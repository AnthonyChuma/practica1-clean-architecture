from decimal import Decimal

from expense_tracker.application.dto import (
    RegisterExpenseInput,
    RegisterExpenseOutput,
)
from expense_tracker.application.ports import ExpenseRepository
from expense_tracker.domain.constants import ALERT_THRESHOLD_PERCENT
from expense_tracker.domain.entities import Expense


class RegisterExpense:
    def __init__(self, repository: ExpenseRepository) -> None:
        self.repository = repository

    def execute(self, data: RegisterExpenseInput) -> RegisterExpenseOutput:
        expense = Expense(
            amount=data.amount,
            category=data.category,
            expense_date=data.expense_date,
            description=data.description,
        )

        previous_total = self.repository.get_monthly_total(
            category=expense.category,
            year=expense.expense_date.year,
            month=expense.expense_date.month,
        )

        accumulated_total = previous_total + expense.amount

        budget = self.repository.get_budget(expense.category)

        alert = None

        if budget is not None:
            threshold = (
                budget.amount * Decimal(ALERT_THRESHOLD_PERCENT) / Decimal("100")
            )

            if accumulated_total > budget.amount:
                alert = "EXCEDIDO"
            elif accumulated_total >= threshold:
                alert = "CERCA DEL LÍMITE"

        saved_expense = self.repository.save_expense(expense)

        return RegisterExpenseOutput(
            id=saved_expense.id,
            amount=saved_expense.amount,
            category=saved_expense.category,
            expense_date=saved_expense.expense_date,
            description=saved_expense.description,
            alert=alert,
        )
