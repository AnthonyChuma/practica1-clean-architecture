from decimal import Decimal

from expense_tracker.application.dto import (
    CategorySummaryOutput,
    MonthlySummaryInput,
    MonthlySummaryOutput,
)
from expense_tracker.application.ports import ExpenseRepository
from expense_tracker.domain.constants import (
    ALERT_THRESHOLD_PERCENT,
    EXPENSE_CATEGORIES,
)


class MonthlySummary:
    def __init__(self, repository: ExpenseRepository) -> None:
        self.repository = repository

    def execute(self, data: MonthlySummaryInput) -> MonthlySummaryOutput:
        categories = []

        for category in EXPENSE_CATEGORIES:
            total_spent = self.repository.get_monthly_total(
                category=category,
                year=data.year,
                month=data.month,
            )

            budget = self.repository.get_budget(category)

            if budget is None:
                categories.append(
                    CategorySummaryOutput(
                        category=category,
                        total_spent=total_spent,
                        budget=None,
                        remaining=None,
                        status="SIN PRESUPUESTO",
                    )
                )
                continue

            remaining = budget.amount - total_spent

            threshold = (
                budget.amount * Decimal(ALERT_THRESHOLD_PERCENT) / Decimal("100")
            )

            if total_spent > budget.amount:
                status = "EXCEDIDO"
            elif total_spent >= threshold:
                status = "CERCA DEL LÍMITE"
            else:
                status = "OK"

            categories.append(
                CategorySummaryOutput(
                    category=category,
                    total_spent=total_spent,
                    budget=budget.amount,
                    remaining=remaining,
                    status=status,
                )
            )

        return MonthlySummaryOutput(
            year=data.year,
            month=data.month,
            categories=categories,
        )
