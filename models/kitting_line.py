from odoo import api, fields, models, _
from odoo.exceptions import ValidationError


class KittingLine(models.Model):
    _name = 'kitting.line'
    _description = 'Kitting Line'
    _order = 'id'

    kitting_id = fields.Many2one(
        'kitting.kitting',
        string='Kitting',
        required=True,
        ondelete='cascade',
        index=True,
    )
    product_id = fields.Many2one(
        'product.product',
        string='Product',
        required=True,
        ondelete='restrict',
    )
    quantity = fields.Float(
        string='Quantity',
        required=True,
        default=1.0,
        digits='Product Unit of Measure',
    )
    price = fields.Float(
        string='Price',
        related='product_id.lst_price',
        store=True,
        readonly=True,
        digits='Product Price',
    )
    currency_id = fields.Many2one(
        'res.currency',
        related='kitting_id.currency_id',
        store=True,
    )
    total_price = fields.Monetary(
        string='Total Price',
        compute='_compute_total_price',
        store=True,
        currency_field='currency_id',
    )

    @api.depends('quantity', 'price')
    def _compute_total_price(self):
        for line in self:
            line.total_price = line.quantity * line.price

    @api.constrains('quantity')
    def _check_quantity(self):
        for line in self:
            if line.quantity <= 0:
                raise ValidationError(_('Component quantity must be greater than zero.'))
