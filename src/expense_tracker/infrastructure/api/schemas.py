from datetime import date
from decimal import Decimal

from pydantic import BaseModel


class BudgetRequest(BaseModel):
    category: str
    amount: Decimal


class ExpenseRequest(BaseModel):
    amount: Decimal
    category: str
    expense_date: date
    description: str
