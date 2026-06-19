# -*- coding: utf-8 -*-

import json
from odoo import models, fields, api, _
from odoo.exceptions import UserError


class RigidFsrsRunWizard(models.TransientModel):
    _name = 'rigid.fsrs.run.wizard'
    _description = 'Run Action Trigger Wizard'

    action_trigger_ids = fields.Many2many(
        'rigid.fsrs.action.trigger', string='Action Triggers',
        default=lambda self: self._default_action_triggers())
    company_id = fields.Many2one('res.company', string='Company')
    params = fields.Char(string='Params', readonly=True)
    status_result = fields.Text(string='Status Result', readonly=True)

    def _default_action_triggers(self):
        ids = self.env.context.get('default_action_trigger_ids')
        if ids:
            return ids
        trigger_id = self.env.context.get('default_action_trigger_id')
        if trigger_id:
            return [(6, 0, [trigger_id])]
        return False

    def action_run(self):
        """Execute the trigger functions with config data and params."""
        self.ensure_one()

        if not self.action_trigger_ids:
            raise UserError(_('No Action Trigger selected.'))

        results = []
        for trigger in self.action_trigger_ids:
            result = self._run_single_trigger(trigger)
            results.append({'trigger': trigger.name, 'result': result})
            trigger.write({'status_result': json.dumps(result)})

        summary = ['%s: %s - %s' % (r['trigger'], r['result'].get('status'), r['result'].get('message')) for r in results]
        self.write({'status_result': '\n'.join(summary)})

        return {
            'type': 'ir.actions.act_window',
            'res_model': 'rigid.fsrs.run.wizard',
            'res_id': self.id,
            'view_mode': 'form',
            'target': 'new',
            'context': self.env.context,
        }

    def _run_single_trigger(self, trigger):
        """Run a single action trigger."""
        if not trigger.config_id:
            return {'status': 'error', 'message': 'Action Trigger "%s" has no Config set.' % trigger.name}

        config_data = self._get_config_data(trigger.config_id)

        if not trigger.trigger_function:
            return {'status': 'error', 'message': 'Action Trigger "%s" has no Trigger Function set.' % trigger.name}

        return self._execute_trigger_function(trigger, config_data)

    def _get_config_data(self, config):
        """Fetch data from config's GSheet and return as list of dicts."""
        wizard = self.env['rigid.fsrs.config.gsheet.wizard'].create({
            'config_id': config.id,
            'company_id': self.company_id.id or self.env.company.id,
        })
        wizard.action_fetch_gsheet()

        # Convert lines to list of dicts grouped by record_index
        data = {}
        for line in wizard.result_line_ids:
            rec_idx = line.record_index
            if rec_idx not in data:
                data[rec_idx] = {}
            data[rec_idx][line.column_name] = line.value

        return list(data.values())

    def _execute_trigger_function(self, trigger, config_data):
        """Execute the trigger_function.

        If trigger_function is a method name (e.g. 'sync_backto_default'),
        call that method on the trigger record directly.
        Otherwise, execute it as Python code via exec().
        """
        func_name = trigger.trigger_function.strip()

        # Check if it's a method name defined on the model
        if func_name and hasattr(trigger, func_name) and callable(getattr(trigger, func_name)):
            try:
                method = getattr(trigger, func_name)
                result = method(
                    config_data=config_data,
                    related_field=trigger.related_field,
                    params=self.params or trigger.params or '',
                    company_id=self.company_id.id or trigger.company_id.id,
                )
                return result
            except Exception as e:
                return {'status': 'error', 'message': str(e)}

        # Otherwise execute as Python code
        try:
            local_vars = {
                'env': self.env,
                'model': self.env[trigger.related_model],
                'action_trigger': trigger,
                'config_data': config_data,
                'related_field': trigger.related_field,
                'params': self.params or trigger.params or '',
                'company_id': self.company_id.id or trigger.company_id.id,
            }
            exec(trigger.trigger_function, {}, local_vars)
            result = local_vars.get('result', {'status': 'error', 'message': 'No result variable returned'})
            return result
        except Exception as e:
            return {'status': 'error', 'message': str(e)}
