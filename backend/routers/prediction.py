"""Fraud prediction router."""

from __future__ import annotations

from fastapi import APIRouter, File, Form, Response, UploadFile

from backend.schemas.prediction import (
    BatchPredictRequest,
    BatchPredictResponse,
    CustomPredictRequest,
    SinglePredictRequest,
    SinglePredictResponse,
)
from backend.services.prediction_service import (
    export_batch_csv,
    export_batch_uploaded_csv,
    predict_batch,
    predict_batch_uploaded_csv,
    predict_custom_features,
    predict_single,
)

router = APIRouter(prefix="/api/predict", tags=["Fraud Prediction"])


@router.post("/single", response_model=SinglePredictResponse)
def run_single_prediction(payload: SinglePredictRequest) -> dict:
    return predict_single(
        dataset=payload.dataset,
        transaction_id=payload.transaction_id,
        row_index=payload.row_index,
        sample_size=payload.sample_size,
    )


@router.post("/custom", response_model=SinglePredictResponse)
def run_custom_prediction(payload: CustomPredictRequest) -> dict:
    return predict_custom_features(
        dataset=payload.dataset,
        features=payload.features,
        sample_size=payload.sample_size,
    )


@router.post("/batch", response_model=BatchPredictResponse)
def run_batch_prediction(payload: BatchPredictRequest) -> dict:
    return predict_batch(dataset=payload.dataset, count=payload.count)


@router.post("/batch/upload", response_model=BatchPredictResponse)
def run_batch_upload_prediction(
    file: UploadFile = File(...),
    count: int = Form(100),
) -> dict:
    return predict_batch_uploaded_csv(file=file, count=count)


@router.post("/batch/upload/export")
def download_batch_upload_predictions(
    file: UploadFile = File(...),
    count: int = Form(100),
) -> Response:
    csv_text = export_batch_uploaded_csv(file=file, count=count)
    return Response(
        content=csv_text,
        media_type="text/csv",
        headers={
            "Content-Disposition": 'attachment; filename="gnn_batch_upload_predictions.csv"'
        },
    )


@router.post("/batch/export")
def download_batch_predictions(payload: BatchPredictRequest) -> Response:
    csv_text = export_batch_csv(dataset=payload.dataset, count=payload.count)
    return Response(
        content=csv_text,
        media_type="text/csv",
        headers={
            "Content-Disposition": 'attachment; filename="gnn_fraud_predictions.csv"'
        },
    )
