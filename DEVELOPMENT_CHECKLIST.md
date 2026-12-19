# FinGuard AI — Master Development & Audit Checklist

> **Single Source of Truth:** Consolidates project audit findings, implemented fixes, verified test evidence, browser QA results, and submission readiness. Historical migration tracking also resides in [`docs/migration/MIGRATION_CHECKLIST.md`](docs/migration/MIGRATION_CHECKLIST.md). Permanent AI coding rules live in [`AGENT.md`](AGENT.md).

---

## A. Project Overview

- **Product Name:** FinGuard AI — AI-Powered Fraud Detection & Graph Intelligence Platform
- **Technology Stack:**
  - **Frontend (`frontend/`):** Next.js `15.5.29` (App Router, Turbopack), React `19.1.0`, TypeScript `^5`, Tailwind CSS `^4`, shadcn/ui (`@base-ui/react ^1.9.0`, `shadcn ^4.24.1`), Lucide React `^1.90.0`, Framer Motion `^15.0.2`, Recharts `^3.11.3`, `react-force-graph-2d` `^1.29.3`, Vitest `^5.1.2`, Testing Library, Playwright Core (`playwright-core ^1.66.0`)
  - **Backend (`backend/`):** Python `3.11.18`, FastAPI `0.167.0`, Uvicorn `0.56.0`, Pydantic `2.14.4`, `python-multipart 0.0.34`, pytest `9.2.0`, httpx `0.29.0`
  - **ML / Graph (`models/`, `graph/`, `explainability/`, `utils/`):** PyTorch, PyTorch Geometric (`GATFraudDetector`, `GNNExplainer`), NetworkX, Pandas, NumPy, scikit-learn (`StandardScaler`)
  - **Legacy UI (`app.py`, `streamlit_pages/`):** Streamlit + Plotly (preserved alongside Next.js UI)
- **Current Development Status:** Verified end-to-end across all 6 Next.js routes, 18 FastAPI endpoints, ML/GNN inference & explainability modules, automated backend pytest (`13/13`), frontend Vitest (`15/15`), production build (`10/10` routes), and headless Google Chrome Playwright E2E + responsive QA (`3 viewports x 6 routes` + `6` E2E workflows, `0` errors).
- **Updated Date:** 2026-12-19

---

## B. Phase-wise Status

Legend: `[x]` Fully implemented and verified · `[~]` Partially implemented/scoped · `[ ]` Not implemented · `[!]` Broken or failing verification

- [x] **Phase 1 — FastAPI Backend (`backend/`):** Lifespan GAT preload, LRU DataFrame cache, streaming 200 MB upload limiter, redacted HTTP `500` error handler, canonical node ID serialization, 18 working REST endpoints, and `11/11` passing pytest checks.
- [x] **Phase 2 — Frontend Foundation & SaaS Redesign (`frontend/`):** Next.js App Router shell (`AppShell`, collapsible `Sidebar`, `MobileSidebar`, `Header`, `SystemReadinessDialog`), Obsidian-Slate dark design system (`#080c14` / `#0f1624` / `#2dd4bf`), `Inter` + `JetBrains Mono` typography, `MotionConfig reducedMotion="user"`, typed `apiClient`, `useBackendStatus`, and live data-driven `/` Risk Command Center (`OverviewDashboard`).
- [x] **Phase 3 — Dataset Upload (`/upload`):** Drag-and-drop CSV upload, client & server validation, XHR byte progress, `409` overwrite confirmation, `.bak` backups, live dataset registry, preview, schema, missingness, numeric summary, and Vitest + Playwright verification.
- [~] **Phase 4 — EDA Analytics (`/eda`):** All backend EDA charts, Fraud Balance, `TransactionAmt`/`TransactionDT` distributions, Missingness, Dtypes, Cardinality, Feature Explorer, and Pearson Correlation Heatmap verified in Vitest/Playwright (`0` overflow, `0` errors). Marked `[~]` only because EDA runs on bounded `sample_rows <= 100,000` slices without backend date-range filters and `processed.csv` has `0` raw string categorical columns (`*_freq` encoded).
- [~] **Phase 5 — Fraud Prediction (`/prediction`):** Single lookup, 14-feature custom scoring, batch slice (`1..1500`) + full CSV export, and ad-hoc CSV batch upload + full-row CSV export all verified end-to-end. Marked `[~]` solely because `utils/config.py` defines only binary `FRAUD_THRESHOLD = 0.50` (no Medium Risk tier) and predictions are stateless (no database persistence).
- [x] **Phase 6 — Graph Explorer (`/graph`):** Interactive `react-force-graph-2d` canvas (`spring`, `circular`, `kamada_kawai`, `shell`), canonical node/link IDs (`BUG-12` resolved), zoom/pan/fit/reset controls, node search/focus, fraud filter, Selected Node inspector, fraud-ring/hub/component tables, CSV export, and live Chrome canvas verification.
- [~] **Phase 7 — Explainability (`/explainability`):** GNNExplainer feature/edge/neighbor attributions, local subgraph, `TransactionID` mappings, selectable sample size (`200`/`400`/`800`/`1200`), provenance summary, and CSV/JSON export verified live in Chrome. Marked `[~]` only because `GNNExplainer` masks output unsigned magnitudes (`0..1`) without signed `+`/`-` directionality.
- [x] **Phase 8 — Final Integration & QA:** `npx tsc --noEmit`, `npm run lint`, `npm test` (`15/15`), `npm run build` (`10/10` routes), `pytest` (`11/11`), `models/evaluate.py`, `preprocessing/cleaning.py`, and headless Chrome `playwright-core` E2E + responsive QA (`375px`, `768px`, `1280px`) all passed cleanly.

