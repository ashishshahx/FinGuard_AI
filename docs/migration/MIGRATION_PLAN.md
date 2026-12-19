# Phase 0 — Streamlit-to-Next.js Migration Plan

**Project:** FinGuard AI — AI-Powered Fraud Detection & Graph Intelligence Platform  
**Phase:** Phase 0 (Project Preparation & Migration Planning — No code modified)  
- **Official Product Name:** FinGuard AI (`An explainable Graph Neural Network platform for identifying suspicious transactions and potential fraud rings.`)
- **Target Stack:** Next.js (App Router) + React + TypeScript + Tailwind CSS + shadcn/ui + Framer Motion + Recharts + `react-force-graph-2d` (Frontend) | FastAPI + Uvicorn + Existing Python/PyTorch ML Modules (Backend)

---

## 1. Executive Summary & Architectural Strategy

The existing Streamlit application ([app.py](file:///c:/Users/Ashish/iashish/Our%20Project/Codes/Fraud-GNN/app.py) + 6 pages in `streamlit_pages/`) mixes UI rendering with pandas/NetworkX logic in `Upload_Data.py`, `EDA.py`, `Graph_Visualization.py`, and `Explainability.py`, while the core GNN inference/training/XAI pipeline in [utils/gnn_pipeline.py](file:///c:/Users/Ashish/iashish/Our%20Project/Codes/Fraud-GNN/utils/gnn_pipeline.py), `models/`, `graph/`, and `explainability/` is **already completely free of Streamlit imports**.

### Recommended Approach: Strangler / Side-by-Side Extraction
1. **Preserve Existing ML & Data Core:** Keep `models/gat_model.py`, `models/predict.py`, `graph/graph_builder.py`, `graph/graph_utils.py`, `utils/gnn_pipeline.py`, `dataset/processed.csv`, and `saved_models/fraud_gat_model.pt` intact without retraining or altering the GAT algorithm.
2. **Fix Prerequisite Runtime Bugs First:** Resolve the `GNNExplainer` tensor `.item()` crash (`explainability/gnn_explainer.py:320`), `ExplanationVisualizer` key mismatch (if reused), `preprocessing/cleaning.py` import path, and `models/evaluate.py` checkpoint dimension mismatch before wiring endpoints.
3. **Add a Thin FastAPI Service (`backend/`):** Expose clean JSON/CSV HTTP endpoints wrapping `utils/gnn_pipeline.py`, `FraudGraphBuilder`, `GraphUtils`, and extracted EDA/upload services, with in-memory caching for `fraud_gat_model.pt` and bounded dataset reads.
4. **Build the Next.js SaaS Frontend (`frontend/`):** Implement all 6 pages with parity to existing inputs, outputs, charts, network views, and CSV downloads—without adding databases, authentication, or unrequested features.
5. **Keep Streamlit Running During Migration:** Leave `app.py` and `streamlit_pages/` operational as a behavioral oracle until all Next.js views pass parity verification.

---

## 2. Proposed Repository Folder Structure

```text
Fraud-GNN/
├── app.py                              # Existing Streamlit entry (preserved until cutover)
├── streamlit_pages/                    # Existing Streamlit pages (preserved until cutover)
├── requirements.txt                    # Existing ML deps (plus backend/requirements.txt or merged later)
├── dataset/                            # Existing datasets (processed.csv, raw IEEE-CIS CSVs)
├── saved_models/
│   └── fraud_gat_model.pt              # Existing 14-feature GAT checkpoint (preserved, never overwritten)
├── models/                             # Existing PyTorch Geometric models (GAT, GCN, GraphSAGE)
├── graph/                              # Existing FraudGraphBuilder, GraphUtils, FraudGraphVisualizer
├── explainability/                     # Existing FraudGNNExplainer (fix line 320 bug), ExplanationVisualizer
├── preprocessing/                      # Existing offline preprocessing modules
├── utils/                              # Existing gnn_pipeline.py, config.py, helper.py, logger.py, metrics.py
├── notebooks/                          # Existing Jupyter notebooks
├── docs/
│   ├── technical-audit/                # Existing 12 Phase-0 audit docs
│   └── migration/                      # Phase-0 migration planning docs (this phase)
├── backend/                            # NEW: FastAPI + Uvicorn service layer
│   ├── __init__.py
│   ├── main.py                         # FastAPI app, CORS, lifespan startup cache, router registration
│   ├── config.py                       # Bridges utils/config.py paths & CORS/env settings
│   ├── state.py                        # In-memory cached GAT model, scaler, and bounded DataFrame loader
│   ├── schemas/                        # Pydantic v2 request & response models
│   │   ├── common.py
│   │   ├── datasets.py
│   │   ├── eda.py
│   │   ├── prediction.py
│   │   ├── graph.py
│   │   └── explainability.py
│   ├── services/                       # Pure-Python business logic extracted from Streamlit pages
│   │   ├── dataset_service.py          # Upload validation, CSV metadata, safe saving
│   │   ├── eda_service.py              # Summary, fraud stats, missingness, histograms, corr, box stats
│   │   ├── prediction_service.py       # Wraps utils.gnn_pipeline.score_single_transaction / score_dataframe
│   │   ├── graph_service.py            # Wraps FraudGraphBuilder / GraphUtils + react-force-graph JSON
│   │   └── explain_service.py          # Local subgraph + wraps utils.gnn_pipeline.explain_transaction
│   └── routers/                        # FastAPI APIRouter modules
│       ├── health.py
│       ├── datasets.py
│       ├── eda.py
│       ├── prediction.py
│       ├── graph.py
│       └── explainability.py
└── frontend/                           # NEW: Next.js App Router + TypeScript SaaS UI
    ├── package.json
    ├── next.config.ts
    ├── tsconfig.json
    ├── tailwind.config.ts              # (or Tailwind v4 CSS config matching shadcn/ui)
    ├── components.json                 # shadcn/ui configuration
    └── src/
        ├── app/
        │   ├── layout.tsx              # SaaS AppShell (Sidebar + Header + Motion/Theme)
        │   ├── page.tsx                # 1. Home / Overview (replaces Home.py)
        │   ├── upload/page.tsx         # 2. Upload Data (replaces Upload_Data.py)
        │   ├── eda/page.tsx            # 3. EDA Analytics (replaces EDA.py)
        │   ├── predict/page.tsx        # 4. Fraud Prediction (replaces Fraud_Prediction.py)
        │   ├── graph/page.tsx          # 5. Graph Visualization (replaces Graph_Visualization.py)
        │   └── explain/page.tsx        # 6. Explainability (replaces Explainability.py)
        ├── components/
        │   ├── layout/                 # AppSidebar, TopBar, StatusBadges
        │   ├── ui/                     # shadcn/ui primitives (Button, Card, Table, Select, Slider, etc.)
        │   ├── charts/                 # Recharts wrappers (Bar, Pie, Histogram, HeatmapGrid, BoxSummary)
        │   ├── graph/                  # ForceGraphCanvas (react-force-graph-2d, dynamic ssr: false)
        │   └── common/                 # MetricCard, DataTable, LoadingSkeleton, ErrorBanner
        ├── lib/
        │   ├── api.ts                  # Typed fetch client + CSV download helpers
        │   └── utils.ts                # cn() and formatting helpers
        └── types/
            └── api.ts                  # TypeScript interfaces mirroring Pydantic schemas
```

---

## 3. Complete Feature-to-Target Mapping (All 6 Streamlit Pages)

| Existing Streamlit Page | Existing Features, Inputs & Outputs | Target Next.js Route | Target Backend API(s) | Reusable Existing Python Code |
| :--- | :--- | :--- | :--- | :--- |
| **1. Home** (`Home.py`) | Project overview, problem cards (3), 11 objectives, workflow/graph/GNN/XAI diagrams, how-to-use guide, dataset summary | `/` (`src/app/page.tsx`) | `GET /api/health` (optional live model/dataset badge) | None (pure frontend presentation) |
| **2. Upload Data** (`Upload_Data.py`) | CSV upload (`st.file_uploader`), file size/name, row/col/null/dup metrics, preview slider (5–50), column metadata table, `TransactionID`/`isFraud` validation, fraud count/bar chart, top-30 missingness table, numeric summary `.describe().T`, Save (`uploaded_data.csv` / overwrite `processed.csv` with safety guard) | `/upload` (`src/app/upload/page.tsx`) | `GET /api/datasets`, `POST /api/datasets/inspect`, `POST /api/datasets/save` | None (extracted from `Upload_Data.py`) |
| **3. EDA** (`EDA.py`) | Dataset select (`processed.csv` / `uploaded_data.csv`), row limit (`1k–100k`), preview slider (`5–50`), overview metrics, fraud bar chart + imbalance warning (`<20%`), top-30 missingness table & bar chart, dtype pie chart, numeric feature selector + stats + 50-bin histogram, categorical top-20 bar chart, 50-col correlation heatmap, `TransactionAmt` stats + histogram + Fraud vs Non-Fraud box stats (10k sample), `TransactionDT` histogram, top-30 high-cardinality table, summary card | `/eda` (`src/app/eda/page.tsx`) | `GET /api/datasets`, `GET /api/eda/overview`, `GET /api/eda/numeric`, `GET /api/eda/categorical`, `GET /api/eda/correlation`, `GET /api/eda/transactions` | None (extracted from `EDA.py`) |
| **4. Fraud Prediction** (`Fraud_Prediction.py`) | Model readiness status, dataset select (`nrows=20k`), dataset info metrics, mode toggle (`Single` / `Multiple`), single `TransactionID` selector + row details + Predict button -> prediction/probabilities; batch slider (`1–10,000`, capped at `1,500`) + Run Batch -> label counts, top 50 scored rows, CSV download (`gnn_fraud_predictions.csv`), static GAT explanation | `/predict` (`src/app/predict/page.tsx`) | `GET /api/health`, `GET /api/transactions/ids`, `GET /api/transactions/{id}`, `POST /api/predict/single`, `POST /api/predict/batch`, `POST /api/predict/batch/export` | `utils/gnn_pipeline.py` (`load_gat_checkpoint`, `sample_from_dataframe`, `score_single_transaction`, `score_dataframe`), `models/gat_model.py`, `models/predict.py`, `graph/graph_builder.py` |
| **5. Graph Visualization** (`Graph_Visualization.py`) | Dataset select (`nrows=30k`), dataset metrics, entity column selector (from 18 candidate cols), sample size slider (`10–500`), graph stats (`nodes`, `edges`, `components`, `density`), fraud/non-fraud node counts, top-20 degree table, layout selector (Spring/Circular/Kamada-Kawai/Shell) + interactive network graph, top-30 connected components table, fraud ring candidates (`nodes>=3 & fraud>=1`), CSV download (`fraud_graph_edges.csv`), legend | `/graph` (`src/app/graph/page.tsx`) | `GET /api/graph/config`, `GET /api/graph/network`, `GET /api/graph/export` | `graph/graph_builder.py`, `graph/graph_utils.py` (for stats/components; preserve single-entity graph rule parity) |
| **6. Explainability** (`Explainability.py`) | Concept card, dataset select (`nrows=20k`), model status, `TransactionID` selector (first 500 unique) + details + ground-truth `isFraud` badge, relationship column selector (12 candidate cols), max local transactions slider (`5–100`), local graph stats & network visualization, raw feature values table, local node degrees table, local edges table, **Generate GNN Explanation** button -> GAT prediction + top-10 feature importance, edge importance, important neighbors, CSV download (`transaction_explanation.csv`) | `/explain` (`src/app/explain/page.tsx`) | `GET /api/transactions/ids`, `GET /api/explain/local-graph`, `POST /api/explain/gnn`, `GET /api/explain/export` | `utils/gnn_pipeline.py` (`explain_transaction`, `sample_from_dataframe`), `explainability/gnn_explainer.py` (after fixing line 320 bug) |

---

## 4. Phase-Wise Implementation Plan

| Phase | Scope & Key Activities | Dependencies | Exit Criteria |
| :--- | :--- | :--- | :--- |
| **Phase 0 (Current)** | Complete repo inspection, bug discovery, schema/model audit, API & frontend design, risk register | None | All 5 planning docs reviewed and approved by user |
| **Phase 1: Backend Bug Fixes & Prep** | Fix `gnn_explainer.py:320` tensor `.item()` bug, fix `preprocessing/cleaning.py` import, fix `models/evaluate.py` `input_dim` reading, align `ExplanationVisualizer` keys (or deprecate), fix `.gitignore` backtick fences, pin `requirements.txt` | Phase 0 approval | `explain_transaction()` and `score_single_transaction()` both pass smoke tests without errors |
| **Phase 2: FastAPI Backend & Services** | Scaffold `backend/`, implement `state.py` startup cache (`fraud_gat_model.pt` + cached CSV slices), extract services (`dataset`, `eda`, `prediction`, `graph`, `explain`), expose REST endpoints with Pydantic schemas & CORS, add `pytest` API tests | Phase 1 | Swagger `/docs` loads; all endpoints pass `pytest` and match Streamlit outputs |
| **Phase 3: Next.js Frontend Shell & Core Pages** | Scaffold `frontend/` (Next.js App Router, TS, Tailwind, shadcn/ui, Framer Motion), build SaaS layout + navigation, implement `/` (Home), `/upload` (Upload Data), `/eda` (EDA with Recharts) | Phase 2 (`/health`, `/datasets`, `/eda` APIs) | Pages render cleanly, upload/EDA match Streamlit numbers and charts |
| **Phase 4: Prediction, Graph & XAI Pages** | Implement `/predict` (single + batch + CSV download), `/graph` (`react-force-graph-2d` with `ssr: false`, layout/component/fraud-ring tables, CSV export), `/explain` (local graph + GNNExplainer feature/edge/neighbor charts & tables + export) | Phase 2 (`/predict`, `/graph`, `/explain` APIs) + Phase 3 | End-to-end prediction, interactive network graph, and GNNExplainer work in browser |
| **Phase 5: Parity Testing, Hardening & Cutover** | Side-by-side parity verification against Streamlit (`app.py`), error/loading state polish, README/runbook update, optional deprecation of Streamlit UI | Phase 3 & Phase 4 | Full verification checklist passes; zero regressions on ML outputs |
