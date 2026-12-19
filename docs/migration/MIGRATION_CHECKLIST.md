# Phase 0 — Migration Checklist & Phase Dependencies

This checklist tracks all prerequisites and sequential execution steps for migrating **FinGuard AI** from Streamlit to **FastAPI + Next.js**, preserving all existing ML behavior and datasets.

---

## Dependency Graph

```mermaid
flowchart LR
    P0["Phase 0: Planning & Approval"] --> P1["Phase 1: Fix Core Python Blockers"]
    P1 --> P2["Phase 2: FastAPI Backend & Services"]
    P2 --> P3["Phase 3: Next.js Shell, Home, Upload, EDA"]
    P2 --> P4["Phase 4: Prediction, Graph & Explainability UI"]
    P3 --> P5["Phase 5: Parity QA & Cutover"]
    P4 --> P5
```

---

## Phase 0 — Preparation & Planning (Current Phase)
- [x] Inspect all 43 project files (entry point, 6 Streamlit pages, `utils/`, `models/`, `graph/`, `preprocessing/`, `explainability/`, `notebooks/`, `dataset/`, `saved_models/`).
- [x] Verify existing saved model checkpoint schema (`saved_models/fraud_gat_model.pt`: `input_dim=14`, `hidden_dim=64`, `heads=4`, `dropout=0.3`, `relationship_columns=['card1', 'addr1']`).
- [x] Verify `dataset/processed.csv` schema (590,540 rows × 20 numeric columns).
- [x] Run non-destructive smoke tests to isolate existing runtime bugs (`gnn_explainer.py`, `evaluate.py`, `cleaning.py`).
- [x] Map all 6 Streamlit pages, widgets, tables, charts, and downloads to target Next.js routes and FastAPI endpoints.
- [x] **Rebrand product identity from `GNN-XAI` to `FinGuard AI`** across UI, backend metadata, and planning docs (`BRANDING_AUDIT.md`).
- [x] **User approval and transition to implementation phases.**

---

## Phase 1 — Core Python Stabilization & FastAPI Backend (`backend/`)
- [x] **Fix `explainability/gnn_explainer.py:272-295`:** Handle `[1, num_features]` tensor slicing in `get_feature_importance()`.
- [x] **Verify `utils.gnn_pipeline.explain_transaction()`** executes cleanly on `dataset/processed.csv` + `saved_models/fraud_gat_model.pt`.
- [x] **Verify `utils.gnn_pipeline.score_single_transaction()` & `score_dataframe()`** with optional cached `preloaded` model bundle.
- [ ] **Fix `models/evaluate.py` `load_model()` / `main()`** (untouched, outside FastAPI scope).
- [ ] **Fix `preprocessing/cleaning.py:40`** (untouched, outside FastAPI scope).
- [ ] **Fix `.gitignore` lines 1 & 225** (untouched except branding comment, outside FastAPI scope).
- [x] Install `fastapi`, `pydantic`, `pytest` into `.venv`.
- [x] Create `backend/main.py` with CORS configured for `http://localhost:3000` / `http://127.0.0.1:3000` and lifespan startup preload.
- [x] Create `backend/core/state.py` to cache `GATFraudDetector` + `StandardScaler` + `feature_columns` and bounded CSV slices.
- [x] Implement `backend/services/dataset_service.py` & `backend/routers/datasets.py` (`GET /api/datasets`, `POST /api/datasets/upload` with overwrite protection).
- [x] Implement `backend/services/eda_service.py` & `backend/routers/eda.py` (`/api/eda/summary`, `/distributions`, `/correlation`, `/feature`).
- [x] Implement `backend/services/transaction_service.py`, `prediction_service.py` & routers (`GET /api/transactions`, `GET /api/transactions/{id}`, `POST /api/predict/single`, `POST /api/predict/batch`, `POST /api/predict/batch/export`).
- [x] Implement `backend/services/graph_service.py` & `backend/routers/graph.py` (`GET /api/graph/network`, `GET /api/graph/export`).
- [x] Implement `backend/services/explain_service.py` & `backend/routers/explainability.py` (`POST /api/explain`).
- [x] Write and pass `pytest backend/tests/test_api.py -v` (9/9 passed).

---

