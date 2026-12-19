"""Dataset management router."""

from __future__ import annotations

from typing import Literal

from fastapi import APIRouter, File, Form, UploadFile

from backend.schemas.datasets import DatasetListResponse, DatasetUploadResponse
from backend.services.dataset_service import (
    inspect_and_maybe_save_upload,
    list_datasets,
)

router = APIRouter(prefix="/api/datasets", tags=["Datasets"])


@router.get("", response_model=DatasetListResponse)
def get_datasets() -> dict:
    return list_datasets()


@router.post("/upload", response_model=DatasetUploadResponse)
def upload_dataset(
    file: UploadFile = File(...),
    save_as: Literal["none", "uploaded_data.csv", "processed.csv"] = Form("none"),
    confirm_overwrite: bool = Form(False),
    preview_rows: int = Form(10),
) -> dict:
    return inspect_and_maybe_save_upload(
        file=file,
        save_as=save_as,
        confirm_overwrite=confirm_overwrite,
        preview_rows=preview_rows,
    )
