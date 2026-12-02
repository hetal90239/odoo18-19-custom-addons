
from odoo import models, fields,api,_


class Product(models.Model):
    _inherit = 'sale.order.line'

    box_quantity = fields.Float(string='Box Quantity')
    per_items_box = fields.Float(string='Per-Items Box')
    total_items = fields.Float(compute='_compute_total_qty', string='Total Items', store=True)

    @api.depends('box_quantity', 'per_items_box')
    def _compute_total_qty(self):
        for rec in self:
            rec.total_items = rec.box_quantity * rec.per_items_box

    def _prepare_invoice_line(self, **optional_values):
        print("FINAL DEBUG >>>", self.box_quantity, self.per_items_box)
        vals = super()._prepare_invoice_line(**optional_values)
        vals.update({
            'box_quantity': self.box_quantity or 0.0,
            'per_items_box': self.per_items_box or 0.0,
            'total_items': self.total_items or 0.0,
        })
        return vals

    def _prepare_invoice_line_values(self,**optional_values):
        vals = super()._prepare_invoice_line_values(**optional_values)
        # print("DEBUG CALLED >>>>>>>>>>>>>>>")
        vals.update({
            'box_quantity': self.box_quantity,
            'per_items_box': self.per_items_box,
            'total_items': self.total_items,
        })
        return vals