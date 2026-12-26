from app.analytics import export_observations_csv
from app.main import app
from app.db import get_db
from conftest import login_token


def test_health_ok_and_degraded_503(client):
    res = client.get("/api/health")
    assert res.status_code == 200
    assert res.json()["status"] == "ok"

    class BrokenSession:
        def execute(self, *_args, **_kwargs):
            raise RuntimeError("db down")

    def broken_db():
        yield BrokenSession()

    app.dependency_overrides[get_db] = broken_db
    try:
        err_res = client.get("/api/health")
        assert err_res.status_code == 503
        assert err_res.json()["status"] == "error"
    finally:
        app.dependency_overrides.clear()


def test_unauthenticated_ingest_and_scan_rejected(client):
    ingest = client.post(
        "/api/prices/ingest",
        json={"items": [{"raw_product_name": "Basmati Rice", "raw_price": 2.5}]},
    )
    assert ingest.status_code == 401

    scan = client.post("/api/prices/detect-outliers")
    assert scan.status_code == 401


def test_rbac_operator_cannot_trigger_outlier_scan(client):
    op_token = login_token(client, "operator", "OperatorPass123!")
    scan = client.post(
        "/api/prices/detect-outliers",
        headers={"Authorization": f"Bearer {op_token}"},
    )
    assert scan.status_code == 403


def test_login_rate_limiting_blocks_excess_attempts(client):
    for _ in range(10):
        res = client.post("/api/auth/login", json={"username": "operator", "password": "wrong"})
        assert res.status_code == 401
    blocked = client.post("/api/auth/login", json={"username": "operator", "password": "wrong"})
    assert blocked.status_code == 429


def test_cors_blocks_untrusted_origin(client):
    res = client.options(
        "/api/prices/overview",
        headers={"Origin": "https://evil.example.com", "Access-Control-Request-Method": "GET"},
    )
    assert res.headers.get("access-control-allow-origin") != "https://evil.example.com"


def test_csv_formula_injection_neutralized():
    csv_out = export_observations_csv(
        [
            {
                "id": 1,
                "commodity_name": "=CMD|' /C calc'!A0",
                "region": "+SUM(1,2)",
                "source_name": "@malicious",
                "normalized_price": 2.5,
                "is_outlier": False,
                "outlier_score": 0.1,
                "observed_at": "2026-12-22T00:00:00Z",
            },
            {
                "id": 2,
                "commodity_name": "-1+1",
                "region": "\t=1+1",
                "source_name": "Safe Source",
                "normalized_price": 1.5,
                "is_outlier": False,
                "outlier_score": 0.0,
                "observed_at": "2026-12-22T00:01:00Z",
            },
        ]
    )
    assert "'=CMD" in csv_out
    assert "'+SUM" in csv_out
    assert "'@malicious" in csv_out
    assert "'-1+1" in csv_out
