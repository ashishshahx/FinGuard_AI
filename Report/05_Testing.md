# Chapter 5: Testing

## 5.1 Testing Objectives

Testing in FinGuard AI is aimed at verifying:

1. **Backend API & ML Integration Correctness:** Confirming that all REST endpoints validate inputs, enforce security/size guards, load the 14-feature GAT checkpoint, build valid graphs, and return schema-compliant JSON/CSV responses.
2. **Frontend Logic & Component Reliability:** Confirming CSV validation, RFC-4180 CSV export escaping, API error envelope parsing, and core React UI component rendering.
3. **End-to-End Browser Workflows & Responsive Layout:** Verifying interactive flows across all six routes on mobile (`375px`), tablet (`768px`), and desktop (`1280px`) viewports in headless Chromium.
4. **Honest Defect & Build Verification:** Executing all repository checks directly after codebase inspection and reporting exact observed pass/fail outcomes without altering or concealing failing checks.

---

## 5.2 Testing Strategy

| Test Level | Tool / Command | Scope Covered |
| :--- | :--- | :--- |
| **Backend Integration & API Testing** | `.\.venv\Scripts\python.exe -m pytest backend/tests/test_api.py -v` | FastAPI lifespan preload, 11 test functions covering health, datasets, CSV upload guards (`409`, `400`, `413`), EDA, transactions, single/custom/batch/upload predictions, graph network/export, GNNExplainer, and HTTP `500` redaction. |
| **Frontend Unit & Component Testing** | `npm test` (`vitest run` in `frontend/`) | 4 test suites (15 tests): `csv-export.test.ts`, `upload-validation.test.ts`, `api.test.ts`, and `components.test.tsx`. |
| **Static Type Checking & Linting** | `npx tsc --noEmit` and `npm run lint` (in `frontend/`) | TypeScript strict compilation and ESLint Next.js rules. |
| **Production Build Check** | `npm run build` (`next build --turbopack` in `frontend/`) | Production bundle compilation and Next.js type/lint validation gate. |
| **Browser E2E & Responsive QA** | `npm run qa:browser` (`frontend/e2e/browser-qa.mjs` via `playwright-core`) | Responsive overflow across 3 viewports × 6 routes, mobile menu drawer, and all 6 interactive user workflows in headless Google Chrome. |
| **Standalone ML Evaluation Script** | `.\.venv\Scripts\python.exe models/evaluate.py` | Checkpoint loading (`fraud_gat_model.pt`) and evaluation pipeline execution on synthetic 14-dimensional dummy graph data. |

---

## 5.3 Observed Verification Results Summary

All commands below were executed directly during this verification session:

| Check | Command | Observed Result | Status |
| :--- | :--- | :--- | :--- |
| **Backend Pytest Suite** | `.\.venv\Scripts\python.exe -m pytest backend/tests/test_api.py -v` | `11 passed, 2 warnings in 17.64s` (exit code `0`) | **PASS** |
| **Frontend Vitest Suite** | `npm test` (from `frontend/`) | `4 passed (4)`, `15 passed (15)` in `3.79s` (exit code `0`) | **PASS** |
| **Frontend ESLint** | `npm run lint` (from `frontend/`) | Exit code `0`; `0` errors, `1` warning (`ExplainabilityWorkspace.tsx:14` unused `Badge` import) | **PASS (with 1 warning)** |
| **Frontend TypeScript Check** | `npx tsc --noEmit` (from `frontend/`) | Exit code `1`; `3` `TS2339` errors in unused legacy files (`Sidebar.tsx:211,218` and `OverviewDashboard.tsx:546` referencing removed `stepNumber` on `NavRouteItem`) | **FAIL** |
| **Frontend Production Build** | `npm run build` (from `frontend/`) | Turbopack compiled in `7.6s`, then exited with code `1` during type validation on `./src/components/layout/Sidebar.tsx:211:18` | **FAIL** |
| **Playwright Chrome QA** | `SAVE_QA_SCREENSHOTS=1 npm run qa:browser` (against live Uvicorn `8001` + Next dev `3001`) | `RESPONSIVE_LAYOUT_ALL_ROUTES_OK` (3 viewports × 6 routes, zero overflow) and `WORKFLOW_1..6_OK` passed; failed final `pageErrors.length === 0` assertion (`QA_EXIT=1`) due to `2` RSC payload dev/prod mismatch errors on mobile reload caused by partial `.next` artifacts from the failed `npm run build` | **PARTIAL / FAIL** |
| **Standalone `models/evaluate.py`** | `.\.venv\Scripts\python.exe models/evaluate.py` | Exit code `0`; loaded 14D checkpoint and completed dummy evaluation (`100` nodes, `300` edges, `20` test mask nodes) | **PASS (Synthetic Smoke)** |

---

## 5.4 Structured Test Case Tables

