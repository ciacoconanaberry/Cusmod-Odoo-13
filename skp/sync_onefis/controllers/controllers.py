# -*- coding: utf-8 -*-
# from odoo import http


# class SyncOnefis(http.Controller):
#     @http.route('/sync_onefis/sync_onefis/', auth='public')
#     def index(self, **kw):
#         return "Hello, world"

#     @http.route('/sync_onefis/sync_onefis/objects/', auth='public')
#     def list(self, **kw):
#         return http.request.render('sync_onefis.listing', {
#             'root': '/sync_onefis/sync_onefis',
#             'objects': http.request.env['sync_onefis.sync_onefis'].search([]),
#         })

#     @http.route('/sync_onefis/sync_onefis/objects/<model("sync_onefis.sync_onefis"):obj>/', auth='public')
#     def object(self, obj, **kw):
#         return http.request.render('sync_onefis.object', {
#             'object': obj
#         })
