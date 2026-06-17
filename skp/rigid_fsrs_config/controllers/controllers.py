# -*- coding: utf-8 -*-
# from odoo import http


# class RigidFsrsConfig(http.Controller):
#     @http.route('/rigid_fsrs_config/rigid_fsrs_config/', auth='public')
#     def index(self, **kw):
#         return "Hello, world"

#     @http.route('/rigid_fsrs_config/rigid_fsrs_config/objects/', auth='public')
#     def list(self, **kw):
#         return http.request.render('rigid_fsrs_config.listing', {
#             'root': '/rigid_fsrs_config/rigid_fsrs_config',
#             'objects': http.request.env['rigid_fsrs_config.rigid_fsrs_config'].search([]),
#         })

#     @http.route('/rigid_fsrs_config/rigid_fsrs_config/objects/<model("rigid_fsrs_config.rigid_fsrs_config"):obj>/', auth='public')
#     def object(self, obj, **kw):
#         return http.request.render('rigid_fsrs_config.object', {
#             'object': obj
#         })
