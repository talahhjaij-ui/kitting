from odoo import api, fields, models, _
from odoo.exceptions import UserError

# draft -> confirmed -> approved -> done
# confirmed or approved -> rejected (wizard posts the reason)



class Kitting(models.Model):
    _name = 'kitting.kitting'
    _description = 'Kitting'
    _inherit = ['mail.thread', 'mail.activity.mixin']
    _order = 'id desc'

    name = fields.Char(
        string='Name',
        required=True,
        copy=False,
        readonly=True,
        default=lambda self: _('New'),
        tracking=True,
    )
    state = fields.Selection(
        selection=[
            ('draft', 'Draft'),
            ('confirmed', 'Confirmed'),
            ('approved', 'Approved'),
            ('done', 'Done'),
            ('rejected', 'Rejected'),
        ],
        string='Status',
        default='draft',
        required=True,
        copy=False,
        tracking=True,
        index=True,
    )
    validity_date = fields.Date(string='Validity Date', tracking=True)
    tag_ids = fields.Many2many(
        'kitting.tag',
        'kitting_tag_rel',
        'kitting_id',
        'tag_id',
        string='Tags',
    )
    image = fields.Image(string='Image', max_width=1920, max_height=1920)
    quantity = fields.Float(
        string='Quantity',
        default=1.0,
        digits='Product Unit of Measure',
        tracking=True,
    )
    price = fields.Monetary(
        string='Price',
        currency_field='currency_id',
        tracking=True,
        help='Selling price of this kit. It is entered on the kit and is independent of the component lines.',
    )
    currency_id = fields.Many2one(
        'res.currency',
        string='Currency',
        required=True,
        default=lambda self: self.env.company.currency_id,
    )
    user_id = fields.Many2one(
        'res.users',
        string='Responsible',
        default=lambda self: self.env.user,
        tracking=True,
    )
    line_ids = fields.One2many(
        'kitting.line',
        'kitting_id',
        string='Components',
        copy=True,
    )
    total_price = fields.Monetary(
        string='Total Price',
        compute='_compute_total_price',
        store=True,
        currency_field='currency_id',
        tracking=True,
        help='Sum of the component line totals.',
    )
    reject_reason = fields.Text(string='Rejection Reason', copy=False, readonly=True)
    similar_kitting_count = fields.Integer(
        string='Similar Kittings',
        compute='_compute_similar_kitting_count',
    )

    _name_uniq = models.Constraint(
        'UNIQUE(name)',
        'This kitting reference already exists.',
    )

    @api.depends('line_ids.total_price')
    def _compute_total_price(self):
        for kit in self:
            kit.total_price = sum(kit.line_ids.mapped('total_price'))

    @api.depends('line_ids.product_id')
    def _compute_similar_kitting_count(self):
        for kit in self:
            product_ids = kit.line_ids.product_id.ids
            if not isinstance(kit.id, int) or not product_ids:
                kit.similar_kitting_count = 0
                continue
            kit.similar_kitting_count = self.search_count([
                ('id', '!=', kit.id),
                ('line_ids.product_id', 'in', product_ids),
            ])

    @api.model_create_multi
    def create(self, vals_list):
        for vals in vals_list:
            if vals.get('name', _('New')) == _('New'):
                vals['name'] = self.env['ir.sequence'].next_by_code('kitting.kitting') or _('New')
        return super().create(vals_list)

    def copy(self, default=None):
        default = dict(default or {})
        default.update({
            'name': _('New'),
            'state': 'draft',
            'reject_reason': False,
        })
        return super().copy(default)

    def action_confirm(self):
        for kit in self:
            if kit.state != 'draft':
                continue
            if kit.quantity <= 0:
                raise UserError(_('Quantity must be greater than zero.'))
            if not kit.line_ids:
                raise UserError(_('Add at least one component before confirming.'))
        self.filtered(lambda kit: kit.state == 'draft').write({'state': 'confirmed'})
        return True

    def action_approve(self):
        today = fields.Date.context_today(self)
        for kit in self:
            if kit.state != 'confirmed':
                continue
            if not kit.validity_date:
                raise UserError(_('Set a validity date before approval.'))
            if kit.validity_date < today:
                raise UserError(_('The validity date is already past.'))
        self.filtered(lambda kit: kit.state == 'confirmed').write({'state': 'approved'})
        return True

    def action_done(self):
        self.filtered(lambda kit: kit.state == 'approved').write({'state': 'done'})
        return True

    def action_reject(self):
        self.ensure_one()
        if self.state not in ('confirmed', 'approved'):
            raise UserError(_('Only a confirmed or approved kitting can be rejected.'))
        return {
            'type': 'ir.actions.act_window',
            'name': _('Reject Kitting'),
            'res_model': 'kitting.reject.wizard',
            'view_mode': 'form',
            'target': 'new',
            'context': {'default_kitting_id': self.id},
        }

    def action_view_similar_kittings(self):
        self.ensure_one()
        product_ids = self.line_ids.product_id.ids
        if not product_ids:
            return {
                'type': 'ir.actions.client',
                'tag': 'display_notification',
                'params': {
                    'title': _('No products'),
                    'message': _('Add component lines before looking for similar kittings.'),
                    'type': 'warning',
                    'sticky': False,
                },
            }
        return {
            'type': 'ir.actions.act_window',
            'name': _('Similar Kittings'),
            'res_model': 'kitting.kitting',
            'view_mode': 'list,form',
            'domain': [
                ('id', '!=', self.id),
                ('line_ids.product_id', 'in', product_ids),
            ],
            'context': {'create': False},
        }
