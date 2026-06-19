# -*- coding: utf-8 -*-
# from odoo import http


# class Skp/rigid.fsrs.action.trigger(http.Controller):
#     @http.route('/skp/rigid.fsrs.action.trigger/skp/rigid.fsrs.action.trigger/', auth='public')
#     def index(self, **kw):
#         return "Hello, world"

#     @http.route('/skp/rigid.fsrs.action.trigger/skp/rigid.fsrs.action.trigger/objects/', auth='public')
#     def list(self, **kw):
#         return http.request.render('skp/rigid.fsrs.action.trigger.listing', {
#             'root': '/skp/rigid.fsrs.action.trigger/skp/rigid.fsrs.action.trigger',
#             'objects': http.request.env['skp/rigid.fsrs.action.trigger.skp/rigid.fsrs.action.trigger'].search([]),
#         })

#     @http.route('/skp/rigid.fsrs.action.trigger/skp/rigid.fsrs.action.trigger/objects/<model("skp/rigid.fsrs.action.trigger.skp/rigid.fsrs.action.trigger"):obj>/', auth='public')
#     def object(self, obj, **kw):
#         return http.request.render('skp/rigid.fsrs.action.trigger.object', {
#             'object': obj
#         })
