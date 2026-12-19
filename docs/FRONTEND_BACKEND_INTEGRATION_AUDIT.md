# FinGuard AI — Frontend-Backend Integration Audit

**Audit Date:** 2026-12-19  
**Scope:** Complete end-to-end inspection of `frontend/`, `backend/`, `models/`, `graph/`, `explainability/`, `preprocessing/`, `utils/`, and verification suites.  
**Rule:** Statuses reflect directly observed source code and runtime behavior prior to Phase 4 remediation (`COMPLETED`, `PARTIALLY IMPLEMENTED`, `NOT IMPLEMENTED`, `BLOCKED`, `NEEDS VERIFICATION`).

---

## 1. Executive Summary

FinGuard AI already has a functional FastAPI backend (`18` REST endpoints across `7` routers) backed by the real 14-feature `GATFraudDetector` checkpoint (`saved_models/fraud_gat_model.pt`), `FraudGraphBuilder` (`card1`, `addr1`), `GNNExplainer`, and `dataset/processed.csv`. However, a line-by-line audit of the current frontend (`frontend/src/`) revealed several **integration gaps, disconnected UI controls, stale-state bugs, and orphaned components** that occurred after a landing-page/header redesign:

1. **Dashboard (`/`) is disconnected from the backend:** `frontend/src/app/page.tsx` renders `HomeLanding.tsx`, which makes zero API calls and shows zero live transaction/fraud statistics, while `OverviewDashboard.tsx` (707 lines, fully wired to `/api/eda/summary`, `/api/eda/distributions`, `/api/transactions`, `/api/health`) is orphaned and unreachable.
2. **Navigation on inner pages is broken:** `Header.tsx` only shows homepage anchor links (`#tools`, `#workflow`, `#about`) on `/` and only a single `Home` pill on all 5 workspace pages (`/prediction`, `/upload`, `/eda`, `/graph`, `/explainability`), hiding the mobile menu button on non-home pages (`Header.tsx:131`). `MobileSidebar.tsx` also lacks links to the 5 workspace pages, and `/eda` ("Payment Insights") is not linked from `HomeLanding.tsx`'s tools grid.
3. **Selected dataset is not shared across pages:** `PredictionWorkspace`, `EdaWorkspace`, `GraphWorkspace`, and `ExplainabilityWorkspace` each keep isolated local `selectedDataset` state defaulting to `processed.csv`. `StoredDatasetsPanel` and `UploadResultPanel` link to `/eda` and `/prediction` without `?dataset=...`.
4. **Graph Explorer (`/graph`) gaps:** Selecting a node only displays 4 summary attributes (`id`, `is_fraud`, `degree`, `entity_value`) without fetching full transaction details (`GET /api/transactions/{id}`). `card1` and `addr1` cannot be combined together (`card1+addr1`, matching `RELATIONSHIP_COLUMNS` in `utils/config.py`). Suspicious Group / All Group table rows have no click handler, and `Zoom to Match` searches `graph.nodes` instead of `visibleGraph.nodes` when `"Fraud-linked only"` is active.
5. **Prediction (`/prediction`) stale-state & download edge cases:** Changing the selected dataset does not clear previous `SinglePredictionPanel` or `BatchPredictionPanel` results. Switching `BatchPredictionPanel` from `"dataset"` to `"upload"` leaves the old result rendered while `"Download Results CSV"` silently does nothing (`batchFile === null`). Filtered-empty batch tables show no empty-state message. `PredictionResultCard` lacks a single-result export and does not pass `sample_graph_size` to `/explainability`.
6. **Explainability (`/explainability`) selection bugs:** Clicking a node in `Related Payments Map` updates `selectedTxId` without triggering `runExplanation(id)`. If a neighbor transaction ID is outside the top 40 `txRows` options, `<select id="explain-tx-select">` snaps visually to the first option instead of showing the selected ID. Switching datasets does not clear stale `explainResult`.
7. **Backend HTTP 500 error detail leakage:** `backend/core/state.py:63` (`DATASET_READ_ERROR`) and `backend/services/explain_service.py:157` (`EXPLANATION_FAILED`) include raw `{exc}` strings in HTTP 500 JSON responses instead of logging server-side only.
8. **Stale E2E test suite (`frontend/e2e/browser-qa.mjs`):** References old UI copy/selectors (`"Insights"` in mobile drawer, `/Spot risky payments/i`, `"Why This Decision Was Made"`) and does not verify file downloads, graph node transaction details, cross-page dataset persistence, or browser back/forward navigation.

