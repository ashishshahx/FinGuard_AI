# FinGuard AI — Final End-to-End Integration Report

**Date:** 2026-12-19  
**Role:** Senior Full-Stack Engineer, Backend Architect & QA Engineer  
**Scope:** End-to-end audit, frontend-backend integration, bug remediation, data integrity & security verification, automated testing, and live Google Chrome QA.

---

## 1. Initial Project Condition

At the start of the audit:
- **Backend (`backend/`)** exposed 18 FastAPI endpoints across 7 routers (`health`, `datasets`, `eda`, `transactions`, `prediction`, `graph`, `explainability`) backed by the 14-feature `GATFraudDetector` checkpoint (`saved_models/fraud_gat_model.pt`), `FraudGraphBuilder`, `GraphUtils`, `FraudGNNExplainer`, and `dataset/processed.csv` (`590,540` rows × `20` columns).
- **Frontend (`frontend/`)** had undergone a light purple/indigo redesign of `/`, `Header.tsx`, and `CheckFraudModal.tsx`, which left `HomeLanding.tsx` disconnected from backend APIs, orphaned `OverviewDashboard.tsx` and `Sidebar.tsx`, stripped workspace links from `Header.tsx` and `MobileSidebar.tsx`, and broke several selectors in `frontend/e2e/browser-qa.mjs`.
- **Database:** No relational/ORM database exists in the project; persistence is file-based (`dataset/*.csv` with `.bak` backup, `saved_models/fraud_gat_model.pt`, `outputs/graphs/transaction_graph.gpickle`) with in-memory LRU slice caching (`AppState`).

---

## 2. Frontend Audit Findings

1. **Dashboard (`/`):** `HomeLanding.tsx` displayed static product copy and illustrative step cards (`₹2,450`, `Payment #101`, `Payment #102`) with zero backend API calls, and omitted `/eda` from the `TOOLS` card grid.
2. **Navigation (`Header.tsx`, `MobileSidebar.tsx`):** Inner routes (`/prediction`, `/upload`, `/eda`, `/graph`, `/explainability`) only rendered a single `Home` pill on desktop and hid the mobile menu button (`isHomePage &&`). `MobileSidebar.tsx` only contained homepage hash anchors.
3. **Cross-Page Dataset Consistency:** Each page maintained independent `selectedDataset` state defaulting to `processed.csv`. `StoredDatasetsPanel` and `UploadResultPanel` omitted `?dataset=` query parameters in links.
4. **Payment Fraud Detection (`/prediction`):** Changing datasets did not clear stale single or batch prediction results; switching `BatchPredictionPanel` from `dataset` to `upload` left stale results visible with a silent no-op download button; filtered-empty batch tables rendered no empty-state row; `PredictionResultCard` lacked a single-result download and did not forward `sample_graph_size` to `/explainability`.
5. **Payment Connections (`/graph`):** Node selection displayed only 4 basic fields without fetching transaction details (`GET /api/transactions/{id}`); `card1` and `addr1` could not be viewed together (`card1+addr1`); `Suspicious Groups` and `All Groups` table rows had no click action; `searchMatches` searched `graph.nodes` instead of `visibleGraph.nodes`.
6. **Explainability (`/explainability`):** Clicking a graph node updated `selectedTxId` without running `runExplanation`; `<select id="explain-tx-select">` lacked a fallback `<option>` when a neighbor ID fell outside the first 40 loaded rows; switching datasets did not reset `explainResult` or `entityColumn`.

---

## 3. Backend Audit Findings

1. **HTTP 500 Detail Redaction Gaps:** `backend/core/state.py:63` (`DATASET_READ_ERROR`) and `backend/services/explain_service.py:157` (`EXPLANATION_FAILED`) interpolated raw `{exc}` into HTTP `500` JSON responses instead of logging server-side only.
2. **Combined Graph Entity Mode:** `backend/services/graph_service.py` restricted `/api/graph/network` and `/api/graph/export` to one relationship column at a time, even though `FraudGraphBuilder` and `utils/config.py` (`RELATIONSHIP_COLUMNS = ["card1", "addr1"]`) natively use `card1` and `addr1` together.
3. **Component Representative Node:** `ComponentSummaryItem` and `FraudRingCandidate` lacked a `sample_node_id` field for interactive UI focus when clicking a group row.
4. **Database / ORM:** Not applicable — FinGuard AI uses file-based CSV datasets (`ALLOWED_DATASETS = ("processed.csv", "uploaded_data.csv")`) and `.pt` checkpoints without an external database.

