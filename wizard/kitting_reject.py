from markupsafe import Markup

from odoo import fields, models, _
from odoo.exceptions import UserError


class KittingRejectWizard(models.TransientModel):
    _name = 'kitting.reject.wizard'
    _description = 'Reject Kitting'

    kitting_id = fields.Many2one(
        'kitting.kitting',
        string='Kitting',
        required=True,
    )
    reason = fields.Text(string='Reason', required=True)

    def action_confirm_reject(self):
        self.ensure_one()
        kitting = self.kitting_id
        if kitting.state not in ('confirmed', 'approved'):
            raise UserError(_('Only a confirmed or approved kitting can be rejected.'))
        if not kitting.user_id:
            raise UserError(_('Set a responsible user before rejecting.'))

        kitting.write({
            'state': 'rejected',
            'reject_reason': self.reason,
        })
        kitting.message_subscribe(partner_ids=kitting.user_id.partner_id.ids)
        reason = Markup('<br/>').join(self.reason.splitlines())
        kitting.message_post(
            body=Markup('<p><strong>%s</strong><br/>%s</p>') % (
                _('Kitting rejected'),
                reason,
            ),
            subtype_xmlid='mail.mt_note',
        )
        kitting.activity_schedule(
            'mail.mail_activity_data_todo',
            user_id=kitting.user_id.id,
            summary=_('Kitting %s rejected') % kitting.name,
            note=self.reason,
        )
        return {'type': 'ir.actions.act_window_close'}