---

## C. Feature-level Checklist

| Phase | Feature | Status | Relevant Files | API Endpoints | Verification Evidence | Known Notes |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| P1 | Lifespan Model & Slice Caching | `[x]` | `backend/main.py`, `backend/core/state.py` | `GET /api/health` | `test_health_endpoint`; live `gat` (`14`D, `4` heads) | — |
| P1 | Safe Error Redaction | `[x]` | `backend/core/exceptions.py` | Global handlers | `test_http_500_redacts_internal_exception_details` PASS | Server logs preserve tracebacks |
| P2 | App Shell, Nav & Responsive Drawer | `[x]` | `Sidebar.tsx`, `MobileSidebar.tsx`, `Header.tsx` | `GET /api/health`, `/api/datasets` | Playwright Chrome `375px`/`768px`/`1280px` (`0` overflow, drawer nav OK) | — |
| P3 | Streaming CSV Upload & Overwrite Guard | `[x]` | `UploadWorkspace.tsx`, `upload_utils.py`, `dataset_service.py` | `POST /api/datasets/upload`, `GET /api/datasets` | `11/11` pytest (`413`, `409`, `400` GAT schema) + Vitest (`6/6`) + Chrome E2E | Single `.bak` backup slot |
| P4 | EDA Overview, Distributions & Heatmap | `[x]` | `EdaWorkspace.tsx`, `Eda*Section.tsx`, `eda_service.py` | `GET /api/eda/*` | `test_eda_endpoints` + Chrome E2E all 4 EDA tabs | Sampled slice (`<= 100k`); no date filter |
| P5 | Single, Custom & Batch GAT Scoring | `[x]` | `SinglePredictionPanel.tsx`, `BatchPredictionPanel.tsx`, `prediction_service.py` | `POST /api/predict/single`, `/custom`, `/batch`, `/batch/upload`, `/export` | Pytest + Chrome E2E (Single + Custom + Batch) + full-column upload CSV export | Binary threshold `0.50`; stateless |
| P6 | Interactive Graph Explorer Canvas | `[x]` | `ForceGraphCanvas*.tsx`, `GraphWorkspace.tsx`, `graph_service.py`, `serializers.py` | `GET /api/graph/network`, `/export` | Pytest (`link_ids ⊆ node_ids`) + Chrome `<canvas>` + zoom/fit (`0` page errors) | Limit `10..500` nodes; group cap `30` |
| P7 | GNNExplainer Subgraph & Reports | `[x]` | `ExplainabilityWorkspace.tsx`, `ExplainSummaryCard.tsx`, `explain_service.py` | `POST /api/explain` | Pytest + Chrome E2E (`Generate GNN Explanation` + provenance + canvas) | Non-negative `node_mask` (`0..1`) |
| P8 | Standalone CLI ML / Preprocessing Scripts | `[x]` | `models/evaluate.py`, `preprocessing/cleaning.py` | CLI scripts | `python models/evaluate.py` (`14`D schema PASS); `preprocessing.cleaning` import PASS | Dummy eval uses synthetic graph; real data not modified |

---

## D. Bugs and Issues (Resolution Tracker)

