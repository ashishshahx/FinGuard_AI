# FinGuard AI — FastAPI Backend API Specification

**Base URL (Local Dev):** `http://127.0.0.1:8000`  
**Swagger / OpenAPI:** `http://127.0.0.1:8000/docs`  
**Prefix:** `/api`  
**Execution Model:** Synchronous FastAPI path handlers (`def`) run CPU-bound Pandas, NetworkX, and PyTorch operations in Starlette's worker threadpool without blocking the async event loop.

---

## Error Envelope (`backend/core/exceptions.py`)

All domain, HTTP, validation (`422`), and unhandled (`500`) errors return a consistent JSON structure:

```json
{
  "error": {
    "code": "ERROR_CODE",
    "message": "Human-readable error description",
    "details": null
  }
}
```

- Unhandled `500 INTERNAL_SERVER_ERROR` exceptions log stack traces server-side and return `"details": null` (never exposing raw `str(exc)`).

---

## 1. Health & System Status (`backend/routers/health.py`)

### `GET /api/health`
Returns backend status, dataset availability (`processed.csv`, `uploaded_data.csv`), cached GAT checkpoint load state, and loaded model metadata (`input_dim=14`, `hidden_dim=64`, `heads=4`, `feature_columns`, `relationship_columns`).

---

## 2. Datasets & Upload (`backend/routers/datasets.py`)

### `GET /api/datasets`
Lists allowlisted datasets in `dataset/` (`processed.csv`, `uploaded_data.csv`) with `available`, `size_bytes`, and `size_mb`.

### `POST /api/datasets/upload`
- **Request (`multipart/form-data`):**
  - `file`: `.csv` file (streamed in 1 MB chunks, enforcing `MAX_UPLOAD_BYTES = 200 MB` during read)
  - `save_as`: `"none" | "uploaded_data.csv" | "processed.csv"` (default `"none"`)
  - `confirm_overwrite`: `bool` (default `false`)
  - `preview_rows`: `int` (clamped `5..50`, default `10`)
- **Validation & Guards:**
  - `400 INVALID_FILE_TYPE` if non-`.csv`; `400 EMPTY_FILE` / `EMPTY_DATASET`; `413 FILE_TOO_LARGE` if `> 200 MB`.
  - `409 OVERWRITE_CONFIRMATION_REQUIRED` when overwriting `processed.csv` or existing `uploaded_data.csv` with `confirm_overwrite=false`.
  - `400 INVALID_PROCESSED_SCHEMA` or `INCOMPATIBLE_GAT_SCHEMA` if overwriting `processed.csv` without `TransactionID`, `isFraud`, or all 14 GAT features.
  - Creates `.bak` backup before overwriting and invalidates backend DataFrame cache.
- **Response (`DatasetUploadResponse`):** Returns `file_name`, `file_size_mb`, `rows`, `columns`, `missing_values`, `duplicate_rows`, `preview`, `schema_info`, `validation`, `fraud_distribution`, `missing_analysis_top30`, `numeric_columns_count`, `categorical_columns_count`, `numeric_summary`, `saved`, `saved_as`, `backup_path`.

---

## 3. EDA Analytics (`backend/routers/eda.py`)

### `GET /api/eda/summary`
- **Query Params:** `dataset = "processed.csv"`, `sample_rows: int = 20000` (`100..100000`), `preview_rows: int = 10` (`5..50`)
- **Response (`EDASummaryResponse`):** Sampled totals, preview records, `fraud_analysis` (`fraud_count`, `non_fraud_count`, `fraud_percentage`, `is_highly_imbalanced`), `missing_top30`, `dtype_distribution`, `numeric_columns`, `categorical_columns`, `high_cardinality_top30`, `has_transaction_amt`, `has_transaction_dt`.

### `GET /api/eda/distributions`
- **Query Params:** `dataset = "processed.csv"`, `sample_rows: int = 20000` (`100..100000`)
- **Response (`EDADistributionsResponse`):** `amount_stats`, 50-bin `amount_histogram`, `amount_by_fraud_boxplot` (`min`, `q1`, `median`, `q3`, `max`, `mean` stratified up to 10k rows), and 50-bin `time_histogram`.

### `GET /api/eda/correlation`
- **Query Params:** `dataset = "processed.csv"`, `sample_rows: int = 20000` (`100..100000`), `max_columns: int = 50` (`2..50`)
- **Response (`EDACorrelationResponse`):** Pearson correlation `columns` and `matrix` (`400 INSUFFICIENT_NUMERIC_COLUMNS` if `< 2` numeric columns).

