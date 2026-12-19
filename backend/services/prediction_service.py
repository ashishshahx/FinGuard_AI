"""Fraud prediction services reusing utils/gnn_pipeline.py and cached GAT model."""

from __future__ import annotations

import io
import math
from typing import Dict, Optional, Tuple, Union

import pandas as pd
from fastapi import UploadFile

from backend.core.config import (
    DEFAULT_PREDICT_ROWS,
    MAX_BATCH_PREDICT_ROWS,
    MAX_UPLOAD_BYTES,
    MODEL_PATH,
)
from backend.core.exceptions import AppError
from backend.core.logging import logger
from backend.core.state import app_state
from backend.services.serializers import to_python_scalar
from backend.services.transaction_service import resolve_transaction_row
from backend.services.upload_utils import read_upload_bytes_limited
from utils.config import FRAUD_THRESHOLD
from utils.gnn_pipeline import (
    sample_from_dataframe,
    score_dataframe,
    score_single_transaction,
)


def predict_single(
    dataset: str,
    transaction_id: Optional[Union[int, str]] = None,
    row_index: Optional[int] = None,
    sample_size: int = 1200,
) -> dict:
    bundle = app_state.require_model_bundle()
    df = app_state.get_dataset(dataset, nrows=DEFAULT_PREDICT_ROWS)

    if "TransactionID" not in df.columns:
        raise AppError(
            status_code=400,
            code="MISSING_TRANSACTION_ID",
            message="TransactionID column is required for GAT scoring.",
        )

    if transaction_id is not None:
        matched_id, selected_row = resolve_transaction_row(df, transaction_id)
    elif row_index is not None:
        if row_index < 0 or row_index >= len(df):
            raise AppError(
                status_code=404,
                code="ROW_INDEX_OUT_OF_RANGE",
                message=f"row_index {row_index} is outside loaded dataset (0..{len(df) - 1}).",
            )
        selected_row = df.iloc[[row_index]].copy()
        matched_id = to_python_scalar(selected_row["TransactionID"].iloc[0])
    else:
        raise AppError(
            status_code=400,
            code="MISSING_SELECTOR",
            message="Provide either 'transaction_id' or 'row_index'.",
        )

    raw_id = selected_row["TransactionID"].iloc[0]
    graph_sample = sample_from_dataframe(
        df,
        sample_size=sample_size,
        extra_ids=[raw_id],
    )

    try:
        result = score_single_transaction(
            graph_sample,
            raw_id,
            MODEL_PATH,
            preloaded=bundle,
        )
    except ValueError as exc:
        raise AppError(
            status_code=400,
            code="PREDICTION_INPUT_ERROR",
            message=str(exc),
        ) from exc

    actual_label = (
        int(selected_row["isFraud"].iloc[0])
        if "isFraud" in selected_row.columns and pd.notna(selected_row["isFraud"].iloc[0])
        else None
    )

    logger.info(
        "Single prediction | dataset=%s tx=%s label=%s p_fraud=%.4f",
        dataset,
        matched_id,
        result["prediction_label"],
        result["fraud_probability"],
    )

    return {
        "dataset": dataset,
        "transaction_id": matched_id,
        "predicted_class": int(result["predicted_class"]),
        "prediction_label": str(result["prediction_label"]),
        "fraud_probability": float(result["fraud_probability"]),
        "non_fraud_probability": float(result["non_fraud_probability"]),
        "actual_label": actual_label,
        "sample_graph_size": int(len(graph_sample)),
        "classification_threshold": float(FRAUD_THRESHOLD),
    }


def predict_custom_features(
    dataset: str,
    features: Dict[str, float],
    sample_size: int = 1200,
) -> dict:
    bundle = app_state.require_model_bundle()
    _, checkpoint, _ = bundle
    required_features = list(checkpoint.get("feature_columns", []))

    missing = [col for col in required_features if col not in features]
    if missing:
        raise AppError(
            status_code=400,
            code="MISSING_MODEL_FEATURES",
            message=f"Missing required GAT model features: {missing}",
            details={"missing_features": missing},
        )

    cleaned_row: Dict[str, object] = {}
    for col, raw_val in features.items():
        if not isinstance(raw_val, (int, float)) or not math.isfinite(float(raw_val)):
            raise AppError(
                status_code=400,
                code="INVALID_FEATURE_VALUE",
                message=f"Feature '{col}' must be a finite number.",
            )
        cleaned_row[col] = float(raw_val)

    df = app_state.get_dataset(dataset, nrows=DEFAULT_PREDICT_ROWS)
    synthetic_id = "CUSTOM-TX-INPUT"
    if "TransactionID" in df.columns and pd.api.types.is_numeric_dtype(df["TransactionID"]):
        synthetic_id_val: Union[int, str] = int(pd.to_numeric(df["TransactionID"], errors="coerce").max() or 9999999) + 1
    else:
        synthetic_id_val = synthetic_id

    cleaned_row["TransactionID"] = synthetic_id_val
    if "isFraud" not in cleaned_row:
        cleaned_row["isFraud"] = 0

    for col in df.columns:
        if col not in cleaned_row:
            cleaned_row[col] = 0.0

    background = sample_from_dataframe(df, sample_size=max(sample_size - 1, 9))
    custom_df = pd.DataFrame([cleaned_row])
    combined = pd.concat([background, custom_df], ignore_index=True)

    try:
        result = score_single_transaction(
            combined,
            synthetic_id_val,
            MODEL_PATH,
            preloaded=bundle,
        )
    except ValueError as exc:
        raise AppError(
            status_code=400,
            code="PREDICTION_INPUT_ERROR",
            message=str(exc),
        ) from exc

    logger.info(
        "Custom prediction | dataset=%s label=%s p_fraud=%.4f",
        dataset,
        result["prediction_label"],
        result["fraud_probability"],
    )

    return {
        "dataset": dataset,
        "transaction_id": "Custom Input",
        "predicted_class": int(result["predicted_class"]),
        "prediction_label": str(result["prediction_label"]),
        "fraud_probability": float(result["fraud_probability"]),
        "non_fraud_probability": float(result["non_fraud_probability"]),
        "actual_label": None,
        "sample_graph_size": int(len(combined)),
        "classification_threshold": float(FRAUD_THRESHOLD),
    }


