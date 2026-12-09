import { PartnerList } from "@point_of_sale/app/screens/partner_list/partner_list";
import { patch } from "@web/core/utils/patch";

function hasValidName(partner) {
    return Boolean(partner && partner.name && partner.name.trim() !== "");
}

patch(PartnerList.prototype, {
    // @Override: ocultar clientes sin nombre válido
    getPartners() {
        return super.getPartners(...arguments).filter((partner) => hasValidName(partner));
    },

    // @Override: filtrar también los resultados cargados del servidor
    async getNewPartners() {
        const result = await super.getNewPartners(...arguments);
        return result.filter((partner) => hasValidName(partner));
    },
});
