# -*- coding: utf-8 -*-

import csv
import io
import re
import requests
from odoo import models, fields, api, _
from odoo.exceptions import UserError
from odoo.addons.sf import selection as sf


class RigidFsrsActionTrigger(models.Model):
    _name = 'rigid.fsrs.action.trigger'
    _description = 'Rigid FSRS Action Trigger'
    _rec_name = 'name'
    _order = 'id desc'

    name = fields.Char(string='Name', required=True)
    company_id = fields.Many2one(
        'res.company', string='Company',
        required=False, ondelete='cascade', index=True)
    config_id = fields.Many2one(
        'rigid.fsrs.config', string='Config',
        required=False, ondelete='cascade', index=True)

    # Relation Context tab
    related_model = fields.Char(string='Related Model', required=True)
    related_field = fields.Char(string='Related Field', required=True)
    related_field_type = fields.Selection(
        sf._domain_related_field_type, string='Related Field Type',
        required=True)
    trigger_function = fields.Text(string='Trigger Function')
    params = fields.Char(string='Params')
    status_result = fields.Text(string='Status Result')

    def action_run(self):
        """Open the Run wizard for this action trigger."""
        self.ensure_one()
        return {
            'type': 'ir.actions.act_window',
            'name': 'Run Action Trigger',
            'res_model': 'rigid.fsrs.run.wizard',
            'view_mode': 'form',
            'target': 'new',
            'context': {
                'default_action_trigger_ids': [(6, 0, [self.id])],
                'default_company_id': self.company_id.id,
                'default_params': self.params,
            },
        }

    def action_run_multi(self):
        """Called from tree view Action button. Run selected triggers."""
        return {
            'type': 'ir.actions.act_window',
            'name': 'Run Action Triggers',
            'res_model': 'rigid.fsrs.run.wizard',
            'view_mode': 'form',
            'target': 'new',
            'context': {
                'default_action_trigger_ids': [(6, 0, self.ids)],
            },
        }

    def _extract_sheet_id(self, url):
        match = re.search(r'/d/([a-zA-Z0-9_-]+)', url)
        return match.group(1) if match else False

    def _extract_gid(self, url):
        match = re.search(r'gid=(\d+)', url)
        return match.group(1) if match else '0'

    def _fetch_gsheet_data(self, config, company_registry=None):
        """Fetch data from Google Sheet based on config and filter by company_registry.
        
        Returns tuple (data_rows, return_cols)
        - data_rows: list of dicts containing filter_column and return_column values
        - return_cols: list of return column names
        """
        self.ensure_one()

        # Parse URL
        url = config.url.strip()
        sheet_id = self._extract_sheet_id(url)
        gid = self._extract_gid(url)
        if not sheet_id:
            raise UserError(_('Invalid Google Sheet URL: %s') % url)

        # Download as CSV
        export_url = 'https://docs.google.com/spreadsheets/d/{}/export?format=csv&gid={}'.format(sheet_id, gid)
        try:
            response = requests.get(export_url, timeout=30)
            response.raise_for_status()
            response.encoding = 'utf-8'
        except requests.exceptions.RequestException as e:
            raise UserError(_('Failed to fetch Google Sheet data: %s') % str(e))

        # Parse CSV
        reader = csv.reader(io.StringIO(response.text))
        rows = list(reader)
        if not rows:
            raise UserError(_('The sheet is empty.'))

        # Get configured columns
        filter_cols = config._get_filter_columns()
        return_cols = config._get_return_columns()
        add_cols = config._get_add_columns()

        if not filter_cols:
            raise UserError(_('filter_column is empty.'))
        if not return_cols:
            raise UserError(_('return_column is empty.'))

        all_needed_cols = list(filter_cols) + list(return_cols) + list(add_cols)

        # Find header row
        header_idx = None
        col_map = {}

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
        if company_registry:
            filter_val = company_registry.strip().lower()
            filtered = []
            for rec in data_rows:
                matched = False
                for fc in filter_cols:
                    if fc in rec and filter_val in rec[fc].lower():
                        matched = True
                        break
                if matched:
                    filtered.append(rec)
            data_rows = filtered

        return data_rows, return_cols

    def sync_backto_default(self, company_id=None, related_field=None, params=None, config_data=None):
        """
        Trigger function: read GSheet, then sync data back to related_model.
        
        1. Baca data dari Google Sheet berdasarkan config_id
           - filter_column untuk filter by company_registry
           - return_column sebagai nilai yang akan diupdate
        2. Cari Table/model == related_model
        3. Cari Kolom == related_field
        4. Ubah data related_model[related_field].value = return_column.value
        5. Return {'status': 'success/error', 'message': '...'}
        
        Return: dict {'status': 'success/error', 'message': '...'}
        """
        Model = self.env[self.related_model]

        if not company_id:
            return {'status': 'error', 'message': 'No company selected'}
        if not self.config_id:
            return {'status': 'error', 'message': 'No Config set'}

        # 1. Baca data dari Google Sheet
        try:
            company = self.env['res.company'].browse(company_id)
            company_registry = company.company_registry if company else ''

            data_rows, return_cols = self._fetch_gsheet_data(
                self.config_id,
                company_registry=company_registry,
            )
        except (UserError, Exception) as e:
            return {'status': 'error', 'message': str(e)}

        if not data_rows:
            return {'status': 'error', 'message': 'No data found from sheet'}

        # 2. Cari record di related_model
        record = Model.search([('company', '=', company_id)], limit=1)
        if not record:
            return {'status': 'error', 'message': 'No record found in model %s for company %s' % (self.related_model, company_id)}

        # 3. Ambil nilai return column dari baris pertama data sheet
        row = data_rows[0]
        return_value = None
        for rc in return_cols:
            if rc in row:
                return_value = row[rc]
                break

        if return_value is None:
            return {'status': 'error', 'message': 'Return column %s not found in sheet data' % ', '.join(return_cols)}

        # 4. Update related_field dengan nilai return column
        try:
            record.write({related_field: return_value})
        except Exception as e:
            return {'status': 'error', 'message': 'Failed to update field %s: %s' % (related_field, str(e))}

        return {
            'status': 'success',
            'message': 'Successfully updated %s.%s = %s' % (self.related_model, related_field, return_value),
        }