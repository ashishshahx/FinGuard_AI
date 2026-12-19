"""Explainability request and response schemas."""

from __future__ import annotations

from typing import Any, Dict, List, Optional, Union

from pydantic import BaseModel, Field

from backend.schemas.graph import GraphEdgeItem, GraphNodeItem


class ExplainRequest(BaseModel):
    dataset: str = "processed.csv"
    transaction_id: Union[int, str]
    entity_column: Optional[str] = None
    max_neighbors: int = Field(default=30, ge=5, le=100)
    sample_size: int = Field(default=400, ge=20, le=1500)
    top_k: int = Field(default=10, ge=1, le=64)


class ExplainPrediction(BaseModel):
    node_index: int
    predicted_class: int
    label: str
    non_fraud_probability: float
    fraud_probability: float


class FeatureImportanceItem(BaseModel):
    feature_index: int
    feature_name: str
    importance: float


class EdgeImportanceItem(BaseModel):
    source_node: int
    target_node: int
    source_transaction_id: Optional[Union[int, str]] = None
    target_transaction_id: Optional[Union[int, str]] = None
    importance: float


class ImportantNeighborItem(BaseModel):
    neighbor_node: int
    neighbor_transaction_id: Optional[Union[int, str]] = None
    importance: float


class LocalGraphSummary(BaseModel):
    entity_column: Optional[str] = None
    entity_value: Optional[str] = None
    local_nodes: int
    local_edges: int
    local_fraud_nodes: int
    nodes: List[GraphNodeItem]
    links: List[GraphEdgeItem]


class ExplainResponse(BaseModel):
    dataset: str
    transaction_id: Union[int, str]
    actual_label: Optional[int] = None
    transaction_features: Dict[str, Any]
    available_entity_columns: List[str]
    local_graph: LocalGraphSummary
    prediction: ExplainPrediction
    feature_importance: List[FeatureImportanceItem]
    edge_importance: List[EdgeImportanceItem]
    important_neighbors: List[ImportantNeighborItem]