def _run_batch_scoring(dataset: str, count: int) -> pd.DataFrame:
    bundle = app_state.require_model_bundle()
    df = app_state.get_dataset(dataset, nrows=DEFAULT_PREDICT_ROWS)
    capped_count = min(count, len(df), MAX_BATCH_PREDICT_ROWS)
    if capped_count < 1:
        raise AppError(
            status_code=400,
            code="EMPTY_BATCH",
            message="No transactions available for batch prediction.",
        )

    batch_df = df.head(capped_count).copy()
    try:
        scored = score_dataframe(batch_df, MODEL_PATH, preloaded=bundle)
    except ValueError as exc:
        raise AppError(
            status_code=400,
            code="PREDICTION_INPUT_ERROR",
            message=str(exc),
        ) from exc
    return scored


def _format_batch_response(
    dataset: str,
    scored: pd.DataFrame,
    total_rows_in_file: Optional[int] = None,
) -> dict:
    counts = scored["prediction_label"].value_counts().to_dict()
    summary = {
        "Fraud": int(counts.get("Fraud", 0)),
        "Non-Fraud": int(counts.get("Non-Fraud", 0)),
    }

    has_actual = "isFraud" in scored.columns
    has_tx_id = "TransactionID" in scored.columns
    items = []
    for idx, row in scored.iterrows():
        tx_id = to_python_scalar(row["TransactionID"]) if has_tx_id else int(idx)
        actual = (
            int(row["isFraud"])
            if has_actual and pd.notna(row["isFraud"])
            else None
        )
        items.append(
            {
                "transaction_id": tx_id,
                "predicted_class": int(row["predicted_class"]),
                "prediction_label": str(row["prediction_label"]),
                "fraud_probability": float(row["fraud_probability"]),
                "non_fraud_probability": float(row["non_fraud_probability"]),
                "actual_label": actual,
                "graph_node_index": int(row["graph_node_index"]),
            }
        )

    logger.info(
        "Batch prediction | dataset=%s scored=%d fraud=%d non_fraud=%d",
        dataset,
        len(items),
        summary["Fraud"],
        summary["Non-Fraud"],
    )

    return {
        "dataset": dataset,
        "scored_count": len(items),
        "total_rows_in_file": total_rows_in_file,
        "summary": summary,
        "predictions": items,
        "classification_threshold": float(FRAUD_THRESHOLD),
    }


def predict_batch(dataset: str, count: int = 100) -> dict:
    scored = _run_batch_scoring(dataset, count)
    return _format_batch_response(dataset=dataset, scored=scored)


def _score_uploaded_csv_df(
    file: UploadFile,
    count: int = 100,
) -> Tuple[pd.DataFrame, int, str]:
    file_name = file.filename or "batch.csv"
    if not file_name.lower().endswith(".csv"):
        raise AppError(
            status_code=400,
            code="INVALID_FILE_TYPE",
            message="Only CSV (.csv) files are supported for batch prediction.",
        )

    file_bytes = read_upload_bytes_limited(file, max_bytes=MAX_UPLOAD_BYTES)

    try:
        df = pd.read_csv(io.BytesIO(file_bytes))
    except Exception as exc:
        raise AppError(
            status_code=400,
            code="INVALID_CSV",
            message=f"Could not parse uploaded CSV file: {exc}",
        ) from exc

    if df.empty:
        raise AppError(
            status_code=400,
            code="EMPTY_DATASET",
            message="Uploaded CSV contains 0 rows.",
        )

    bundle = app_state.require_model_bundle()
    _, checkpoint, _ = bundle
    required_features = list(checkpoint.get("feature_columns", []))
    missing_features = [col for col in required_features if col not in df.columns]
    if missing_features:
        raise AppError(
            status_code=400,
            code="INCOMPATIBLE_GAT_SCHEMA",
            message=f"Uploaded CSV is missing {len(missing_features)} required GAT model features.",
            details={"missing_features": missing_features},
        )

    total_rows = int(len(df))
    capped_count = max(1, min(count, total_rows, MAX_BATCH_PREDICT_ROWS))
    batch_df = df.head(capped_count).copy()

    try:
        scored = score_dataframe(batch_df, MODEL_PATH, preloaded=bundle)
    except ValueError as exc:
        raise AppError(
            status_code=400,
            code="PREDICTION_INPUT_ERROR",
            message=str(exc),
        ) from exc

    return scored, total_rows, file_name


def predict_batch_uploaded_csv(
    file: UploadFile,
    count: int = 100,
) -> dict:
    scored, total_rows, file_name = _score_uploaded_csv_df(file=file, count=count)
    return _format_batch_response(
        dataset=file_name,
        scored=scored,
        total_rows_in_file=total_rows,
    )


def export_batch_uploaded_csv(
    file: UploadFile,
    count: int = 100,
) -> str:
    scored, _, _ = _score_uploaded_csv_df(file=file, count=count)
    return scored.to_csv(index=False)


def export_batch_csv(dataset: str, count: int = 100) -> str:
    scored = _run_batch_scoring(dataset, count)
    return scored.to_csv(index=False)