### `GET /api/eda/feature`
- **Query Params:** `column: str` (required), `dataset = "processed.csv"`, `sample_rows: int = 20000`, `bins: int = 50` (`5..100`)
- **Response (`EDAFeatureResponse`):** `"numeric"` (summary stats + histogram) or `"categorical"` (top-20 category counts), or `404 COLUMN_NOT_FOUND`.

---

## 4. Transactions (`backend/routers/transactions.py`)

### `GET /api/transactions`
- **Query Params:** `dataset = "processed.csv"`, `page: int = 1`, `page_size: int = 50` (`1..200`), `search?: str`, `fraud_only?: bool`
- **Response (`TransactionListResponse`):** `dataset_info` + paginated `items`.

### `GET /api/transactions/{transaction_id}`
- **Query Params:** `dataset = "processed.csv"`
- **Response (`TransactionDetailResponse`):** `transaction_id`, `actual_label`, `record` (all row columns), or `404 TRANSACTION_NOT_FOUND`.

---

## 5. Fraud Prediction (`backend/routers/prediction.py`)

All prediction endpoints reuse the cached `fraud_gat_model.pt` checkpoint (`app_state.require_model_bundle()`), `utils.gnn_pipeline`, and `FRAUD_THRESHOLD = 0.50` (`utils/config.py`).

### `POST /api/predict/single`
- **Body (`SinglePredictRequest`):** `{ "dataset": "processed.csv", "transaction_id"?: int | str, "row_index"?: int, "sample_size": 1200 }` (`sample_size` `10..5000`)
- **Response (`SinglePredictResponse`):** `predicted_class`, `prediction_label`, `fraud_probability`, `non_fraud_probability`, `actual_label`, `sample_graph_size`, `classification_threshold` (`0.5`).

### `POST /api/predict/custom`
- **Body (`CustomPredictRequest`):** `{ "dataset": "processed.csv", "features": { "<14 GAT features>": float }, "sample_size": 1200 }`
- **Response (`SinglePredictResponse`):** Scores the custom feature vector inside a sampled context graph (`sample_from_dataframe`). Rejects missing or non-finite feature values with `400`.

### `POST /api/predict/batch`
- **Body (`BatchPredictRequest`):** `{ "dataset": "processed.csv", "count": 100 }` (`1..1500`)
- **Response (`BatchPredictResponse`):** `scored_count`, `summary` (`{"Fraud": int, "Non-Fraud": int}`), `predictions`, `classification_threshold`.

### `POST /api/predict/batch/export`
- **Body (`BatchPredictRequest`):** Streams `gnn_fraud_predictions.csv` (`text/csv`).

### `POST /api/predict/batch/upload`
- **Request (`multipart/form-data`):** `file` (`.csv`, streamed `<= 200 MB`), `count: int = 100` (`capped at 1500`). Validates 14 GAT features (`400 INCOMPATIBLE_GAT_SCHEMA`).
- **Response (`BatchPredictResponse`):** Includes `total_rows_in_file`.

### `POST /api/predict/batch/upload/export`
- **Request (`multipart/form-data`):** `file` (`.csv`), `count: int = 100`. Streams `gnn_batch_upload_predictions.csv` preserving original CSV columns plus GAT prediction columns.

---

## 6. Graph Explorer (`backend/routers/graph.py`)

### `GET /api/graph/network`
- **Query Params:** `dataset = "processed.csv"`, `entity_column?: str`, `limit: int = 100` (`10..500`), `layout: "spring" | "circular" | "kamada_kawai" | "shell"`
- **Response (`GraphNetworkResponse`):** `available_entity_columns`, `dataset_info`, `statistics`, `nodes` (`id`, `is_fraud`, `degree`, `entity_value`, `x`, `y`), `links`, `top_degree_nodes`, `components`, and `fraud_ring_candidates` (`total_nodes >= 3` and `fraud_nodes >= 1`).

### `GET /api/graph/export`
- **Query Params:** `dataset`, `entity_column`, `limit` (`10..500`). Streams `fraud_graph_edges.csv` (`Source,Target,Relationship`).

---

## 7. Explainability (`backend/routers/explainability.py`)

### `POST /api/explain`
- **Body (`ExplainRequest`):** `{ "dataset": "processed.csv", "transaction_id": int | str, "entity_column"?: str, "max_neighbors": 30, "sample_size": 400, "top_k": 10 }`
- **Response (`ExplainResponse`):** Returns `transaction_features`, `available_entity_columns`, `local_graph`, `prediction`, unsigned `feature_importance`, `edge_importance` (with mapped `source_transaction_id` / `target_transaction_id`), and `important_neighbors` (with mapped `neighbor_transaction_id`).
