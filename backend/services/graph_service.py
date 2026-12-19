"""Graph Explorer service reusing FraudGraphBuilder and GraphUtils."""

from __future__ import annotations

from typing import Dict, Literal, Optional

import networkx as nx
import pandas as pd

from backend.core.config import CANDIDATE_ENTITY_COLUMNS, DEFAULT_GRAPH_ROWS
from backend.core.exceptions import AppError
from backend.core.state import app_state
from backend.services.serializers import canonical_node_id, to_python_scalar
from graph.graph_builder import FraudGraphBuilder
from graph.graph_utils import GraphUtils


LayoutType = Literal["spring", "circular", "kamada_kawai", "shell"]


def compute_layout_positions(graph: nx.Graph, layout: LayoutType) -> Dict:
    if graph.number_of_nodes() == 0:
        return {}
    if layout == "circular":
        return nx.circular_layout(graph)
    if layout == "kamada_kawai":
        return nx.kamada_kawai_layout(graph)
    if layout == "shell":
        return nx.shell_layout(graph)
    return nx.spring_layout(graph, seed=42)


def _prepare_graph_df(df: pd.DataFrame) -> pd.DataFrame:
    work = df.copy()
    if "TransactionID" not in work.columns:
        work["TransactionID"] = work.index.astype(str)
    if "isFraud" not in work.columns:
        work["isFraud"] = 0
    return work


def _build_graph_payload(
    dataset: str,
    entity_column: Optional[str],
    limit: int,
    layout: LayoutType,
) -> tuple:
    df = app_state.get_dataset(dataset, nrows=DEFAULT_GRAPH_ROWS)
    available_entities = [c for c in CANDIDATE_ENTITY_COLUMNS if c in df.columns]
    if not available_entities:
        raise AppError(
            status_code=400,
            code="NO_ENTITY_COLUMNS",
            message="No graph relationship columns found in dataset.",
        )

    if "card1" in available_entities and "addr1" in available_entities:
        insert_idx = available_entities.index("card1") + 1
        available_entities.insert(insert_idx, "card1+addr1")

    selected_entity = entity_column or available_entities[0]
    if selected_entity not in available_entities:
        raise AppError(
            status_code=400,
            code="INVALID_ENTITY_COLUMN",
            message=f"Entity column '{selected_entity}' not available. Choose from {available_entities}.",
        )

    relationship_cols = (
        ["card1", "addr1"] if selected_entity == "card1+addr1" else [selected_entity]
    )

    fraud_transactions = int((df["isFraud"] == 1).sum()) if "isFraud" in df.columns else None
    dataset_info = {
        "transactions": int(len(df)),
        "columns": int(df.shape[1]),
        "fraud_transactions": fraud_transactions,
    }

    graph_df = df.head(min(limit, len(df))).copy()
    if len(relationship_cols) == 1:
        graph_df = graph_df[graph_df[relationship_cols[0]].notna()].copy()
    else:
        mask = pd.Series(False, index=graph_df.index)
        for col in relationship_cols:
            mask = mask | graph_df[col].notna()
        graph_df = graph_df[mask].copy()
    graph_df = _prepare_graph_df(graph_df)

    if graph_df.empty:
        raise AppError(
            status_code=400,
            code="EMPTY_GRAPH_SAMPLE",
            message=f"No non-null records found for entity column '{selected_entity}'.",
        )

    builder = FraudGraphBuilder(relationship_columns=relationship_cols)
    graph = builder.build_graph(graph_df)
    utils = GraphUtils(graph)

    return (
        graph,
        utils,
        graph_df,
        selected_entity,
        available_entities,
        dataset_info,
    )


def get_graph_network(
    dataset: str = "processed.csv",
    entity_column: Optional[str] = None,
    limit: int = 100,
    layout: LayoutType = "spring",
) -> dict:
    (
        graph,
        utils,
        graph_df,
        selected_entity,
        available_entities,
        dataset_info,
    ) = _build_graph_df_and_payload(dataset, entity_column, limit, layout)
    return _format_graph_response(
        dataset=dataset,
        graph=graph,
        utils=utils,
        graph_df=graph_df,
        selected_entity=selected_entity,
        available_entities=available_entities,
        dataset_info=dataset_info,
        layout=layout,
        limit=limit,
    )


def _build_graph_df_and_payload(
    dataset: str,
    entity_column: Optional[str],
    limit: int,
    layout: LayoutType,
):
    return _build_graph_payload(dataset, entity_column, limit, layout)


