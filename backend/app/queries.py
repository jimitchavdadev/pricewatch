from typing import Any, Optional

from sqlalchemy import desc, distinct, func
from sqlalchemy.orm import Session, joinedload

from .analytics import build_regional_summary_and_plotly
from .db import PriceObservation, PriceSource


def serialize_observations(
    db: Session, region: Optional[str] = None, limit: Optional[int] = None
) -> list[dict[str, Any]]:
    q = (
        db.query(PriceObservation)
        .options(joinedload(PriceObservation.commodity), joinedload(PriceObservation.source))
        .order_by(desc(PriceObservation.observed_at))
    )
    if region and region != "ALL":
        q = q.filter(PriceObservation.region == region)
    if limit is not None:
        q = q.limit(limit)
    return [
        {
            "id": o.id,
            "observed_at": o.observed_at.isoformat(),
            "commodity_id": o.commodity_id,
            "commodity_name": o.commodity.canonical_name,
            "category": o.commodity.category,
            "standard_unit": o.commodity.standard_unit,
            "source_id": o.source_id,
            "source_name": o.source.name,
            "source_type": o.source.source_type,
            "source_confidence": o.source.confidence_score,
            "region": o.region,
            "raw_product_name": o.raw_product_name,
            "raw_unit": o.raw_unit,
            "normalized_price": o.normalized_price,
            "currency": o.currency,
            "is_outlier": o.is_outlier,
            "outlier_score": o.outlier_score,
        }
        for o in q.all()
    ]


def get_overview_data(db: Session, region: Optional[str] = None) -> dict[str, Any]:
    obs_filter = []
    if region and region != "ALL":
        obs_filter.append(PriceObservation.region == region)

    total_observations = db.query(func.count(PriceObservation.id)).filter(*obs_filter).scalar() or 0
    tracked_commodities = (
        db.query(func.count(distinct(PriceObservation.commodity_id))).filter(*obs_filter).scalar() or 0
    )
    active_sources = (
        db.query(func.count(distinct(PriceObservation.source_id))).filter(*obs_filter).scalar() or 0
    )
    outlier_alerts = (
        db.query(func.count(PriceObservation.id))
        .filter(*obs_filter, PriceObservation.is_outlier.is_(True))
        .scalar()
        or 0
    )

    all_records = serialize_observations(db, region=region, limit=None)
    analytics = build_regional_summary_and_plotly(all_records)
    outliers = [r for r in all_records if r["is_outlier"]]
    sources = db.query(PriceSource).order_by(PriceSource.id).all()

    return {
        "metrics": {
            "total_observations": int(total_observations),
            "tracked_commodities": int(tracked_commodities),
            "active_sources": int(active_sources),
            "outlier_alerts": int(outlier_alerts),
        },
        "sources": [
            {
                "id": s.id,
                "name": s.name,
                "source_type": s.source_type,
                "confidence_score": s.confidence_score,
            }
            for s in sources
        ],
        "regional_comparison": analytics["regional_comparison"],
        "plotly_chart": analytics["plotly_chart"],
        "outliers": outliers[:20],
        "recent_observations": all_records[:40],
    }
