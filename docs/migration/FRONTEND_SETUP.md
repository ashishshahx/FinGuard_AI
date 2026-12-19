# FinGuard AI — Frontend Setup & Architecture Guide

**Scope:** Complete Next.js App Router frontend, obsidian-slate + mint/teal design system, responsive SaaS application shell, typed FastAPI client, and all 6 live workspace modules (`/`, `/upload`, `/eda`, `/prediction`, `/graph`, `/explainability`).

---

## 1. Prerequisites

- **Node.js:** `v26.15.0` (verified)
- **npm:** `11.21.3` (verified)
- **Python FastAPI Backend:** Running at `http://127.0.0.1:8000` (see `backend/main.py`)

---

## 2. Installed Technologies & Versions

| Package | Version | Purpose |
| :--- | :--- | :--- |
| `next` | `15.5.29` | Next.js App Router & Turbopack build pipeline |
| `react` / `react-dom` | `19.1.0` | React UI runtime |
| `typescript` | `^5` | Strict TypeScript checking (`noEmit`) |
| `tailwindcss` / `@tailwindcss/postcss` | `^4` | CSS utility framework & `@theme` tokens |
| `shadcn` / `@base-ui/react` | `^4.24.1` / `^1.9.0` | Accessible UI component primitives (`button`, `card`, `badge`, `separator`, `sheet`) |
| `lucide-react` | `^1.90.0` | Navigation & status iconography |
| `framer-motion` | `^15.0.2` | Sidebar collapse & route transition animations |
| `recharts` | `^3.11.3` | EDA histograms, pies, batch summary & GNNExplainer feature charts |
| `react-force-graph-2d` | `^1.29.3` | Client-only (`ssr: false`) 2D interactive transaction & local subgraph canvas |
| `vitest` + `@testing-library/react` + `playwright-core` | `^5.1.2` / `^16.3.3` / `^1.66.0` | Unit/component tests (`npm test`) and Chrome E2E QA (`npm run qa:browser`) |

---

## 3. Environment Variables

Create `frontend/.env.local` (from `frontend/.env.example`):

```env
NEXT_PUBLIC_API_BASE_URL=http://127.0.0.1:8000
```

`backend/core/config.py` allows `http://localhost:3000` and `http://127.0.0.1:3000` via CORS by default (`GNN_XAI_CORS_ORIGINS`).

---

## 4. Architecture & Design Tokens

- **Design System (`frontend/src/app/globals.css`):**
  - Clean SaaS palette (`#f8fafc` background, `#ffffff` card/sidebar surfaces, `#0f172a` foreground, `#1d4ed8` primary accent, `#e2e8f0` borders).
  - Semantic status tokens reused across all future phases:
    - Fraud: `--status-fraud` (`#dc2626`), `--status-fraud-muted`, `--status-fraud-border`
    - Non-Fraud: `--status-non-fraud` (`#059669`), `--status-non-fraud-muted`, `--status-non-fraud-border`
    - Warning/Checking: `--status-warning` (`#d97706`), `--status-warning-muted`, `--status-warning-border`
  - Uses local/system font stacks (`ui-sans-serif`, `ui-monospace`) so production builds succeed reliably offline without external Google Fonts requests.
- **Application Shell (`src/components/layout/`):**
  - `AppShell.tsx`: Coordinates desktop collapsible `Sidebar.tsx`, responsive `MobileSidebar.tsx` drawer (`Sheet`), sticky `Header.tsx`, and `BackendStatusProvider`.
  - `Header.tsx`: Displays breadcrumb, mobile drawer trigger, live dataset availability pill, GAT model readiness pill (shown when API connected), and `API Connected` / `API Disconnected` / `API Checking` indicator.
- **Typed API Client (`src/lib/api.ts`):**
  - Centralizes `GET`, `POST` JSON, and `POST` `FormData` calls with `AbortController` timeouts (`DEFAULT_REQUEST_TIMEOUT_MS = 15000`) and structured `ApiError` parsing matching `backend/core/exceptions.py`.

---

## 5. Implemented Routes

