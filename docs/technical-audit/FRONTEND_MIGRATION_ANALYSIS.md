# Frontend Migration Feasibility Analysis (Streamlit → Next.js / React)

**Target Frontend Stack:** Next.js, React, TypeScript, Tailwind CSS, shadcn/ui, Framer Motion, Recharts (+ graph visualization library for network views).

---

## 1. Executive Feasibility Verdict

**Feasibility: High (Straightforward Architecture Split), Moderate Effort.**  
The project's core ML/graph inference logic in `utils/gnn_pipeline.py`, `models/`, `graph/`, and `explainability/` is **already decoupled from Streamlit**—there are zero `import streamlit` statements outside `app.py` and `streamlit_pages/`. However, **no HTTP API currently exists**, and significant pandas/NetworkX analytics currently live directly inside `EDA.py`, `Upload_Data.py`, `Graph_Visualization.py`, and `Explainability.py`.

---

## 2. Direct Answers to Migration Questions

### Q1. Can the existing backend remain unchanged?
**Partially.**
- **Can stay mostly unchanged:** `models/gat_model.py`, `models/gcn_model.py`, `models/graphsage_model.py`, `models/predict.py`, `models/train.py`, `graph/graph_builder.py`, `graph/graph_utils.py`, `utils/gnn_pipeline.py`, `utils/config.py`.
- **Must be fixed or wrapped:**
  1. `explainability/gnn_explainer.py` line 320 (`get_feature_importance()` tensor `.item()` bug) must be fixed so explainability works.
  2. Business logic currently embedded inside `streamlit_pages/EDA.py`, `Upload_Data.py`, and `Graph_Visualization.py` (CSV validation, EDA aggregations, Plotly-free graph JSON serialization) must be extracted into Python service functions.
  3. A thin API layer (e.g., **FastAPI + Uvicorn**) must be added in front of these Python modules.

### Q2. Are APIs already available?
**No.** There are zero REST, GraphQL, or WebSocket APIs for the ML/data layer. Streamlit communicates over its own internal protocol directly with Python scripts.

### Q3. Which backend functions are tightly coupled with Streamlit?
- **Inside `utils/`, `models/`, `graph/`, `explainability/`, `preprocessing/`:** **None.** All 20 core Python modules have zero Streamlit imports.
- **Inside `streamlit_pages/` (UI + logic mixed together):**
  - `Upload_Data.py`: CSV parsing, schema validation, missingness summary, numeric `.describe()`, disk persistence (`uploaded_data.csv` / `processed.csv`).
  - `EDA.py`: Dataset sampling (`nrows`), fraud class distribution, missing value ranking, dtype distribution, numeric histogram binning, top-20 categorical counts, correlation matrix (first 50 numeric cols), `TransactionAmt` box/hist stats, `TransactionDT` histogram, high cardinality table.
  - `Graph_Visualization.py`: Inline `nx.Graph` construction, layout coordinate calculation (`spring_layout`, `circular_layout`, `kamada_kawai_layout`, `shell_layout`), degree ranking, connected components, fraud-ring candidate detection (`len >= 3 and fraud >= 1`), edge CSV export.
  - `Explainability.py`: Local single-entity subgraph construction and raw feature table formatting.

### Q4. Which features need new APIs?
All interactive screens need new JSON/multipart HTTP endpoints (recommended via FastAPI):
1. `GET /api/health` (model & dataset readiness)
2. `GET /api/datasets` & `POST /api/datasets/upload` (file upload, validation, metadata)
3. `GET /api/eda/overview`, `/api/eda/distributions`, `/api/eda/correlation` (aggregated JSON for Recharts instead of sending raw 20,000-row CSVs to the browser)
4. `GET /api/transactions` & `GET /api/transactions/{id}` (paginated transaction browser / search)
5. `POST /api/predict/single` & `POST /api/predict/batch` (wrapping `utils.gnn_pipeline`)
6. `GET /api/graph/network` (nodes with `x, y` or raw topology, edges, component stats, fraud-ring candidates)
7. `POST /api/explain` (wrapping `utils.gnn_pipeline.explain_transaction` + local neighborhood)

