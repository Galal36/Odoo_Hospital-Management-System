# -*- coding: utf-8 -*-
# from odoo import http


# class HmsAddon(http.Controller):
#     @http.route('/hms_addon/hms_addon', auth='public')
#     def index(self, **kw):
#         return "Hello, world"

#     @http.route('/hms_addon/hms_addon/objects', auth='public')
#     def list(self, **kw):
#         return http.request.render('hms_addon.listing', {
#             'root': '/hms_addon/hms_addon',
#             'objects': http.request.env['hms_addon.hms_addon'].search([]),
#         })

#     @http.route('/hms_addon/hms_addon/objects/<model("hms_addon.hms_addon"):obj>', auth='public')
#     def object(self, obj, **kw):
#         return http.request.render('hms_addon.object', {
#             'object': obj
#         })

