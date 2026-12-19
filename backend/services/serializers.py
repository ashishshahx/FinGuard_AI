"""Shared helpers for converting Pandas/NumPy values into JSON-safe Python primitives."""

from __future__ import annotations

import math
from typing import Any, Dict, List

import numpy as np
import pandas as pd


def to_python_scalar(value: Any) -> Any:
    """Convert NumPy/Pandas scalars and NaN/Inf values into JSON-safe Python types."""
    if value is None:
        return None
    if isinstance(value, (np.bool_, bool)):
        return bool(value)
    if isinstance(value, (np.integer,)):
        return int(value)
    if isinstance(value, (np.floating, float)):
        fval = float(value)
        if math.isnan(fval) or math.isinf(fval):
            return None
        return fval
    if pd.isna(value):
        return None
    if isinstance(value, np.ndarray):
        return [to_python_scalar(v) for v in value.tolist()]
    return value


def canonical_node_id(value: Any) -> str:
    """Convert TransactionID / NetworkX node keys into a consistent string ID without trailing '.0'."""
    scalar = to_python_scalar(value)
    if isinstance(scalar, float) and scalar.is_integer():
        return str(int(scalar))
    return str(scalar)


def dataframe_to_records(df: pd.DataFrame) -> List[Dict[str, Any]]:
    """Convert a DataFrame to a list of JSON-safe dicts."""
    if df.empty:
        return []
    clean = df.replace([np.inf, -np.inf], np.nan)
    records = clean.to_dict(orient="records")
    return [
        {str(k): to_python_scalar(v) for k, v in row.items()}
        for row in records
    ]


def compute_histogram(series: pd.Series, bins: int = 50) -> List[Dict[str, Any]]:
    """Compute fixed-bin histogram buckets for numeric series."""
    clean = pd.to_numeric(series, errors="coerce").replace([np.inf, -np.inf], np.nan).dropna()
    if clean.empty:
        return []
    counts, edges = np.histogram(clean.to_numpy(dtype=float), bins=bins)
    buckets: List[Dict[str, Any]] = []
    for i, count in enumerate(counts):
        start = float(edges[i])
        end = float(edges[i + 1])
        buckets.append(
            {
                "bin_start": start,
                "bin_end": end,
                "label": f"{start:.2f}–{end:.2f}",
                "count": int(count),
            }
        )
    return buckets
