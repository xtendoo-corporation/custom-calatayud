import { patch } from '@web/core/utils/patch';
import { rpc } from '@web/core/network/rpc';
import { browser } from '@web/core/browser/browser';
import { redirect } from '@web/core/utils/urls';
import wSaleUtils from '@website_sale/js/website_sale_utils';
import { CartLine } from '@website_sale/interactions/cart_line';
import { parseQty, formatQty } from './qty_utils';

patch(CartLine.prototype, {
    /**
     * Show the server-rendered quantity with the language decimal separator.
     *
     * @override
     */
    start() {
        super.start?.(...arguments);
        this.el.querySelectorAll('input.js_quantity').forEach(input => {
            const qty = parseQty(input.value);
            if (!isNaN(qty)) input.value = formatQty(qty);
        });
    },

    /**
     * Increase or decrease the quantity of a cart line by 0.1 (decimal quantities).
     *
     * @override
     */
    async incOrDecQuantity(ev, currentTargetEl) {
        const input = currentTargetEl.closest('.css_quantity').querySelector('input.js_quantity');
        const maxQuantity = parseFloat(input.dataset.max || Infinity);
        const oldQuantity = parseQty(input.value || 0) || 0;
        const step = currentTargetEl.querySelector('i').classList.contains('oi-minus') ? -0.1 : 0.1;
        const newQuantity = parseFloat(
            Math.min(Math.max(oldQuantity + step, 0), maxQuantity).toFixed(1)
        );
        if (oldQuantity !== newQuantity) {
            input.value = formatQty(newQuantity);
            await this._changeQuantity(input);
        }
    },

    /**
     * Same as core, but the quantity is a float instead of an integer.
     *
     * @override
     */
    async _changeQuantity(input) {
        let quantity = parseQty(input.value || 0);
        if (isNaN(quantity)) quantity = 1;
        const lineId = parseInt(input.dataset.lineId);
        const data = await this.waitFor(rpc('/shop/cart/update', {
            line_id: lineId,
            product_id: parseInt(input.dataset.productId),
            quantity: quantity,
        }));

        if (!data.cart_quantity) {
            // Ensure the last cart removal is recorded.
            browser.sessionStorage.setItem('website_sale_cart_quantity', 0);
            return redirect('/shop/cart');
        }
        input.value = formatQty(data.quantity);
        this.el.querySelectorAll(`.js_quantity[data-line-id="${lineId}"]`).forEach(input =>
            input.value = formatQty(data.quantity)
        );

        const cart = this.el.closest('#shop_cart');
        // Regenerated cart lines must be (re)handled by the interactions.
        this.services['public.interactions'].stopInteractions(cart);
        wSaleUtils.updateCartNavBar(data);
        wSaleUtils.updateQuickReorderSidebar(data);
        this.services['public.interactions'].startInteractions(cart);
        wSaleUtils.showWarning(data.warning);
        // Propagate the change to the express checkout forms.
        this.env.bus.trigger('cart_amount_changed', [data.amount, data.minor_amount]);
    },
});
