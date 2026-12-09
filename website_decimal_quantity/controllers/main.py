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
from odoo.http import route

from odoo.addons.website_sale.controllers.cart import Cart


class CartDecimalQuantity(Cart):
    """Odoo 19 casts the quantity of the cart routes to int ("Do not allow float
    values in ecommerce by default"). The float quantity is forwarded through
    `decimal_quantity` up to `sale.order._cart_add` / `_cart_update_line_quantity`,
    where it replaces the integer one (the sale.order layer already works with
    floats).
    """

    @route()
    def add_to_cart(self, product_template_id, product_id, quantity=1.0, **kwargs):
        decimal_quantity = _to_float(quantity, default=1.0)
        return super().add_to_cart(
            product_template_id,
            product_id,
            quantity=int(decimal_quantity) or 1,
            decimal_quantity=decimal_quantity,
            **kwargs,
        )

    @route()
    def update_cart(self, line_id, quantity, product_id=None, **kwargs):
        decimal_quantity = _to_float(quantity, default=0.0)
        return super().update_cart(
            line_id,
            int(decimal_quantity),
            product_id=product_id,
            decimal_quantity=decimal_quantity,
            **kwargs,
        )


def _to_float(value, default):
    try:
        return float(value) if value else default
    except (TypeError, ValueError):
        return default
