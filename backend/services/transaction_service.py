"""Transaction listing, search, and detail lookup services."""

from __future__ import annotations

import math
from typing import Optional, Tuple, Union

import pandas as pd

from backend.core.config import DEFAULT_PREDICT_ROWS
from backend.core.exceptions import AppError
from backend.core.state import app_state
from backend.services.serializers import dataframe_to_records, to_python_scalar


def resolve_transaction_row(
    df: pd.DataFrame,
    transaction_id: Union[int, str],
) -> Tuple[Union[int, str], pd.DataFrame]:
    """Find matching TransactionID row handling int/str query param conversions."""
    if "TransactionID" not in df.columns:
        raise AppError(
            status_code=400,
            code="MISSING_TRANSACTION_ID",
            message="Dataset does not contain a 'TransactionID' column.",
        )

    series = df["TransactionID"]
    match = df[series == transaction_id]
    if match.empty:
        # Try casting query parameter to column dtype (e.g., str -> int)
        try:
            sample_val = series.dropna().iloc[0]
            cast_id = type(sample_val)(transaction_id)
            match = df[series == cast_id]
            if not match.empty:
                return to_python_scalar(cast_id), match.iloc[[0]].copy()
        except Exception:
            pass

        # Fallback string comparison
        match = df[series.astype(str) == str(transaction_id)]

    if match.empty:
        raise AppError(
            status_code=404,
            code="TRANSACTION_NOT_FOUND",
            message=f"TransactionID '{transaction_id}' was not found in the loaded dataset slice.",
        )

    matched_val = to_python_scalar(match["TransactionID"].iloc[0])
    return matched_val, match.iloc[[0]].copy()


def list_transactions(
    dataset: str,
    page: int = 1,
    page_size: int = 50,
    search: Optional[str] = None,
    fraud_only: Optional[bool] = None,
) -> dict:
    df = app_state.get_dataset(dataset, nrows=DEFAULT_PREDICT_ROWS)
    total_rows = int(len(df))
    has_tx_id = "TransactionID" in df.columns
    known_fraud = int((df["isFraud"] == 1).sum()) if "isFraud" in df.columns else None

    filtered = df
    if search is not None and search.strip():
        needle = search.strip()
        if has_tx_id:
            filtered = filtered[
                filtered["TransactionID"].astype(str).str.contains(needle, regex=False)
            ]
        else:
            filtered = filtered[
                filtered.index.astype(str).str.contains(needle, regex=False)
            ]

    if fraud_only is True and "isFraud" in filtered.columns:
        filtered = filtered[filtered["isFraud"] == 1]
    elif fraud_only is False and "isFraud" in filtered.columns:
        filtered = filtered[filtered["isFraud"] == 0]

    total = int(len(filtered))
    total_pages = max(1, math.ceil(total / page_size)) if total > 0 else 1
    offset = (page - 1) * page_size
    page_df = filtered.iloc[offset : offset + page_size]

    return {
        "dataset": dataset,
        "dataset_info": {
            "total_transactions": total_rows,
            "total_features": int(df.shape[1]),
            "known_fraud_records": known_fraud,
            "has_transaction_id": has_tx_id,
        },
        "page": page,
        "page_size": page_size,
        "total": total,
        "total_pages": total_pages,
        "items": dataframe_to_records(page_df),
    }


def get_transaction_detail(dataset: str, transaction_id: Union[int, str]) -> dict:
    df = app_state.get_dataset(dataset, nrows=DEFAULT_PREDICT_ROWS)
    matched_id, row_df = resolve_transaction_row(df, transaction_id)
    actual_label = (
        int(row_df["isFraud"].iloc[0])
        if "isFraud" in row_df.columns and pd.notna(row_df["isFraud"].iloc[0])
        else None
    )
    record = dataframe_to_records(row_df)[0]
    return {
        "dataset": dataset,
        "transaction_id": matched_id,
        "actual_label": actual_label,
        "record": record,
    }
