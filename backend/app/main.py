import os
from contextlib import asynccontextmanager
from typing import Optional

from fastapi import Depends, FastAPI, HTTPException, Request, Response, status
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy import text
from sqlalchemy.orm import Session

from .analytics import export_observations_csv
from .auth import (
    check_login_rate_limit,
    create_access_token,
    get_current_user,
    require_roles,
    verify_password,
)
from .db import PriceObservation, SessionLocal, User, get_db, init_db
from .schemas import IngestPayload, LoginRequest, TokenResponse, UserOut
from .seed import seed_database
from .queries import get_overview_data, serialize_observations
from .services import ingest_observations, recompute_outliers_and_confidence


def _get_cors_origins() -> list[str]:
    raw = os.getenv("CORS_ORIGINS", "http://127.0.0.1:13207,http://localhost:13207")
    return [origin.strip() for origin in raw.split(",") if origin.strip()]


@asynccontextmanager
async def lifespan(_: FastAPI):
    init_db()
    db = SessionLocal()
    try:
        seed_database(db)
    finally:
        db.close()
    yield


app = FastAPI(title="PriceWatch API", version="1.1.0", lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=_get_cors_origins(),
    allow_credentials=True,
    allow_methods=["GET", "POST", "OPTIONS"],
    allow_headers=["Authorization", "Content-Type"],
)


@app.get("/api/health")
def health(response: Response, db: Session = Depends(get_db)):
    try:
        db.execute(text("SELECT 1"))
        count = db.query(PriceObservation).count()
        return {"status": "ok", "service": "pricewatch-api", "observations": count}
    except Exception:
        response.status_code = status.HTTP_503_SERVICE_UNAVAILABLE
        return {"status": "error", "service": "pricewatch-api", "detail": "database unavailable"}


@app.post("/api/auth/login", response_model=TokenResponse)
def login(payload: LoginRequest, request: Request, db: Session = Depends(get_db)):
    check_login_rate_limit(request, payload.username)
    user = db.query(User).filter(User.username == payload.username, User.is_active.is_(True)).first()
    if not user or not verify_password(payload.password, user.password_hash):
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid username or password")
    token = create_access_token(user.username, user.role)
    return TokenResponse(access_token=token, user=UserOut(username=user.username, role=user.role))


@app.get("/api/auth/me", response_model=UserOut)
def auth_me(current_user: User = Depends(get_current_user)):
    return UserOut(username=current_user.username, role=current_user.role)


@app.get("/api/prices/overview")
def overview(region: Optional[str] = None, db: Session = Depends(get_db)):
    return get_overview_data(db, region=region)


@app.post("/api/prices/ingest")
def ingest_prices(
    payload: IngestPayload,
    _: User = Depends(require_roles("OPERATOR", "ADMIN")),
    db: Session = Depends(get_db),
):
    created_ids = ingest_observations(db, [item.model_dump() for item in payload.items])
    return {"ingested": len(created_ids), "ids": created_ids}


@app.post("/api/prices/detect-outliers")
def run_outlier_detection(
    _: User = Depends(require_roles("ADMIN")),
    db: Session = Depends(get_db),
):
    result = recompute_outliers_and_confidence(db)
    db.commit()
    return result


@app.get("/api/prices/export.csv")
def export_csv(region: Optional[str] = None, db: Session = Depends(get_db)):
    records = serialize_observations(db, region=region, limit=None)
    csv_text = export_observations_csv(records)
    return Response(
        content=csv_text,
        media_type="text/csv",
        headers={"Content-Disposition": "attachment; filename=pricewatch_report.csv"},
    )
