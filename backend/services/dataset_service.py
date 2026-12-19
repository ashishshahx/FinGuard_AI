"""Dataset listing, CSV upload inspection, validation, and safe persistence."""

from __future__ import annotations

import io
import shutil
from typing import Literal, Optional

import numpy as np
import pandas as pd
from fastapi import UploadFile

from backend.core.config import ALLOWED_DATASETS, DATASET_DIR, MAX_UPLOAD_BYTES
from backend.core.exceptions import AppError
from backend.core.logging import logger
from backend.core.state import app_state
from backend.services.serializers import dataframe_to_records, to_python_scalar
from backend.services.upload_utils import read_upload_bytes_limited


def list_datasets() -> dict:
    items = []
    for name in ALLOWED_DATASETS:
        path = DATASET_DIR / name
        available = path.exists() and path.stat().st_size > 0
        size_bytes = path.stat().st_size if available else 0
        items.append(
            {
                "name": name,
                "available": available,
                "size_bytes": int(size_bytes),
                "size_mb": round(size_bytes / (1024 * 1024), 2),
            }
        )
    return {"datasets": items}


def _build_numeric_summary(df: pd.DataFrame) -> list:
    numeric_cols = df.select_dtypes(include="number").columns
    if len(numeric_cols) == 0:
        return []
    desc = df[numeric_cols].describe().T
    summary = []
    for col, row in desc.iterrows():
        summary.append(
            {
                "column": str(col),
                "count": float(to_python_scalar(row.get("count", 0)) or 0.0),
                "mean": to_python_scalar(row.get("mean")),
                "std": to_python_scalar(row.get("std")),
                "min": to_python_scalar(row.get("min")),
                "p25": to_python_scalar(row.get("25%")),
                "p50": to_python_scalar(row.get("50%")),
                "p75": to_python_scalar(row.get("75%")),
                "max": to_python_scalar(row.get("max")),
            }
        )
    return summary


