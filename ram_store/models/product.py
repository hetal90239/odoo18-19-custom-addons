from odoo import models, fields

class Product(models.Model):
    _inherit = 'product.template'

    box_quantity = fields.Integer(string="Box Quantity")