from odoo import fields, models


class KittingTag(models.Model):
    _name = 'kitting.tag'
    _description = 'Kitting Tag'
    _order = 'name'

    name = fields.Char(required=True)
    color = fields.Integer(string='Color')

    _name_uniq = models.Constraint(
        'UNIQUE(name)',
        'A tag with this name already exists.',
    )
