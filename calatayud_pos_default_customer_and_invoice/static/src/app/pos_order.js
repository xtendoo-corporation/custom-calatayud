import { PosOrder } from "@point_of_sale/app/models/pos_order";
import { patch } from "@web/core/utils/patch";

patch(PosOrder.prototype, {
    // @Override: forzar facturación siempre activa
    setToInvoice(to_invoice) {
        super.setToInvoice(true);
    },
    // @Override
    isToInvoice() {
        return true;
    },
});
