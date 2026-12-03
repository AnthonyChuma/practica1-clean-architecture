from dataclasses import dataclass
from datetime import date
from decimal import Decimal


@dataclass
class DefineBudgetInput:
    category: str
    amount: Decimal


@dataclass
class DefineBudgetOutput:
    category: str
    amount: Decimal


@dataclass
class RegisterExpenseInput:
    amount: Decimal
    category: str
    expense_date: date
    description: str


@dataclass
class RegisterExpenseOutput:
    id: int | None
    amount: Decimal
    category: str
    expense_date: date
    description: str
    alert: str | None


@dataclass
class ListExpensesInput:
    year: int
    month: int
    category: str | None = None


@dataclass
class ExpenseItemOutput:
    id: int | None
    amount: Decimal
    category: str
    expense_date: date
    description: str


@dataclass
class ListExpensesOutput:
    expenses: list[ExpenseItemOutput]


@dataclass
class MonthlySummaryInput:
    year: int
    month: int


@dataclass
class CategorySummaryOutput:
    category: str
    total_spent: Decimal
    budget: Decimal | None
    remaining: Decimal | None
    status: str


@dataclass
class MonthlySummaryOutput:
    year: int
    month: int
    categories: list[CategorySummaryOutput]
