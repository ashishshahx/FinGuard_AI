# AGENT.md — FinGuard AI Engineering & AI Agent Manual

> Permanent instructions for all AI coding agents (Claude Code, Antigravity, Codex, Cursor, etc.) working inside **FinGuard AI**. Read this document and inspect the referenced source files before making any edits.

---

## A. Project Identity

- **Product Name:** **FinGuard AI**
- **Category:** AI-Powered Fraud Detection & Graph Intelligence Platform
- **Purpose:** Detects suspicious financial transactions and candidate fraud rings by modeling IEEE-CIS transaction relationships as a graph (`card1`, `addr1`) and scoring transactions with a 2-layer Graph Attention Network (`GATFraudDetector`) paired with `GNNExplainer` attributions.

### Architecture & Role Breakdown

| Layer | Directory / Entry Point | Stack | Responsibility |
| :--- | :--- | :--- | :--- |
| **Frontend (Primary UI)** | `frontend/` (`src/app/`) | Next.js 15 (App Router, Turbopack), React 19, TypeScript, Tailwind CSS v4, shadcn/ui, Framer Motion, Recharts, `react-force-graph-2d` | 6-route SaaS analytics dashboard (`/`, `/upload`, `/eda`, `/prediction`, `/graph`, `/explainability`) |
| **Backend API** | `backend/` (`backend/main.py`) | Python 3.11, FastAPI, Uvicorn, Pydantic v2 | REST API exposing cached GAT inference, EDA aggregations, transaction lookup, graph building, CSV upload validation, and GNNExplainer |
| **ML / Graph / XAI Core** | `models/`, `graph/`, `explainability/`, `preprocessing/`, `utils/` | PyTorch, PyTorch Geometric, NetworkX, Pandas, NumPy, scikit-learn | Graph construction (`FraudGraphBuilder`), GAT training/inference (`utils/gnn_pipeline.py`), `FraudGNNExplainer`, preprocessing utilities |
| **Legacy UI (Reference)** | `app.py`, `streamlit_pages/` | Streamlit, Plotly | Legacy multi-page Python dashboard kept intact as an offline reference |

---

## B. Critical Project Rules

1. **Never make unnecessary architectural changes.** Respect the existing Next.js App Router + FastAPI + Python ML separation.
2. **Never rewrite working modules purely for style.** Keep changes surgical and scoped to verified requirements.
3. **Never remove existing functionality without explicit user approval.** Preserve all 6 routes, API endpoints, and legacy Streamlit pages.
4. **Never introduce unrelated features or over-engineer.** Do not add authentication, databases, or speculative abstractions unless requested.
5. **Preserve the FinGuard AI visual design system:** Obsidian-slate dark background (`#080c14`), surface hierarchy (`#0b101b`, `#0f1624`), mint/teal accent (`#2dd4bf`), semantic fraud/non-fraud/warning tokens, and `prefers-reduced-motion` support (`frontend/src/app/globals.css`).
6. **Reuse existing components, hooks, utilities, services, and API clients** (`frontend/src/lib/api.ts`, `frontend/src/hooks/useBackendStatus.tsx`, `frontend/src/components/shared/`, `backend/core/state.py`, `utils/gnn_pipeline.py`).
7. **Follow existing conventions:** Naming, folder layout, Pydantic schemas, `AppError` JSON error envelopes (`backend/core/exceptions.py`), and `file://` links in agent reports.
8. **Never introduce mock data or fabricated ML outputs.** No fake prediction histories, fabricated Medium Risk tiers, fake feature contributions, or simulated graph connections.
9. **Never silently change API contracts.** Keep existing endpoints, HTTP methods, and response structures backwards-compatible.
10. **Never assume behavior from docs alone.** Verify endpoints, Pydantic models, props, package versions, and runtime behavior directly from source code.
11. **Do not add dependencies unless genuinely required.**

---

## C. Protected Files and Modules — Strict No-Change Policy

If a genuine bug requires editing a protected file below, **STOP**, explain the root cause, impact, and minimal proposed diff, and wait for explicit approval before modifying it.

1. **Trained Model Artifacts (Strict Read-Only):**
   - `saved_models/fraud_gat_model.pt`
   - Never retrain, overwrite, replace, or delete saved `.pt`/`.pth` checkpoints.

2. **Datasets & Data Artifacts (Strict Read-Only):**
   - `dataset/processed.csv`
   - `dataset/train_transaction.csv`, `dataset/train_identity.csv`, `dataset/test_transaction.csv`, `dataset/test_identity.csv`, `dataset/sample_submission.csv`
   - `dataset/uploaded_data.csv` (if present) and `*.bak` backups
   - `outputs/graphs/transaction_graph.gpickle`
   - Never overwrite, truncate, or delete datasets during coding or test runs. API tests that exercise uploads must use in-memory `BytesIO` CSVs with `save_as="none"` or temp buffers.

3. **Core ML / GNN & Preprocessing Pipeline:**
   - `models/gat_model.py`, `models/gcn_model.py`, `models/graphsage_model.py`, `models/train.py`, `models/predict.py`
   - `graph/graph_builder.py`, `graph/graph_utils.py`, `graph/graph_visualizer.py`
   - `explainability/gnn_explainer.py`
   - `preprocessing/data_loader.py`, `preprocessing/encoding.py`, `preprocessing/feature_engineering.py`
   - `utils/gnn_pipeline.py`, `utils/config.py`, `utils/metrics.py`
   - Do not alter GAT architecture (`input_dim=14`, `hidden_dim=64`, `heads=4`, `dropout=0.3`), the 14-feature input schema/order, `RELATIONSHIP_COLUMNS = ["card1", "addr1"]`, `FRAUD_THRESHOLD = 0.50`, scaling, or prediction semantics.

