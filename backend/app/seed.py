from datetime import datetime, timedelta, timezone
from sqlalchemy.orm import Session
from .db import Commodity, PriceObservation, PriceSource
from .analytics import detect_price_outliers, compute_source_confidence


def seed_database(db: Session) -> None:
    if db.query(PriceObservation).count() > 0:
        return

    commodities = [
        Commodity(canonical_name="Basmati & Long-Grain Rice", category="Grains", standard_unit="kg"),
        Commodity(canonical_name="Wheat Flour", category="Grains", standard_unit="kg"),
        Commodity(canonical_name="Cooking Oil", category="Oils & Fats", standard_unit="L"),
        Commodity(canonical_name="Fresh Whole Milk", category="Dairy", standard_unit="L"),
        Commodity(canonical_name="Refined Cane Sugar", category="Pantry", standard_unit="kg"),
    ]
    db.add_all(commodities)
    db.flush()

    sources = [
        PriceSource(name="National Market Board", source_type="government", confidence_score=0.96),
        PriceSource(name="Regional Wholesale Hub", source_type="wholesale", confidence_score=0.91),
        PriceSource(name="Metro Retail Index", source_type="retail", confidence_score=0.84),
        PriceSource(name="Community Price Watch", source_type="crowd", confidence_score=0.74),
    ]
    db.add_all(sources)
    db.flush()

    base_prices = {
        "Basmati & Long-Grain Rice": 2.40,
        "Wheat Flour": 1.35,
        "Cooking Oil": 3.10,
        "Fresh Whole Milk": 1.55,
        "Refined Cane Sugar": 1.80,
    }
    region_offsets = {"North": 0.0, "South": 0.12, "East": -0.08, "West": 0.18}
    now = datetime.now(timezone.utc)

    observations: list[PriceObservation] = []
    for day_offset in range(6):
        ts = now - timedelta(days=5 - day_offset)
        for comm in commodities:
            base = base_prices[comm.canonical_name]
            for r_idx, (region, offset) in enumerate(region_offsets.items()):
                src = sources[(day_offset + r_idx) % len(sources)]
                price = round(base + offset + (day_offset * 0.02), 2)
                # Inject realistic outlier spikes for anomaly detection demo
                if day_offset == 5 and comm.canonical_name == "Cooking Oil" and region == "West":
                    price = 7.95
                if day_offset == 4 and comm.canonical_name == "Wheat Flour" and region == "South":
                    price = 4.20

                observations.append(
                    PriceObservation(
                        observed_at=ts,
                        commodity_id=comm.id,
                        source_id=src.id,
                        region=region,
                        raw_product_name=comm.canonical_name,
                        raw_unit=comm.standard_unit,
                        normalized_price=price,
                        currency="USD",
                        is_outlier=False,
                        outlier_score=0.0,
                    )
                )

    db.add_all(observations)
    db.flush()

    # Run outlier detection across seeded observations
    rows = [
        {
            "id": o.id,
            "commodity_id": o.commodity_id,
            "normalized_price": o.normalized_price,
        }
        for o in observations
    ]
    analyzed = detect_price_outliers(rows)
    by_id = {r["id"]: r for r in analyzed}
    for obs in observations:
        res = by_id.get(obs.id)
        if res:
            obs.is_outlier = bool(res["is_outlier"])
            obs.outlier_score = float(res["outlier_score"])

    # Update source confidence based on outlier ratio
    for src in sources:
        src_obs = [o for o in observations if o.source_id == src.id]
        if src_obs:
            ratio = sum(1 for o in src_obs if o.is_outlier) / len(src_obs)
            src.confidence_score = compute_source_confidence(src.source_type, ratio)

    db.commit()
