"""Transactions browsing router."""

from __future__ import annotations

from typing import Optional

from fastapi import APIRouter, Query

from backend.core.config import DEFAULT_DATASET
from backend.schemas.transactions import (
    TransactionDetailResponse,
    TransactionListResponse,
)
from backend.services.transaction_service import (
    get_transaction_detail,
    list_transactions,
)

router = APIRouter(prefix="/api/transactions", tags=["Transactions"])


@router.get("", response_model=TransactionListResponse)
def get_transactions(
    dataset: str = Query(DEFAULT_DATASET),
    page: int = Query(1, ge=1),
    page_size: int = Query(50, ge=1, le=200),
    search: Optional[str] = Query(None),
    fraud_only: Optional[bool] = Query(None),
) -> dict:
    return list_transactions(
        dataset=dataset,
        page=page,
        page_size=page_size,
        search=search,
        fraud_only=fraud_only,
    )


@router.get("/{transaction_id}", response_model=TransactionDetailResponse)
def get_transaction(
    transaction_id: str,
    dataset: str = Query(DEFAULT_DATASET),
) -> dict:
    return get_transaction_detail(dataset=dataset, transaction_id=transaction_id)
