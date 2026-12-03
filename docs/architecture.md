# Clean Architecture

The Personal Expense Tracker follows Clean Architecture. Dependencies point inward:

```mermaid
flowchart TD
    I[Infrastructure: FastAPI, SQLite composition]
    A[Adapters: repositories, presenter]
    AP[Application: DTOs, use cases, repository port]
    D[Domain: entities, constants, exceptions]

    I --> A
    A --> AP
    AP --> D
```

## Domain

The domain layer contains `Expense` and `Budget`, the personalized constants,
categories, and business exceptions. It does not import frameworks or
infrastructure packages.

## Application

The application layer contains simple DTOs, the `ExpenseRepository` port, and
the four use cases: defining budgets, registering expenses, listing expenses,
and producing monthly summaries.

## Adapters

Adapters implement external technical behavior. They contain the in-memory
repository, SQLite repository, and `OutputPresenter`.

## Infrastructure

Infrastructure contains FastAPI schemas and routes, SQLAlchemy configuration,
and centralized dependency composition. The production application is composed
in `src/expense_tracker/infrastructure/composition.py`.

Inner layers never import FastAPI, Pydantic, SQLAlchemy, or infrastructure
modules. Use cases access storage only through `ExpenseRepository`.
