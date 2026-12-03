from datetime import date
from decimal import Decimal

from expense_tracker.adapters.presenters import OutputPresenter
from expense_tracker.adapters.repositories import (
    InMemoryExpenseRepository,
    SQLiteExpenseRepository,
)
from expense_tracker.domain.entities import Budget, Expense


def test_in_memory_repository_stores_expense() -> None:
    repository = InMemoryExpenseRepository()
    saved = repository.save_expense(
        Expense(Decimal("25"), "Alimentacion", date(2026, 1, 5), "Lunch")
    )
    assert saved.id == 1
    assert len(repository.list_expenses(2026, 1)) == 1


def test_sqlite_repository_persists_budget(tmp_path) -> None:
    database = tmp_path / "budget.db"
    repository = SQLiteExpenseRepository(f"sqlite:///{database}")
    repository.save_budget(Budget("Salud", Decimal("250")))
    reloaded = SQLiteExpenseRepository(f"sqlite:///{database}")
    assert reloaded.get_budget("Salud").amount == Decimal("250")


def test_sqlite_repository_persists_expense_across_instances(tmp_path) -> None:
    database = tmp_path / "expense.db"
    first = SQLiteExpenseRepository(f"sqlite:///{database}")
    first.save_expense(Expense(Decimal("45"), "Transporte", date(2026, 2, 3), "Taxi"))

    second = SQLiteExpenseRepository(f"sqlite:///{database}")
    expenses = second.list_expenses(2026, 2)

    assert len(expenses) == 1
    assert expenses[0].amount == Decimal("45")
    assert expenses[0].description == "Taxi"


def test_presenter_readable_text() -> None:
    presenter = OutputPresenter()
    rendered = presenter.present(
        {"category": "Salud", "status": "OK"},
        "text",
    )
    assert "Category: Salud" in rendered
    assert "Status: OK" in rendered


def test_presenter_valid_json_and_decimal_date_serialization() -> None:
    presenter = OutputPresenter()
    rendered = presenter.present(
        {
            "amount": Decimal("100.50"),
            "date": date(2026, 3, 4),
            "items": [{"status": "OK"}],
        },
        "json",
    )
    assert '"amount": "100.50"' in rendered
    assert '"date": "2026-03-04"' in rendered
