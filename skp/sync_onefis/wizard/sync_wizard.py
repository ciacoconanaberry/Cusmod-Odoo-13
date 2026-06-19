# -*- coding: utf-8 -*-

import requests
import json
from odoo import models, fields, api, _
from odoo.exceptions import UserError


class SyncOnefisWizard(models.TransientModel):
    _name = 'sync.onefis.wizard'
    _description = 'Sync Onefis Wizard'

    company_id = fields.Many2one('res.company', string='Company', required=True,
                                  default=lambda self: self.env.company)
    sync_type = fields.Selection([
        ('amt', 'AMT'),
        ('mt', 'MT'),
    ], string='AMT / MT', required=True, default='amt')
    no_id_card = fields.Char(string='No ID Card')
    nopol = fields.Char(string='Nopol')
    start_date = fields.Date(string='Start Date', required=True,
                              default=lambda self: fields.Date.today())
    end_date = fields.Date(string='End Date', required=True,
                            default=lambda self: fields.Date.today())

    @api.onchange('sync_type')
    def _onchange_sync_type(self):
        """Clear fields when switching type."""
        if self.sync_type == 'amt':
            self.nopol = False
        elif self.sync_type == 'mt':
            self.no_id_card = False

    def action_sync(self):
        self.ensure_one()

        if not self.company_id:
            raise UserError(_('Please select a Company.'))

        # Build payload based on sync_type
        payload = {
            'company_id': self.company_id.id,
            'company_code': self.company_id.code or self.company_id.company_registry or '',
            'sync_type': self.sync_type,
        }

        if self.start_date and self.end_date and self.start_date > self.end_date:
            raise UserError(_('Start Date cannot be later than End Date.'))

        payload['start_date'] = self.start_date and self.start_date.isoformat() or ''
        payload['end_date'] = self.end_date and self.end_date.isoformat() or ''

        if self.sync_type == 'amt':
            if not self.no_id_card:
                raise UserError(_('No ID Card is required for AMT sync type.'))
            payload['no_id_card'] = self.no_id_card
        elif self.sync_type == 'mt':
            if not self.nopol:
                raise UserError(_('Nopol is required for MT sync type.'))
            payload['nopol'] = self.nopol

        # TODO: Replace with actual external controller URL
        # This is a placeholder for the external Odoo controller endpoint
        external_url = 'http://your-external-odoo-instance.com/sync_onefis/external_sync'

        try:
            response = requests.post(
                external_url,
                data=json.dumps(payload),
                headers={'Content-Type': 'application/json'},
                timeout=60,
            )
            response.raise_for_status()
            result = response.json()
        except requests.exceptions.ConnectionError:
            raise UserError(_(
                'Cannot connect to external server at %s. '
                'Please check the URL and network connection.'
            ) % external_url)
        except requests.exceptions.Timeout:
            raise UserError(_('Connection timed out while contacting external server.'))
        except requests.exceptions.HTTPError as e:
            raise UserError(_(
                'External server returned HTTP error: %s'
            ) % str(e))
        except (ValueError, json.JSONDecodeError):
            raise UserError(_('Invalid response from external server (not valid JSON).'))
        except requests.exceptions.RequestException as e:
            raise UserError(_('Request failed: %s') % str(e))

        # If we get here, sync was successful
        # Show success message with optional result data
        message = _('Sync completed successfully!')
        if result and result.get('message'):
            message = result['message']

        return {
            'type': 'ir.actions.act_window',
            'res_model': 'sync.onefis.wizard',
            'res_id': self.id,
            'view_mode': 'form',
            'target': 'new',
            'context': self.env.context,
        }