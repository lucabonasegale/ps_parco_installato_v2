from odoo import models, fields


class PsProductModule(models.Model):
    _name = 'ps2.product.module'
    _description = 'Modulo Prodotto PS'
    _order = 'product_id, sequence, name'

    name = fields.Char(string='Nome Modulo', required=True)
    code = fields.Char(string='Codice Modulo', required=True)
    product_id = fields.Many2one(
        'ps2.product', string='Prodotto',
        required=True, ondelete='cascade'
    )
    description = fields.Text(string='Descrizione')
    sequence = fields.Integer(default=10)
    active = fields.Boolean(default=True)

    _sql_constraints = [
        ('code_product_unique', 'unique(code, product_id)',
         'Il codice modulo deve essere univoco per prodotto.')
    ]
