"""Graph Explorer router."""

from __future__ import annotations

from typing import Literal, Optional

from fastapi import APIRouter, Query, Response

from backend.core.config import DEFAULT_DATASET
from backend.schemas.graph import GraphNetworkResponse
from backend.services.graph_service import (
    export_graph_edges_csv,
    get_graph_network,
)

router = APIRouter(prefix="/api/graph", tags=["Graph Explorer"])


@router.get("/network", response_model=GraphNetworkResponse)
def graph_network(
    dataset: str = Query(DEFAULT_DATASET),
    entity_column: Optional[str] = Query(None),
    limit: int = Query(100, ge=10, le=500),
    layout: Literal["spring", "circular", "kamada_kawai", "shell"] = Query("spring"),
) -> dict:
    return get_graph_network(
        dataset=dataset,
        entity_column=entity_column,
        limit=limit,
        layout=layout,
    )


@router.get("/export")
def graph_export(
    dataset: str = Query(DEFAULT_DATASET),
    entity_column: Optional[str] = Query(None),
    limit: int = Query(100, ge=10, le=500),
) -> Response:
    csv_text = export_graph_edges_csv(
        dataset=dataset,
        entity_column=entity_column,
        limit=limit,
    )
    return Response(
        content=csv_text,
        media_type="text/csv",
        headers={"Content-Disposition": 'attachment; filename="fraud_graph_edges.csv"'},
    )