### A. Backend API & Integration Test Cases (`backend/tests/test_api.py`)

| Test Case ID | Test Scenario | Input | Expected Result | Actual Result | Status |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **API-TC-01** | Health & model preload verification | `GET /api/health` | HTTP `200`, `status="ok"`, `processed.csv` available, `model_loaded=True`, `input_dim=14`, `14` `feature_columns` | Passed; returned `200`, `14`D GAT metadata verified | **PASS** |
| **API-TC-02** | Dataset registry listing | `GET /api/datasets` | HTTP `200`, `processed.csv` listed with `available=True` and `size_bytes > 0` | Passed (`85,668,080` bytes) | **PASS** |
| **API-TC-03** | CSV upload preview & overwrite protection | `POST /api/datasets/upload` with 2-row CSV (`save_as="none"`, then `save_as="processed.csv"` with `confirm_overwrite=false`, then `true`) | `200` on preview (`saved=False`); `409 OVERWRITE_CONFIRMATION_REQUIRED` without confirm; `400 INCOMPATIBLE_GAT_SCHEMA` on missing GAT columns | Passed all three assertions | **PASS** |
| **API-TC-04** | Upload rejects non-CSV and empty files | `notes.txt` (`text/plain`) and `0`-byte `empty.csv` | `400 INVALID_FILE_TYPE` and `400 EMPTY_FILE` | Passed | **PASS** |
| **API-TC-05** | EDA summary, distributions, correlation & feature lookup | `GET /api/eda/summary`, `/distributions`, `/correlation`, `/feature?column=TransactionAmt`, and `/feature?column=NONEXISTENT` (`sample_rows=1000`) | `200` with `1000` rows, `20` cols, `50` histogram bins, `10x10` matrix; `404` on nonexistent column | Passed | **PASS** |
| **API-TC-06** | Transaction pagination, search, detail & missing ID | `GET /api/transactions?page=1&page_size=10`, search, detail, and `999999999999` | `200` on valid list/search/detail; `404` on nonexistent ID | Passed | **PASS** |
| **API-TC-07** | Single, custom 14-feature, batch, CSV export & ad-hoc upload prediction | `POST /api/predict/single`, `/batch` (`50`), `/batch/export`, `/custom` (`14` features), `/batch/upload`, and 2-col invalid CSV | `200` with valid probabilities summing to `1.0`, CSV text, and `400 INCOMPATIBLE_GAT_SCHEMA` on 2-col upload | Passed | **PASS** |
| **API-TC-08** | Graph network generation & edge CSV export | `GET /api/graph/network?entity_column=card1&limit=100&layout=spring` and `/api/graph/export` | `200`, matching node/edge counts, all `links` endpoints in `nodes` set, valid CSV headers | Passed | **PASS** |
| **API-TC-09** | GNNExplainer endpoint execution | `POST /api/explain` (`entity_column="card1"`, `sample_size=200`, `top_k=5`) | `200`, valid label, `5` feature attributions, valid local subgraph nodes/links, `TransactionID`-mapped edges | Passed | **PASS** |
| **API-TC-10** | Batch upload CSV export & streaming `413` size guard | `POST /api/predict/batch/upload/export` + monkeypatched `MAX_UPLOAD_BYTES=64` on `/datasets/upload` & `/predict/batch/upload` | `200` CSV preserving original columns + predictions; `413 FILE_TOO_LARGE` on both endpoints | Passed | **PASS** |
| **API-TC-11** | Internal HTTP `500` exception redaction | Monkeypatched `list_datasets` raising `RuntimeError("SECRET_INTERNAL_TRACE_DO_NOT_EXPOSE")` on `GET /api/health` | `500 INTERNAL_SERVER_ERROR`, `details=None`, secret string absent from response body | Passed | **PASS** |

### B. Frontend Unit & Component Test Cases (`Vitest`)

| Test Case ID | Suite File | Test Scenario | Input | Expected Result | Actual Result | Status |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **FE-TC-01** | `csv-export.test.ts` | Standard CSV generation | 2 headers/rows | Standard header + 2 rows | Passed | **PASS** |
| **FE-TC-02** | `csv-export.test.ts` | RFC-4180 quote/comma/null escaping | `'hello, "world"'`, `null` | `'1,"hello, ""world""",'` | Passed | **PASS** |
| **FE-TC-03** | `upload-validation.test.ts` | Reject null, `.txt`, `0`-byte, `>200 MB` files; accept `.csv`/`.CSV`; format sizes | Mock `File` objects & sizes (`512`, `2048`, `5 MB`) | Appropriate validation booleans/messages and formatted units | Passed (6/6 tests) | **PASS** |
| **FE-TC-04** | `api.test.ts` | Parse FastAPI error envelope, map network failure & `AbortError` | Mocked `fetch` 404 JSON, `TypeError`, `AbortError` | `ApiError` with `code`, `isNetworkError=true`, `isTimeout=true` | Passed (3/3 tests) | **PASS** |
| **FE-TC-05** | `components.test.tsx` | Render `StatusIndicator`, `ErrorBanner` retry, `PredictionResultCard`, `KpiCard` & `SegmentedTabs` | Props & click events | Correct ARIA roles, `78.25%`, `0.50`, `/explainability` link, callbacks | Passed (4/4 tests) | **PASS** |

