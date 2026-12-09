from odoo import fields, models


class PosOrder(models.Model):
    _inherit = 'pos.order'

    # En Odoo 19 el POS envía todos los campos del modelo (serializeForORM) y
    # los carga con la definición de campos de Python: no hace falta _order_fields.
    walkin_zip_code = fields.Char(
        string='Código Postal (Cliente Contado)',
        help='Código postal capturado para cliente contado',
        index=True
    )
