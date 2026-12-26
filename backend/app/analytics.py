import io
import math
import re
from typing import Any

import numpy as np
import pandas as pd
import plotly.graph_objects as go
from sklearn.ensemble import IsolationForest

# Ordered from most specific phrases/tokens to general tokens
CANONICAL_RULES: list[tuple[tuple[str, ...], tuple[str, str, str]]] = [
    (("rice", "flour"), ("Wheat Flour", "Grains", "kg")),
    (("basmati",), ("Basmati & Long-Grain Rice", "Grains", "kg")),
    (("rice",), ("Basmati & Long-Grain Rice", "Grains", "kg")),
    (("wheat",), ("Wheat Flour", "Grains", "kg")),
    (("flour",), ("Wheat Flour", "Grains", "kg")),
    (("sunflower",), ("Cooking Oil", "Oils & Fats", "L")),
    (("oil",), ("Cooking Oil", "Oils & Fats", "L")),
    (("milk",), ("Fresh Whole Milk", "Dairy", "L")),
    (("sugar",), ("Refined Cane Sugar", "Pantry", "kg")),
]

UNIT_MULTIPLIERS = {
    "kg": 1.0,
    "g": 0.001,
    "500g": 0.5,
    "2kg": 2.0,
    "5kg": 5.0,
    "l": 1.0,
    "liter": 1.0,
    "ml": 0.001,
    "500ml": 0.5,
}
LIQUID_UNITS = {"l", "liter", "ml", "500ml"}
FORMULA_PREFIXES = ("=", "+", "-", "@", "\t", "\r")


def _neutralize_csv_cell(value: Any) -> Any:
    """Prevent CSV spreadsheet formula injection on string cells."""
    if not isinstance(value, str):
        return value
    stripped = value.lstrip(" ")
    if value.startswith(FORMULA_PREFIXES) or stripped.startswith(FORMULA_PREFIXES):
        return f"'{value}"
    return value


def normalize_product_and_price(raw_name: str, raw_price: float, raw_unit: str) -> dict[str, Any]:
    if not math.isfinite(raw_price) or raw_price <= 0:
        raise ValueError("raw_price must be a finite positive number")

    unit_key = raw_unit.strip().lower().replace(" ", "")
    if unit_key not in UNIT_MULTIPLIERS:
        raise ValueError(f"Unsupported raw_unit '{raw_unit}'. Allowed: {', '.join(sorted(UNIT_MULTIPLIERS))}")

    tokens = set(re.findall(r"[a-z0-9]+", raw_name.lower()))
    canonical_name = raw_name.strip().title()
    category = "Essentials"
    standard_unit = "L" if unit_key in LIQUID_UNITS else "kg"

    for required_tokens, (canon, cat, std_unit) in CANONICAL_RULES:
        if all(tok in tokens for tok in required_tokens):
            canonical_name = canon
            category = cat
            standard_unit = std_unit
            break

    multiplier = UNIT_MULTIPLIERS[unit_key]
    normalized_price = round(float(raw_price) / multiplier, 2)

    return {
        "canonical_name": canonical_name,
        "category": category,
        "standard_unit": standard_unit,
        "normalized_price": normalized_price,
    }


def compute_source_confidence(source_type: str, outlier_ratio: float) -> float:
    base_weights = {
        "government": 0.96,
        "wholesale": 0.91,
        "retail": 0.84,
        "crowd": 0.74,
    }
    base = base_weights.get(source_type.lower(), 0.80)
    adjusted = max(0.35, min(0.99, base - outlier_ratio * 0.35))
    return round(adjusted, 2)


def detect_price_outliers(records: list[dict[str, Any]]) -> list[dict[str, Any]]:
    if not records:
        return []

    df = pd.DataFrame(records)
    df["is_outlier"] = False
    df["outlier_score"] = 0.0

    for _, grp in df.groupby("commodity_id"):
        if len(grp) < 4:
            continue
        prices = grp["normalized_price"].values.reshape(-1, 1)
        if not np.all(np.isfinite(prices)):
            continue
        median = float(np.median(prices))
        mad = float(np.median(np.abs(prices - median))) or max(median * 0.1, 0.05)

        model = IsolationForest(contamination=0.12, random_state=42)
        preds = model.fit_predict(prices)
        raw_scores = -model.score_samples(prices)

        for idx, pred, rscore in zip(grp.index, preds, raw_scores):
            price_val = float(df.loc[idx, "normalized_price"])
            robust_z = abs(price_val - median) / (1.4826 * mad)
            df.loc[idx, "is_outlier"] = bool(pred == -1 and robust_z > 2.2)
            df.loc[idx, "outlier_score"] = round(float(rscore), 3)

    return df.to_dict(orient="records")


def build_regional_summary_and_plotly(records: list[dict[str, Any]]) -> dict[str, Any]:
    if not records:
        return {
            "regional_comparison": [],
            "plotly_chart": {"data": [], "layout": {"title": "No observations"}},
        }

    df = pd.DataFrame(records)
    clean_df = df[~df["is_outlier"]] if (~df["is_outlier"]).any() else df

    grouped = (
        clean_df.groupby(["commodity_name", "region"], as_index=False)["normalized_price"]
        .agg(["mean", "min", "max", "count"])
        .reset_index()
    )
    regional_rows = [
        {
            "commodity": row["commodity_name"],
            "region": row["region"],
            "avg_price": round(float(row["mean"]), 2),
            "min_price": round(float(row["min"]), 2),
            "max_price": round(float(row["max"]), 2),
            "samples": int(row["count"]),
        }
        for _, row in grouped.iterrows()
    ]

    fig = go.Figure()
    for commodity_name, grp in grouped.groupby("commodity_name"):
        fig.add_trace(
            go.Bar(
                name=str(commodity_name),
                x=grp["region"].tolist(),
                y=[round(float(v), 2) for v in grp["mean"].tolist()],
            )
        )
    fig.update_layout(
        title="Regional Essential Commodity Price Comparison",
        barmode="group",
        xaxis_title="Region",
        yaxis_title="Normalized Price (USD / Standard Unit)",
        template="plotly_dark",
        paper_bgcolor="#0f172a",
        plot_bgcolor="#1e293b",
    )

    return {
        "regional_comparison": regional_rows,
        "plotly_chart": fig.to_plotly_json(),
    }


def export_observations_csv(records: list[dict[str, Any]]) -> str:
    if not records:
        return "observed_at,commodity_name,region,source_name,normalized_price,is_outlier,outlier_score\n"
    df = pd.DataFrame(records)[
        [
            "observed_at",
            "commodity_name",
            "region",
            "source_name",
            "normalized_price",
            "is_outlier",
            "outlier_score",
        ]
    ].copy()
    for col in ("observed_at", "commodity_name", "region", "source_name"):
        df[col] = df[col].map(_neutralize_csv_cell)
    buf = io.StringIO()
    df.to_csv(buf, index=False)
    return buf.getvalue()