---

## 2. Feature-Wise Status Matrix (Initial Audit Baseline)

| Feature | Frontend | Backend | Integration | Test Status |
|---|---|---|---|---|
| Manual Fraud Check | COMPLETED | COMPLETED | PARTIALLY IMPLEMENTED | NEEDS VERIFICATION |
| CSV Upload | COMPLETED | COMPLETED | PARTIALLY IMPLEMENTED | COMPLETED |
| Dataset Selection | PARTIALLY IMPLEMENTED | COMPLETED | PARTIALLY IMPLEMENTED | NEEDS VERIFICATION |
| Explainability | PARTIALLY IMPLEMENTED | COMPLETED | PARTIALLY IMPLEMENTED | NEEDS VERIFICATION |
| Payment Graph | PARTIALLY IMPLEMENTED | PARTIALLY IMPLEMENTED | PARTIALLY IMPLEMENTED | NEEDS VERIFICATION |
| Reports & Downloads | PARTIALLY IMPLEMENTED | COMPLETED | PARTIALLY IMPLEMENTED | NEEDS VERIFICATION |
| Dashboard | NOT IMPLEMENTED | COMPLETED | NOT IMPLEMENTED | NOT IMPLEMENTED |
| Navigation | PARTIALLY IMPLEMENTED | COMPLETED | PARTIALLY IMPLEMENTED | NOT IMPLEMENTED |

---

## 3. Detailed Gap Inventory (10 Audit Categories)

### 3.1 UI Elements with No Event Handler / Dead Actions
- `GraphAnalyticsPanels.tsx` (`Suspicious Groups` & `All Groups` tables): Rows have no `onClick` handler to focus/select a representative node in the graph (unlike `Most Connected`).
- `BatchPredictionPanel.tsx`: Clicking `"Download Results CSV"` after switching `sourceMode` from `"dataset"` to `"upload"` before selecting a file silently does nothing (`else if (batchFile)` evaluates false).

### 3.2 Forms & Controls with Submission / State Issues
- `ExplainabilityWorkspace.tsx`: `<select id="explain-tx-select">` drops the selected neighbor ID visually whenever the neighbor is not in the first 40 rows of `txRows`.
- `SinglePredictionPanel.tsx` & `BatchPredictionPanel.tsx` & `ExplainabilityWorkspace.tsx`: Changing `selectedDataset` leaves stale results from the previous dataset on screen.
- `GraphWorkspace.tsx`: `searchMatches` computes against `graph.nodes` instead of `visibleGraph.nodes`, allowing `"Zoom to Match"` to target a hidden node when `"Fraud-linked only"` is enabled.

### 3.3 Missing or Incorrectly Mapped API Calls
- `HomeLanding.tsx` (`/`): Does not call `GET /api/health`, `GET /api/eda/summary`, `GET /api/eda/distributions`, or `GET /api/transactions`.
- `GraphWorkspace.tsx`: Does not call `GET /api/transactions/{id}` when a node is selected to display full transaction details (`TransactionAmt`, `TransactionDT`, `card1`, `addr1`, etc.).
- `StoredDatasetsPanel.tsx` & `UploadResultPanel.tsx`: Links to `/eda` and `/prediction` omit `?dataset=<name>`.
- `PredictionResultCard.tsx`: Deep-link to `/explainability` omits `&sample_size=<n>`.