| Route | Label | Status |
| :--- | :--- | :--- |
| `/` | Overview | **Live** — Architecture overview + real-time `/api/health` & `/api/datasets` readiness panel |
| `/upload` | Upload Dataset | **Live** — Drag-and-drop CSV inspection, validation, progress bar, overwrite guard & registry |
| `/eda` | EDA Analytics | **Live** — Sampled dataset overview, fraud balance, `TransactionAmt`/`TransactionDT`, missingness & correlations |
| `/prediction` | Fraud Prediction | **Live** — Dataset lookup, 14-feature custom scoring, batch slice & CSV upload scoring, CSV export |
| `/graph` | Graph Explorer | **Live** — `react-force-graph-2d` network, 4 layouts, search/filters, fraud rings & edge export |
| `/explainability` | Explainability | **Live** — GAT summary, GNNExplainer feature/edge/neighbor masks, local subgraph & CSV/JSON export |

---

## 6. Running & Verification Commands

```powershell
# 1. Start FastAPI backend from project root
.\.venv\Scripts\python.exe -m uvicorn backend.main:app --host 127.0.0.1 --port 8000

# 2. Start Next.js frontend dev server from frontend/
Push-Location frontend
npm run dev

# 3. Run static checks, unit tests, production build & browser QA
npx tsc --noEmit
npm run lint
npm test
npm run build
npm run qa:browser   # Requires local Chrome/Edge + FastAPI (8000) + Next.js (3000)
Pop-Location
```

---

## 7. Completed vs. Pending Tasks

- **Completed (Phase 2):** Next.js 15 + TypeScript + Tailwind v4 + shadcn/ui foundation, design tokens, `AppShell` (`Sidebar`, `MobileSidebar`, `Header`), `apiClient` (`GET /api/health`, `GET /api/datasets`), all 6 routes, `tsc`, `eslint`, and production `next build`.
- **Completed (Phase 3 — Dataset Upload Module):** Obsidian-slate dark theme (`#080c14`) with mint/teal accent (`#2dd4bf`), `MotionConfig reducedMotion="user"`, `table` & `dialog` shadcn/ui primitives, `uploadWithProgress` XHR client (`POST /api/datasets/upload`), `validateCsvFile` client rules (`.csv`, non-empty, `<= 200 MB`), `UploadWorkspace` with drag-and-drop `UploadDropzone`, `OverwriteConfirmDialog`, `StoredDatasetsPanel` (`GET /api/datasets`), and tabbed `UploadResultPanel`.
- **Completed (Phase 4 — EDA Analytics):** `/eda` (`EdaWorkspace`, `EdaOverviewSection`, `EdaDistributionsSection`, `EdaQualitySection`, `EdaStatisticalSection`) connected to `/api/eda/summary`, `/api/eda/distributions`, `/api/eda/correlation`, and `/api/eda/feature`.
- **Completed (Phase 5 — Fraud Prediction):** `/prediction` (`PredictionWorkspace`, `SinglePredictionPanel`, `BatchPredictionPanel`, `PredictionResultCard`) connected to `/api/transactions`, `/api/predict/single`, `/api/predict/custom`, `/api/predict/batch`, `/api/predict/batch/upload`, and `/api/predict/batch/export`, using `FRAUD_THRESHOLD = 0.50` from `utils/config.py`.
- **Completed (Phase 6 — Graph Explorer):** `/graph` (`GraphWorkspace`, `ForceGraphCanvas`, `ForceGraphCanvasInner`, `GraphAnalyticsPanels`) connected to `/api/graph/network` and `/api/graph/export`.
- **Completed (Phase 7 — Explainability):** `/explainability` (`ExplainabilityWorkspace`, `ExplainFeatureChart`, `ExplainSummaryCard`, local `ForceGraphCanvas`) connected to `/api/explain` (with `TransactionID` enrichment for edges/neighbors in `backend/services/explain_service.py`) and CSV/JSON report downloads.
- **Completed (Phase 8 — QA, Fixes & Build Verification):** Fixed NetworkX node ID serialization (`BUG-12`), hardened upload streaming (`413`) & HTTP `500` redaction, repaired `models/evaluate.py` & `preprocessing/cleaning.py`, removed unused form libraries, added Vitest (`14/14` pass) and `playwright-core` headless Chrome QA (`3 viewports x 6 routes`, `0` errors), updated `requirements.txt`, `AGENT.md`, `DEVELOPMENT_CHECKLIST.md`, and synced API documentation.
- **Optional Future Parity Note:** Legacy Streamlit (`app.py`, `streamlit_pages/`) remains preserved intact alongside the Next.js + FastAPI platform.
