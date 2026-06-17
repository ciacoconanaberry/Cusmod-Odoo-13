# -*- coding: utf-8 -*-

import csv
import io
import re
import requests
from odoo import models, fields, api, _
from odoo.exceptions import UserError


class RigidFsrsConfigGsheetWizard(models.TransientModel):
    _name = 'rigid.fsrs.config.gsheet.wizard'
    _description = 'GSheet Data Viewer'

    config_id = fields.Many2one('rigid.fsrs.config', string='Configuration', required=True,
                                 default=lambda self: self.env.context.get('default_config_id'))
    company_id = fields.Many2one('res.company', string='Company', required=True,
                                  default=lambda self: self.env.company)
    
    # Result fields
    result_line_ids = fields.One2many('rigid.fsrs.config.gsheet.line', 'wizard_id', 
                                       string='Result Data', readonly=True)
    show_result = fields.Boolean(string='Show Result', default=False)

    def action_fetch_gsheet(self):
        """Fetch data from Google Sheet: filter by filter_column, display return_column."""
        self.ensure_one()
        
        if not self.config_id:
            raise UserError(_('No configuration selected.'))
        if not self.company_id:
            raise UserError(_('Please select a Company.'))
        if not self.company_id.company_registry:
            raise UserError(_('Company "%s" has no Company Registry set. Please fill it first.') % self.company_id.name)
        
        # Parse URL to get sheet ID and gid
        url = self.config_id.url.strip()
        sheet_id = self._extract_sheet_id(url)
        gid = self._extract_gid(url)
        if not sheet_id:
            raise UserError(_('Invalid Google Sheet URL: %s') % url)
        
        # Download as CSV (public sheet)
        export_url = f'https://docs.google.com/spreadsheets/d/{sheet_id}/export?format=csv&gid={gid}'
        try:
            response = requests.get(export_url, timeout=30)
            response.raise_for_status()
            response.encoding = 'utf-8'
        except requests.exceptions.RequestException as e:
            raise UserError(_('Failed to fetch Google Sheet data: %s') % str(e))
        
        # Parse CSV
        csv_content = response.text
        reader = csv.reader(io.StringIO(csv_content))
        rows = list(reader)
        if not rows:
            raise UserError(_('The sheet is empty.'))
        
        # Get configured columns from model
        filter_cols = self.config_id._get_filter_columns()   # e.g. ['Plant Code', 'LPG Terminal']
        return_cols = self.config_id._get_return_columns()   # e.g. ['Status Default', 'DI', 'PTI']
        add_cols = self.config_id._get_add_columns()         # additional display columns
        
        if not filter_cols:
            raise UserError(_('filter_column is empty. Please set at least one filter column.'))
        if not return_cols:
            raise UserError(_('return_column is empty. Please set at least one return column.'))
        
        # Build list of all columns to look for in sheet headers
        all_needed_cols = list(filter_cols) + list(return_cols) + list(add_cols)
        
        # Find header row by looking for column name matches
        header_idx = None
        col_map = {}  # display_col_name -> sheet_col_index
        
        for row_idx, row in enumerate(rows):
            if not row:
                continue
            found = {}
            for col_name in all_needed_cols:
                cn_lower = col_name.lower().strip()
                for cidx, cell in enumerate(row):
                    cl_lower = cell.strip().lower()
                    if cl_lower == cn_lower or (len(cn_lower) > 2 and cn_lower in cl_lower):
                        found[col_name] = cidx
                        break
            if found:
                header_idx = row_idx
                col_map = found
                break
        
        if header_idx is None:
            raise UserError(_('Could not find header row with columns: %s') % ', '.join(all_needed_cols))
        
        # Parse data rows
        data_rows = []
        for row_idx in range(header_idx + 1, len(rows)):
            row = rows[row_idx]
            if not row or not any(c.strip() for c in row):
                continue
            record = {}
            has_data = False
            for col_name, col_i in col_map.items():
                if col_i < len(row):
                    val = row[col_i].strip()
                    if val:
                        has_data = True
                    record[col_name] = val
            if has_data:
                data_rows.append(record)
        
        if not data_rows:
            raise UserError(_('No data rows found in the sheet.'))
        
        # Filter by company_registry matching filter_column values
        filter_val = self.company_id.company_registry.strip().lower()
        filtered = []
        for rec in data_rows:
            matched = False
            for fc in filter_cols:
                if fc in rec and filter_val in rec[fc].lower():
                    matched = True
                    break
            if matched:
                filtered.append(rec)
        
        if not filtered:
            raise UserError(_('No data found for Company Registry "%s" in column(s): %s') % 
                          (self.company_id.company_registry, ', '.join(filter_cols)))
        
        # Build display columns: filter_cols + add_cols + return_cols
        display_cols = list(filter_cols)
        for c in add_cols:
            if c not in display_cols:
                display_cols.append(c)
        for c in return_cols:
            if c not in display_cols:
                display_cols.append(c)
        
        # Store column headers for view reference
        self._set_column_headers(display_cols)
        
        # Clear old lines and create new ones
        self.result_line_ids.unlink()
        
        line_vals = []
        for rec in filtered:
            line_data = {}
            for col in display_cols:
                mapped = self._find_mapped_column(col, col_map)
                line_data[col] = rec.get(mapped, '')
            
            vals = {'col01': '', 'col02': '', 'col03': '', 'col04': '', 'col05': '',
                    'col06': '', 'col07': '', 'col08': '', 'col09': '', 'col10': ''}
            for i, col in enumerate(display_cols):
                if i < 10:
                    vals['col%02d' % (i + 1)] = line_data.get(col, '')
            
            line_vals.append((0, 0, vals))
        
        self.result_line_ids = line_vals
        self.show_result = True
        
        return {
            'type': 'ir.actions.act_window',
            'res_model': 'rigid.fsrs.config.gsheet.wizard',
            'res_id': self.id,
            'view_mode': 'form',
            'target': 'new',
            'context': self.env.context,
        }
    
    def _find_mapped_column(self, col_name, col_map):
        """Find actual key in col_map matching col_name (case-insensitive)."""
        cn_lower = col_name.lower().strip()
        for k in col_map:
            if k.lower().strip() == cn_lower or cn_lower in k.lower().strip():
                return k
        return col_name
    
    def _set_column_headers(self, columns):
        headers = ' | '.join(columns[:10])
        self.column_headers = headers
    
    column_headers = fields.Char(string='Column Headers', readonly=True)
    
    def _extract_sheet_id(self, url):
        match = re.search(r'/d/([a-zA-Z0-9_-]+)', url)
        return match.group(1) if match else False
    
    def _extract_gid(self, url):
        match = re.search(r'gid=(\d+)', url)
        return match.group(1) if match else '0'


class RigidFsrsConfigGsheetLine(models.TransientModel):
    _name = 'rigid.fsrs.config.gsheet.line'
    _description = 'GSheet Data Line'
    
    wizard_id = fields.Many2one('rigid.fsrs.config.gsheet.wizard', string='Wizard', ondelete='cascade')
    col01 = fields.Char(string='Col 01', readonly=True)
    col02 = fields.Char(string='Col 02', readonly=True)
    col03 = fields.Char(string='Col 03', readonly=True)
    col04 = fields.Char(string='Col 04', readonly=True)
    col05 = fields.Char(string='Col 05', readonly=True)
    col06 = fields.Char(string='Col 06', readonly=True)
    col07 = fields.Char(string='Col 07', readonly=True)
    col08 = fields.Char(string='Col 08', readonly=True)
    col09 = fields.Char(string='Col 09', readonly=True)
    col10 = fields.Char(string='Col 10', readonly=True)