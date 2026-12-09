# -*- coding: utf-8 -*-
#############################################################################
#
#    Cybrosys Technologies Pvt. Ltd.
#
#    Copyright (C) 2024-TODAY Cybrosys Technologies(<https://www.cybrosys.com>)
#    Author: Cybrosys Techno Solutions(<https://www.cybrosys.com>)
#
#    You can modify it under the terms of the GNU AFFERO
#    GENERAL PUBLIC LICENSE (AGPL v3), Version 3.
#
#    This program is distributed in the hope that it will be useful,
#    but WITHOUT ANY WARRANTY; without even the implied warranty of
#    MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.  See the
#    GNU AFFERO GENERAL PUBLIC LICENSE (AGPL v3) for more details.
#
#    You should have received a copy of the GNU AFFERO GENERAL PUBLIC LICENSE
#    (AGPL v3) along with this program.
#    If not, see <http://www.gnu.org/licenses/>.
#
#############################################################################
from odoo import api, fields, models


class SaleOrder(models.Model):
    """Allow decimal quantities in the website cart."""
    _inherit = 'sale.order'

    # Integer in core: decimals would be truncated.
    cart_quantity = fields.Float(compute='_compute_cart_info')

    @api.depends('order_line.product_uom_qty', 'order_line.product_id')
    def _compute_cart_info(self):
        """Making cart_quantity integer is avoided in order to represent it in
        decimal values."""
        for order in self:
            order.cart_quantity = sum(order.mapped('website_order_line.product_uom_qty'))
            order.only_services = all(
                line.product_id.type == 'service' for line in order.website_order_line
            )

    def _cart_add(self, product_id, quantity=1.0, *, uom_id=None, decimal_quantity=None, **kwargs):
        # Optional/linked products keep the quantity computed by the controller.
        if decimal_quantity is not None and not kwargs.get('linked_line_id'):
            quantity = decimal_quantity
        return super()._cart_add(product_id, quantity, uom_id=uom_id, **kwargs)

    def _cart_update_line_quantity(self, line_id, quantity, decimal_quantity=None, **kwargs):
        if decimal_quantity is not None:
            quantity = decimal_quantity
        return super()._cart_update_line_quantity(line_id, quantity, **kwargs)
