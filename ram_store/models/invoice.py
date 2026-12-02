from email.policy import default

from odoo import models, fields,api


class Product(models.Model):
    _inherit = 'account.move.line'


    no_of_box = fields.Integer(string='No Of Box', default=1)

    def _calculate_quantity(self, product, no_of_box):
        box_qty = product.box_quantity or 0.0
        return no_of_box * box_qty

    @api.onchange('product_id', 'no_of_box')
    def _onchange_set_quantity(self):
        for rec in self:
            if rec.product_id:
                box_qty = rec.product_id.box_quantity or 0.0
                if not rec.no_of_box:
                    rec.quantity = box_qty
                else:
                    rec.quantity = rec._calculate_quantity(rec.product_id, rec.no_of_box)

    # @api.model
    # def create(self, vals):
    #     if vals.get('product_id'):
    #         product = self.env['product.product'].browse(vals['product_id'])
    #         no_box = vals.get('no_of_box', 0)
    #
    #         box_qty = product.box_quantity or 0.0
    #
    #         if no_box:
    #             vals['quantity'] = no_box * box_qty
    #         else:
    #             vals['quantity'] = box_qty
    #
    #     return super().create(vals)
    #
    # def write(self, vals):
    #     for rec in self:
    #         product = rec.product_id
    #
    #         if vals.get('product_id'):
    #             product = self.env['product.product'].browse(vals['product_id'])
    #
    #         no_box = vals.get('no_of_box', rec.no_of_box)
    #
    #         if product:
    #             box_qty = product.box_quantity or 0.0
    #
    #             if no_box:
    #                 vals['quantity'] = no_box * box_qty
    #             else:
    #                 vals['quantity'] = box_qty
    #
    #     return super().write(vals)





