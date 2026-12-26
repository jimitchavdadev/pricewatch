import math
from typing import List, Literal

from pydantic import BaseModel, Field, field_validator

from .analytics import UNIT_MULTIPLIERS

SourceType = Literal["government", "wholesale", "retail", "crowd"]
UserRole = Literal["OPERATOR", "ADMIN"]


class LoginRequest(BaseModel):
    username: str = Field(..., min_length=2, max_length=64)
    password: str = Field(..., min_length=4, max_length=128)


class UserOut(BaseModel):
    username: str
    role: UserRole


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user: UserOut


class IngestItem(BaseModel):
    raw_product_name: str = Field(..., min_length=2, max_length=160)
    raw_price: float = Field(..., gt=0, le=1_000_000)
    raw_unit: str = Field(default="kg", min_length=1, max_length=32)
    region: str = Field(default="North", min_length=2, max_length=80)
    source_name: str = Field(default="Regional Wholesale Hub", min_length=2, max_length=120)
    source_type: SourceType = Field(default="wholesale")

    @field_validator("raw_price")
    @classmethod
    def validate_finite_price(cls, value: float) -> float:
        if not math.isfinite(value):
            raise ValueError("raw_price must be finite")
        return value

    @field_validator("raw_unit")
    @classmethod
    def validate_raw_unit(cls, value: str) -> str:
        normalized = value.strip().lower().replace(" ", "")
        if normalized not in UNIT_MULTIPLIERS:
            allowed = ", ".join(sorted(UNIT_MULTIPLIERS))
            raise ValueError(f"Unsupported unit '{value}'. Allowed units: {allowed}")
        return value.strip()

    @field_validator("raw_product_name", "region", "source_name")
    @classmethod
    def validate_non_blank(cls, value: str) -> str:
        stripped = value.strip()
        if len(stripped) < 2:
            raise ValueError("Field must contain at least 2 non-whitespace characters")
        return stripped


class IngestPayload(BaseModel):
    items: List[IngestItem] = Field(..., min_length=1, max_length=100)
