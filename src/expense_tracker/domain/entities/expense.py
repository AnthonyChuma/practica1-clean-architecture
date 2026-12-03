from dataclasses import dataclass
from datetime import date
from decimal import Decimal

from expense_tracker.domain.constants import (
    EXPENSE_CATEGORIES,
    MAX_EXPENSE_AMOUNT,
)
from expense_tracker.domain.exceptions import (
    FutureExpenseDateError,
    InvalidCategoryError,
    InvalidExpenseAmountError,
)


@dataclass
class Expense:
    amount: Decimal
    category: str
    expense_date: date
    description: str
    id: int | None = None

    def __post_init__(self) -> None:
        self.amount = Decimal(str(self.amount))
        self._validate_amount()
        self._validate_category()
        self._validate_date()

    def _validate_amount(self) -> None:
        if self.amount <= 0:
            raise InvalidExpenseAmountError("Expense amount must be greater than zero.")

        if self.amount > MAX_EXPENSE_AMOUNT:
            raise InvalidExpenseAmountError(
                f"Expense amount cannot exceed {MAX_EXPENSE_AMOUNT} Bs."
            )

    def _validate_category(self) -> None:
        if self.category not in EXPENSE_CATEGORIES:
            allowed_categories = ", ".join(EXPENSE_CATEGORIES)
            raise InvalidCategoryError(
                f"Invalid category. Allowed categories: {allowed_categories}."
            )

    def _validate_date(self) -> None:
        if self.expense_date > date.today():
            raise FutureExpenseDateError("Expense date cannot be in the future.")
