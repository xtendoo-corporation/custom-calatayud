import { Component, useState } from "@odoo/owl";
import { Dialog } from "@web/core/dialog/dialog";
import { _t } from "@web/core/l10n/translation";

/**
 * Diálogo que solicita el código postal (opcional) del cliente contado.
 * Sustituye al parche sobre el ConfirmationDialog global que se usaba en 18.
 */
export class ZipCodeDialog extends Component {
    static template = "pos_orders_zip.ZipCodeDialog";
    static components = { Dialog };
    static props = {
        title: { type: String, optional: true },
        body: { type: String, optional: true },
        confirmLabel: { type: String, optional: true },
        cancelLabel: { type: String, optional: true },
        getPayload: Function,
        close: Function,
    };

    setup() {
        this.state = useState({ zipCode: "", zipError: "" });
    }

    onZipCodeChange(ev) {
        this.state.zipCode = ev.target.value;
        this.state.zipError = "";
    }

    confirm() {
        const zipCode = this.state.zipCode.trim();
        if (zipCode && (zipCode.length < 4 || zipCode.length > 10)) {
            this.state.zipError = _t("El código postal debe tener entre 4 y 10 caracteres.");
            return;
        }
        this.props.getPayload(zipCode);
        this.props.close();
    }

    skip() {
        this.props.getPayload("");
        this.props.close();
    }
}
