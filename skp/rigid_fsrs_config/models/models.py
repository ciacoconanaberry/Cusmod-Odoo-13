# -*- coding: utf-8 -*-

import json
from odoo import models, fields, api, _
from odoo.exceptions import ValidationError


class RigidFsrsConfig(models.Model):
    _name = 'rigid.fsrs.config'
    _description = 'Rigid FSRS Configuration'
    _rec_name = 'title'
    _order = 'id desc'

    title = fields.Char(string='Title', required=True)
    url = fields.Char(string='URL', required=True)
    sheet_name = fields.Char(string='Sheet Name', required=True)
    filter_column = fields.Char(string='Filter Column', required=True,
                                 help='Comma-separated column names for filtering (e.g. LPG Terminal, Plant Code)')
    add_column = fields.Text(string='Add Column', required=True,
                              help='Additional columns to display, comma-separated')
    return_column = fields.Char(string='Return Column', required=True,
                                 help='Comma-separated column names to return (e.g. Status Default, DI, PTI)')

    _sql_constraints = [
        ('unique_url', 'unique(url)', 'URL must be unique! This URL is already used by another configuration.'),
    ]

    @api.constrains('filter_column', 'add_column', 'return_column')
    def _check_columns(self):
        for rec in self:
            for field_name in ['filter_column', 'add_column', 'return_column']:
                val = getattr(rec, field_name)
                if val:
                    # Allow comma-separated values
                    items = [x.strip() for x in val.split(',') if x.strip()]
                    if not items:
                        raise ValidationError(_('%s cannot be empty.') % field_name)

    def _get_column_list(self, field_name):
        """Convert a comma-separated field value to a list of strings."""
        val = getattr(self, field_name)
        if not val:
            return []
        return [x.strip() for x in val.split(',') if x.strip()]

    def _get_filter_columns(self):
        """Get filter columns as list."""
        return self._get_column_list('filter_column')

    def _get_return_columns(self):
        """Get return columns as list."""
        return self._get_column_list('return_column')

    def _get_add_columns(self):
        """Get add columns as list."""
        return self._get_column_list('add_column')

    def _get_all_display_columns(self):
        """Get all columns that should be displayed/used for matching."""
        result = []
        result.extend(self._get_filter_columns())
        result.extend(self._get_add_columns())
        result.extend(self._get_return_columns())
        # Remove duplicates while preserving order
        seen = set()
        unique = []
        for col in result:
            if col.lower() not in seen:
                seen.add(col.lower())
                unique.append(col)
        return unique

    def action_open_gsheet_wizard(self):
        """Open the GSheet reader wizard for this config record."""
        self.ensure_one()
        return {
            'type': 'ir.actions.act_window',
            'name': 'Read GSheet Data',
            'res_model': 'rigid.fsrs.config.gsheet.wizard',
            'view_mode': 'form',
            'target': 'new',
            'context': {
                'default_config_id': self.id,
            },
        }