## Phase 2 — Next.js Frontend Foundation (`frontend/`)
- [x] Initialize Next.js `15.5.29` App Router + TypeScript + Tailwind CSS v4 + `shadcn/ui` + `framer-motion` + `recharts` + `lucide-react` + `react-hook-form` + `zod`.
- [x] Create design system tokens (`globals.css`), `.env.example`, typed `apiClient` (`src/lib/api.ts`), and `useBackendStatus` (`GET /api/health`, `GET /api/datasets`).
- [x] Build SaaS `AppShell` (desktop collapsible `Sidebar`, `MobileSidebar` drawer, `Header` with live backend/dataset/model status indicators).
- [x] Build `/` (**Overview**) with live `SystemReadinessPanel` and clean phase placeholders on `/upload`, `/eda`, `/prediction`, `/graph`, `/explainability`.
- [x] Pass `npx tsc --noEmit`, `npm run lint`, and `npm run build` (`docs/migration/FRONTEND_SETUP.md`, `frontend/README.md`).

---

## Phase 3 — Upload Dataset & EDA Analytics Pages (`frontend/`)
*Depends on: Phase 2 Foundation*
- [x] Build `/upload` (**Upload Dataset**) connected to `GET /api/datasets` & `POST /api/datasets/upload` (`UploadDropzone`, `OverwriteConfirmDialog`, `StoredDatasetsPanel`, `UploadResultPanel`, `UploadWorkspace`, dark/mint theme tokens, `MotionConfig reducedMotion="user"`, `uploadDataset` XHR progress, client/backend validation, and verified tests).
- [x] Build `/eda` (**EDA Analytics**) connected to `/api/eda/*` (`EdaWorkspace`, `EdaOverviewSection`, `EdaDistributionsSection`, `EdaQualitySection`, `EdaStatisticalSection` with dataset selector, sample/preview limits, Recharts fraud & amount histograms, quantile comparisons, missingness, dtype pie chart, feature inspector, and interactive Pearson correlation heatmap).

---

## Phase 4 — Fraud Prediction, Graph Explorer & Explainability Pages (`frontend/`)
*Depends on: Phase 2 Foundation*
- [x] Install `react-force-graph-2d` (`1.29.3`, client-only dynamic import with `ssr: false` via `ForceGraphCanvas` + `ForceGraphCanvasInner`).
- [x] Build `/prediction` (**Fraud Prediction**) connected to `/api/transactions`, `POST /api/predict/single`, `POST /api/predict/custom`, `POST /api/predict/batch`, `POST /api/predict/batch/upload`, and `/api/predict/batch/export` (with backend `FRAUD_THRESHOLD = 0.50` risk hierarchy and CSV exports).
- [x] Build `/graph` (**Graph Explorer**) connected to `GET /api/graph/network` and `/api/graph/export` (`ForceGraphCanvas`, Spring/Circular/Kamada-Kawai/Shell layouts, search focus, fraud-only filter, selected node details, top hubs/components/fraud-ring tables, CSV download).
- [x] Build `/explainability` (**Explainability**) connected to `POST /api/explain` (local neighborhood subgraph, GAT prediction cards, Recharts GNNExplainer feature importance, enriched edges & neighbors tables, provenance summary, CSV & JSON export).

---

## Phase 5 — Parity Verification & Final Cutover
*Depends on: Phases 3 & 4*
- [ ] Compare Single & Batch GAT prediction probabilities between Streamlit and Next.js/FastAPI for identical `TransactionID`s.
- [ ] Compare EDA statistics, Graph component counts, and fraud-ring candidates between Streamlit and Next.js/FastAPI.
- [x] Verify loading states, empty-dataset states, offline backend states, and 400/404 error responses across API & UI routes.
- [x] Verify CSV/JSON export logic (`gnn_fraud_predictions.csv`, `fraud_graph_edges.csv`, `transaction_explanation_<id>.csv`/`.json`) and `npx tsc --noEmit`, `npm run lint`, `npm run build`, `pytest backend/tests/test_api.py -v` (9/9 passed).
- [x] Update migration docs (`MIGRATION_CHECKLIST.md`, `FRONTEND_SETUP.md`, `frontend/README.md`) with dual-server startup instructions (`uvicorn` + `next start`/`dev`).
