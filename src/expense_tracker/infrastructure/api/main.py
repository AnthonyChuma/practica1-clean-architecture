import json
from typing import Annotated, Literal

from fastapi import FastAPI, Query, Request
from fastapi.responses import JSONResponse, PlainTextResponse

from expense_tracker.application.dto import (
    DefineBudgetInput,
    ListExpensesInput,
    MonthlySummaryInput,
    RegisterExpenseInput,
)
from expense_tracker.domain.exceptions import BusinessRuleError
from expense_tracker.infrastructure.api.schemas import (
    BudgetRequest,
    ExpenseRequest,
)
from expense_tracker.infrastructure.composition import (
    ApplicationComposition,
    production_application,
)

OutputFormat = Literal["json", "text"]
STUDENT_NAME = "MARCO ANTONIO CHUMACERO"


def present_response(
    composition: ApplicationComposition,
    data: object,
    output_format: OutputFormat,
) -> JSONResponse | PlainTextResponse:
    rendered = composition.presenter.present(data, output_format)

    if output_format == "text":
        return PlainTextResponse(rendered)

    return JSONResponse(content=json.loads(rendered))


def create_app(
    composition: ApplicationComposition | None = None,
) -> FastAPI:
    application = composition or production_application
    app = FastAPI(
        title="Personal Expense Tracker",
        description=(
            f"Personal Expense Tracker for {STUDENT_NAME}. "
            "Alert threshold: 73%. Maximum expense: 100 Bs."
        ),
        version="0.1.0",
    )

    @app.exception_handler(BusinessRuleError)
    async def business_rule_error_handler(
        request: Request,
        exc: BusinessRuleError,
    ) -> JSONResponse:
        return JSONResponse(
            status_code=400,
            content={"error": str(exc)},
        )

    @app.get("/")
    def root() -> dict[str, str]:
        return {
            "message": "Personal Expense Tracker",
            "student": STUDENT_NAME,
            "alert_threshold_percent": "73%",
            "maximum_expense": "100 Bs",
        }

    @app.post("/budgets", response_model=None)
    def create_budget(
        payload: BudgetRequest,
        output_format: Annotated[
            OutputFormat,
            Query(alias="format"),
        ] = "json",
    ) -> JSONResponse | PlainTextResponse:
        result = application.define_budget.execute(
            DefineBudgetInput(
                category=payload.category,
                amount=payload.amount,
            )
        )

        return present_response(application, result, output_format)

    @app.post("/expenses", response_model=None)
    def create_expense(
        payload: ExpenseRequest,
        output_format: Annotated[
            OutputFormat,
            Query(alias="format"),
        ] = "json",
    ) -> JSONResponse | PlainTextResponse:
        result = application.register_expense.execute(
            RegisterExpenseInput(
                amount=payload.amount,
                category=payload.category,
                expense_date=payload.expense_date,
                description=payload.description,
            )
        )

        return present_response(application, result, output_format)

    @app.get("/expenses", response_model=None)
    def get_expenses(
        year: Annotated[int, Query(ge=1)],
        month: Annotated[int, Query(ge=1, le=12)],
        category: Annotated[str | None, Query()] = None,
        output_format: Annotated[
            OutputFormat,
            Query(alias="format"),
        ] = "json",
    ) -> JSONResponse | PlainTextResponse:
        result = application.list_expenses.execute(
            ListExpensesInput(
                year=year,
                month=month,
                category=category,
            )
        )

        return present_response(application, result, output_format)

    @app.get("/summary", response_model=None)
    def get_summary(
        year: Annotated[int, Query(ge=1)],
        month: Annotated[int, Query(ge=1, le=12)],
        output_format: Annotated[
            OutputFormat,
            Query(alias="format"),
        ] = "json",
    ) -> JSONResponse | PlainTextResponse:
        result = application.monthly_summary.execute(
            MonthlySummaryInput(
                year=year,
                month=month,
            )
        )

        return present_response(application, result, output_format)

    return app


app = create_app()
