import os
from fastapi.testclient import TestClient

from app.analytics import detect_price_outliers, normalize_product_and_price
from app.main import app


def test_product_normalization_and_unit_conversion():
    res = normalize_product_and_price("Premium Basmati Rice Pack", 1.25, "500g")
    assert res["canonical_name"] == "Basmati & Long-Grain Rice"
    assert res["standard_unit"] == "kg"
    assert res["normalized_price"] == 2.50


def test_outlier_detection_flags_extreme_spike():
    samples = [
        {"id": 1, "commodity_id": 1, "normalized_price": 2.40},
        {"id": 2, "commodity_id": 1, "normalized_price": 2.45},
        {"id": 3, "commodity_id": 1, "normalized_price": 2.38},
        {"id": 4, "commodity_id": 1, "normalized_price": 2.50},
        {"id": 5, "commodity_id": 1, "normalized_price": 2.42},
        {"id": 6, "commodity_id": 1, "normalized_price": 9.90},
    ]
    analyzed = detect_price_outliers(samples)
    flagged = [r for r in analyzed if r["is_outlier"]]
    assert len(flagged) >= 1
    assert any(r["id"] == 6 for r in flagged)


def test_api_overview_ingest_and_export():
    with TestClient(app) as client:
        health = client.get("/api/health")
        assert health.status_code == 200
        assert health.json()["status"] == "ok"

        overview = client.get("/api/prices/overview")
        assert overview.status_code == 200
        body = overview.json()
        assert body["metrics"]["tracked_commodities"] >= 5
        assert len(body["regional_comparison"]) > 0

        ingest = client.post(
            "/api/prices/ingest",
            json={
                "items": [
                    {
                        "raw_product_name": "Golden Sunflower Oil",
                        "raw_price": 1.65,
                        "raw_unit": "500ml",
                        "region": "North",
                        "source_name": "Regional Wholesale Hub",
                        "source_type": "wholesale",
                    }
                ]
            },
        )
        assert ingest.status_code == 200
        assert ingest.json()["ingested"] == 1

        csv_res = client.get("/api/prices/export.csv")
        assert csv_res.status_code == 200
        assert "normalized_price" in csv_res.text
