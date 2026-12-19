# FinGuard AI — Frontend (`frontend/`)

**Product:** FinGuard AI — AI-Powered Fraud Detection & Graph Intelligence Platform  
**Description:** An explainable Graph Neural Network platform for identifying suspicious transactions and potential fraud rings.  
**Current Stage:** Phases 2–8 Complete — Full FinGuard AI Next.js Frontend (`/`, `/upload`, `/eda`, `/prediction`, `/graph`, `/explainability`)

---

## 1. Tech Stack & Installed Versions

| Technology | Version (`package.json`) | Purpose |
| :--- | :--- | :--- |
| Next.js | `15.5.29` | React framework (App Router, Turbopack) |
| React / React DOM | `19.1.0` | UI runtime |
| TypeScript | `^5` | Static type checking |
| Tailwind CSS | `^4` (`@tailwindcss/postcss`) | Utility styling & CSS design tokens |
| shadcn/ui (`base-nova`) | `@base-ui/react ^1.9.0`, `shadcn ^4.24.1` | Accessible UI primitives |
| Lucide React | `^1.90.0` | Icons |
| Framer Motion | `^15.0.2` | Lightweight sidebar & page transitions |
| Recharts | `^3.11.3` | Interactive analytics & feature attribution charts |
| React Force Graph 2D | `^1.29.3` | Dynamic client-only transaction network & subgraph canvas |
| Vitest + Testing Library + Playwright Core | `^5.1.2` / `^16.3.3` / `^1.66.0` | Unit/component tests (`npm test`) and headless Chrome QA (`npm run qa:browser`) |

---

## 2. Folder Structure

```text
frontend/
├── .env.example
├── .env.local                  # Local environment config (gitignored)
├── components.json             # shadcn/ui configuration
├── package.json
├── tsconfig.json
├── public/
│   └── images/
└── src/
    ├── app/
    │   ├── layout.tsx          # Root layout & FinGuard AI metadata
    │   ├── globals.css         # Tailwind v4 obsidian-slate dark theme, mint/teal accent & fraud tokens
    │   ├── loading.tsx
    │   ├── error.tsx
    │   ├── not-found.tsx
    │   ├── page.tsx            # / (Overview + live backend readiness)
    │   ├── upload/page.tsx     # /upload (Phase 3 Dataset Upload workspace)
    │   ├── eda/page.tsx        # /eda (Phase 4 EDA Analytics workspace)
    │   ├── prediction/page.tsx # /prediction (Phase 5 GAT Fraud Prediction workspace)
    │   ├── graph/page.tsx      # /graph (Phase 6 Graph Explorer workspace)
    │   └── explainability/page.tsx # /explainability (Phase 7 GNNExplainer workspace)
    ├── components/
    │   ├── layout/             # AppShell, Sidebar, MobileSidebar, Header, NavIcon
    │   ├── shared/             # Logo, PageHeader, StatusIndicator, EmptyState, SystemReadinessPanel, ErrorBanner, DatasetSelectBar
    │   ├── upload/             # UploadWorkspace, UploadDropzone, OverwriteConfirmDialog, StoredDatasetsPanel, UploadResultPanel
    │   ├── eda/                # EdaWorkspace, EdaOverviewSection, EdaDistributionsSection, EdaQualitySection, EdaStatisticalSection
    │   ├── prediction/         # PredictionWorkspace, SinglePredictionPanel, BatchPredictionPanel, PredictionResultCard
    │   ├── graph/              # GraphWorkspace, ForceGraphCanvas, ForceGraphCanvasInner, GraphAnalyticsPanels
    │   ├── explainability/     # ExplainabilityWorkspace, ExplainFeatureChart, ExplainSummaryCard
    │   └── ui/                 # shadcn/ui primitives (button, card, badge, separator, sheet, table, dialog)
    ├── config/
    │   └── navigation.ts       # Route definitions & metadata
    ├── hooks/
    │   └── useBackendStatus.tsx # /api/health + /api/datasets polling hook/context
    ├── lib/
    │   ├── api.ts              # Typed HTTP client + XHR uploadWithProgress with timeout & error parsing
    │   ├── chart-theme.ts      # Shared obsidian dark Recharts theme & numeric formatters
    │   ├── constants.ts        # Branding, API base URL, thresholds & upload limits
    │   ├── csv-export.ts       # RFC-4180 CSV & file download helpers
    │   ├── upload-validation.ts # Client-side CSV extension, non-empty & max-size validation
    │   └── utils.ts            # cn() class helper
    └── types/
        └── api.ts              # TypeScript interfaces matching FastAPI Pydantic schemas
```

---

## 3. Environment Configuration

Copy `.env.example` to `.env.local`:

```env
NEXT_PUBLIC_API_BASE_URL=http://127.0.0.1:8000
```

---

## 4. Setup & Commands

From `frontend/`:

```powershell
# Install dependencies
npm install

# Run development server (http://localhost:3000)
npm run dev

# TypeScript type-check
npx tsc --noEmit

# Run unit/component tests
npm test

# ESLint check
npm run lint

# Production build
npm run build

# Live browser responsive & E2E QA (with FastAPI + Next.js running)
npm run qa:browser
```

Ensure the FastAPI backend is running from the project root so the header and Overview readiness cards reflect live `/api/health` and `/api/datasets` status:

```powershell
.\.venv\Scripts\python.exe -m uvicorn backend.main:app --host 127.0.0.1 --port 8000
```
