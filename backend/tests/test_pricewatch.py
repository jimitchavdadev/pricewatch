from conftest import login_token
from app.analytics import detect_price_outliers, normalize_product_and_price


def test_product_normalization_and_word_boundaries():
    res = normalize_product_and_price("Premium Basmati Rice Pack", 1.25, "500g")
    assert res["canonical_name"] == "Basmati & Long-Grain Rice"
    assert res["standard_unit"] == "kg"
    assert res["normalized_price"] == 2.50

    # 'boiled' must NOT match 'oil', and 'price' must NOT match 'rice'
    other = normalize_product_and_price("Boiled Price Tag Item", 3.0, "kg")
    assert other["canonical_name"] == "Boiled Price Tag Item"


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


def test_validation_rejects_bad_units_bounds_and_infinity(client):
    token = login_token(client, "operator", "OperatorPass123!")
    headers = {"Authorization": f"Bearer {token}"}

    bad_unit = client.post(
        "/api/prices/ingest",
        headers=headers,
        json={"items": [{"raw_product_name": "Rice", "raw_price": 2.5, "raw_unit": "bushel"}]},
    )
    assert bad_unit.status_code == 422

    bad_len = client.post(
        "/api/prices/ingest",
        headers=headers,
        json={"items": [{"raw_product_name": "A" * 200, "raw_price": 2.5, "raw_unit": "kg"}]},
    )
    assert bad_len.status_code == 422

    empty_items = client.post("/api/prices/ingest", headers=headers, json={"items": []})
    assert empty_items.status_code == 422


def test_overview_ingest_outlier_scan_and_region_export(client):
    op_token = login_token(client, "operator", "OperatorPass123!")
    admin_token = login_token(client, "admin", "AdminPass123!")

    overview = client.get("/api/prices/overview?region=North")
    assert overview.status_code == 200
    body = overview.json()
    assert body["metrics"]["tracked_commodities"] >= 5
    assert len(body["regional_comparison"]) > 0
    assert len(body["recent_observations"]) > 0
    assert "data" in body["plotly_chart"]

    ingest = client.post(
        "/api/prices/ingest",
        headers={"Authorization": f"Bearer {op_token}"},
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

    scan = client.post(
        "/api/prices/detect-outliers",
        headers={"Authorization": f"Bearer {admin_token}"},
    )
    assert scan.status_code == 200
    assert scan.json()["checked"] >= 121

    csv_res = client.get("/api/prices/export.csv?region=North")
    assert csv_res.status_code == 200
    assert "normalized_price" in csv_res.text
    assert "North" in csv_res.text
