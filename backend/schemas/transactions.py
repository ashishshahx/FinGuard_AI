"""Transaction browsing and detail schemas."""

from __future__ import annotations

from typing import Any, Dict, List, Optional, Union

from pydantic import BaseModel


class TransactionDatasetInfo(BaseModel):
    total_transactions: int
    total_features: int
    known_fraud_records: Optional[int] = None
    has_transaction_id: bool


class TransactionListResponse(BaseModel):
    dataset: str
    dataset_info: TransactionDatasetInfo
    page: int
    page_size: int
    total: int
    total_pages: int
    items: List[Dict[str, Any]]


class TransactionDetailResponse(BaseModel):
    dataset: str
    transaction_id: Union[int, str]
    actual_label: Optional[int] = None
    record: Dict[str, Any]
