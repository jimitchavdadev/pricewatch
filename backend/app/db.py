import logging
import os
from datetime import datetime, timezone

from sqlalchemy import (
    Boolean,
    Column,
    DateTime,
    Float,
    ForeignKey,
    Index,
    Integer,
    String,
    create_engine,
    text,
)
from sqlalchemy.orm import declarative_base, relationship, sessionmaker

logger = logging.getLogger("pricewatch.db")


def _get_database_url() -> str:
    url = os.getenv("DATABASE_URL")
    if url:
        return url
    if os.getenv("PRICEWATCH_ENV", "development").lower() == "production":
        raise RuntimeError("DATABASE_URL environment variable is required in production.")
    return "postgresql+psycopg://pricewatch:pricewatch_dev_password@127.0.0.1:15607/pricewatch"


DATABASE_URL = _get_database_url()
engine = create_engine(DATABASE_URL, pool_pre_ping=True)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()


class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    username = Column(String(64), unique=True, nullable=False, index=True)
    password_hash = Column(String(256), nullable=False)
    role = Column(String(20), nullable=False, default="OPERATOR")
    is_active = Column(Boolean, nullable=False, default=True)
    created_at = Column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        nullable=False,
    )


class Commodity(Base):
    __tablename__ = "commodities"

    id = Column(Integer, primary_key=True, index=True)
    canonical_name = Column(String(120), unique=True, nullable=False, index=True)
    category = Column(String(80), nullable=False)
    standard_unit = Column(String(32), nullable=False, default="kg")
    observations = relationship("PriceObservation", back_populates="commodity")


class PriceSource(Base):
    __tablename__ = "price_sources"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(120), unique=True, nullable=False)
    source_type = Column(String(40), nullable=False)
    confidence_score = Column(Float, nullable=False, default=0.85)
    observations = relationship("PriceObservation", back_populates="source")


class PriceObservation(Base):
    __tablename__ = "price_observations"
    __table_args__ = (
        Index("ix_obs_commodity_observed", "commodity_id", "observed_at"),
        Index("ix_obs_region_observed", "region", "observed_at"),
    )

    id = Column(Integer, primary_key=True, autoincrement=True)
    observed_at = Column(
        DateTime(timezone=True),
        primary_key=True,
        default=lambda: datetime.now(timezone.utc),
        nullable=False,
        index=True,
    )
    commodity_id = Column(Integer, ForeignKey("commodities.id"), nullable=False, index=True)
    source_id = Column(Integer, ForeignKey("price_sources.id"), nullable=False, index=True)
    region = Column(String(80), nullable=False, index=True)
    raw_product_name = Column(String(160), nullable=False)
    raw_unit = Column(String(32), nullable=False, default="kg")
    normalized_price = Column(Float, nullable=False)
    currency = Column(String(8), nullable=False, default="USD")
    is_outlier = Column(Boolean, nullable=False, default=False)
    outlier_score = Column(Float, nullable=False, default=0.0)

    commodity = relationship("Commodity", back_populates="observations")
    source = relationship("PriceSource", back_populates="observations")


def init_db() -> None:
    Base.metadata.create_all(bind=engine)
    with engine.begin() as conn:
        try:
            conn.execute(text("CREATE EXTENSION IF NOT EXISTS timescaledb CASCADE;"))
            conn.execute(
                text(
                    "SELECT create_hypertable('price_observations', 'observed_at', "
                    "if_not_exists => TRUE, migrate_data => TRUE);"
                )
            )
        except Exception as exc:
            logger.warning("TimescaleDB hypertable initialization skipped: %s", exc)


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
