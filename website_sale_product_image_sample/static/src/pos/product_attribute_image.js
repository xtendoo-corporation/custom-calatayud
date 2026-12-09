import { patch } from "@web/core/utils/patch";
import { ImageProductAttribute } from "@point_of_sale/app/components/popups/product_configurator_popup/product_configurator_popup";

/**
 * Core Odoo 19 already renders `display_type == 'image'` attributes in the POS
 * configurator, using the image of the attribute value. This patch shows instead
 * the image of the product variant resulting from picking each value, built once in
 * `setup()` for the values of this attribute line (only variants identified by a
 * single attribute value are considered, as in previous versions).
 */
patch(ImageProductAttribute.prototype, {
    setup() {
        super.setup(...arguments);
        this.imageUrlByValueId = this._buildImageUrlIndex();
    },

    _buildImageUrlIndex() {
        const index = new Map();
        const wantedIds = new Set(this.props.attribute.values().map((value) => value.id));
        for (const product of this.pos.models["product.product"].getAll()) {
            const ptavs = product.product_template_variant_value_ids;
            if (ptavs?.length === 1 && wantedIds.has(ptavs[0].id)) {
                index.set(ptavs[0].id, product.getImageUrl());
            }
        }
        return index;
    },

    getVariantImageUrl(value) {
        return this.imageUrlByValueId.get(value.id) || false;
    },
});