| ID | Issue | Severity | Affected Area | Resolution Implemented | Status |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `BUG-01` | `requirements.txt` omitted FastAPI backend & pytest deps | High | `requirements.txt` | Added `fastapi`, `uvicorn`, `pydantic`, `python-multipart`, `pytest`, `httpx` compatible with `.venv` (`0.167.0`, `0.56.0`, etc.) | `[x]` Fixed & verified |
| `BUG-02` | Missing frontend unit tests & unverified browser/responsive QA | High | `frontend/` | Added Vitest + Testing Library (`15/15` pass) & Playwright Chrome `e2e/browser-qa.mjs` (`3` viewports x `6` routes + interactive flows pass) | `[x]` Fixed & verified |
| `BUG-03` | `models/evaluate.py` failed (`16`D dummy vs `14`D checkpoint + `torch.load`) | Medium | `models/evaluate.py` | Updated `load_model` (`weights_only=False` + checkpoint `input_dim`) and aligned `create_dummy_data(input_dim=expected_dim)`; ran cleanly from root | `[x]` Fixed & verified |
| `BUG-04` | `preprocessing/cleaning.py:40` broken `DataLoader` import from root | Medium | `preprocessing/cleaning.py` | Added package-safe `from preprocessing.data_loader import DataLoader` with fallback; verified import cleanly | `[x]` Fixed & verified |
| `BUG-05` | Upload endpoints buffered entire payload before `MAX_UPLOAD_BYTES` check | Medium | `upload_utils.py`, `dataset_service.py`, `prediction_service.py` | Implemented `read_upload_bytes_limited()` 1 MB chunked reader aborting immediately with `413 FILE_TOO_LARGE` | `[x]` Fixed & verified |
| `BUG-06` | Sampling variance between `/prediction` (`1200`) & `/explainability` (`400`) | Medium | `ExplainabilityWorkspace.tsx`, `ExplainSummaryCard.tsx` | Added user-selectable sample size (`200`, `400`, `800`, `1200`) & deterministic seed/divergence disclosure in provenance UI | `[x]` Fixed & verified |
| `BUG-07` | Unhandled HTTP 500 response exposed `str(exc)` in `details` | Medium | `backend/core/exceptions.py` | Changed `500` handler client `details` to `None` while retaining full server logging; verified via pytest | `[x]` Fixed & verified |
| `BUG-08` | Outdated `API_DOCUMENTATION.md` & `API_DESIGN.md` draft route drift | Medium | `docs/technical-audit/API_DOCUMENTATION.md`, `docs/migration/API_DESIGN.md` | Marked audit doc historical and synced `API_DESIGN.md` to all 18 implemented FastAPI endpoints & schemas | `[x]` Fixed & verified |
| `BUG-09` | Unused frontend packages & 2 `npm audit` vulnerabilities | Low | `frontend/package.json`, `package-lock.json` | Uninstalled unused `react-hook-form`, `@hookform/resolvers`, `zod`; documented remaining `next@15.5.29 -> postcss` advisories (fix requires major `next@16.5.1`) | `[~]` Partially resolved |
| `BUG-10` | `.gitignore` contained markdown fence lines (lines 1 & 225) | Low | `.gitignore` | Removed literal code-fence wrappers while keeping all ignore rules intact | `[x]` Fixed & verified |
| `BUG-11` | Ad-hoc CSV upload download omitted original source columns | Low | `prediction.py`, `prediction_service.py`, `api.ts`, `BatchPredictionPanel.tsx` | Added `POST /api/predict/batch/upload/export` returning full source CSV columns + predictions; verified via pytest | `[x]` Fixed & verified |
| `BUG-12` | NetworkX mixed `float`/`int` node IDs (`'2987002.0'` vs `'2987018'`) crashed `d3-force` in Chrome (`node not found: 2987018`) | High (caught in Chrome QA) | `serializers.py`, `graph_service.py`, `explain_service.py` | Added `canonical_node_id()` normalizing integer-valued floats before serialization; verified with pytest & `0`-error Playwright Chrome run | `[x]` Fixed & verified |

---

## E. Testing & QA Verification Ledger