### C. Frontend Static Analysis, Build & Browser E2E Test Cases

| Test Case ID | Test Scenario | Input / Command | Expected Result | Actual Result | Status |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **QA-TC-01** | TypeScript strict typecheck | `npx tsc --noEmit` | Exit code `0` | Exit code `1`: 3 `TS2339` errors (`stepNumber` missing in `Sidebar.tsx` and `OverviewDashboard.tsx`) | **FAIL** |
| **QA-TC-02** | ESLint static rules | `npm run lint` | Exit code `0`, zero errors | Exit code `0`, `0` errors, `1` unused-import warning (`Badge` in `ExplainabilityWorkspace.tsx`) | **PASS** |
| **QA-TC-03** | Next.js production build | `npm run build` | Compiled production bundle, exit `0` | Turbopack compiled (`7.6s`), failed at typecheck on `Sidebar.tsx:211:18` (exit `1`) | **FAIL** |
| **QA-TC-04** | Responsive zero-overflow across viewports | `browser-qa.mjs` across `375x812`, `768x1024`, `1280x800` × 6 routes | `scrollWidth <= innerWidth + 1` on all 18 checks + mobile drawer nav | `RESPONSIVE_LAYOUT_ALL_ROUTES_OK` printed | **PASS** |
| **QA-TC-05** | End-to-end UI workflows (1–6) | `browser-qa.mjs` against Uvicorn `8001` + Next dev `3001` | All 6 interactive workflows complete with `0` console/page errors | All 6 workflows (`WORKFLOW_1..6_OK`) completed and 7 screenshots captured; `2` mobile RSC dev/prod mismatch page errors from prior partial `.next` build caused `QA_EXIT=1` | **FAIL (Partial)** |
| **QA-TC-06** | Legacy Streamlit UI (`app.py`) automated suite | `streamlit run app.py` | Interactive rendering of 6 legacy pages | Not executed in this session (preserved offline reference) | **Not Run** |

---

## 5.5 Performance Considerations

- **Cold Startup vs. Cached Requests:** Preloading `fraud_gat_model.pt` (`21,058` parameters) takes under `1` second on CPU; once cached in `AppState`, all `11` backend API tests (including EDA, single/custom/batch scoring, graph building, and 50-epoch `GNNExplainer`) completed in `17.64s` total.
- **Bounded DataFrame Slicing:** Because `processed.csv` has `590,540` rows (`81.70 MB`), limiting interactive operations to `20,000`–`100,000` rows prevents multi-second Pandas deserializations on every request.
- **Graph Star Cap (`max_group_size = 30`):** Prevents dense entity groups from generating thousands of redundant edges during `dataframe_to_pyg()` and `Graph Explorer` requests.

---

## 5.6 Known Issues and Limitations Discovered During Testing

1. **Orphaned Component TypeScript Drift (`Sidebar.tsx` & `OverviewDashboard.tsx`):** Although `DEVELOPMENT_CHECKLIST.md` previously recorded `tsc` and `npm run build` as passing, executing them against the current repository reveals `3` `TS2339` errors (`Property 'stepNumber' does not exist on type 'NavRouteItem'`). Those two components were superseded by `Header.tsx` and `HomeLanding.tsx` when `stepNumber` was removed from `navigation.ts`, but remain un-updated on disk, blocking `npm run build`.
2. **Unused Import Warning:** `ExplainabilityWorkspace.tsx` line 14 imports `Badge` without using it, producing 1 ESLint warning.
3. **Browser QA RSC Mismatch After Failed Build:** Running `npm run build` left partial production artifacts in `frontend/.next/` before failing on `Sidebar.tsx`, triggering `2` RSC payload mismatch errors in `next dev` during mobile viewport navigation (even though all 6 desktop interactive workflows succeeded). Clearing `.next` before running `next dev` avoids this artifact conflict.
4. **No Real-Dataset Model Evaluation Artifact:** `models/evaluate.py` executes cleanly (`exit 0`) but evaluates `fraud_gat_model.pt` only against a synthetic `100`-node random graph (`Accuracy: 0.5000`, `AUROC: 0.4848` on random labels), which verifies pipeline mechanics rather than real fraud classification quality.
5. **Untested `409` Overwrite Success Execution:** `test_api.py` tests `409` rejection and `400` schema rejection without actually overwriting `dataset/processed.csv` on disk (intentional per `AGENT.md` read-only data policy).
