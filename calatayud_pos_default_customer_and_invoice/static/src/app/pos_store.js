import { PosStore } from "@point_of_sale/app/services/pos_store";
import { patch } from "@web/core/utils/patch";

patch(PosStore.prototype, {
    // @Override
    getDefaultPartnerId() {
        return this.config._calatayud_default_partner_id || super.getDefaultPartnerId();
    },

    _getCalatayudDefaultPartner() {
        const id = this.config._calatayud_default_partner_id;
        return id ? this.models["res.partner"].get(id) : null;
    },

    // @Override
    createNewOrder(data = {}) {
        const order = super.createNewOrder(...arguments);
        const partner = this._getCalatayudDefaultPartner();
        if (partner && !order.partner_id) {
            order.setPartner(partner);
        }
        // Facturación automática siempre activa
        order.to_invoice = true;
        return order;
    },
});