---

## 4. Features Successfully Connected

- **Dashboard (`/`):** Live Workspace Overview section (`#live-overview`) wired to `GET /api/health`, `GET /api/datasets`, `GET /api/eda/summary`, and `GET /api/transactions` with active dataset switcher, real transaction/fraud counts, GAT readiness card, and sample transaction action links (`Check Risk`, `Why Flagged`).
- **Navigation (`Header.tsx`, `MobileSidebar.tsx`):** Full 6-route navigation bar on inner workspace pages, mobile hamburger button enabled on all routes, and `/eda` ("Payment Insights") added to the `/` tools grid.
- **Session Dataset Synchronization (`useBackendStatus.tsx`):** Shared `selectedDataset` persisted in `sessionStorage` (`finguard_selected_dataset`) and synced across `/`, `/upload`, `/eda`, `/prediction`, `/graph`, and `/explainability` with `?dataset=` URL support.
- **Upload (`/upload`):** Saving a file updates shared `selectedDataset` and `datasets`; `StoredDatasetsPanel` and `UploadResultPanel` pass `?dataset=` to `/eda` and `/prediction`.
- **Payment Fraud Detection (`/prediction`):** Single lookup, 14-feature manual custom form, batch slice (`1..1500`), ad-hoc CSV batch upload, full CSV exports, and single-result JSON download (`fraud_prediction_<id>.json`).
- **Payment Connections (`/graph`):** Combined `card1+addr1` option, live `GET /api/transactions/{id}` details in the `Selected Payment` inspector, clickable `Suspicious Groups` and `All Groups` rows, visibility-aware search, and `fraud_graph_edges.csv` export.
- **Explainability (`/explainability`):** `POST /api/explain` wired with neighbor-safe dropdown options, graph-click re-explanation, `?sample_size=` parity from `/prediction`, and CSV/JSON report downloads.

---

## 5. Missing Features Discovered

1. Live backend telemetry on `/` (`HomeLanding.tsx`).
2. Multi-page navigation links on non-home pages (`Header.tsx`, `MobileSidebar.tsx`).
3. Cross-page selected dataset synchronization (`sessionStorage` + `?dataset=` links).
4. Transaction detail lookup in Graph Explorer's `Selected Payment` panel.
5. Combined `card1+addr1` graph construction endpoint option.
6. Interactive click-to-focus on Graph `Suspicious Groups` / `All Groups` tables.
7. Single-prediction JSON export on `PredictionResultCard.tsx`.

---

## 6. Features Implemented or Repaired

| Area | Change Summary | Files Modified |
|---|---|---|
| Backend Safety & Graph | Redacted `{exc}` in 500 JSON responses; added `card1+addr1` and `sample_node_id` | `backend/core/state.py`, `backend/services/explain_service.py`, `backend/schemas/graph.py`, `backend/services/graph_service.py` |
| Shared State & Nav | Added `sessionStorage`-backed `selectedDataset`; enabled full route nav in `Header` & `MobileSidebar` | `frontend/src/hooks/useBackendStatus.tsx`, `frontend/src/components/layout/Header.tsx`, `frontend/src/components/layout/MobileSidebar.tsx` |
| Dashboard (`/`) | Connected `#live-overview` to `/api/health`, `/api/eda/summary`, `/api/transactions`; added `/eda` tool card | `frontend/src/components/overview/HomeLanding.tsx` |
| Upload & EDA | Synced dataset selection & `?dataset=` links across `UploadWorkspace`, `StoredDatasetsPanel`, `UploadResultPanel`, `EdaWorkspace` | `UploadWorkspace.tsx`, `StoredDatasetsPanel.tsx`, `UploadResultPanel.tsx`, `EdaWorkspace.tsx`, `app/eda/page.tsx` |
| Prediction | Cleared stale results on dataset/mode change; added empty-filter state, `Download JSON`, and `?sample_size=` parity | `PredictionWorkspace.tsx`, `SinglePredictionPanel.tsx`, `BatchPredictionPanel.tsx`, `PredictionResultCard.tsx` |
| Graph (`/graph`) | Added `card1+addr1` label, `getTransactionDetail` inspector, clickable groups, `visibleGraph` search, `<Suspense>` | `app/graph/page.tsx`, `GraphWorkspace.tsx`, `GraphAnalyticsPanels.tsx`, `feature-labels.ts`, `types/api.ts` |
| Explainability | Synced dataset & `?sample_size=`, fixed neighbor `<option>` desync, click-to-explain on canvas, dataset-switch reset | `ExplainabilityWorkspace.tsx` |

