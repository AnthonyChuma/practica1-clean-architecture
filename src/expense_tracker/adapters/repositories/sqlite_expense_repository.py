from datetime import date
from decimal import Decimal

from sqlalchemy import Date, Integer, String, create_engine, select
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, sessionmaker

from expense_tracker.application.ports import ExpenseRepository
from expense_tracker.domain.entities import Budget, Expense


class Base(DeclarativeBase):
    pass


class BudgetModel(Base):
    __tablename__ = "budgets"

    category: Mapped[str] = mapped_column(String(50), primary_key=True)
    amount: Mapped[str] = mapped_column(String(50), nullable=False)


class ExpenseModel(Base):
    __tablename__ = "expenses"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    amount: Mapped[str] = mapped_column(String(50), nullable=False)
    category: Mapped[str] = mapped_column(String(50), nullable=False)
    expense_date: Mapped[date] = mapped_column(Date, nullable=False)
    description: Mapped[str] = mapped_column(String(255), nullable=False)


class SQLiteExpenseRepository(ExpenseRepository):
    def __init__(
        self,
        database_url: str = "sqlite:///expense_tracker.db",
    ) -> None:
        self._engine = create_engine(database_url)
        Base.metadata.create_all(self._engine)
        self._session_factory = sessionmaker(bind=self._engine)

    def save_budget(self, budget: Budget) -> Budget:
        with self._session_factory() as session:
            model = session.get(BudgetModel, budget.category)

            if model is None:
                model = BudgetModel(
                    category=budget.category,
                    amount=str(budget.amount),
                )
                session.add(model)
            else:
                model.amount = str(budget.amount)

            session.commit()

        return Budget(
            category=budget.category,
            amount=budget.amount,
        )

    def get_budget(self, category: str) -> Budget | None:
        with self._session_factory() as session:
            model = session.get(BudgetModel, category)

            if model is None:
                return None

            return Budget(
                category=model.category,
                amount=Decimal(model.amount),
            )

    def save_expense(self, expense: Expense) -> Expense:
        with self._session_factory() as session:
            model = ExpenseModel(
                amount=str(expense.amount),
                category=expense.category,
                expense_date=expense.expense_date,
                description=expense.description,
            )

            session.add(model)
            session.commit()
            session.refresh(model)

            return Expense(
                id=model.id,
                amount=Decimal(model.amount),
                category=model.category,
                expense_date=model.expense_date,
                description=model.description,
            )

    def list_expenses(
        self,
        year: int,
        month: int,
        category: str | None = None,
    ) -> list[Expense]:
        start_date = date(year, month, 1)

        if month == 12:
            end_date = date(year + 1, 1, 1)
        else:
            end_date = date(year, month + 1, 1)

        statement = select(ExpenseModel).where(
            ExpenseModel.expense_date >= start_date,
            ExpenseModel.expense_date < end_date,
        )

        if category is not None:
            statement = statement.where(ExpenseModel.category == category)

        statement = statement.order_by(ExpenseModel.id)

        with self._session_factory() as session:
            models = session.scalars(statement).all()

            return [
                Expense(
                    id=model.id,
                    amount=Decimal(model.amount),
                    category=model.category,
                    expense_date=model.expense_date,
                    description=model.description,
                )
                for model in models
            ]

    def get_monthly_total(
        self,
        category: str,
        year: int,
        month: int,
    ) -> Decimal:
        expenses = self.list_expenses(
            year=year,
            month=month,
            category=category,
        )

        return sum(
            (expense.amount for expense in expenses),
            Decimal("0"),
        )
