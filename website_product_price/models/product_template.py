# -*- coding: utf-8 -*-
from odoo import models, api


class ProductTemplate(models.Model):
    _inherit = 'product.template'

    @api.model
    def _apply_taxes_to_price(
        self, price, currency, product_taxes, taxes, product_or_template, website=None,
    ):
        """Website 1 shows the raw price, without applying taxes.

        Odoo 19: `_price_with_tax_computed` (Odoo 17) no longer exists; the website
        price taxes are applied in `_apply_taxes_to_price`.
        """
        website = website or self.env['website'].get_current_website()
        if website.id == 1:
            return price
        return super()._apply_taxes_to_price(
            price, currency, product_taxes, taxes, product_or_template, website=website,
        )
