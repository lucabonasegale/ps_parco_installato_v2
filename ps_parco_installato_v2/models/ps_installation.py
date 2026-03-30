from odoo import models, fields, api


class PsInstallation(models.Model):
    _name = 'ps2.installation'
    _description = 'Installazione Cliente'
    _rec_name = 'display_name'
    _order = 'partner_id, product_id'

    # --- Campi principali ---
    partner_id = fields.Many2one(
        'res.partner', string='Cliente',
        required=True, index=True
    )
    product_id = fields.Many2one(
        'ps.product', string='Prodotto',
        required=True, index=True
    )
    channel = fields.Selection([
        ('direct', 'Diretto'),
        ('swh', 'Tramite SWH Partner'),
    ], string='Canale', required=True, default='direct')

    swh_partner_id = fields.Many2one(
        'res.partner', string='SWH Partner',
        domain=[('is_company', '=', True)],
        help='Valorizzare solo se il canale è SWH'
    )
    state = fields.Selection([
        ('active', 'Attivo'),
        ('trial', 'Trial'),
        ('migrating', 'In Migrazione'),
        ('inactive', 'Non Attivo'),
    ], string='Stato', required=True, default='active', index=True)

    version = fields.Char(string='Versione')
    date_start = fields.Date(string='Data Attivazione')
    date_end = fields.Date(string='Data Disattivazione')
    notes = fields.Text(string='Note')

    # --- Righe moduli ---
    module_line_ids = fields.One2many(
        'ps2.installation.module', 'installation_id',
        string='Moduli'
    )

    # --- Campi calcolati ---
    display_name = fields.Char(
        compute='_compute_display_name',
        store=True, string='Nome'
    )
    active_module_count = fields.Integer(
        compute='_compute_module_count',
        string='Moduli Attivi', store=True
    )
    total_module_count = fields.Integer(
        compute='_compute_module_count',
        string='Moduli Totali', store=True
    )

    _sql_constraints = [
        ('partner_product_unique', 'unique(partner_id, product_id)',
         "Esiste già un'installazione per questo cliente e prodotto.")
    ]

    @api.depends('partner_id', 'product_id')
    def _compute_display_name(self):
        for rec in self:
            partner = rec.partner_id.name or ''
            product = rec.product_id.name or ''
            rec.display_name = f"{partner} – {product}"

    @api.depends('module_line_ids', 'module_line_ids.state')
    def _compute_module_count(self):
        for rec in self:
            rec.total_module_count = len(rec.module_line_ids)
            rec.active_module_count = len(
                rec.module_line_ids.filtered(lambda l: l.state == 'active')
            )

    @api.onchange('product_id')
    def _onchange_product_id(self):
        """Popola automaticamente tutte le righe moduli del prodotto selezionato."""
        if self.product_id and not self.module_line_ids:
            new_lines = []
            for module in self.product_id.module_ids:
                new_lines.append((0, 0, {
                    'module_id': module.id,
                    'state': 'inactive',
                }))
            self.module_line_ids = new_lines

    @api.onchange('channel')
    def _onchange_channel(self):
        if self.channel == 'direct':
            self.swh_partner_id = False
