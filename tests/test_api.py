from datetime import date

import pytest
from fastapi.testclient import TestClient

from expense_tracker.adapters.repositories import InMemoryExpenseRepository
from expense_tracker.infrastructure.api.main import create_app
from expense_tracker.infrastructure.composition import build_application


@pytest.fixture
def client() -> TestClient:
    composition = build_application(InMemoryExpenseRepository())
    return TestClient(create_app(composition))


def test_root_returns_student_name(client: TestClient) -> None:
    response = client.get("/")
    assert response.status_code == 200
    assert "MARCO ANTONIO CHUMACERO" in response.text
    assert "Personal Expense Tracker" in response.text


def test_post_budget(client: TestClient) -> None:
    response = client.post(
        "/budgets",
        json={"category": "Alimentacion", "amount": "100"},
    )
    assert response.status_code == 200
    assert response.json()["category"] == "Alimentacion"


def test_post_expense(client: TestClient) -> None:
    response = client.post(
        "/expenses",
        json={
            "amount": "50",
            "category": "Alimentacion",
            "expense_date": date.today().isoformat(),
            "description": "Lunch",
        },
    )
    assert response.status_code == 200
    assert response.json()["category"] == "Alimentacion"


def test_get_expenses(client: TestClient) -> None:
    today = date.today()
    client.post(
        "/expenses",
        json={
            "amount": "20",
            "category": "Salud",
            "expense_date": today.isoformat(),
            "description": "Check",
        },
    )
    response = client.get(
        "/expenses",
        params={"year": today.year, "month": today.month},
    )
    assert response.status_code == 200
    assert len(response.json()["expenses"]) == 1


def test_get_summary(client: TestClient) -> None:
    today = date.today()
    response = client.get(
        "/summary",
        params={"year": today.year, "month": today.month},
    )
    assert response.status_code == 200
    assert "categories" in response.json()


def test_text_format_returns_plain_text(client: TestClient) -> None:
    response = client.post(
        "/budgets?format=text",
        json={"category": "Estudios", "amount": "100"},
    )
    assert response.status_code == 200
    assert response.headers["content-type"].startswith("text/plain")
    assert "Category: Estudios" in response.text


def test_invalid_business_rule_returns_400(client: TestClient) -> None:
    response = client.post(
        "/expenses",
        json={
            "amount": "101",
            "category": "Salud",
            "expense_date": date.today().isoformat(),
            "description": "Too expensive",
        },
    )
    assert response.status_code == 400
    assert "cannot exceed 100 Bs" in response.json()["error"]
