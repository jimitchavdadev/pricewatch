import pytest
from fastapi.testclient import TestClient

from app.auth import reset_rate_limiter
from app.main import app


@pytest.fixture(autouse=True)
def _clear_rate_limiter():
    reset_rate_limiter()
    yield
    reset_rate_limiter()


@pytest.fixture()
def client():
    with TestClient(app) as test_client:
        yield test_client


def login_token(client: TestClient, username: str, password: str) -> str:
    res = client.post("/api/auth/login", json={"username": username, "password": password})
    assert res.status_code == 200, res.text
    return res.json()["access_token"]
