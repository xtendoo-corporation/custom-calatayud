from odoo import http
from odoo.http import request
import logging
_logger = logging.getLogger(__name__)


class WebsiteSaleCustom(http.Controller):

    @http.route(['/shop/payment/validate/custom'], type='http', auth="public", website=True)
    def payment_validate_custom(self, **post):
        # Odoo 19: `website.sale_get_order()` was replaced by `request.cart`
        order = request.cart
        if not order:
            return request.redirect('/shop')

        try:
            # Confirmar pedido
            order.action_confirm()
        except Exception as e:
            _logger.error("Error al confirmar el pedido %s: %s", order.id, str(e))
            return request.redirect('/shop/payment')

        # Forzar envío de correo para Almacenes Calatayud. El usuario de la web
        # (portal/público) no tiene acceso a mail.template: se usa sudo. Un fallo de
        # correo no debe invalidar un pedido ya confirmado.
        if order.company_id.name == 'Almacenes Calatayud S.L.':
            try:
                template_id = request.env.ref('sale.email_template_edi_sale').sudo()
                _logger.info("Enviando correo para pedido %s de Almacenes Calatayud S.L.", order.name)
                template_id.with_context(
                    force_send=True,
                    mark_so_as_sent=True
                ).send_mail(order.id)
            except Exception as e:
                _logger.error("Pedido %s confirmado pero falló el envío del correo: %s", order.name, str(e))

        # /shop/confirmation reads the order from the session (`sale_last_order_id`)
        request.session['sale_last_order_id'] = order.id
        request.website.sale_reset()
        # Odoo 19: `payment.post.processing.item` no longer exists
        return request.redirect('/shop/confirmation')
