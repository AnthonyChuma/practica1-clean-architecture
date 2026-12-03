from decimal import Decimal

from expense_tracker.application.ports import ExpenseRepository
from expense_tracker.domain.entities import Budget, Expense


class InMemoryExpenseRepository(ExpenseRepository):
    def __init__(self) -> None:
        self._budgets: dict[str, Budget] = {}
        self._expenses: list[Expense] = []
        self._next_id = 1

    def save_budget(self, budget: Budget) -> Budget:
        self._budgets[budget.category] = budget
        return budget

    def get_budget(self, category: str) -> Budget | None:
        return self._budgets.get(category)

    def save_expense(self, expense: Expense) -> Expense:
        if expense.id is None:
            expense.id = self._next_id
            self._next_id += 1

        self._expenses.append(expense)
        return expense

    def list_expenses(
        self,
        year: int,
        month: int,
        category: str | None = None,
    ) -> list[Expense]:
        expenses = [
            expense
            for expense in self._expenses
            if expense.expense_date.year == year and expense.expense_date.month == month
        ]

        if category is not None:
            expenses = [expense for expense in expenses if expense.category == category]

        return expenses

    def get_monthly_total(
        self,
        category: str,
        year: int,
        month: int,
    ) -> Decimal:
        expenses = self.list_expenses(
            year=year,
            month=month,
            category=category,
        )

        return sum(
            (expense.amount for expense in expenses),
            Decimal("0"),
        )
