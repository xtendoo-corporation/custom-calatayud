{
    'name': "POS Default Customer and Invoice | Point of Sales Default Customer and Invoice ",
    'version': '19.0.0.0',
    'category': 'Point of Sale',
    'summary': '',
    'description': """  """,
    'author': 'Abraham Carrasco',
    'website': "",
    'depends': ['point_of_sale', 'account'],
    'data': [
        'views/pos_config.xml',
    ],
    'assets': {
        'point_of_sale._assets_pos': [
            'calatayud_pos_default_customer_and_invoice/static/src/app/**/*',
        ],
    },
    'license': 'LGPL-3',
    'installable': True,
    'application': False,
    'auto_install': False,
}
