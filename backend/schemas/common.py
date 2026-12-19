"""Health and shared error schemas."""

from __future__ import annotations

from typing import Any, List, Optional

from pydantic import BaseModel


class ErrorDetail(BaseModel):
    code: str
    message: str
    details: Optional[Any] = None


class ErrorResponse(BaseModel):
    error: ErrorDetail


class ModelMetadata(BaseModel):
    model_name: str
    input_dim: int
    hidden_dim: int
    output_dim: int
    heads: int
    dropout: float
    feature_columns: List[str]
    relationship_columns: List[str]


class DatasetAvailability(BaseModel):
    name: str
    available: bool
    size_bytes: int = 0
    size_mb: float = 0.0


class HealthResponse(BaseModel):
    status: str
    datasets_available: List[str]
    datasets: List[DatasetAvailability]
    model_available: bool
    model_loaded: bool
    model_path: str
    model_error: Optional[str] = None
    model_metadata: Optional[ModelMetadata] = None
