"""Graph Explorer response schemas."""

from __future__ import annotations

from typing import List, Optional

from pydantic import BaseModel


class GraphDatasetInfo(BaseModel):
    transactions: int
    columns: int
    fraud_transactions: Optional[int] = None


class GraphStatistics(BaseModel):
    nodes: int
    edges: int
    density: float
    connected_components: int
    average_degree: float
    fraud_nodes: int
    non_fraud_nodes: int
    fraud_rate_percentage: float


class GraphNodeItem(BaseModel):
    id: str
    is_fraud: int
    degree: int
    entity_value: Optional[str] = None
    x: float
    y: float


class GraphEdgeItem(BaseModel):
    source: str
    target: str
    relationship_count: int
    shared_entities: List[str]


class TopDegreeNode(BaseModel):
    transaction_id: str
    connections: int
    is_fraud: Optional[int] = None


class ComponentSummaryItem(BaseModel):
    component_id: int
    nodes: int
    edges: int
    fraud_nodes: int
    non_fraud_nodes: int
    fraud_rate: float
    fraud_present: bool
    sample_node_id: Optional[str] = None


class FraudRingCandidate(BaseModel):
    component_id: int
    total_nodes: int
    fraud_nodes: int
    risk_indicator: str
    sample_node_id: Optional[str] = None


class GraphNetworkResponse(BaseModel):
    dataset: str
    entity_column: str
    available_entity_columns: List[str]
    layout: str
    limit: int
    dataset_info: GraphDatasetInfo
    statistics: GraphStatistics
    nodes: List[GraphNodeItem]
    links: List[GraphEdgeItem]
    top_degree_nodes: List[TopDegreeNode]
    components: List[ComponentSummaryItem]
    fraud_ring_candidates: List[FraudRingCandidate]
