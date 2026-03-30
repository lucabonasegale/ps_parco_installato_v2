{
    'name': 'PS Parco Installato v1.2',
    'version': '17.0.1.2.0',
    'summary': 'Tracciamento prodotti e moduli installati per cliente',
    'description': """
        Modulo per Progetti e Soluzioni S.p.A.
        Versione 1.2
    """,
    'category': 'Sales/CRM',
    'author': 'Progetti e Soluzioni S.p.A.',
    'depends': ['base', 'contacts', 'web'],
    'data': [
        'security/ir.model.access.csv',
        'views/ps_product_views.xml',
        'views/ps_installation_views.xml',
        'views/ps_dashboard_views.xml',
        'views/menus.xml',
        'wizard/ps_gap_analysis_wizard_view.xml',
    ],
    'installable': True,
    'application': True,
    'license': 'LGPL-3',
    'images': ['static/description/icon.png'],
}
