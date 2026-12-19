# Phase 0 — Migration Risks & Mitigation Register

All risks below are grounded in direct repository inspection and non-destructive runtime verification performed on `2026-12-11`.

---

## 1. Critical Blockers (Verified Existing Bugs)

| ID | Risk / Issue | Location | Impact on Migration | Mitigation Strategy |
| :--- | :--- | :--- | :--- | :--- |
| **B-1** | **`GNNExplainer` runtime tensor crash** | `explainability/gnn_explainer.py:272-320` | `POST /api/explain/gnn` and `/explain` page will crash (`RuntimeError: a Tensor with 14 elements cannot be converted to Scalar`) on every request | **Phase 1 blocker:** Squeeze `target_node` to 1D (`if target_node.dim() > 1: target_node = target_node.squeeze(0)`) before `torch.argsort()`, and verify `explain_transaction()` passes |
| **B-2** | **Model input-dimension mismatch in `evaluate.py`** | `models/evaluate.py:537, 624-678` | Running `models/evaluate.py` fails (`14` vs `16`) and gives false confidence if used as a regression check | Update `evaluate.py` in Phase 1 to read `checkpoint["input_dim"]` (matching `models/predict.py`) |
| **B-3** | **Dictionary-key mismatch in `ExplanationVisualizer`** | `explainability/explanation_visualizer.py` vs `gnn_explainer.py` | Fails if any backend endpoint attempts to reuse `ExplanationVisualizer.create_text_summary()` or plots | Do not use `ExplanationVisualizer` in FastAPI JSON routes; return `FraudGNNExplainer` dicts directly to Recharts, and align keys if visualizer is kept |
| **B-4** | **Broken package import in `preprocessing/cleaning.py`** | `preprocessing/cleaning.py:40` | `import preprocessing.cleaning` raises `ModuleNotFoundError: No module named 'data_loader'` | Fix import to `from preprocessing.data_loader import DataLoader` if `preprocessing/` is ever imported from root |

---

## 2. Data-Loss & Model-Integrity Risks

