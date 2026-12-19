"""Health check router."""

from __future__ import annotations

from fastapi import APIRouter

from backend.core.state import app_state
from backend.schemas.common import HealthResponse
from backend.services.dataset_service import list_datasets

router = APIRouter(prefix="/api", tags=["Health"])


@router.get("/health", response_model=HealthResponse)
def get_health() -> dict:
    app_state.load_model()
    model_info = app_state.model_status()
    ds_items = list_datasets()["datasets"]
    available_names = [d["name"] for d in ds_items if d["available"]]
    return {
        "status": "ok",
        "datasets_available": available_names,
        "datasets": ds_items,
        **model_info,
    }
