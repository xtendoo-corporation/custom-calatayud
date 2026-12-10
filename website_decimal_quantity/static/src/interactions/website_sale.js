import { patch } from '@web/core/utils/patch';
import { WebsiteSale } from '@website_sale/interactions/website_sale';
import { parseQty, formatQty } from './qty_utils';

patch(WebsiteSale.prototype, {
    /**
     * Increase or decrease the quantity from the product page by 0.1 (decimal quantities).
     * The quantity is shown with the language decimal separator ("5,5").
     *
     * @override
     * @param {MouseEvent} ev
     */
    onChangeQuantity(ev) {
        const input = ev.currentTarget.closest('.input-group').querySelector('input');
        const min = parseFloat(input.dataset.min || 0);
        const max = parseFloat(input.dataset.max || Infinity);
        const previousQty = parseQty(input.value || 0) || 0;
        const quantity = (ev.currentTarget.name === 'remove_one' ? -0.1 : 0.1) + previousQty;
        const newQty = quantity > min ? (quantity < max ? quantity : max) : min;

        if (newQty !== previousQty) {
            input.value = formatQty(parseFloat(newQty.toFixed(1)));
            // Trigger `onChangeAddQuantity`.
            input.dispatchEvent(new Event('change', { bubbles: true }));
        }
    },

    /**
     * Core reads the quantity with parseFloat(): "5,5" would become 5.
     * Normalise the input value while core reads it, then restore the display.
     *
     * @override
     */
    _updateRootProduct(form) {
        const input = (form.closest('.js_product') ?? form).querySelector('input[name="add_qty"]');
        const shown = input?.value;
        if (input) {
            const qty = parseQty(shown);
            if (!isNaN(qty)) input.value = String(qty);
        }
        try {
            return super._updateRootProduct(...arguments);
        } finally {
            if (input) input.value = shown;
        }
    },

    /**
     * Show whatever the customer typed ("5.5" or "5,5") with the language separator.
     *
     * @override
     */
    onChangeAddQuantity(ev) {
        const qty = parseQty(ev.currentTarget.value);
        if (!isNaN(qty)) ev.currentTarget.value = formatQty(qty);
        return super.onChangeAddQuantity(...arguments);
    },
});