| ID | Risk | Source | Severity | Mitigation Strategy |
| :--- | :--- | :--- | :--- | :--- |
| **D-1** | **Unprotected overwrite of `dataset/processed.csv`** | `Upload_Data.py:566-576` | **High** | Any upload saved as `processed.csv` permanently destroys the 85.67 MB / 590,540-row dataset, even if `TransactionID` or the 14 required GAT features are missing. **Mitigation:** Require explicit `confirm_overwrite=true`, validate required columns, and create `.bak` before replacing |
| **D-2** | **Schema divergence between `saved_models/fraud_gat_model.pt` and `processed.csv` / `preprocessing/`** | `fraud_gat_model.pt` (`14` features) vs `processed.csv` (`18` numeric features) vs `preprocessing/feature_engineering.py` (different column names) | **High** | Re-training `train_processed_dataset()` or regenerating `processed.csv` via `preprocessing/` would silently change `input_dim` and feature names. **Mitigation:** Strictly do NOT retrain or overwrite `fraud_gat_model.pt` or `processed.csv`; read `feature_columns` dynamically from the checkpoint (`load_gat_checkpoint`) |
| **D-3** | **Unsafe checkpoint deserialization (`weights_only=False` / `pickle.load`)** | `utils/gnn_pipeline.py:274,286`, `models/evaluate.py:112`, `models/predict.py:111`, `graph/graph_utils.py:1040` | **Medium** | Arbitrary code execution if untrusted `.pt`/`.gpickle` files are loaded; `models/evaluate.py` & `predict.py` may also fail under PyTorch 2.6+ default `weights_only=True`. **Mitigation:** Restrict checkpoint/graph loading strictly to server-controlled `saved_models/` and `outputs/` paths (never accept uploaded `.pt` files) |
| **D-4** | **Git exclusion misconfiguration** | `.gitignore:1, 225` | **Medium** | Wrapping ````gitignore` backticks invalidate ignore rules; initializing Git without fixing this could accidentally stage 1.3 GB+ of CSVs or `.pt` binaries | Fix `.gitignore` fences in Phase 1 before committing |

---

## 3. ML Behavior & Consistency Risks

| ID | Risk | Details | Mitigation Strategy |
| :--- | :--- | :--- | :--- |
| **M-1** | **Transductive graph sampling variance** | `Fraud_Prediction.py` & `Explainability.py` build a fresh `sample_from_dataframe(df, sample_size=1200/400, extra_ids=[tid])` per request. Because GAT predictions depend on graph neighbors, changing `df` slice or `extra_ids` shifts neighbor aggregation and slightly alters probabilities | Preserve exact `sample_from_dataframe(..., random_state=42)` parameters (`nrows=20000`, `sample_size=1200` / `400`) in FastAPI services so Next.js predictions match Streamlit 1:1 |
| **M-2** | **Silent 1,500-row batch truncation** | `Fraud_Prediction.py:495-550` lets users slide up to `10,000` rows, then silently truncates to `1,500` rows | Surface the `1,500`-row cap clearly in the Next.js slider/UI and return `{requested_count, scored_count}` in `/api/predict/batch` |
| **M-3** | **Silent `NaN` zero-fill & missing column checks** | `dataframe_to_pyg` fills `NaN` with `0.0` before `StandardScaler`; custom uploaded CSVs lacking any of the 14 `feature_columns` raise `ValueError` (`Missing feature columns`) | Catch `ValueError` cleanly in FastAPI (`400 Bad Request`) and display actionable missing-column messages in `/predict` and `/explain` |

---

## 4. Performance, Scalability & Concurrency Risks

| ID | Risk | Impact | Mitigation Strategy |
| :--- | :--- | :--- | :--- |
| **P-1** | **Repeated 85.67 MB CSV & model disk loads** | Currently `EDA.py`, `Fraud_Prediction.py`, `Graph_Visualization.py`, and `Explainability.py` read 20k–30k CSV rows and reload `fraud_gat_model.pt` on every interaction | Cache the loaded `GATFraudDetector` + `StandardScaler` in `backend/state.py` at FastAPI startup, and cache bounded CSV DataFrames in memory with invalidation on `POST /api/datasets/save` |
| **P-2** | **CPU-bound `GNNExplainer` & `batch` scoring blocking FastAPI** | `GNNExplainer` (50 epochs) and PyTorch forward passes run synchronously on CPU (`torch 2.15.0+cpu`), which would stall FastAPI's asyncio loop if placed inside `async def` handlers | Define ML/EDA/graph routes as regular `def` functions (AnyIO threadpool) and add loading skeletons + request timeouts on the frontend |
| **P-3** | **`O(k²)` clique blowup in `Graph_Visualization.py`** | Inline loop creates complete cliques for large entity groups (unlike `FraudGraphBuilder`'s `max_group_size=30` star cap), stalling `spring_layout`/`kamada_kawai_layout` and `<canvas>` rendering | Use `FraudGraphBuilder`'s star-hub cap (`max_group_size=30`) or enforce a max-edges threshold in `graph_service.py` and surface a truncation badge in `/graph` |
| **P-4** | **Correlation matrix & large DataFrames over JSON** | Sending 20,000 raw rows to Next.js would freeze the browser | Aggregate all histograms, quantiles, correlations, and top-N tables on the FastAPI backend; paginate/search `TransactionID`s server-side |

---

## 5. Frontend Technology & Parity Risks

| ID | Risk | Details | Mitigation Strategy |
| :--- | :--- | :--- | :--- |
| **F-1** | **`react-force-graph-2d` SSR crash in Next.js** | `react-force-graph-2d` accesses `window` and HTML5 Canvas at import time, causing Next.js Server Component / SSR build errors | Always wrap `ForceGraph2D` in a `"use client"` component loaded via `next/dynamic(() => import(...), { ssr: false })` |
| **F-2** | **Recharts lacks native BoxPlot & Heatmap** | `EDA.py` uses Plotly `px.box` (`TransactionAmt` vs `isFraud`) and `px.imshow` (50×50 correlation matrix), which Recharts does not provide out of the box | Render box-plot quantiles (`min, q1, median, q3, max`) via a custom SVG/Recharts `ComposedChart` summary, and render the correlation matrix via a responsive CSS/SVG `HeatmapGrid` with hover tooltips |
| **F-3** | **Explainability pre-click vs post-click UI confusion** | `Explainability.py` displays raw feature values and node degrees under headings `"Important Features"` / `"Important Nodes"` before GNNExplainer runs, and its download button exports raw values | Separate **Local Graph Inspection** from **GNNExplainer Results** in `/explain` tabs, and allow exporting GNNExplainer feature importance (and raw features if desired) |
| **F-4** | **Python version compatibility for FastAPI + PyG** | System Python `3.14`/`3.15` are incompatible with existing PyG environment; project `.venv` uses Python `3.11.18` | Run `uvicorn` inside the existing `.venv` (Python `3.11.18`) |
