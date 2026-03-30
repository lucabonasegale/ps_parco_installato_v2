from odoo import models, fields


class PsInstallationModule(models.Model):
    _name = 'ps2.installation.module'
    _description = 'Modulo Installato'
    _order = 'installation_id, module_id'

    installation_id = fields.Many2one(
        'ps2.installation', string='Installazione',
        required=True, ondelete='cascade', index=True
    )
    module_id = fields.Many2one(
        'ps2.product.module', string='Modulo',
        required=True
    )
    # Campi denormalizzati per report/filtri più veloci
    product_id = fields.Many2one(
        related='installation_id.product_id',
        store=True, string='Prodotto', index=True
    )
    partner_id = fields.Many2one(
        related='installation_id.partner_id',
        store=True, string='Cliente', index=True
    )
    channel = fields.Selection(
        related='installation_id.channel',
        store=True, string='Canale'
    )
    swh_partner_id = fields.Many2one(
        related='installation_id.swh_partner_id',
        store=True, string='SWH Partner'
    )

    state = fields.Selection([
        ('active', 'Attivo'),
        ('inactive', 'Non Attivo'),
    ], string='Stato', required=True, default='inactive', index=True)

    date_activated = fields.Date(string='Data Attivazione Modulo')
    notes = fields.Text(string='Note')
