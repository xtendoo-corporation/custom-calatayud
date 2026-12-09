from odoo import api, models, _
from odoo.tools import html_escape


class IrUiView(models.Model):
    _inherit = 'ir.ui.view'

    def _calatayud_fix_stale_website_views(self, keys=None):
        """Restablece las vistas qweb por-website de website_sale que conservan el
        template Odoo 17 (desactualizado tras la migración) al template
        genérico actual de Odoo 19.

        Criterio: para cada vista por-website activa de website_sale.* (o de las
        `keys` indicadas) que tenga una vista genérica equivalente (misma key,
        website_id NULL), si su arch difiere del genérico se guarda copia de
        seguridad y se restablece.

        Devuelve un dict {view_id: key} con las vistas corregidas.
        """
        View = self.env['ir.ui.view']
        fixed = []

        domain = [
            ('type', '=', 'qweb'),
            ('key', 'like', 'website_sale.%'),
            ('website_id', '!=', False),
            ('active', '=', True),
        ]
        if keys:
            domain[1] = ('key', 'in', keys)

        stale = View.with_context(lang=None).search(domain)

        for view in stale:
            generic = View.with_context(lang=None).search([
                ('key', '=', view.key),
                ('website_id', '=', False),
            ], order='id', limit=1)

            if not generic:
                # Sin vista genérica de referencia: no podemos determinar el estado,
                # la dejamos tal cual.
                continue

            arch = view.arch_db or ''
            generic_arch = generic.arch_db or ''
            if arch == generic_arch:
                continue

            self._calatayud_backup_view_arch(view, arch)
            view.write({'arch_db': generic_arch})
            fixed.append(view.id)

        return fixed

    def _calatayud_backup_view_arch(self, view, arch):
        """Guarda una copia del arch previo de una vista como ir.attachment."""
        Attachment = self.env['ir.attachment']
        name = 'backup_%s_id%d_arch.xml' % (html_escape(view.key or 'view'), view.id)
        existing = Attachment.search([('name', '=', name)], limit=1)
        data = ('<?xml version="1.0" encoding="UTF-8"?>\n'
                '<!-- Backup de la vista %s (id %s, website %s) - previo a '
                'calatayud_website_migration_fix -->\n%s'
                % (view.key, view.id, view.website_id.id, arch))
        vals = {
            'name': name,
            'type': 'binary',
            'mimetype': 'application/xml',
            'raw': data.encode('utf-8'),
            'description': _('Backup del arch de la vista %s antes de la corrección de migración') % view.key,
        }
        if existing:
            existing.write({'raw': vals['raw']})
        else:
            Attachment.create(vals)

    def action_calatayud_fix_stale_website_product_views(self):
        """Método accionable (automatización/action) para lanzar la corrección y
        notificar el resultado."""
        fixed = self._calatayud_fix_stale_website_views()
        if fixed:
            message = _('Se corrigieron %s vista(s) de producto de la web: %s') % (
                len(fixed), ', '.join(str(v) for v in fixed))
            self.env['bus.bus']._sendone('odoo', 'notification', {
                'type': 'user_message',
                'message': message,
            })
        return fixed

    @api.model
    def _calatayud_fix_dynamic_snippet_template_keys(self):
        """Los snippets dinámicos de producto guardados en el contenido de la web
        (p. ej. data-template-key="website_sale.dynamic_filter_template_product_product_borderless_1")
        usan claves de plantilla de Odoo 17/18 que ya no existen en Odoo 19 (solo queda
        'products_item'; la variante visual va en la clase CSS s_product_product_*).
        Al renderizarlos, la ficha de producto y la portada lanzan MissingError
        ("Template not found") en /website/snippet/filters. Se redirigen a la
        plantilla vigente. Idempotente; se ejecuta en cada actualización del módulo."""
        target = 'website_sale.dynamic_filter_template_product_product_products_item'
        if not self.env['ir.ui.view'].sudo().search_count([('key', '=', target)]):
            return 0
        self.env.cr.execute(
            """
            UPDATE ir_ui_view
               SET arch_db = regexp_replace(
                       arch_db::text,
                       'website_sale\\.dynamic_filter_template_product_product_(?!products_item)[a-z0-9_]+',
                       %s, 'g')::jsonb
             WHERE type = 'qweb'
               AND arch_db::text ~ 'website_sale\\.dynamic_filter_template_product_product_(?!products_item)[a-z0-9_]+'
            """,
            [target],
        )
        count = self.env.cr.rowcount
        if count:
            self.env.invalidate_all()
        return count
