import { PaymentScreen } from "@point_of_sale/app/screens/payment_screen/payment_screen";
import { patch } from "@web/core/utils/patch";
import { _t } from "@web/core/l10n/translation";
import { makeAwaitable } from "@point_of_sale/app/utils/make_awaitable_dialog";
import { ZipCodeDialog } from "./zipcode_dialog";

patch(PaymentScreen.prototype, {
    // @Override: solicita el código postal (opcional) a los clientes CONTADO
    async validateOrder(isForceValidate) {
        const order = this.currentOrder;
        const askZipCode = Boolean(this.pos.config.ask_walkin_zip_code);
        const partnerName = (order.getPartner()?.name || "").toUpperCase();
        const isWalkInCustomer = partnerName.includes("CONTADO");

        if (askZipCode && isWalkInCustomer && !order.walkin_zip_code) {
            const zipCode = await makeAwaitable(this.dialog, ZipCodeDialog, {
                title: _t("Código Postal del Cliente"),
                body: _t(
                    "Puede introducir el código postal del cliente para mejorar las estadísticas de ventas."
                ),
                confirmLabel: _t("Guardar"),
                cancelLabel: _t("Omitir"),
            });
            if (zipCode) {
                order.walkin_zip_code = zipCode;
                this.notification.add(_t("Código postal guardado: %s", zipCode), {
                    type: "success",
                });
            }
        }
        return super.validateOrder(...arguments);
    },
});
