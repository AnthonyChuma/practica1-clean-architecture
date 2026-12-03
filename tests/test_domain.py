from datetime import date, timedelta
from decimal import Decimal

import pytest

from expense_tracker.domain.entities import Budget, Expense
from expense_tracker.domain.exceptions import (
    FutureExpenseDateError,
    InvalidBudgetAmountError,
    InvalidCategoryError,
    InvalidExpenseAmountError,
)


def test_valid_expense_is_accepted() -> None:
    expense = Expense(Decimal("25"), "Alimentacion", date.today(), "Lunch")
    assert expense.amount == Decimal("25")


@pytest.mark.parametrize("amount", [Decimal("0"), Decimal("-1")])
def test_expense_zero_or_negative_is_rejected(amount: Decimal) -> None:
    with pytest.raises(InvalidExpenseAmountError):
        Expense(amount, "Alimentacion", date.today(), "Invalid")


def test_expense_exactly_100_is_accepted() -> None:
    expense = Expense(Decimal("100"), "Estudios", date.today(), "Course")
    assert expense.amount == Decimal("100")


def test_expense_above_100_is_rejected() -> None:
    with pytest.raises(InvalidExpenseAmountError):
        Expense(Decimal("100.01"), "Salud", date.today(), "Medicine")


def test_valid_category_is_accepted() -> None:
    expense = Expense(Decimal("10"), "Entretenimiento", date.today(), "Cinema")
    assert expense.category == "Entretenimiento"


def test_invalid_category_is_rejected() -> None:
    with pytest.raises(InvalidCategoryError):
        Expense(Decimal("10"), "Otros", date.today(), "Other")


def test_today_is_accepted() -> None:
    expense = Expense(Decimal("10"), "Transporte", date.today(), "Bus")
    assert expense.expense_date == date.today()


def test_future_date_is_rejected() -> None:
    with pytest.raises(FutureExpenseDateError):
        Expense(
            Decimal("10"),
            "Transporte",
            date.today() + timedelta(days=1),
            "Future",
        )


def test_positive_budget_is_accepted() -> None:
    budget = Budget("Alimentacion", Decimal("100"))
    assert budget.amount == Decimal("100")


@pytest.mark.parametrize("amount", [Decimal("0"), Decimal("-10")])
def test_zero_or_negative_budget_is_rejected(amount: Decimal) -> None:
    with pytest.raises(InvalidBudgetAmountError):
        Budget("Alimentacion", amount)
