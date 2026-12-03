from expense_tracker.application.dto import (
    ExpenseItemOutput,
    ListExpensesInput,
    ListExpensesOutput,
)
from expense_tracker.application.ports import ExpenseRepository


class ListExpenses:
    def __init__(self, repository: ExpenseRepository) -> None:
        self.repository = repository

    def execute(self, data: ListExpensesInput) -> ListExpensesOutput:
        expenses = self.repository.list_expenses(
            year=data.year,
            month=data.month,
            category=data.category,
        )

        items = [
            ExpenseItemOutput(
                id=expense.id,
                amount=expense.amount,
                category=expense.category,
                expense_date=expense.expense_date,
                description=expense.description,
            )
            for expense in expenses
        ]

        return ListExpensesOutput(expenses=items)
