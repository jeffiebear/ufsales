from odoo import http
from odoo.http import request
from odoo.exceptions import AccessDenied

class ImpersonateController(http.Controller):

    @http.route('/impersonate/<int:user_id>', type='http', auth='user', website=False)
    def impersonate_user(self, user_id):
        if not request.env.user.has_group('base.group_system'):
            raise AccessDenied("Only admins can impersonate.")

        target_user = request.env['res.users'].sudo().browse(user_id)
        if target_user.id == 1:
            raise AccessDenied("Cannot impersonate the superuser.")

        # Keep the admin's id across the switch. logout() empties the session, so the id is
        # read before it and written back after it; stored the other way round it was wiped,
        # and "Stop Impersonating" had nothing to go back to.
        original_uid = request.session.get('original_uid') or request.session.uid

        request.session.logout(keep_db=True)
        request.session.uid = target_user.id
        request.session['original_uid'] = original_uid

        return request.redirect('/web')

    @http.route('/stop-impersonation', type='http', auth='user', website=False)
    def stop_impersonation(self):
        original_uid = request.session.get('original_uid')
        if original_uid:
            request.session.logout(keep_db=True)
            request.session.uid = original_uid
        return request.redirect('/web')

    @http.route('/web/session/info', type='json', auth="user")
    def session_info(self):
        # Call Odoo’s built-in method
        info = request.env['ir.http'].session_info()
        # Inject our custom field
        info['original_uid'] = request.session.get('original_uid')
        return info