4. **Configuration & Brand Assets:**
   - `backend/core/config.py`, `frontend/.env.example`, `frontend/.env.local`, `frontend/components.json`, `assets/logo.png`
   - Never commit or expose secrets/credentials; do not change dataset/model path constants casually.

5. **Repository State & Version Control:**
   - Never run destructive Git commands (`reset --hard`, `push --force`, `clean -fd`, `rebase`, `commit --amend`), and never commit or push unless explicitly instructed by the user.

---

## D. Standard Development Workflow

Every AI agent must execute changes in this order:
1. Understand the requested task and identify affected modules.
2. Read the relevant source files (`backend/`, `frontend/src/`, `utils/`, etc.) and `DEVELOPMENT_CHECKLIST.md`.
3. Identify potential side effects (API contract changes, cache invalidation, SSR/client boundaries).
4. Formulate a concise step-by-step plan.
5. Implement minimal, clean, non-duplicative changes.
6. Run relevant verification commands (TypeScript, ESLint, frontend tests, production build, backend pytest, live checks).
7. Confirm existing features (`/`, `/upload`, `/eda`, `/prediction`, `/graph`, `/explainability`) remain intact.
8. Update `DEVELOPMENT_CHECKLIST.md` and impacted documentation with real test results.
9. Report modified files, exact test outputs, browser QA status, and any open limitations.

---

## E. Frontend Rules (`frontend/`)

- **Framework:** Next.js App Router (`15.5.29`), Server Components by default; add `"use client"` only when hooks, browser APIs, charts, or canvas interaction require it.
- **TypeScript:** Maintain `strict: true`; fix type errors cleanly rather than using `any` or `@ts-ignore`.
- **Styling & UI:** Use Tailwind CSS v4 tokens in `frontend/src/app/globals.css` and `shadcn/ui` primitives in `frontend/src/components/ui/`. Do not introduce competing CSS frameworks.
- **Client-Only Canvas & Query Params:** Keep `react-force-graph-2d` behind `next/dynamic(..., { ssr: false })` (`ForceGraphCanvas.tsx`), and wrap `useSearchParams()` pages in `<Suspense>`.
- **Accessibility & Motion:** Keep `aria-label` / keyboard focus states, `<MotionConfig reducedMotion="user">`, and `@media (prefers-reduced-motion: reduce)`.
- **UX States:** Always implement explicit loading, empty-dataset, offline-backend, and API error states without silent fallback mocks.

---

## F. Backend Rules (`backend/`)

- **Structure:** Keep routers (`backend/routers/`), Pydantic schemas (`backend/schemas/`), domain services (`backend/services/`), and shared state/config/errors (`backend/core/`) cleanly separated.
- **Sync Execution for CPU-Bound ML:** Use synchronous `def` route handlers (not `async def`) when running Pandas, NetworkX, or PyTorch CPU operations directly unless reading async I/O cleanly before offloading.
- **Validation & Security:** Enforce `ALLOWED_DATASETS`, `ALLOWED_SAVE_TARGETS`, bounded upload sizes (`MAX_UPLOAD_BYTES = 200 MB` via streaming checks), CSV validation, and overwrite guards (`409 OVERWRITE_CONFIRMATION_REQUIRED` + `.bak` backup).
- **Safe Error Handling:** Log exceptions server-side; never leak raw stack traces or unhandled `str(exc)` internals in client HTTP `500` JSON responses.
- **Caching:** Reuse `app_state.load_model()` / `app_state.get_dataset()` (`backend/core/state.py`); never reload `fraud_gat_model.pt` on every HTTP request.

---

## G. ML / GNN Rules

- **Authoritative Checkpoint Contract:** `saved_models/fraud_gat_model.pt` expects `14` numeric features (`TransactionAmt`, `TransactionDT`, `card1`, `card2`, `card3`, `card5`, `addr1`, `addr2`, `TransactionHour`, `TransactionDay`, `TransactionAmtLog`, `ProductCD_freq`, `card4_freq`, `card6_freq`). Never alter feature order or dimensionality silently.
- **Thresholds & Risk Labels:** `utils/config.py` defines binary `FRAUD_THRESHOLD = 0.50` (`Low Risk` `< 0.50` vs. `High Risk` `>= 0.50`). Do not invent arbitrary intermediate thresholds.
- **Explainability Honesty:** `GNNExplainer` produces unsigned feature/edge importance magnitudes (`0..1`). Present them honestly as attribution magnitudes; never invent `+`/`-` directional polarity.
- **Provenance Separation:** Clearly separate neural model predictions/attributions from deterministic graph neighborhood counts and application rules.

---

## H. Testing & Documentation Rules

- **Verify Before Reporting:** Never mark a checklist item complete or report a test as passing unless actually executed after the final edit.
- **Browser QA Honesty:** If live Chromium viewport/DOM inspection cannot be executed in an environment, explicitly record browser verification as **`NOT VERIFIED`**.
- **Required Checks After Code Changes:**
  - Frontend: `npx tsc --noEmit`, `npm run lint`, `npm test`, `npm run build` (from `frontend/`)
  - Backend: `.\.venv\Scripts\python.exe -m pytest backend/tests/test_api.py -v` (from project root)
- **Single Source of Truth:** Keep `DEVELOPMENT_CHECKLIST.md` synchronized with actual code, verified test outputs, known bugs, and limitations.
