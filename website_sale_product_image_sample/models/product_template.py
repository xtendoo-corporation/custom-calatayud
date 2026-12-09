from odoo import models


class ProductTemplate(models.Model):
    _inherit = "product.template"

    def _get_variant_image_url(self, combination, ptav):
        """URL (256px) of the variant that results from picking ``ptav``.

        The values of ``combination`` belonging to other attribute lines are kept;
        the one of ``ptav``'s line is replaced by ``ptav``. Returns '' when no
        variant matches.
        """
        self.ensure_one()
        new_combination = (
            combination.filtered(lambda c: c.attribute_line_id != ptav.attribute_line_id) | ptav
        )
        variant = self._get_variant_for_combination(new_combination)
        if variant:
            return self.env["website"].image_url(variant.sudo(), "image_256", size=256)
        return ""

    def get_single_product_variant(self):
        res = super().get_single_product_variant()
        # With image attributes always open the configurator, even if there is a
        # single variant, so that the user can see the image samples.
        if any(
            line.attribute_id.display_type == "image" for line in self.attribute_line_ids
        ):
            return {}
        return res
