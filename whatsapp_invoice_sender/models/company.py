from odoo import models, fields


class WhatsappResCompany(models.Model):
    _inherit ='res.company'

    odh_send_invoice = fields.Selection([('pdf','PDF'),('image','Image')],string='Send Invoice As?',default='image')

