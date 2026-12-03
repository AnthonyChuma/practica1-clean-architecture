from datetime import date
from decimal import Decimal

from expense_tracker.adapters.repositories import InMemoryExpenseRepository
from expense_tracker.application.dto import (
    DefineBudgetInput,
    ListExpensesInput,
    MonthlySummaryInput,
    RegisterExpenseInput,
)
from expense_tracker.application.use_cases import (
    DefineBudget,
    ListExpenses,
    MonthlySummary,
    RegisterExpense,
)


def build_uses(repository: InMemoryExpenseRepository) -> tuple[
    DefineBudget,
    RegisterExpense,
    ListExpenses,
    MonthlySummary,
]:
    return (
        DefineBudget(repository),
        RegisterExpense(repository),
        ListExpenses(repository),
        MonthlySummary(repository),
    )


def test_define_budget_saves_budget() -> None:
    repository = InMemoryExpenseRepository()
    define_budget, _, _, _ = build_uses(repository)
    result = define_budget.execute(DefineBudgetInput("Salud", Decimal("200")))
    assert result.amount == Decimal("200")
    assert repository.get_budget("Salud").amount == Decimal("200")


def test_modifying_budget_replaces_it() -> None:
    repository = InMemoryExpenseRepository()
    define_budget, _, _, _ = build_uses(repository)
    define_budget.execute(DefineBudgetInput("Salud", Decimal("200")))
    define_budget.execute(DefineBudgetInput("Salud", Decimal("300")))
    assert repository.get_budget("Salud").amount == Decimal("300")


def test_register_without_budget_has_no_alert() -> None:
    repository = InMemoryExpenseRepository()
    _, register, _, _ = build_uses(repository)
    result = register.execute(
        RegisterExpenseInput(Decimal("20"), "Estudios", date(2026, 1, 5), "Book")
    )
    assert result.alert is None


def test_exactly_73_percent_produces_near_limit() -> None:
    repository = InMemoryExpenseRepository()
    define_budget, register, _, _ = build_uses(repository)
    define_budget.execute(DefineBudgetInput("Alimentacion", Decimal("100")))
    register.execute(
        RegisterExpenseInput(Decimal("50"), "Alimentacion", date(2026, 1, 5), "A")
    )
    result = register.execute(
        RegisterExpenseInput(Decimal("23"), "Alimentacion", date(2026, 1, 6), "B")
    )
    assert result.alert == "CERCA DEL LÍMITE"


def test_above_100_percent_exceeded_and_expense_is_saved() -> None:
    repository = InMemoryExpenseRepository()
    define_budget, register, _, _ = build_uses(repository)
    define_budget.execute(DefineBudgetInput("Alimentacion", Decimal("100")))
    register.execute(
        RegisterExpenseInput(Decimal("73"), "Alimentacion", date(2026, 1, 5), "A")
    )
    result = register.execute(
        RegisterExpenseInput(Decimal("30"), "Alimentacion", date(2026, 1, 6), "B")
    )
    assert result.alert == "EXCEDIDO"
    assert repository.get_monthly_total("Alimentacion", 2026, 1) == Decimal("103")


def test_below_73_percent_has_no_alert() -> None:
    repository = InMemoryExpenseRepository()
    define_budget, register, _, _ = build_uses(repository)
    define_budget.execute(DefineBudgetInput("Alimentacion", Decimal("100")))
    result = register.execute(
        RegisterExpenseInput(Decimal("72"), "Alimentacion", date(2026, 1, 5), "A")
    )
    assert result.alert is None


def test_list_expenses_filters_year_and_month() -> None:
    repository = InMemoryExpenseRepository()
    _, register, list_expenses, _ = build_uses(repository)
    register.execute(
        RegisterExpenseInput(Decimal("10"), "Salud", date(2026, 1, 5), "Jan")
    )
    register.execute(
        RegisterExpenseInput(Decimal("10"), "Salud", date(2025, 1, 5), "Old")
    )
    result = list_expenses.execute(ListExpensesInput(2026, 1))
    assert len(result.expenses) == 1
    assert result.expenses[0].description == "Jan"


def test_list_expenses_category_filter() -> None:
    repository = InMemoryExpenseRepository()
    _, register, list_expenses, _ = build_uses(repository)
    register.execute(
        RegisterExpenseInput(Decimal("10"), "Salud", date(2026, 1, 5), "Health")
    )
    register.execute(
        RegisterExpenseInput(Decimal("10"), "Estudios", date(2026, 1, 5), "Study")
    )
    result = list_expenses.execute(ListExpensesInput(2026, 1, "Salud"))
    assert len(result.expenses) == 1
    assert result.expenses[0].category == "Salud"


def test_monthly_summary_ok() -> None:
    repository = InMemoryExpenseRepository()
    define_budget, register, _, summary = build_uses(repository)
    define_budget.execute(DefineBudgetInput("Alimentacion", Decimal("100")))
    register.execute(
        RegisterExpenseInput(Decimal("72"), "Alimentacion", date(2026, 1, 5), "A")
    )
    result = summary.execute(MonthlySummaryInput(2026, 1))
    category = next(c for c in result.categories if c.category == "Alimentacion")
    assert category.status == "OK"


def test_monthly_summary_near_limit() -> None:
    repository = InMemoryExpenseRepository()
    define_budget, register, _, summary = build_uses(repository)
    define_budget.execute(DefineBudgetInput("Alimentacion", Decimal("100")))
    register.execute(
        RegisterExpenseInput(Decimal("73"), "Alimentacion", date(2026, 1, 5), "A")
    )
    category = next(
        c
        for c in summary.execute(MonthlySummaryInput(2026, 1)).categories
        if c.category == "Alimentacion"
    )
    assert category.status == "CERCA DEL LÍMITE"
    assert category.total_spent == Decimal("73")
    assert category.remaining == Decimal("27")


def test_monthly_summary_exceeded() -> None:
    repository = InMemoryExpenseRepository()
    define_budget, register, _, summary = build_uses(repository)
    define_budget.execute(DefineBudgetInput("Alimentacion", Decimal("100")))
    register.execute(
        RegisterExpenseInput(Decimal("73"), "Alimentacion", date(2026, 1, 5), "A")
    )
    register.execute(
        RegisterExpenseInput(Decimal("30"), "Alimentacion", date(2026, 1, 6), "B")
    )
    category = next(
        c
        for c in summary.execute(MonthlySummaryInput(2026, 1)).categories
        if c.category == "Alimentacion"
    )
    assert category.status == "EXCEDIDO"
    assert category.remaining == Decimal("-3")


def test_monthly_summary_without_budget() -> None:
    repository = InMemoryExpenseRepository()
    _, register, _, summary = build_uses(repository)
    register.execute(
        RegisterExpenseInput(Decimal("20"), "Estudios", date(2026, 1, 5), "Book")
    )
    category = next(
        c
        for c in summary.execute(MonthlySummaryInput(2026, 1)).categories
        if c.category == "Estudios"
    )
    assert category.status == "SIN PRESUPUESTO"