| Check | Command | Expected Result | Actual Result | Status |
| :--- | :--- | :--- | :--- | :--- |
| TypeScript | `Push-Location frontend; npx tsc --noEmit` | Exit 0 | Exit 0 | **PASS** |
| ESLint | `Push-Location frontend; npm run lint` | Exit 0, clean | Exit 0 (`0` errors, `0` warnings) | **PASS** |
| Frontend Unit Tests | `Push-Location frontend; npm test` | All suites pass | `4 passed (4)`, `15 tests passed (15)` in `5.79s` | **PASS** |
| Production Build | `Push-Location frontend; npm run build` | `10/10` pages | Compiled in `7.4s`, `10/10` static pages (`237 kB` shared) | **PASS** |
| Backend Pytest | `.\.venv\Scripts\python.exe -m pytest backend/tests/test_api.py -v` | All 13 tests pass | `13 passed, 2 warnings in 16.58s` | **PASS** |
| Standalone `evaluate.py` | `.\.venv\Scripts\python.exe models/evaluate.py` | Runs clean on `14`D checkpoint | Executed from root (`Node features: [100, 14]`, `Evaluation completed successfully.`) | **PASS** |
| Standalone `cleaning.py` | `.\.venv\Scripts\python.exe -c "import preprocessing.cleaning as c; print(c.DataLoader.__name__)"` | Imports cleanly | `CLEANING_IMPORT_OK: DataLoader` | **PASS** |
| Playwright Headless Chrome QA | `Push-Location frontend; node e2e/browser-qa.mjs` | `3` viewports x `6` routes + 6 workflows + downloads, `0` errors | `RESPONSIVE_LAYOUT_ALL_ROUTES_OK`, `WORKFLOW_1..6_OK`, `BROWSER_QA_CLEAN: 0 console errors, 0 page errors` (`1m 15s`) | **PASS** |
| npm Security Audit | `Push-Location frontend; npm audit --json` | Advisories inspected | `2` (`0` critical, `1` high, `1` moderate — transitive `next@15.5.29 -> postcss`, major `next@16.5.1` deferred) | **WARN** |

---

## F. Documentation Checklist

- [x] [`docs/FRONTEND_BACKEND_INTEGRATION_AUDIT.md`](docs/FRONTEND_BACKEND_INTEGRATION_AUDIT.md) — End-to-end frontend/backend integration audit and post-fix status matrix
- [x] [`docs/FINAL_INTEGRATION_REPORT.md`](docs/FINAL_INTEGRATION_REPORT.md) — Complete 15-section integration & QA report
- [x] [`docs/UNUSED_FILES_AUDIT.md`](docs/UNUSED_FILES_AUDIT.md) — Complete 212-file repository unused-code, asset, and dependency classification
- [x] [`docs/CLEANUP_REPORT.md`](docs/CLEANUP_REPORT.md) — Safe cleanup report with post-cleanup verification ledger
- [x] [`AGENT.md`](AGENT.md) — Created permanent project & agent engineering rules with exact protected paths
- [x] [`DEVELOPMENT_CHECKLIST.md`](DEVELOPMENT_CHECKLIST.md) — Consolidated master source of truth
- [x] [`docs/migration/API_DESIGN.md`](docs/migration/API_DESIGN.md) — Synced to all 18 implemented FastAPI endpoints
- [x] [`docs/technical-audit/API_DOCUMENTATION.md`](docs/technical-audit/API_DOCUMENTATION.md) — Marked clearly as historical pre-migration snapshot
- [x] [`docs/migration/FRONTEND_SETUP.md`](docs/migration/FRONTEND_SETUP.md), [`frontend/README.md`](frontend/README.md), [`README.md`](README.md), [`docs/migration/MIGRATION_CHECKLIST.md`](docs/migration/MIGRATION_CHECKLIST.md) — Updated and consistent

---

## G. Final Submission Readiness

- **Verdict: READY FOR FINAL SUBMISSION**
- **Reason:** All critical, high, and medium engineering, security, ML schema, documentation, and browser/responsive QA items identified during the repository audit (`BUG-01` through `BUG-08`, `BUG-10`, `BUG-11`, plus `BUG-12` caught and fixed during live Google Chrome testing) are resolved and verified via executed unit, integration, build, and live headless Chrome tests.
- **Remaining Transparent Limitations:**
  1. `frontend` `npm audit` retains `2` transitive advisories in `next@15.5.29 -> postcss` (upgrading to Next 16 is a major version change deferred intentionally).
  2. Risk classification uses the model's documented binary threshold (`FRAUD_THRESHOLD = 0.50`); GNNExplainer masks provide unsigned magnitudes (`0..1`); EDA queries inspect up to `100,000` sampled rows (`processed.csv` uses numeric `*_freq` encoding).
