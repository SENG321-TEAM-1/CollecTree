import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient
from pydantic import BaseModel, Field

from app.core.errors import ProblemError, register_error_handlers

pytestmark = pytest.mark.api


class _Item(BaseModel):
    price: float = Field(ge=0)


def _app() -> FastAPI:
    app = FastAPI()
    register_error_handlers(app)

    @app.post("/items")
    def create(item: _Item) -> dict[str, float]:
        return {"price": item.price}

    @app.get("/conflict")
    def conflict() -> None:
        raise ProblemError(409, code="ITEM_IN_PENDING_OFFER", detail="Answer the offers first.")

    @app.get("/crash")
    def crash() -> None:
        raise RuntimeError("bug")

    return app


@pytest.fixture
def client() -> TestClient:
    return TestClient(_app(), raise_server_exceptions=False)


def test_problem_error_is_returned_as_problem_json(client: TestClient) -> None:
    response = client.get("/conflict")

    assert response.status_code == 409
    assert response.headers["content-type"] == "application/problem+json"
    assert response.json() == {
        "title": "Conflict",
        "status": 409,
        "code": "ITEM_IN_PENDING_OFFER",
        "detail": "Answer the offers first.",
    }


def test_invalid_body_returns_400_not_422(client: TestClient) -> None:
    response = client.post("/items", json={"price": -1})

    assert response.status_code == 400
    body = response.json()
    assert body["code"] == "VALIDATION_ERROR"
    assert body["detail"].startswith("price:")


def test_unexpected_error_returns_500_problem_without_details(client: TestClient) -> None:
    response = client.get("/crash")

    assert response.status_code == 500
    assert response.json() == {
        "title": "Internal server error",
        "status": 500,
        "code": "INTERNAL_ERROR",
    }


def test_method_not_allowed_is_a_problem(client: TestClient) -> None:
    response = client.delete("/items")

    assert response.status_code == 405
    assert response.json()["code"] == "METHOD_NOT_ALLOWED"