---

## 7. Features Still Incomplete / Scoped Limitations

1. **Binary Classification Threshold:** `utils/config.py` defines a single binary cutoff `FRAUD_THRESHOLD = 0.50` (`Low Risk` vs. `High Risk`); no intermediate Medium Risk tier exists by design.
2. **Unsigned GNNExplainer Attributions:** `GNNExplainer` masks produce non-negative importance magnitudes (`0..1`) without `+`/`-` directional polarity.
3. **Stateless Predictions (No Database):** Single and batch predictions are returned on demand and exportable via CSV/JSON rather than persisted in a database.
4. **Bounded Slices:** Backend reads bounded slices (`DEFAULT_PREDICT_ROWS = 20,000`, `DEFAULT_GRAPH_ROWS = 30,000`, `MAX_EDA_ROWS = 100,000`, `MAX_BATCH_PREDICT_ROWS = 1,500`) to keep CPU latency interactive on `processed.csv` (`590,540` rows).
5. **Custom Manual Form `card1` Context:** The 14-feature manual form submits the exact 14 `feature_columns` required by `fraud_gat_model.pt`; `card1` is not in those 14 model features and defaults to `0.0` in `predict_custom_features`.
6. **Orphaned Legacy Migration Components:** `OverviewDashboard.tsx` and `Sidebar.tsx` remain on disk as unused reference files after the active `HomeLanding.tsx` + `Header.tsx` shell was adopted.

---

## 8. Bugs Identified and Fixed

1. **Silent no-op CSV export in `BatchPredictionPanel.tsx`** when switching `sourceMode` from `dataset` to `upload` with stale `result` -> fixed by clearing `result` on `dataset` or `sourceMode` change.
2. **Dropdown desync in `ExplainabilityWorkspace.tsx`** when selecting a neighbor ID not in the first 40 `txRows` -> fixed by rendering a fallback `<option>` for `selectedTxId`.
3. **Stale prediction/explanation/node state on dataset change** across `SinglePredictionPanel`, `BatchPredictionPanel`, `GraphWorkspace`, and `ExplainabilityWorkspace` -> fixed via cleanup effects.
4. **`Zoom to Match` targeting hidden nodes** when `"Fraud-linked only"` was active in `GraphWorkspace.tsx` -> fixed by computing `searchMatches` from `visibleGraph.nodes`.
5. **HTTP 500 raw exception leakage** in `state.py` and `explain_service.py` -> fixed with server-side `logger.exception` and redacted client messages.
6. **Missing mobile menu button on inner routes** (`Header.tsx:131`) -> fixed by rendering the drawer toggle across all routes.
7. **Stale Playwright selectors in `frontend/e2e/browser-qa.mjs`** -> updated and expanded to verify all 6 routes, 3 viewports, downloads, graph node details, and back/forward navigation.

---

## 9. API Integration Details

All 18 FastAPI endpoints were verified against frontend clients (`frontend/src/lib/api.ts`) and pytest (`backend/tests/test_api.py`):
- `GET /api/health`, `GET /api/datasets`, `POST /api/datasets/upload`
- `GET /api/eda/summary`, `GET /api/eda/distributions`, `GET /api/eda/correlation`, `GET /api/eda/feature`
- `GET /api/transactions`, `GET /api/transactions/{transaction_id}`
- `POST /api/predict/single`, `POST /api/predict/custom`, `POST /api/predict/batch`, `POST /api/predict/batch/export`, `POST /api/predict/batch/upload`, `POST /api/predict/batch/upload/export`
- `GET /api/graph/network` (now supporting `card1+addr1` alongside single columns), `GET /api/graph/export`
- `POST /api/explain`

---

## 10. Database Integration Details

FinGuard AI does not use a SQL/NoSQL database. Data persistence relies on:
- `dataset/processed.csv` (read-only primary dataset) and optional `dataset/uploaded_data.csv` (with `.bak` overwrite backups).
- `saved_models/fraud_gat_model.pt` (read-only preloaded PyTorch GAT checkpoint).
- `AppState` (`backend/core/state.py`) thread-safe LRU DataFrame slice cache (`max_cached_frames=6`) invalidated on dataset overwrite.
- Browser `sessionStorage` (`finguard_selected_dataset`) for cross-page dataset persistence.

