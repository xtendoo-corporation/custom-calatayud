from odoo import models
from odoo.tools import is_html_empty


class ProductTemplate(models.Model):
    _inherit = 'product.template'

    def _get_ribbon(self, price_vals=None, auto_assign_ribbons=None, variant=None):
        """Show the "Out of stock" ribbon on out-of-stock products (shop grid and
        product page), unless the product already has a ribbon.

        Only applies on websites that have configured their own out-of-stock
        message (Website Settings > Shop - Products > Mensaje de sin stock).
        Websites that leave it empty keep the default Odoo behavior untouched.

        Odoo 19: the shop grid computes the ribbon through this method, so the
        old TableCompute.process monkey-patch is replaced by this override.
        """
        ribbon = super()._get_ribbon(
            price_vals=price_vals, auto_assign_ribbons=auto_assign_ribbons, variant=variant,
        )
        if ribbon:
            return ribbon
        website = self.env['website'].sudo().get_current_website()
        if is_html_empty(website.default_out_of_stock_message):
            return ribbon
        out_of_stock_ribbon = self.env.ref('website_sale.out_of_stock_ribbon', raise_if_not_found=False)
        if out_of_stock_ribbon and self.sudo()._is_sold_out():
            return out_of_stock_ribbon.sudo()
        return ribbon
