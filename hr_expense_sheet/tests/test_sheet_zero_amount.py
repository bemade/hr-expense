"""Zero-amount expenses in an expense report (Durpro port of 18.0's guard).

Acceptance criteria:
- Creating an expense with a zero total from the report form (context
  ``check_total_amount_not_zero``, set by the report's expense lines field)
  raises a UserError.
- Setting the total of an expense that belongs to a report to zero raises a
  UserError.
- An expense outside any report can still be zero (OCR drafts start at 0).
"""

from odoo import Command
from odoo.exceptions import UserError
from odoo.tests import tagged

from .common import TestHrExpenseSheetCommon


@tagged("-at_install", "post_install")
class TestSheetZeroAmount(TestHrExpenseSheetCommon):
    def _line_vals(self, amount):
        return {
            "name": "Zero guard line",
            "employee_id": self.expense_employee.id,
            "product_id": self.product_c.id,
            "total_amount_currency": amount,
        }

    def test_create_zero_from_report_form_refused(self):
        expense_model = self.env["hr.expense"].with_context(
            check_total_amount_not_zero=True
        )
        with self.assertRaises(UserError):
            expense_model.create(self._line_vals(0.0))

    def test_zero_on_reported_expense_refused(self):
        expense = self.env["hr.expense"].create(self._line_vals(50.0))
        self.create_expense_report({"expense_line_ids": [Command.set(expense.ids)]})
        self.assertTrue(expense.sheet_id)
        with self.assertRaises(UserError):
            expense.total_amount_currency = 0.0

    def test_zero_outside_report_allowed(self):
        expense = self.env["hr.expense"].create(self._line_vals(0.0))
        self.assertFalse(expense.sheet_id)
        expense.total_amount_currency = 0.0
