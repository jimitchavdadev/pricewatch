import os
from datetime import datetime, timedelta, timezone

from sqlalchemy.orm import Session

from .auth import hash_password
from .db import Commodity, PriceObservation, PriceSource, User
from .services import recompute_outliers_and_confidence


def _seed_demo_users(db: Session) -> None:
    if db.query(User).count() > 0:
        return
    op_pw = os.getenv("SEED_OPERATOR_PASSWORD", "OperatorPass123!")
    admin_pw = os.getenv("SEED_ADMIN_PASSWORD", "AdminPass123!")
    db.add_all(
        [
            User(username="operator", password_hash=hash_password(op_pw), role="OPERATOR"),
            User(username="admin", password_hash=hash_password(admin_pw), role="ADMIN"),
        ]
    )
    db.flush()


def seed_database(db: Session) -> None:
    if os.getenv("SEED_DEMO_ON_START", "true").lower() not in ("1", "true", "yes"):
        return

    _seed_demo_users(db)

    if db.query(PriceObservation).count() > 0:
        db.commit()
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
    recompute_outliers_and_confidence(db)
    db.commit()
