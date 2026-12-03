from dataclasses import dataclass
from decimal import Decimal

from expense_tracker.domain.constants import EXPENSE_CATEGORIES
from expense_tracker.domain.exceptions import (
    InvalidBudgetAmountError,
    InvalidCategoryError,
)


@dataclass
class Budget:
    category: str
    amount: Decimal

    def __post_init__(self) -> None:
        self.amount = Decimal(str(self.amount))
        self._validate_category()
        self._validate_amount()

    def _validate_category(self) -> None:
        if self.category not in EXPENSE_CATEGORIES:
            allowed_categories = ", ".join(EXPENSE_CATEGORIES)
            raise InvalidCategoryError(
                f"Invalid category. Allowed categories: {allowed_categories}."
            )

    def _validate_amount(self) -> None:
        if self.amount <= 0:
            raise InvalidBudgetAmountError("Budget amount must be greater than zero.")
