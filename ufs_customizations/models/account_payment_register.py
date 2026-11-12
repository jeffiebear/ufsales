# -*- coding: utf-8 -*-
"""
Check # on Register Payment.

UFS takes customer checks, deposits them in batches, and matches each
bank deposit back to the checks in it. Before this, staff recorded those
checks as "Manual Payment" with only the invoice number in the memo, so
at reconcile time nothing tied a deposit line to a specific check.

The inbound "Check" method on Business Adv Fundamentals (the old "Batch
Deposit" line, renamed 2026-11-12) now asks for the check number:

* The Register Payment wizard shows a required "Check #" field when the
  chosen method is Check on an incoming payment.
* The number lands on the payment's ``payment_reference`` (Odoo's own
  field for "Eg. check number") and is prefixed to the memo, so Bank
  Matching and the payments list can be searched by check number.

A method counts as Check when it is the batch-deposit method
(code ``batch_payment``) or its name is "Check". Outgoing printed checks
(``check_printing``) are untouched; Odoo numbers those itself.
"""
from odoo import _, api, fields, models
from odoo.exceptions import UserError


def ufs_is_incoming_check(method_line, payment_type):
    if payment_type != 'inbound' or not method_line:
        return False
    return (
        method_line.code == 'batch_payment'
        or (method_line.name or '').strip().lower() == 'check'
    )


class AccountPaymentRegister(models.TransientModel):
    _inherit = 'account.payment.register'

    ufs_check_number = fields.Char(string="Check #")
    ufs_requires_check_number = fields.Boolean(
        compute='_compute_ufs_requires_check_number',
    )

    @api.depends('payment_method_line_id', 'payment_type')
    def _compute_ufs_requires_check_number(self):
        for wizard in self:
            wizard.ufs_requires_check_number = ufs_is_incoming_check(
                wizard.payment_method_line_id, wizard.payment_type,
            )

    def _ufs_apply_check_number(self, payment_vals):
        if not self.ufs_requires_check_number:
            return payment_vals
        number = (self.ufs_check_number or '').strip()
        if not number:
            raise UserError(_("Enter the check number."))
        payment_vals['payment_reference'] = number
        memo = payment_vals.get('memo') or ''
        payment_vals['memo'] = (
            _("Check %(number)s - %(memo)s", number=number, memo=memo)
            if memo else _("Check %(number)s", number=number)
        )
        return payment_vals

    def _create_payment_vals_from_wizard(self, batch_result):
        vals = super()._create_payment_vals_from_wizard(batch_result)
        return self._ufs_apply_check_number(vals)

    def _create_payment_vals_from_batch(self, batch_result):
        vals = super()._create_payment_vals_from_batch(batch_result)
        return self._ufs_apply_check_number(vals)
