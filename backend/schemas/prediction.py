"""Fraud prediction request and response schemas."""

from __future__ import annotations

from typing import Dict, List, Optional, Union

from pydantic import BaseModel, Field


class SinglePredictRequest(BaseModel):
    dataset: str = "processed.csv"
    transaction_id: Optional[Union[int, str]] = None
    row_index: Optional[int] = Field(default=None, ge=0)
    sample_size: int = Field(default=1200, ge=10, le=5000)


class SinglePredictResponse(BaseModel):
    dataset: str
    transaction_id: Union[int, str]
    predicted_class: int
    prediction_label: str
    fraud_probability: float
    non_fraud_probability: float
    actual_label: Optional[int] = None
    sample_graph_size: int
    classification_threshold: float = 0.5


class CustomPredictRequest(BaseModel):
    dataset: str = "processed.csv"
    features: Dict[str, float]
    sample_size: int = Field(default=1200, ge=10, le=5000)


class BatchPredictRequest(BaseModel):
    dataset: str = "processed.csv"
    count: int = Field(default=100, ge=1, le=1500)


class BatchPredictionItem(BaseModel):
    transaction_id: Union[int, str]
    predicted_class: int
    prediction_label: str
    fraud_probability: float
    non_fraud_probability: float
    actual_label: Optional[int] = None
    graph_node_index: int


class BatchPredictResponse(BaseModel):
    dataset: str
    scored_count: int
    total_rows_in_file: Optional[int] = None
    summary: Dict[str, int]
    predictions: List[BatchPredictionItem]
    classification_threshold: float = 0.5