def inspect_and_maybe_save_upload(
    file: UploadFile,
    save_as: Literal["none", "uploaded_data.csv", "processed.csv"] = "none",
    confirm_overwrite: bool = False,
    preview_rows: int = 10,
) -> dict:
    filename = file.filename or ""
    if not filename.lower().endswith(".csv"):
        raise AppError(
            status_code=400,
            code="INVALID_FILE_TYPE",
            message="Only .csv files are supported.",
        )

    raw_bytes = read_upload_bytes_limited(file, max_bytes=MAX_UPLOAD_BYTES)

    try:
        df = pd.read_csv(io.BytesIO(raw_bytes))
    except Exception as exc:
        raise AppError(
            status_code=400,
            code="INVALID_CSV",
            message=f"Unable to parse CSV file: {exc}",
        ) from exc

    if df.empty or df.shape[1] == 0:
        raise AppError(
            status_code=400,
            code="EMPTY_DATASET",
            message="Uploaded CSV contains no rows or columns.",
        )

    rows, cols = int(df.shape[0]), int(df.shape[1])
    missing_values = int(df.isnull().sum().sum())
    duplicate_rows = int(df.duplicated().sum())

    schema_info = [
        {
            "column": str(col),
            "dtype": str(df[col].dtype),
            "missing_values": int(df[col].isnull().sum()),
            "unique_values": int(df[col].nunique()),
        }
        for col in df.columns
    ]

    required_columns = ["TransactionID", "isFraud"]
    missing_required = [c for c in required_columns if c not in df.columns]

    gat_required_features: list = []
    missing_gat_features: list = []
    warnings: list = []

    bundle = app_state.load_model()
    if bundle is not None:
        _, checkpoint, _ = bundle
        gat_required_features = list(checkpoint.get("feature_columns", []))
        missing_gat_features = [c for c in gat_required_features if c not in df.columns]

    if missing_required:
        warnings.append(f"Missing required columns: {', '.join(missing_required)}")
    if missing_gat_features:
        warnings.append(
            f"Missing {len(missing_gat_features)} GAT model feature column(s): "
            f"{', '.join(missing_gat_features[:8])}"
            + ("..." if len(missing_gat_features) > 8 else "")
        )

    validation = {
        "required_columns": required_columns,
        "missing_required_columns": missing_required,
        "has_required_columns": len(missing_required) == 0,
        "gat_required_features": gat_required_features,
        "missing_gat_features": missing_gat_features,
        "has_gat_features": len(missing_gat_features) == 0,
        "warnings": warnings,
    }

    if "isFraud" in df.columns and rows > 0:
        fraud_count = int((df["isFraud"] == 1).sum())
        non_fraud_count = int((df["isFraud"] == 0).sum())
        fraud_distribution = {
            "available": True,
            "fraud_count": fraud_count,
            "non_fraud_count": non_fraud_count,
            "fraud_percentage": round(fraud_count / rows * 100, 4),
            "non_fraud_percentage": round(non_fraud_count / rows * 100, 4),
        }
    else:
        fraud_distribution = {"available": False}

    missing_series = df.isnull().sum().sort_values(ascending=False).head(30)
    missing_top30 = [
        {
            "column": str(col),
            "missing_values": int(cnt),
            "missing_percentage": round((int(cnt) / rows * 100) if rows > 0 else 0.0, 4),
        }
        for col, cnt in missing_series.items()
    ]

    numeric_columns = df.select_dtypes(include="number").columns
    categorical_columns = df.select_dtypes(exclude="number").columns

    saved = False
    saved_as: Optional[str] = None
    backup_path_str: Optional[str] = None

    if save_as != "none":
        target_path = DATASET_DIR / save_as
        DATASET_DIR.mkdir(parents=True, exist_ok=True)

        if save_as == "processed.csv":
            if not confirm_overwrite:
                raise AppError(
                    status_code=409,
                    code="OVERWRITE_CONFIRMATION_REQUIRED",
                    message=(
                        "Overwriting processed.csv requires explicit confirm_overwrite=true "
                        "to prevent accidental loss of the primary dataset."
                    ),
                )
            if missing_required:
                raise AppError(
                    status_code=400,
                    code="INVALID_PROCESSED_SCHEMA",
                    message=f"Cannot save as processed.csv; missing required columns: {missing_required}",
                )
            if missing_gat_features:
                raise AppError(
                    status_code=400,
                    code="INCOMPATIBLE_GAT_SCHEMA",
                    message=(
                        "Cannot overwrite processed.csv because the uploaded CSV is missing "
                        f"trained GAT feature columns: {missing_gat_features}"
                    ),
                )
        elif target_path.exists() and not confirm_overwrite:
            raise AppError(
                status_code=409,
                code="OVERWRITE_CONFIRMATION_REQUIRED",
                message=(
                    f"Dataset '{save_as}' already exists. Pass confirm_overwrite=true to replace it."
                ),
            )

        if target_path.exists():
            backup_path = DATASET_DIR / f"{save_as}.bak"
            shutil.copy2(target_path, backup_path)
            backup_path_str = str(backup_path.name)
            logger.info("Created backup '%s' before overwriting '%s'.", backup_path.name, save_as)

        target_path.write_bytes(raw_bytes)
        app_state.invalidate_dataset_cache(save_as)
        saved = True
        saved_as = save_as
        logger.info("Saved uploaded CSV as '%s' (%d rows, %d cols).", save_as, rows, cols)

    preview_limit = max(5, min(preview_rows, 50))
    return {
        "file_name": filename,
        "file_size_mb": round(len(raw_bytes) / (1024 * 1024), 4),
        "rows": rows,
        "columns": cols,
        "missing_values": missing_values,
        "duplicate_rows": duplicate_rows,
        "preview": dataframe_to_records(df.head(preview_limit)),
        "schema_info": schema_info,
        "validation": validation,
        "fraud_distribution": fraud_distribution,
        "missing_analysis_top30": missing_top30,
        "numeric_columns_count": int(len(numeric_columns)),
        "categorical_columns_count": int(len(categorical_columns)),
        "numeric_summary": _build_numeric_summary(df),
        "saved": saved,
        "saved_as": saved_as,
        "backup_path": backup_path_str,
    }
