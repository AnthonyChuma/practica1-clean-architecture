class BusinessRuleError(Exception):
    """Base exception for business rule violations."""


class InvalidExpenseAmountError(BusinessRuleError):
    """Raised when the expense amount is invalid."""


class InvalidCategoryError(BusinessRuleError):
    """Raised when the expense category is not allowed."""


class FutureExpenseDateError(BusinessRuleError):
    """Raised when the expense date is in the future."""


class InvalidBudgetAmountError(BusinessRuleError):
    """Raised when the budget amount is invalid."""
