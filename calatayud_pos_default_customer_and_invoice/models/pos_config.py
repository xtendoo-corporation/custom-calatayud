from odoo import api, fields, models


class PosConfig(models.Model):
    _inherit = 'pos.config'

    res_partner_id = fields.Many2one('res.partner', string="default Customer")

    def get_limited_partners_loading(self, offset=0):
        # Garantiza que el cliente por defecto se carga en el TPV.
        partner_ids = super().get_limited_partners_loading(offset)
        if self.res_partner_id and (self.res_partner_id.id,) not in partner_ids:
            partner_ids.append((self.res_partner_id.id,))
        return partner_ids

    @api.model
    def _load_pos_data_read(self, records, config):
        read_records = super()._load_pos_data_read(records, config)
        if read_records:
            read_records[0]['_calatayud_default_partner_id'] = config.res_partner_id.id or False
        return read_records