---

## 11. ML Pipeline Verification

- Verified `saved_models/fraud_gat_model.pt` loads with `input_dim=14`, `hidden_dim=64`, `heads=4`, `dropout=0.3`, `relationship_columns=['card1', 'addr1']`, and `FRAUD_THRESHOLD = 0.50`.
- Confirmed `FEATURE_EXCLUDE = {"TransactionID", "isFraud"}` in `utils/gnn_pipeline.py` ensures target labels are never passed as model inputs.
- Confirmed `models/evaluate.py` (`evaluate=0`) and `preprocessing/cleaning.py` (`cleaning=0`) execute/import cleanly without modifying saved artifacts or datasets.

---

## 12. Testing Performed

1. **Backend Pytest Suite:** `.\.venv\Scripts\python.exe -m pytest backend/tests/test_api.py -v` (includes isolated `tmp_path` test for saving `uploaded_data.csv` and querying it across EDA, Predict, Graph, and Explain, plus HTTP 500 redaction and `card1+addr1` tests).
2. **Frontend TypeScript, Lint, Unit Tests, Production Build:** `npx tsc --noEmit`, `npm run lint`, `npm test` (Vitest), and `npm run build` (`next build --turbopack`).
3. **Standalone ML/Preprocessing Verification:** `.\.venv\Scripts\python.exe models/evaluate.py` and `preprocessing.cleaning` import check.
4. **Live Google Chrome Playwright E2E & Responsive QA:** `node e2e/browser-qa.mjs` executed against live `uvicorn` (port `8011`) and `next dev` (port `3011`) covering 3 viewports (`375px`, `768px`, `1280px`) × 6 routes, mobile drawer navigation, header/back/forward navigation, dashboard live stats, CSV preview/validation, single + custom 14-feature + batch prediction, graph `card1+addr1` + node transaction details, explainability, and all CSV/JSON downloads with file content assertions.

---

## 13. Test Results with Actual Pass/Fail Counts

| Suite / Check | Result | Pass / Fail Counts |
|---|---|---|
| Backend Pytest (`backend/tests/test_api.py`) | **PASS** | **13 passed, 0 failed** (`8.98s`) |
| Frontend TypeScript (`npx tsc --noEmit`) | **PASS** | **0 errors** |
| Frontend ESLint (`npm run lint`) | **PASS** | **0 errors, 0 warnings** |
| Frontend Vitest (`npm test`) | **PASS** | **4 files passed, 15 tests passed, 0 failed** (`3.76s`) |
| Frontend Production Build (`npm run build`) | **PASS** | **10/10 static pages built** (`5.2s` compile) |
| Chrome Playwright E2E + Responsive QA (`npm run qa:browser`) | **PASS** | **3×6 responsive checks + 6 E2E workflows passed; 0 console errors, 0 page errors** (`58s`) |
| Standalone `models/evaluate.py` & `preprocessing/cleaning.py` | **PASS** | **2/2 passed** (`exit 0`) |

---

## 14. Remaining Limitations

- In offline/restricted network sandboxes without outbound internet access to `fonts.googleapis.com`, `next build` cannot download Google Fonts (`Inter`, `JetBrains Mono`) unless built with network access or cached fonts (verified building cleanly with `build=0` outside the network-blocked sandbox).
- Automated E2E upload test exercises `save_as="none"` in browser against live `dataset/` to obey the protected-dataset rule (`AGENT.md` C.2), while `save_as="uploaded_data.csv"` end-to-end persistence across all modules is verified in an isolated `tmp_path` pytest (`test_saved_uploaded_dataset_accessible_across_modules`).
- `npm audit` on `frontend/` retains 2 transitive `next@15.5.29 -> postcss` advisories documented in `DEVELOPMENT_CHECKLIST.md` (`BUG-09`).

---

## 15. Final Integration Status

- **Status:** **INTEGRATED & VERIFIED**
- Every visible interactive feature across all 6 FinGuard AI routes (`/`, `/prediction`, `/upload`, `/eda`, `/graph`, `/explainability`) is connected to its real FastAPI/Python ML/GNN backend implementation, verified end-to-end in Google Chrome and automated test suites, with transparent documentation of bounded-slice and model-design constraints.
