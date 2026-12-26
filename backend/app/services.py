from datetime import datetime, timezone
from typing import Any

from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from .analytics import (
    compute_source_confidence,
    detect_price_outliers,
    normalize_product_and_price,
)
from .db import Commodity, PriceObservation, PriceSource


def parse_feed_items(items: list[dict[str, Any]]) -> list[dict[str, Any]]:
    normalized = []
    for item in items:
        norm = normalize_product_and_price(
            item["raw_product_name"],
            float(item["raw_price"]),
            item.get("raw_unit", "kg"),
        )
        normalized.append(
            {
                "raw_product_name": item["raw_product_name"],
                "raw_unit": item.get("raw_unit", "kg"),
                "region": item.get("region", "North"),
                "source_name": item.get("source_name", "Regional Wholesale Hub"),
                "source_type": item.get("source_type", "wholesale"),
                **norm,
            }
        )
    return normalized


def _get_or_create_commodity(db: Session, row: dict[str, Any]) -> Commodity:
    comm = db.query(Commodity).filter(Commodity.canonical_name == row["canonical_name"]).first()
    if comm:
        return comm
    try:
        with db.begin_nested():
            comm = Commodity(
                canonical_name=row["canonical_name"],
                category=row["category"],
                standard_unit=row["standard_unit"],
            )
            db.add(comm)
            db.flush()
            return comm
    except IntegrityError:
        comm = db.query(Commodity).filter(Commodity.canonical_name == row["canonical_name"]).first()
        if not comm:
            raise
        return comm


def _get_or_create_source(db: Session, row: dict[str, Any]) -> PriceSource:
    src = db.query(PriceSource).filter(PriceSource.name == row["source_name"]).first()
    if src:
        return src
    try:
        with db.begin_nested():
            src = PriceSource(
                name=row["source_name"],
                source_type=row["source_type"],
                confidence_score=compute_source_confidence(row["source_type"], 0.0),
            )
            db.add(src)
            db.flush()
            return src
    except IntegrityError:
        src = db.query(PriceSource).filter(PriceSource.name == row["source_name"]).first()
        if not src:
            raise
        return src


def recompute_outliers_and_confidence(db: Session) -> dict[str, int]:
    """Score all observations for outliers and recalculate source confidence inside current tx."""
    all_obs = db.query(PriceObservation).all()
    rows = [
        {"id": o.id, "commodity_id": o.commodity_id, "normalized_price": o.normalized_price}
        for o in all_obs
    ]
    analyzed = detect_price_outliers(rows)
    by_id = {r["id"]: r for r in analyzed}

    flagged = 0
    for obs in all_obs:
        res = by_id.get(obs.id)
        if res:
            obs.is_outlier = bool(res["is_outlier"])
            obs.outlier_score = float(res["outlier_score"])
            if obs.is_outlier:
                flagged += 1

    for src in db.query(PriceSource).all():
        src_obs = [o for o in all_obs if o.source_id == src.id]
        if src_obs:
            ratio = sum(1 for o in src_obs if o.is_outlier) / len(src_obs)
            src.confidence_score = compute_source_confidence(src.source_type, ratio)

    return {"checked": len(all_obs), "outliers_flagged": flagged}


def ingest_observations(db: Session, items: list[dict[str, Any]]) -> list[int]:
    parsed = parse_feed_items(items)
    created_ids: list[int] = []
    for row in parsed:
        comm = _get_or_create_commodity(db, row)
        src = _get_or_create_source(db, row)
        obs = PriceObservation(
            observed_at=datetime.now(timezone.utc),
            commodity_id=comm.id,
            source_id=src.id,
            region=row["region"],
            raw_product_name=row["raw_product_name"],
            raw_unit=row["raw_unit"],
            normalized_price=row["normalized_price"],
            currency="USD",
        )
        db.add(obs)
        db.flush()
        created_ids.append(obs.id)

    recompute_outliers_and_confidence(db)
    db.commit()
    return created_ids