### 3.4 Backend Capabilities Not Exposed in Frontend
- `utils/config.py` defines `RELATIONSHIP_COLUMNS = ["card1", "addr1"]` (used by GAT inference), and `FraudGraphBuilder` supports multi-column graphs, but `/api/graph/network` and `GraphWorkspace` only offered single-column selection (`card1` OR `addr1`), not combined `card1+addr1`.
- `POST /api/predict/single` supports `row_index` selector (backend API capability used via `transaction_id` in UI; `row_index` is intentionally omitted in UI in favor of `TransactionID` search/picker).
- `SinglePredictionPanel` custom mode exposes the 14 trained GAT input features; `card1` is a graph-link column defaulted to `0.0` on the backend (`prediction_service.py:155`) because the checkpoint's `feature_columns` is strictly 14D.

### 3.5 Static / Decorative Elements vs Live Data
- `HomeLanding.tsx`: Displays only static product copy and illustrative step mockups (`₹2,450`, `Payment #101`, `Payment #102` inside the "How It Works" visual cards) with no live backend telemetry card/section.
- `OverviewDashboard.tsx` and `Sidebar.tsx`: Dead/orphaned files not rendered by `page.tsx` or `AppShell.tsx`.

### 3.6 Downloads & Exports Audit
- `BatchPredictionPanel.tsx`: `"Download Results CSV"` -> `POST /api/predict/batch/export` (`gnn_fraud_predictions.csv`) and `POST /api/predict/batch/upload/export` (`gnn_batch_upload_predictions.csv`). Works when state matches `sourceMode`, broken when switching to `upload` with stale `result`.
- `GraphWorkspace.tsx`: `"Download Links CSV"` -> `GET /api/graph/export` (`fraud_graph_edges.csv`). Works, returns `Source,Target,Relationship`.
- `ExplainabilityWorkspace.tsx`: `"Download Report (CSV)"` -> `transaction_explanation_<id>.csv` and `"Download Data (JSON)"` -> `transaction_explanation_<id>.json`. Client-side generation from real `ExplainResponse`.
- `PredictionResultCard.tsx`: Single-payment predictions have no download button yet.

### 3.7 Security & Data Integrity Findings
- ML pipeline (`saved_models/fraud_gat_model.pt`, `utils/gnn_pipeline.py`, `FRAUD_THRESHOLD = 0.50`, 14-feature order) is intact and does NOT pass `isFraud` as a model input (`FEATURE_EXCLUDE = {"TransactionID", "isFraud"}`).
- `GNNExplainer` outputs unsigned attribution magnitudes (`0..1`) and UI accurately describes them without fabricating polarity.
- **Minor issue:** `backend/core/state.py:63` and `backend/services/explain_service.py:157` expose `{exc}` in HTTP `500` error messages.

---

## 4. Post-Remediation Verified Status Matrix (Phase 4–6)

Updated after completing Phase 4 fixes and executing `pytest` (`13/13`), `vitest` (`15/15`), `tsc --noEmit`, `eslint`, `next build` (`10/10`), and live Google Chrome Playwright E2E + responsive QA (`3` viewports × `6` routes + `6` E2E workflows, `0` console/page errors):

| Feature | Frontend | Backend | Integration | Test Status |
|---|---|---|---|---|
| Manual Fraud Check | COMPLETED | COMPLETED | COMPLETED | COMPLETED |
| CSV Upload | COMPLETED | COMPLETED | COMPLETED | COMPLETED |
| Dataset Selection | COMPLETED | COMPLETED | COMPLETED | COMPLETED |
| Explainability | COMPLETED | COMPLETED | COMPLETED | COMPLETED |
| Payment Graph | COMPLETED | COMPLETED | COMPLETED | COMPLETED |
| Reports & Downloads | COMPLETED | COMPLETED | COMPLETED | COMPLETED |
| Dashboard | COMPLETED | COMPLETED | COMPLETED | COMPLETED |
| Navigation | COMPLETED | COMPLETED | COMPLETED | COMPLETED |

*Note:* All 8 features now have verified end-to-end frontend-backend integration. See [`docs/FINAL_INTEGRATION_REPORT.md`](FINAL_INTEGRATION_REPORT.md) for exact command evidence, scoped limitations (binary `0.50` threshold, unsigned GNNExplainer magnitudes, stateless predictions, bounded slices), and regression test counts.
