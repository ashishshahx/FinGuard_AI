"""Dataset management schemas."""

from __future__ import annotations

from typing import Any, Dict, List, Optional

from pydantic import BaseModel


class DatasetItem(BaseModel):
    name: str
    available: bool
    size_bytes: int
    size_mb: float


class DatasetListResponse(BaseModel):
    datasets: List[DatasetItem]


class ColumnSchemaItem(BaseModel):
    column: str
    dtype: str
    missing_values: int
    unique_values: int


class MissingColumnItem(BaseModel):
    column: str
    missing_values: int
    missing_percentage: float


class NumericSummaryItem(BaseModel):
    column: str
    count: float
    mean: Optional[float] = None
    std: Optional[float] = None
    min: Optional[float] = None
    p25: Optional[float] = None
    p50: Optional[float] = None
    p75: Optional[float] = None
    max: Optional[float] = None


class DatasetValidationResult(BaseModel):
    required_columns: List[str]
    missing_required_columns: List[str]
    has_required_columns: bool
    gat_required_features: List[str]
    missing_gat_features: List[str]
    has_gat_features: bool
    warnings: List[str]


class FraudDistributionSummary(BaseModel):
    available: bool
    fraud_count: Optional[int] = None
    non_fraud_count: Optional[int] = None
    fraud_percentage: Optional[float] = None
    non_fraud_percentage: Optional[float] = None


class DatasetUploadResponse(BaseModel):
    file_name: str
    file_size_mb: float
    rows: int
    columns: int
    missing_values: int
    duplicate_rows: int
    preview: List[Dict[str, Any]]
    schema_info: List[ColumnSchemaItem]
    validation: DatasetValidationResult
    fraud_distribution: FraudDistributionSummary
    missing_analysis_top30: List[MissingColumnItem]
    numeric_columns_count: int
    categorical_columns_count: int
    numeric_summary: List[NumericSummaryItem]
    saved: bool
    saved_as: Optional[str] = None
    backup_path: Optional[str] = None