### Q5. Which UI features need complete recreation?
All 6 Streamlit pages must be recreated as Next.js App Router pages/components:
1. **App Shell & Navigation:** Collapsible SaaS sidebar, header, model/dataset status indicators (replacing `app.py`).
2. **Overview / Dashboard Home:** Modern SaaS overview & workflow visualization (replacing `Home.py`).
3. **Dataset Upload & Schema Validator:** Drag-and-drop CSV upload, validation badges, preview table, missing-value table (replacing `Upload_Data.py` using `shadcn/ui` Table + Dropzone).
4. **EDA Analytics Views:** Bar, pie, histogram, box-plot/quantile summary, correlation heatmap (replacing `EDA.py` Plotly Express charts using **Recharts**; note Recharts does not have a built-in native boxplot/heatmap like Plotly, so boxplots can use custom bars/whiskers or summary cards and heatmaps can use a Tailwind grid or `@nivo/heatmap` / Plotly if full parity is needed).
5. **Fraud Prediction Console:** Single transaction lookup + probability gauge/cards, batch scoring runner, results table, CSV export (replacing `Fraud_Prediction.py`).
6. **Interactive Fraud Ring Graph Explorer:** Note that **Recharts does NOT support force-directed network graphs**. Replace `plotly.graph_objects` network scatter plots in `Graph_Visualization.py` and `Explainability.py` with a dedicated React graph library such as **`react-force-graph-2d`**, **`@xyflow/react` (React Flow)**, **`cytoscape`**, or **`sigma.js`**.
7. **Explainability Drawer / Page:** Feature importance bar chart (Recharts), important edges/neighbors table, local subgraph highlighting (replacing `Explainability.py`).

### Q6. What changes are needed in project structure?
Recommended monorepo layout keeping existing ML modules intact:

```text
Fraud-GNN/
├── backend/                    # New FastAPI service layer
│   ├── main.py                 # FastAPI app, CORS, lifespan model cache
│   ├── routers/                # datasets.py, eda.py, predict.py, graph.py, explain.py
│   ├── services/               # Extracted EDA/upload/graph services
│   └── schemas/                # Pydantic request/response models
├── frontend/                   # New Next.js + TypeScript + Tailwind + shadcn/ui app
│   ├── src/app/                # App Router pages (/, /upload, /eda, /predict, /graph, /explain)
│   ├── src/components/         # Reusable UI, Recharts, GraphCanvas
│   └── src/lib/api.ts          # Typed API client
├── models/                     # Existing (unchanged)
├── graph/                      # Existing (unchanged; reuse FraudGraphBuilder & GraphUtils)
├── explainability/             # Existing (fix gnn_explainer.py bug)
├── preprocessing/              # Existing (clean up or keep for offline batch)
├── utils/                      # Existing (gnn_pipeline.py, config.py)
├── dataset/                    # Existing CSVs
└── saved_models/               # Existing fraud_gat_model.pt
```

### Q7. What are the major migration risks?
1. **No In-Memory Model/Dataset Caching:** Currently `gnn_pipeline.py` reloads `fraud_gat_model.pt` and builds a fresh graph on every call; a FastAPI backend should cache the loaded model in app lifespan state (`@lru_cache` / `app.state`) and avoid re-reading `processed.csv` on every request.
2. **Broken XAI Backend:** `explain_transaction()` currently crashes (`RuntimeError` in `gnn_explainer.py:320`); migrating the UI without fixing this leaves the Explainability page broken.
3. **Long-Running Sync Requests:** `GNNExplainer` (50 epochs) and large batch scoring can block FastAPI's async event loop unless run in threadpool (`def` endpoints / `run_in_threadpool`) or background jobs.
4. **Graph Library Selection:** Recharts covers charts in `EDA.py`, but **cannot** render interactive network graphs from `Graph_Visualization.py` and `Explainability.py`—a separate graph visualization library must be chosen.
5. **Transductive Sampling Variance:** `sample_from_dataframe()` constructs a different 1,200-node random neighborhood if `df` changes, so identical `TransactionID`s may get slightly different probabilities depending on the sampled graph window unless the graph window/cache is stabilized.
6. **Dataset Overwrite & Missing Auth:** Exposing `Upload_Data.py`'s `Save as processed.csv` over HTTP without authentication or validation creates a data-corruption risk.

### Q8. What is the estimated migration complexity?
- **Overall Complexity:** **Medium** (roughly **1–2 weeks** for a single full-stack developer for full parity).
  - Backend FastAPI extraction & caching + bug fix: **Low–Medium** (~2–3 days).
  - Next.js + shadcn/ui + Tailwind + Framer Motion shell & Prediction/Upload/EDA pages: **Medium** (~3–4 days).
  - Interactive Graph & Explainability network views: **Medium–High** (~2–3 days).

### Q9. Which implementation approach is most suitable?
**Strangler / Side-by-Side API-First Approach:**
1. Keep the existing Streamlit app (`app.py`) untouched as a working reference.
2. Fix `explainability/gnn_explainer.py` and add a lightweight **FastAPI** backend (`backend/`) that imports `utils.gnn_pipeline`, `graph.graph_builder`, and `graph.graph_utils` directly, caching `processed.csv` (sampled/indexed) and `fraud_gat_model.pt` at startup.
3. Build `frontend/` in **Next.js (App Router) + TypeScript + Tailwind CSS + shadcn/ui**, using **Recharts** for EDA/feature-importance charts, **Framer Motion** for SaaS transitions, and **`react-force-graph-2d` or `@xyflow/react`** for the fraud-ring network graph.
4. Validate API responses against the existing Streamlit outputs before retiring `app.py`.
