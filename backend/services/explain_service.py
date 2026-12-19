"""Explainability service wrapping utils.gnn_pipeline.explain_transaction and local subgraph."""

from __future__ import annotations

from typing import Optional, Union

import networkx as nx
import pandas as pd

from backend.core.config import DEFAULT_PREDICT_ROWS, EXPLAIN_ENTITY_COLUMNS, MODEL_PATH
from backend.core.exceptions import AppError
from backend.core.logging import logger
from backend.core.state import app_state
from backend.services.serializers import (
    canonical_node_id,
    dataframe_to_records,
    to_python_scalar,
)
from backend.services.transaction_service import resolve_transaction_row
from graph.graph_builder import FraudGraphBuilder
from utils.gnn_pipeline import explain_transaction, sample_from_dataframe


def _build_local_graph_summary(
    df: pd.DataFrame,
    selected_row: pd.DataFrame,
    entity_column: Optional[str],
    max_neighbors: int,
) -> dict:
    available_entities = [c for c in EXPLAIN_ENTITY_COLUMNS if c in df.columns]
    if not available_entities:
        return {
            "entity_column": None,
            "entity_value": None,
            "local_nodes": 1,
            "local_edges": 0,
            "local_fraud_nodes": int(selected_row["isFraud"].iloc[0] == 1)
            if "isFraud" in selected_row.columns
            else 0,
            "nodes": [],
            "links": [],
        }

    chosen_entity = entity_column or available_entities[0]
    if chosen_entity not in available_entities:
        raise AppError(
            status_code=400,
            code="INVALID_ENTITY_COLUMN",
            message=f"Entity column '{chosen_entity}' not available. Choose from {available_entities}.",
        )

    target_val = selected_row[chosen_entity].iloc[0]
    if pd.isna(target_val):
        local_df = selected_row.copy()
        entity_value_str = None
    else:
        local_df = df[df[chosen_entity] == target_val].head(max_neighbors).copy()
        # Ensure target row is always included even if beyond head(max_neighbors)
        target_id = selected_row["TransactionID"].iloc[0]
        if target_id not in local_df["TransactionID"].values:
            local_df = pd.concat([selected_row, local_df.iloc[:-1]], ignore_index=True)
        entity_value_str = str(to_python_scalar(target_val))

    if "isFraud" not in local_df.columns:
        local_df["isFraud"] = 0

    builder = FraudGraphBuilder(relationship_columns=[chosen_entity])
    graph = builder.build_graph(local_df)
    positions = nx.spring_layout(graph, seed=42) if graph.number_of_nodes() > 0 else {}

    nodes = []
    local_fraud = 0
    for node_id, attrs in graph.nodes(data=True):
        is_f = int(attrs.get("isFraud", 0))
        if is_f == 1:
            local_fraud += 1
        pos = positions.get(node_id, (0.0, 0.0))
        nodes.append(
            {
                "id": canonical_node_id(node_id),
                "is_fraud": is_f,
                "degree": int(graph.degree(node_id)),
                "entity_value": entity_value_str,
                "x": float(pos[0]),
                "y": float(pos[1]),
            }
        )

    links = [
        {
            "source": canonical_node_id(src),
            "target": canonical_node_id(dst),
            "relationship_count": int(attrs.get("relationship_count", 1)),
            "shared_entities": [str(x) for x in attrs.get("shared_entities", [])],
        }
        for src, dst, attrs in graph.edges(data=True)
    ]

    return {
        "entity_column": chosen_entity,
        "entity_value": entity_value_str,
        "local_nodes": int(graph.number_of_nodes()),
        "local_edges": int(graph.number_of_edges()),
        "local_fraud_nodes": int(local_fraud),
        "nodes": nodes,
        "links": links,
    }


def explain_single_transaction(
    dataset: str,
    transaction_id: Union[int, str],
    entity_column: Optional[str] = None,
    max_neighbors: int = 30,
    sample_size: int = 400,
    top_k: int = 10,
) -> dict:
    bundle = app_state.require_model_bundle()
    df = app_state.get_dataset(dataset, nrows=DEFAULT_PREDICT_ROWS)
    matched_id, selected_row = resolve_transaction_row(df, transaction_id)
    raw_id = selected_row["TransactionID"].iloc[0]

    available_entities = [c for c in EXPLAIN_ENTITY_COLUMNS if c in df.columns]
    local_graph = _build_local_graph_summary(
        df=df,
        selected_row=selected_row,
        entity_column=entity_column,
        max_neighbors=max_neighbors,
    )

    graph_sample = sample_from_dataframe(
        df,
        sample_size=sample_size,
        extra_ids=[raw_id],
    )

    with app_state.explain_lock:
        try:
            explanation = explain_transaction(
                graph_sample,
                raw_id,
                MODEL_PATH,
                top_k=top_k,
                preloaded=bundle,
            )
        except ValueError as exc:
            raise AppError(
                status_code=400,
                code="EXPLANATION_INPUT_ERROR",
                message=str(exc),
            ) from exc
        except Exception as exc:
            logger.exception("GNNExplainer execution failed for TransactionID=%s", matched_id)
            raise AppError(
                status_code=500,
                code="EXPLANATION_FAILED",
                message="GNNExplainer execution failed while generating attribution.",
            ) from exc

    actual_label = (
        int(selected_row["isFraud"].iloc[0])
        if "isFraud" in selected_row.columns and pd.notna(selected_row["isFraud"].iloc[0])
        else None
    )
    features_dict = dataframe_to_records(selected_row)[0]

    logger.info(
        "Explanation completed | dataset=%s tx=%s label=%s p_fraud=%.4f",
        dataset,
        matched_id,
        explanation["prediction"]["label"],
        explanation["prediction"]["fraud_probability"],
    )

    tx_ids_list = (
        [to_python_scalar(v) for v in graph_sample["TransactionID"].tolist()]
        if "TransactionID" in graph_sample.columns
        else []
    )

    def _lookup_tx_id(idx: int):
        if 0 <= idx < len(tx_ids_list):
            return tx_ids_list[idx]
        return None

    enriched_edges = [
        {
            **edge,
            "source_transaction_id": _lookup_tx_id(int(edge["source_node"])),
            "target_transaction_id": _lookup_tx_id(int(edge["target_node"])),
        }
        for edge in explanation["edge_importance"]
    ]
    enriched_neighbors = [
        {
            **neighbor,
            "neighbor_transaction_id": _lookup_tx_id(int(neighbor["neighbor_node"])),
        }
        for neighbor in explanation["important_neighbors"]
    ]

    return {
        "dataset": dataset,
        "transaction_id": matched_id,
        "actual_label": actual_label,
        "transaction_features": features_dict,
        "available_entity_columns": available_entities,
        "local_graph": local_graph,
        "prediction": explanation["prediction"],
        "feature_importance": explanation["feature_importance"],
        "edge_importance": enriched_edges,
        "important_neighbors": enriched_neighbors,
    }
