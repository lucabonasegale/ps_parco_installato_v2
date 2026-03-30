from odoo import models, fields, api, _
from odoo.exceptions import UserError


class PsGapAnalysisWizard(models.TransientModel):
    _name = 'ps2.gap.analysis.wizard'
    _description = 'Gap Analysis – Chi non ha il modulo X'

    analysis_type = fields.Selection([
        ('missing_module', 'Chi NON ha un modulo specifico'),
        ('missing_product', 'Chi NON ha un prodotto'),
        ('no_active_modules', 'Chi ha il prodotto ma zero moduli attivi'),
    ], string='Tipo Analisi', required=True, default='missing_module')

    # Campi per "missing_module"
    product_id = fields.Many2one('ps2.product', string='Prodotto')
    module_id = fields.Many2one(
        'ps2.product.module', string='Modulo',
        domain="[('product_id', '=', product_id)]"
    )

    # Filtri comuni
    channel_filter = fields.Selection([
        ('all', 'Tutti'),
        ('direct', 'Solo Diretti'),
        ('swh', 'Solo SWH'),
    ], string='Canale', default='all')

    swh_partner_id = fields.Many2one(
        'res.partner', string='Filtra per SWH Partner',
        domain=[('is_company', '=', True)]
    )

    # Risultato preview
    result_count = fields.Integer(
        string='Clienti trovati', readonly=True
    )
    result_partner_ids = fields.Many2many(
        'res.partner', string='Clienti', readonly=True
    )

    @api.onchange('product_id')
    def _onchange_product_id(self):
        self.module_id = False

    def _get_base_domain(self):
        domain = [('state', '=', 'active')]
        if self.channel_filter != 'all':
            domain.append(('channel', '=', self.channel_filter))
        if self.swh_partner_id:
            domain.append(('swh_partner_id', '=', self.swh_partner_id.id))
        if self.product_id and self.analysis_type != 'missing_product':
            domain.append(('product_id', '=', self.product_id.id))
        return domain

    def action_run_analysis(self):
        if self.analysis_type == 'missing_module':
            return self._run_missing_module()
        elif self.analysis_type == 'missing_product':
            return self._run_missing_product()
        elif self.analysis_type == 'no_active_modules':
            return self._run_no_active_modules()

    def _run_missing_module(self):
        if not self.product_id or not self.module_id:
            raise UserError(_(
                'Seleziona un prodotto e un modulo per eseguire '
                'la Gap Analysis.'
            ))

        # Tutti i clienti attivi con questo prodotto
        all_installations = self.env['ps2.installation'].search(
            self._get_base_domain()
        )

        # Tra questi, chi NON ha il modulo attivo
        missing_partner_ids = []
        for inst in all_installations:
            has_module_active = any(
                line.module_id.id == self.module_id.id and line.state == 'active'
                for line in inst.module_line_ids
            )
            if not has_module_active:
                missing_partner_ids.append(inst.partner_id.id)

        return self._open_partner_list(
            missing_partner_ids,
            title=_(
                f'Clienti senza "{self.module_id.name}" '
                f'({self.product_id.name}) – '
                f'{len(missing_partner_ids)} trovati'
            )
        )

    def _run_missing_product(self):
        if not self.product_id:
            raise UserError(_('Seleziona un prodotto.'))

        # Tutti i partner che hanno almeno un'installazione attiva di questo prodotto
        domain = [
            ('product_id', '=', self.product_id.id),
            ('state', '=', 'active'),
        ]
        if self.channel_filter != 'all':
            domain.append(('channel', '=', self.channel_filter))

        partners_with_product = self.env['ps2.installation'].search(
            domain
        ).mapped('partner_id').ids

        # Tutti i partner che hanno almeno un'installazione (qualsiasi prodotto)
        all_partners_with_any_installation = self.env['ps2.installation'].search(
            [('state', '=', 'active')]
        ).mapped('partner_id').ids

        # Chi ha qualcosa ma NON questo prodotto
        missing = list(
            set(all_partners_with_any_installation) - set(partners_with_product)
        )

        return self._open_partner_list(
            missing,
            title=_(
                f'Clienti senza "{self.product_id.name}" '
                f'(ma con altri prodotti) – {len(missing)} trovati'
            )
        )

    def _run_no_active_modules(self):
        if not self.product_id:
            raise UserError(_('Seleziona un prodotto.'))

        domain = self._get_base_domain()
        all_installations = self.env['ps2.installation'].search(domain)

        missing_partner_ids = []
        for inst in all_installations:
            if inst.active_module_count == 0:
                missing_partner_ids.append(inst.partner_id.id)

        return self._open_partner_list(
            missing_partner_ids,
            title=_(
                f'Clienti con "{self.product_id.name}" ma zero moduli attivi – '
                f'{len(missing_partner_ids)} trovati'
            )
        )

    def _open_partner_list(self, partner_ids, title):
        """Apre la lista dei partner risultato dell'analisi."""
        if not partner_ids:
            raise UserError(_('Nessun cliente trovato con i criteri selezionati.'))

        return {
            'name': title,
            'type': 'ir.actions.act_window',
            'res_model': 'res.partner',
            'view_mode': 'list,form',
            'domain': [('id', 'in', partner_ids)],
            'context': {
                'create': False,
                'delete': False,
            },
            'target': 'current',
        }
