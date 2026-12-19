"""Explainability router wrapping GNNExplainer."""

from __future__ import annotations

from fastapi import APIRouter

from backend.schemas.explainability import ExplainRequest, ExplainResponse
from backend.services.explain_service import explain_single_transaction

router = APIRouter(prefix="/api", tags=["Explainability"])


@router.post("/explain", response_model=ExplainResponse)
def explain_transaction_endpoint(payload: ExplainRequest) -> dict:
    return explain_single_transaction(
        dataset=payload.dataset,
        transaction_id=payload.transaction_id,
        entity_column=payload.entity_column,
        max_neighbors=payload.max_neighbors,
        sample_size=payload.sample_size,
        top_k=payload.top_k,
    )
