from abc import ABC, abstractmethod
from decimal import Decimal

from expense_tracker.domain.entities import Budget, Expense


class ExpenseRepository(ABC):
    @abstractmethod
    def save_budget(self, budget: Budget) -> Budget:
        pass

    @abstractmethod
    def get_budget(self, category: str) -> Budget | None:
        pass

    @abstractmethod
    def save_expense(self, expense: Expense) -> Expense:
        pass

    @abstractmethod
    def list_expenses(
        self,
        year: int,
        month: int,
        category: str | None = None,
    ) -> list[Expense]:
        pass

    @abstractmethod
    def get_monthly_total(
        self,
        category: str,
        year: int,
        month: int,
    ) -> Decimal:
        pass
