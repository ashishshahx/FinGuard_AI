"""EDA analytics router."""

from __future__ import annotations

from fastapi import APIRouter, Query

from backend.core.config import DEFAULT_DATASET, DEFAULT_EDA_ROWS, MAX_EDA_ROWS
from backend.schemas.eda import (
    EDACorrelationResponse,
    EDADistributionsResponse,
    EDAFeatureResponse,
    EDASummaryResponse,
)
from backend.services.eda_service import (
    get_eda_correlation,
    get_eda_distributions,
    get_eda_feature,
    get_eda_summary,
)

router = APIRouter(prefix="/api/eda", tags=["EDA"])


@router.get("/summary", response_model=EDASummaryResponse)
def eda_summary(
    dataset: str = Query(DEFAULT_DATASET),
    sample_rows: int = Query(DEFAULT_EDA_ROWS, ge=100, le=MAX_EDA_ROWS),
    preview_rows: int = Query(10, ge=5, le=50),
) -> dict:
    return get_eda_summary(
        dataset=dataset,
        sample_rows=sample_rows,
        preview_rows=preview_rows,
    )


@router.get("/distributions", response_model=EDADistributionsResponse)
def eda_distributions(
    dataset: str = Query(DEFAULT_DATASET),
    sample_rows: int = Query(DEFAULT_EDA_ROWS, ge=100, le=MAX_EDA_ROWS),
) -> dict:
    return get_eda_distributions(dataset=dataset, sample_rows=sample_rows)


@router.get("/correlation", response_model=EDACorrelationResponse)
def eda_correlation(
    dataset: str = Query(DEFAULT_DATASET),
    sample_rows: int = Query(DEFAULT_EDA_ROWS, ge=100, le=MAX_EDA_ROWS),
    max_columns: int = Query(50, ge=2, le=50),
) -> dict:
    return get_eda_correlation(
        dataset=dataset,
        sample_rows=sample_rows,
        max_columns=max_columns,
    )


@router.get("/feature", response_model=EDAFeatureResponse)
def eda_feature(
    column: str = Query(...),
    dataset: str = Query(DEFAULT_DATASET),
    sample_rows: int = Query(DEFAULT_EDA_ROWS, ge=100, le=MAX_EDA_ROWS),
    bins: int = Query(50, ge=5, le=100),
) -> dict:
    return get_eda_feature(
        dataset=dataset,
        column=column,
        sample_rows=sample_rows,
        bins=bins,
    )
