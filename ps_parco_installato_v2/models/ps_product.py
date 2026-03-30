from odoo import models, fields, api


class PsProduct(models.Model):
    _name = 'ps2.product'
    _description = 'Prodotto PS'
    _order = 'name'

    name = fields.Char(string='Nome Prodotto', required=True)
    code = fields.Char(string='Codice', required=True)
    description = fields.Text(string='Descrizione')
    active = fields.Boolean(default=True)
    color = fields.Integer(string='Colore')

    module_ids = fields.One2many(
        'ps2.product.module', 'product_id',
        string='Moduli'
    )
    module_count = fields.Integer(
        compute='_compute_counts',
        string='N° Moduli'
    )
    installation_count = fields.Integer(
        compute='_compute_counts',
        string='N° Installazioni Attive'
    )

    _sql_constraints = [
        ('code_unique', 'unique(code)', 'Il codice prodotto deve essere univoco.')
    ]

    @api.depends('module_ids')
    def _compute_counts(self):
        for rec in self:
            rec.module_count = len(rec.module_ids)
            rec.installation_count = self.env['ps2.installation'].search_count([
                ('product_id', '=', rec.id),
                ('state', '=', 'active'),
            ])
