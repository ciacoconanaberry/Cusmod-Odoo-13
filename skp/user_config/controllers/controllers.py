# -*- coding: utf-8 -*-
# from odoo import http


# class Skp/user.config(http.Controller):
#     @http.route('/skp/user.config/skp/user.config/', auth='public')
#     def index(self, **kw):
#         return "Hello, world"

#     @http.route('/skp/user.config/skp/user.config/objects/', auth='public')
#     def list(self, **kw):
#         return http.request.render('skp/user.config.listing', {
#             'root': '/skp/user.config/skp/user.config',
#             'objects': http.request.env['skp/user.config.skp/user.config'].search([]),
#         })

#     @http.route('/skp/user.config/skp/user.config/objects/<model("skp/user.config.skp/user.config"):obj>/', auth='public')
#     def object(self, obj, **kw):
#         return http.request.render('skp/user.config.object', {
#             'object': obj
#         })
