"""EDA aggregation services preserving calculations from streamlit_pages/EDA.py."""

from __future__ import annotations

import numpy as np
import pandas as pd

from backend.core.exceptions import AppError
from backend.core.state import app_state
from backend.services.serializers import (
    compute_histogram,
    dataframe_to_records,
    to_python_scalar,
)


def get_eda_summary(dataset: str, sample_rows: int = 20000, preview_rows: int = 10) -> dict:
    df = app_state.get_dataset(dataset, nrows=sample_rows)
    rows, cols = int(df.shape[0]), int(df.shape[1])
    missing_values = int(df.isnull().sum().sum())
    duplicate_rows = int(df.duplicated().sum())

    if "isFraud" in df.columns and rows > 0:
        fraud_count = int((df["isFraud"] == 1).sum())
        non_fraud_count = int((df["isFraud"] == 0).sum())
        fraud_pct = fraud_count / rows * 100
        non_fraud_pct = non_fraud_count / rows * 100
        fraud_analysis = {
            "available": True,
            "fraud_count": fraud_count,
            "non_fraud_count": non_fraud_count,
            "fraud_percentage": round(fraud_pct, 4),
            "non_fraud_percentage": round(non_fraud_pct, 4),
            "is_highly_imbalanced": fraud_pct < 20.0,
        }
    else:
        fraud_analysis = {"available": False}

    missing_series = df.isnull().sum().sort_values(ascending=False).head(30)
    missing_top30 = [
        {
            "column": str(col),
            "missing_values": int(cnt),
            "missing_percentage": round((int(cnt) / rows * 100) if rows > 0 else 0.0, 4),
        }
        for col, cnt in missing_series.items()
    ]

    dtype_counts = df.dtypes.astype(str).value_counts()
    dtype_distribution = [
        {"dtype": str(dtype), "count": int(count)}
        for dtype, count in dtype_counts.items()
    ]

    numeric_columns = df.select_dtypes(include=np.number).columns.tolist()
    categorical_columns = df.select_dtypes(exclude=np.number).columns.tolist()

    cardinality = (
        pd.Series({col: df[col].nunique() for col in df.columns})
        .sort_values(ascending=False)
        .head(30)
    )
    high_cardinality_top30 = [
        {"column": str(col), "unique_values": int(val)}
        for col, val in cardinality.items()
    ]

    return {
        "dataset": dataset,
        "sample_rows": sample_rows,
        "total_rows": rows,
        "total_columns": cols,
        "missing_values": missing_values,
        "duplicate_rows": duplicate_rows,
        "preview": dataframe_to_records(df.head(preview_rows)),
        "fraud_analysis": fraud_analysis,
        "missing_top30": missing_top30,
        "dtype_distribution": dtype_distribution,
        "numeric_columns": [str(c) for c in numeric_columns],
        "categorical_columns": [str(c) for c in categorical_columns],
        "high_cardinality_top30": high_cardinality_top30,
        "has_transaction_amt": "TransactionAmt" in df.columns,
        "has_transaction_dt": "TransactionDT" in df.columns,
    }


def get_eda_distributions(dataset: str, sample_rows: int = 20000) -> dict:
    df = app_state.get_dataset(dataset, nrows=sample_rows)

    has_amt = "TransactionAmt" in df.columns
    amount_stats = None
    amount_histogram = []
    amount_boxplot = []

    if has_amt:
        amt_series = pd.to_numeric(df["TransactionAmt"], errors="coerce").dropna()
        if not amt_series.empty:
            amount_stats = {
                "mean": to_python_scalar(amt_series.mean()),
                "median": to_python_scalar(amt_series.median()),
                "min": to_python_scalar(amt_series.min()),
                "max": to_python_scalar(amt_series.max()),
            }
            amount_histogram = compute_histogram(amt_series, bins=50)

        if "isFraud" in df.columns:
            plot_df = df[["TransactionAmt", "isFraud"]].dropna()
            if len(plot_df) > 10000:
                plot_df = plot_df.sample(10000, random_state=42)
            for label_val, status_name in [(0, "Non-Fraud"), (1, "Fraud")]:
                subset = pd.to_numeric(
                    plot_df[plot_df["isFraud"] == label_val]["TransactionAmt"],
                    errors="coerce",
                ).dropna()
                if not subset.empty:
                    amount_boxplot.append(
                        {
                            "status": status_name,
                            "count": int(len(subset)),
                            "min": float(subset.min()),
                            "q1": float(subset.quantile(0.25)),
                            "median": float(subset.median()),
                            "q3": float(subset.quantile(0.75)),
                            "max": float(subset.max()),
                            "mean": float(subset.mean()),
                        }
                    )

    has_dt = "TransactionDT" in df.columns
    time_histogram = compute_histogram(df["TransactionDT"], bins=50) if has_dt else []

    return {
        "dataset": dataset,
        "sample_rows": sample_rows,
        "has_transaction_amt": has_amt,
        "amount_stats": amount_stats,
        "amount_histogram": amount_histogram,
        "amount_by_fraud_boxplot": amount_boxplot,
        "has_transaction_dt": has_dt,
        "time_histogram": time_histogram,
    }


def get_eda_correlation(dataset: str, sample_rows: int = 20000, max_columns: int = 50) -> dict:
    df = app_state.get_dataset(dataset, nrows=sample_rows)
    numeric_columns = df.select_dtypes(include=np.number).columns.tolist()[:max_columns]
    if len(numeric_columns) < 2:
        raise AppError(
            status_code=400,
            code="INSUFFICIENT_NUMERIC_COLUMNS",
            message="At least two numerical features are required for correlation analysis.",
        )

    corr_df = df[numeric_columns].corr()
    matrix = [
        [to_python_scalar(val) for val in row]
        for row in corr_df.to_numpy()
    ]
    return {
        "dataset": dataset,
        "sample_rows": sample_rows,
        "columns": [str(c) for c in numeric_columns],
        "matrix": matrix,
    }


def get_eda_feature(
    dataset: str,
    column: str,
    sample_rows: int = 20000,
    bins: int = 50,
) -> dict:
    df = app_state.get_dataset(dataset, nrows=sample_rows)
    if column not in df.columns:
        raise AppError(
            status_code=404,
            code="COLUMN_NOT_FOUND",
            message=f"Column '{column}' does not exist in '{dataset}'.",
        )

    if pd.api.types.is_numeric_dtype(df[column]):
        series = pd.to_numeric(df[column], errors="coerce").dropna()
        stats = (
            {
                "mean": to_python_scalar(series.mean()),
                "median": to_python_scalar(series.median()),
                "min": to_python_scalar(series.min()),
                "max": to_python_scalar(series.max()),
            }
            if not series.empty
            else {"mean": None, "median": None, "min": None, "max": None}
        )
        return {
            "dataset": dataset,
            "sample_rows": sample_rows,
            "column": column,
            "feature_type": "numeric",
            "stats": stats,
            "histogram": compute_histogram(series, bins=bins),
            "top_categories": [],
        }

    counts = df[column].astype(str).value_counts().head(20)
    return {
        "dataset": dataset,
        "sample_rows": sample_rows,
        "column": column,
        "feature_type": "categorical",
        "stats": None,
        "histogram": [],
        "top_categories": [
            {"category": str(cat), "count": int(cnt)}
            for cat, cnt in counts.items()
        ],
    }
