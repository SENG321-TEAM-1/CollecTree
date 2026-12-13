import pytest
from fastapi.testclient import TestClient
from sqlalchemy.exc import OperationalError

from app.core.db import get_db
from app.main import create_app

pytestmark = pytest.mark.api


def test_health_returns_ok_when_the_database_answers(client: TestClient) -> None:
    response = client.get("/api/v1/health")

    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


class _BrokenSession:
    def execute(self, *_: object) -> None:
        raise OperationalError("SELECT 1", {}, Exception("connection refused"))


def test_health_returns_503_problem_when_the_database_is_down() -> None:
    app = create_app()
    app.dependency_overrides[get_db] = lambda: _BrokenSession()

    response = TestClient(app).get("/api/v1/health")

    assert response.status_code == 503
    assert response.headers["content-type"] == "application/problem+json"
    assert response.json() == {
        "title": "Service unavailable",
        "status": 503,
        "code": "DATABASE_UNAVAILABLE",
    }


def test_unknown_path_returns_404_problem(client: TestClient) -> None:
    response = client.get("/api/v1/does-not-exist")

    assert response.status_code == 404
    assert response.json()["code"] == "NOT_FOUND"