def _format_graph_response(
    dataset: str,
    graph: nx.Graph,
    utils: GraphUtils,
    graph_df: pd.DataFrame,
    selected_entity: str,
    available_entities: list,
    dataset_info: dict,
    layout: LayoutType,
    limit: int,
) -> dict:
    basic_stats = utils.get_basic_statistics()
    fraud_stats = utils.get_fraud_statistics()
    positions = compute_layout_positions(graph, layout)

    if selected_entity == "card1+addr1":
        entity_lookup = {}
        for _, row in graph_df[["TransactionID", "card1", "addr1"]].iterrows():
            parts = []
            c1 = to_python_scalar(row["card1"])
            a1 = to_python_scalar(row["addr1"])
            if c1 is not None:
                parts.append(f"card1:{c1}")
            if a1 is not None:
                parts.append(f"addr1:{a1}")
            entity_lookup[canonical_node_id(row["TransactionID"])] = " · ".join(parts) if parts else None
    else:
        entity_lookup = {
            canonical_node_id(row["TransactionID"]): str(to_python_scalar(row[selected_entity]))
            for _, row in graph_df[["TransactionID", selected_entity]].iterrows()
        }

    nodes = []
    for node_id, attrs in graph.nodes(data=True):
        pos = positions.get(node_id, (0.0, 0.0))
        norm_id = canonical_node_id(node_id)
        nodes.append(
            {
                "id": norm_id,
                "is_fraud": int(attrs.get("isFraud", 0)),
                "degree": int(graph.degree(node_id)),
                "entity_value": entity_lookup.get(norm_id),
                "x": float(pos[0]),
                "y": float(pos[1]),
            }
        )

    links = []
    for src, dst, attrs in graph.edges(data=True):
        links.append(
            {
                "source": canonical_node_id(src),
                "target": canonical_node_id(dst),
                "relationship_count": int(attrs.get("relationship_count", 1)),
                "shared_entities": [str(x) for x in attrs.get("shared_entities", [])],
            }
        )

    top_degree_df = utils.get_high_degree_nodes(top_n=20)
    top_degree_nodes = [
        {
            "transaction_id": canonical_node_id(row["TransactionID"]),
            "connections": int(row["Degree"]),
            "is_fraud": int(row["isFraud"]) if pd.notna(row["isFraud"]) else None,
        }
        for _, row in top_degree_df.iterrows()
    ]

    raw_components = utils.get_connected_components()
    component_sample_lookup: Dict[int, str] = {}
    for comp_idx, comp_nodes in enumerate(raw_components, start=1):
        if comp_nodes:
            best_node = max(
                comp_nodes,
                key=lambda nid: (
                    1 if graph.nodes[nid].get("isFraud", 0) == 1 else 0,
                    graph.degree(nid),
                ),
            )
            component_sample_lookup[comp_idx] = canonical_node_id(best_node)

    comp_df = utils.get_component_summary()
    if not comp_df.empty:
        comp_df = comp_df.sort_values(["Fraud_Nodes", "Nodes"], ascending=False)

    components = []
    fraud_ring_candidates = []
    for _, row in comp_df.head(30).iterrows():
        c_nodes = int(row["Nodes"])
        c_fraud = int(row["Fraud_Nodes"])
        c_id = int(row["Component_ID"])
        components.append(
            {
                "component_id": c_id,
                "nodes": c_nodes,
                "edges": int(row["Edges"]),
                "fraud_nodes": c_fraud,
                "non_fraud_nodes": int(row["Non_Fraud_Nodes"]),
                "fraud_rate": float(row["Fraud_Rate"]),
                "fraud_present": c_fraud > 0,
                "sample_node_id": component_sample_lookup.get(c_id),
            }
        )

    for _, row in comp_df.iterrows():
        c_nodes = int(row["Nodes"])
        c_fraud = int(row["Fraud_Nodes"])
        c_id = int(row["Component_ID"])
        if c_nodes >= 3 and c_fraud >= 1:
            fraud_ring_candidates.append(
                {
                    "component_id": c_id,
                    "total_nodes": c_nodes,
                    "fraud_nodes": c_fraud,
                    "risk_indicator": "Investigate",
                    "sample_node_id": component_sample_lookup.get(c_id),
                }
            )

    return {
        "dataset": dataset,
        "entity_column": selected_entity,
        "available_entity_columns": available_entities,
        "layout": layout,
        "limit": limit,
        "dataset_info": dataset_info,
        "statistics": {
            "nodes": int(basic_stats["nodes"]),
            "edges": int(basic_stats["edges"]),
            "density": float(basic_stats["density"]),
            "connected_components": int(basic_stats["connected_components"]),
            "average_degree": float(basic_stats["average_degree"]),
            "fraud_nodes": int(fraud_stats["fraud_nodes"]),
            "non_fraud_nodes": int(fraud_stats["non_fraud_nodes"]),
            "fraud_rate_percentage": float(fraud_stats["fraud_rate_percentage"]),
        },
        "nodes": nodes,
        "links": links,
        "top_degree_nodes": top_degree_nodes,
        "components": components,
        "fraud_ring_candidates": fraud_ring_candidates,
    }


def export_graph_edges_csv(
    dataset: str = "processed.csv",
    entity_column: Optional[str] = None,
    limit: int = 100,
) -> str:
    graph, _, _, _, _, _ = _build_graph_payload(dataset, entity_column, limit, "spring")
    records = [
        {
            "Source": canonical_node_id(src),
            "Target": canonical_node_id(dst),
            "Relationship": ", ".join(str(x) for x in attrs.get("shared_entities", [])),
        }
        for src, dst, attrs in graph.edges(data=True)
    ]
    return pd.DataFrame(records, columns=["Source", "Target", "Relationship"]).to_csv(index=False)
