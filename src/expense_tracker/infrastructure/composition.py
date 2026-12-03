from dataclasses import dataclass

from expense_tracker.adapters.presenters import OutputPresenter
from expense_tracker.adapters.repositories import SQLiteExpenseRepository
from expense_tracker.application.ports import ExpenseRepository
from expense_tracker.application.use_cases import (
    DefineBudget,
    ListExpenses,
    MonthlySummary,
    RegisterExpense,
)


@dataclass
class ApplicationComposition:
    repository: ExpenseRepository
    presenter: OutputPresenter
    define_budget: DefineBudget
    register_expense: RegisterExpense
    list_expenses: ListExpenses
    monthly_summary: MonthlySummary


def build_application(
    repository: ExpenseRepository | None = None,
) -> ApplicationComposition:
    selected_repository = repository or SQLiteExpenseRepository()
    presenter = OutputPresenter()

    return ApplicationComposition(
        repository=selected_repository,
        presenter=presenter,
        define_budget=DefineBudget(selected_repository),
        register_expense=RegisterExpense(selected_repository),
        list_expenses=ListExpenses(selected_repository),
        monthly_summary=MonthlySummary(selected_repository),
    )


production_application = build_application()
