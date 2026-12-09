import { PaymentScreen } from "@point_of_sale/app/screens/payment_screen/payment_screen";
import OrderPaymentValidation from "@point_of_sale/app/utils/order_payment_validation";
import { patch } from "@web/core/utils/patch";
import { useService } from "@web/core/utils/hooks";

patch(OrderPaymentValidation.prototype, {
    // @Override: no descargar el PDF de la factura al validar
    shouldDownloadInvoice() {
        return false;
    },
});

patch(PaymentScreen.prototype, {
    setup() {
        super.setup(...arguments);
        this.orm = useService("orm");
    },

    // @Override
    async validateOrder(isForceValidate) {
        const receiptNumber = this.currentOrder.name;
        const result = await super.validateOrder(...arguments);
        try {
            const invoice = await this.orm.call("pos.order", "get_invoice", [receiptNumber]);
            this.pos.invoice = invoice.invoice_name;
        } catch (error) {
            console.error("Error obteniendo factura:", error);
        }
        return result;
    },
});
