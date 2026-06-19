# -*- coding: utf-8 -*-

from odoo import models, fields, api


class UserConfig(models.Model):
    _name = 'user.config'
    _description = 'User Config'

    company = fields.Many2one('res.company', string='Company', required=True)
    plant_code = fields.Integer(string='Plant Code')
    value = fields.Text(string='Value')