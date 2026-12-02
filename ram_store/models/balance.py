from odoo import models, fields, api

class AccountMove(models.Model):
    _inherit = 'account.move'

    opening_balance = fields.Monetary(
        string="Opening Balance",
        compute="_compute_partner_balance"
    )

    this_bill = fields.Monetary(
        string="This Bill",
        compute="_compute_partner_balance"
    )

    closing_balance = fields.Monetary(
        string="Closing Balance",
        compute="_compute_partner_balance"
    )

    @api.depends('partner_id', 'invoice_date', 'amount_total')
    def _compute_partner_balance(self):
        for move in self:
            move.opening_balance = 0.0
            move.this_bill = move.amount_total
            move.closing_balance = 0.0

            if not move.partner_id:
                continue

            # ALL posted receivable/payable lines before invoice date
            domain = [
                ('partner_id', '=', move.partner_id.id),
                ('account_id.account_type', 'in', ['asset_receivable']),
                ('move_id.state', '=', 'posted'),
                ('date', '<', move.invoice_date or fields.Date.today()),
            ]

            lines = self.env['account.move.line'].search(domain)

            balance = sum(lines.mapped('balance'))

            move.opening_balance = balance
            move.this_bill = move.amount_total
            move.closing_balance = balance + move.this_bill