from contextlib import asynccontextmanager
from datetime import datetime, timezone
from typing import List, Optional

from fastapi import Depends, FastAPI, Response
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field
from sqlalchemy import desc
from sqlalchemy.orm import Session

from .analytics import (
    build_regional_summary_and_plotly,
    compute_source_confidence,
    detect_price_outliers,
    export_observations_csv,
)
from .db import Commodity, PriceObservation, PriceSource, SessionLocal, get_db, init_db
from .scraper import parse_feed_items
from .seed import seed_database


@asynccontextmanager
async def lifespan(_: FastAPI):
    init_db()
    db = SessionLocal()
    try:
        seed_database(db)
    finally:
        db.close()
    yield


app = FastAPI(title="PriceWatch API", version="1.0.0", lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


class IngestItem(BaseModel):
    raw_product_name: str = Field(..., min_length=2)
    raw_price: float = Field(..., gt=0)
    raw_unit: str = Field(default="kg")
    region: str = Field(default="North")
    source_name: str = Field(default="Regional Wholesale Hub")
    source_type: str = Field(default="wholesale")


class IngestPayload(BaseModel):
    items: List[IngestItem]


def _serialize_observations(db: Session, region: Optional[str] = None, limit: int = 200) -> list[dict]:
    q = db.query(PriceObservation).order_by(desc(PriceObservation.observed_at))
    if region and region != "ALL":
        q = q.filter(PriceObservation.region == region)
    obs_list = q.limit(limit).all()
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
        for o in obs_list
    ]


@app.get("/api/health")
def health(db: Session = Depends(get_db)):
    count = db.query(PriceObservation).count()
    return {"status": "ok", "service": "pricewatch-api", "observations": count}


@app.get("/api/prices/overview")
def overview(region: Optional[str] = None, db: Session = Depends(get_db)):
    records = _serialize_observations(db, region=region, limit=250)
    sources = db.query(PriceSource).all()
    commodities = db.query(Commodity).all()
    analytics = build_regional_summary_and_plotly(records)
    outliers = [r for r in records if r["is_outlier"]]

    return {
        "metrics": {
            "total_observations": len(records),
            "tracked_commodities": len(commodities),
            "active_sources": len(sources),
            "outlier_alerts": len(outliers),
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
        "recent_observations": records[:40],
    }


@app.post("/api/prices/ingest")
def ingest_prices(payload: IngestPayload, db: Session = Depends(get_db)):
    parsed = parse_feed_items([item.model_dump() for item in payload.items])
    created_ids = []

    for row in parsed:
        comm = db.query(Commodity).filter(Commodity.canonical_name == row["canonical_name"]).first()
        if not comm:
            comm = Commodity(
                canonical_name=row["canonical_name"],
                category=row["category"],
                standard_unit=row["standard_unit"],
            )
            db.add(comm)
            db.flush()

        src = db.query(PriceSource).filter(PriceSource.name == row["source_name"]).first()
        if not src:
            src = PriceSource(
                name=row["source_name"],
                source_type=row["source_type"],
                confidence_score=compute_source_confidence(row["source_type"], 0.0),
            )
            db.add(src)
            db.flush()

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

    db.commit()
    run_outlier_detection(db)
    return {"ingested": len(created_ids), "ids": created_ids}


@app.post("/api/prices/detect-outliers")
def run_outlier_detection(db: Session = Depends(get_db)):
    all_obs = db.query(PriceObservation).all()
    rows = [
        {"id": o.id, "commodity_id": o.commodity_id, "normalized_price": o.normalized_price}
        for o in all_obs
    ]
    analyzed = detect_price_outliers(rows)
    by_id = {r["id"]: r for r in analyzed}

    flagged = 0
    for o in all_obs:
        res = by_id.get(o.id)
        if res:
            o.is_outlier = bool(res["is_outlier"])
            o.outlier_score = float(res["outlier_score"])
            if o.is_outlier:
                flagged += 1

    for src in db.query(PriceSource).all():
        src_obs = [o for o in all_obs if o.source_id == src.id]
        if src_obs:
            ratio = sum(1 for o in src_obs if o.is_outlier) / len(src_obs)
            src.confidence_score = compute_source_confidence(src.source_type, ratio)

    db.commit()
    return {"checked": len(all_obs), "outliers_flagged": flagged}


@app.get("/api/prices/export.csv")
def export_csv(region: Optional[str] = None, db: Session = Depends(get_db)):
    records = _serialize_observations(db, region=region, limit=500)
    csv_text = export_observations_csv(records)
    return Response(
        content=csv_text,
        media_type="text/csv",
        headers={"Content-Disposition": "attachment; filename=pricewatch_report.csv"},
    )
