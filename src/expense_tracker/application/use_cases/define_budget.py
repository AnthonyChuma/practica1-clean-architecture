from expense_tracker.application.dto import (
    DefineBudgetInput,
    DefineBudgetOutput,
)
from expense_tracker.application.ports import ExpenseRepository
from expense_tracker.domain.entities import Budget


class DefineBudget:
    def __init__(self, repository: ExpenseRepository) -> None:
        self.repository = repository

    def execute(self, data: DefineBudgetInput) -> DefineBudgetOutput:
        budget = Budget(
            category=data.category,
            amount=data.amount,
        )

        saved_budget = self.repository.save_budget(budget)

        return DefineBudgetOutput(
            category=saved_budget.category,
            amount=saved_budget.amount,
        )
