# API Documentation (Historical Pre-Migration Snapshot)

> **Historical Audit Snapshot Notice:** This document was generated during the pre-migration audit before **Phase 1 (FastAPI Backend)** was implemented. The FastAPI REST backend is now live under `backend/` and the runtime `GNNExplainer` issue documented below has been resolved. For the authoritative implemented REST API specification, see [`docs/migration/API_DESIGN.md`](../migration/API_DESIGN.md) and `backend/routers/`.

## 1. Pre-Migration API Status (Historical)

**No HTTP/REST/GraphQL API exists in this repository.**

- There is no FastAPI, Flask, Django, Express, or microservice backend.
- Streamlit (`app.py`) serves the UI over its own internal HTTP/WebSocket protocol (health check observed at `GET /_stcore/health -> 200`, UI at `GET / -> 200`) and executes Python functions directly in-process.

---

## 2. Internal Python Service Contracts (Current Callable Interfaces)

The closest equivalent to backend "endpoints" are the pure-Python functions in `utils/gnn_pipeline.py`, which have **zero Streamlit dependencies** and are invoked by `streamlit_pages/Fraud_Prediction.py` and `streamlit_pages/Explainability.py`.

### A. `utils.gnn_pipeline.score_single_transaction(df, transaction_id, model_path)`
- **Called by:** `streamlit_pages/Fraud_Prediction.py` (Single Transaction mode)
- **Inputs:**
  - `df`: `pd.DataFrame` (graph sample up to 1,200 rows containing `transaction_id`, `TransactionID`, `feature_columns`, and relationship columns `card1`, `addr1`)
  - `transaction_id`: `int | str`
  - `model_path`: `Path` (`saved_models/fraud_gat_model.pt`)
- **Output (`dict`):**
```json
{
  "transaction_id": 2990906,
  "predicted_class": 1,
  "prediction_label": "Fraud",
  "fraud_probability": 0.5406408905982971,
  "non_fraud_probability": 0.45935916900634766
}
```
- **Errors:** Raises `FileNotFoundError` if model missing; `ValueError` if `transaction_id` not found, no feature columns, or no relationship columns exist.

### B. `utils.gnn_pipeline.score_dataframe(df, model_path)`
- **Called by:** `streamlit_pages/Fraud_Prediction.py` (Multiple Transactions mode, capped at 1,500 rows)
- **Inputs:** `df` (`pd.DataFrame`), `model_path` (`Path`)
- **Output:** Copy of `df` with added columns: `predicted_class`, `fraud_probability`, `non_fraud_probability`, `prediction_label`, `graph_node_index`.

### C. `utils.gnn_pipeline.explain_transaction(df, transaction_id, model_path, top_k=10)`
- **Called by:** `streamlit_pages/Explainability.py` ("Generate GNN Explanation" button, 400-row sample)
- **Inputs:** `df` (`pd.DataFrame`), `transaction_id`, `model_path` (`Path`), `top_k` (`int`)
- **Intended Output (`dict`):**
```json
{
  "prediction": {
    "node_index": 0,
    "predicted_class": 1,
    "label": "Fraud",
    "non_fraud_probability": 0.45,
    "fraud_probability": 0.55
  },
  "feature_importance": [{"feature_index": 0, "feature_name": "TransactionAmt", "importance": 0.82}],
  "edge_importance": [{"source_node": 0, "target_node": 12, "importance": 0.74}],
  "important_neighbors": [{"neighbor_node": 12, "importance": 0.74}]
}
```
- **Current Verified Runtime Status:** **Fails** with `RuntimeError: a Tensor with 14 elements cannot be converted to Scalar` at `explainability/gnn_explainer.py:320`.

### D. `utils.gnn_pipeline.train_processed_dataset(csv_path=None, sample_size=1200, epochs=25)`
- **Called by:** `models/train.py` CLI (`sample_size=1500, epochs=40`)
- **Output:** `Path` to `saved_models/fraud_gat_model.pt`

---

## 3. Recommended REST API Surface for Next.js Migration (Target Design — Not Implemented)

If the Streamlit frontend is replaced with a React/Next.js frontend, a thin Python backend (e.g., **FastAPI**) will need to expose the following endpoints wrapping existing modules:

| Method | Proposed Endpoint | Purpose | Underlying Module to Wrap |
| :--- | :--- | :--- | :--- |
| `GET` | `/api/health` | Service, model file, and dataset readiness check | `utils/config.py`, `saved_models/` |
| `GET` | `/api/datasets` | List available CSV datasets (`processed.csv`, `uploaded_data.csv`) | `dataset/` filesystem scan |
| `POST` | `/api/datasets/upload` | Upload & validate CSV (`TransactionID`, `isFraud`, summary stats) | Logic extracted from `Upload_Data.py` |
| `GET` | `/api/eda/summary` | Overview, fraud class counts, missing values, dtype distribution | Logic extracted from `EDA.py` |
| `GET` | `/api/eda/feature` | Numeric/categorical distribution, box plot, correlation subset | Logic extracted from `EDA.py` |
| `GET` | `/api/transactions` | Paginated/searchable transaction list & single transaction details | `dataset/*.csv` reader |
| `POST` | `/api/predict/single` | Score one `TransactionID` within sampled transaction graph | `utils.gnn_pipeline.score_single_transaction` |
| `POST` | `/api/predict/batch` | Score batch of transactions + return JSON/CSV export | `utils.gnn_pipeline.score_dataframe` |
| `GET` | `/api/graph` | Build similarity graph, layout/nodes/edges, components, fraud rings | `FraudGraphBuilder` + `GraphUtils` |
| `POST` | `/api/explain` | Run GNNExplainer for a `TransactionID` (once tensor bug is fixed) | `utils.gnn_pipeline.explain_transaction` |
