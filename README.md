# Personal Expense Tracker

A university Personal Expense Tracker implemented with Python and Clean
Architecture. It exposes all expense operations through FastAPI and persists
data with SQLite.

**Author:** MARCO ANTONIO CHUMACERO

## Technology stack

- Python 3.13
- FastAPI
- SQLAlchemy
- SQLite
- pytest
- httpx
- Black
- Ruff
- import-linter
- Uvicorn

## Personalized values

- D1 = 3
- D2 = 0
- Alert threshold = 73%
- Maximum expense = 100 Bs
- Categories: Alimentacion, Transporte, Estudios, Salud, Entretenimiento

## Clean Architecture

The project has exactly four layers:

1. **Domain**: entities, constants, categories, and business exceptions.
2. **Application**: DTOs, use cases, and the repository port.
3. **Adapters**: in-memory/SQLite repositories and the output presenter.
4. **Infrastructure**: FastAPI, schemas, SQLAlchemy database setup, and
   centralized dependency composition.

The allowed dependency direction is:

`Infrastructure -> Adapters -> Application -> Domain`

Inner layers do not import FastAPI, Pydantic, SQLAlchemy, or infrastructure.

## Windows installation

Open PowerShell in the repository directory.

```powershell
py -3.13 -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
pip install -e .
```

If PowerShell blocks activation, allow it for the current PowerShell session:

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.venv\Scripts\Activate.ps1
```

## Run the API

```powershell
uvicorn expense_tracker.infrastructure.api.main:app --reload
```

Open Swagger at `http://127.0.0.1:8000/docs`.

The welcome endpoint is `http://127.0.0.1:8000/`.

## Use cases

- DefineBudget
- RegisterExpense
- ListExpenses
- MonthlySummary

## API endpoints

| Method | Route | Purpose |
|---|---|---|
| GET | `/` | Personal Expense Tracker welcome and student name |
| POST | `/budgets` | Define or modify a category budget |
| POST | `/expenses` | Register an expense |
| GET | `/expenses` | List monthly expenses |
| GET | `/summary` | Produce a monthly summary |

POST routes and GET list/summary routes accept `?format=json` or
`?format=text`. The default is `json`.

### Define a budget

```json
{
  "category": "Alimentacion",
  "amount": 100
}
```

### Register an expense

```json
{
  "amount": 50,
  "category": "Alimentacion",
  "expense_date": "2026-12-03",
  "description": "Lunch"
}
```

## Business rules

- Expense amounts must be greater than zero and at most 100 Bs.
- Expense dates cannot be in the future.
- Budgets must be positive and apply to all months for a category.
- At or above 73% of a budget, a new expense can trigger `CERCA DEL LÍMITE`.
- Above 100% triggers `EXCEDIDO`, and the expense is still saved.
- Categories without budgets save expenses without an alert and have the
  `SIN PRESUPUESTO` summary status.

## Persistence

Production dependency composition uses `SQLiteExpenseRepository` in
`src/expense_tracker/infrastructure/composition.py`. The default database is
`expense_tracker.db`. API tests use an isolated in-memory repository. SQLite
integration tests use temporary files through pytest `tmp_path`.

SQLite database files (`*.db`) are excluded from Git.

## Project structure

```text
src/expense_tracker/
  domain/
  application/
  adapters/
  infrastructure/
tests/
docs/
.github/workflows/
```

## Tests and quality checks

```powershell
pytest
black src tests
black --check src tests
ruff check src tests
lint-imports
```

The pytest suite covers domain rules, in-memory use cases, SQLite persistence,
the presenter, and FastAPI routes.

## CI

GitHub Actions runs on push and pull request. It uses Python 3.13, installs
dependencies, checks Black formatting, runs Ruff, executes pytest, and runs
import-linter.

## Sources and references

- FastAPI: https://fastapi.tiangolo.com/
- Pydantic: https://docs.pydantic.dev/
- SQLAlchemy: https://docs.sqlalchemy.org/
- pytest: https://docs.pytest.org/
- Black: https://black.readthedocs.io/
- Ruff: https://docs.astral.sh/ruff/
- import-linter: https://import-linter.readthedocs.io/
