"""EDA endpoint response schemas."""

from __future__ import annotations

from typing import Any, Dict, List, Optional

from pydantic import BaseModel

from backend.schemas.datasets import MissingColumnItem


class DtypeCountItem(BaseModel):
    dtype: str
    count: int


class CardinalityItem(BaseModel):
    column: str
    unique_values: int


class FraudAnalysisSummary(BaseModel):
    available: bool
    fraud_count: Optional[int] = None
    non_fraud_count: Optional[int] = None
    fraud_percentage: Optional[float] = None
    non_fraud_percentage: Optional[float] = None
    is_highly_imbalanced: Optional[bool] = None


class EDASummaryResponse(BaseModel):
    dataset: str
    sample_rows: int
    total_rows: int
    total_columns: int
    missing_values: int
    duplicate_rows: int
    preview: List[Dict[str, Any]]
    fraud_analysis: FraudAnalysisSummary
    missing_top30: List[MissingColumnItem]
    dtype_distribution: List[DtypeCountItem]
    numeric_columns: List[str]
    categorical_columns: List[str]
    high_cardinality_top30: List[CardinalityItem]
    has_transaction_amt: bool
    has_transaction_dt: bool


class HistogramBin(BaseModel):
    bin_start: float
    bin_end: float
    label: str
    count: int


class NumericStats(BaseModel):
    mean: Optional[float] = None
    median: Optional[float] = None
    min: Optional[float] = None
    max: Optional[float] = None


class FraudAmountBoxStats(BaseModel):
    status: str
    count: int
    min: float
    q1: float
    median: float
    q3: float
    max: float
    mean: float


class EDADistributionsResponse(BaseModel):
    dataset: str
    sample_rows: int
    has_transaction_amt: bool
    amount_stats: Optional[NumericStats] = None
    amount_histogram: List[HistogramBin]
    amount_by_fraud_boxplot: List[FraudAmountBoxStats]
    has_transaction_dt: bool
    time_histogram: List[HistogramBin]


class EDACorrelationResponse(BaseModel):
    dataset: str
    sample_rows: int
    columns: List[str]
    matrix: List[List[Optional[float]]]


class CategoryCountItem(BaseModel):
    category: str
    count: int


class EDAFeatureResponse(BaseModel):
    dataset: str
    sample_rows: int
    column: str
    feature_type: str  # "numeric" | "categorical"
    stats: Optional[NumericStats] = None
    histogram: List[HistogramBin] = []
    top_categories: List[CategoryCountItem] = []
