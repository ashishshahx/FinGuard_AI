# Phase 0 — Frontend Architecture (Next.js App Router)

**Target Stack:** Next.js (App Router) + React + TypeScript + Tailwind CSS + `shadcn/ui` + Framer Motion + Recharts + `react-force-graph-2d`

---

## 1. Layout & SaaS Application Shell (`src/app/layout.tsx`)

Replaces `app.py`'s `st.set_page_config()` + `st.navigation()` and removes the duplicate static sidebar lists currently rendered inside 5 of the 6 Streamlit pages.

- **Browser Metadata (`metadata` in `layout.tsx`):**
  - `title`: `"FinGuard AI"`
  - `description`: `"An explainable Graph Neural Network platform for identifying suspicious transactions and potential fraud rings."`
- **Persistent Left Sidebar (`AppSidebar`):**
  - Brand header: `FinGuard AI` / `AI-Powered Fraud Detection & Graph Intelligence Platform`
  - 6 navigation links matching existing Streamlit routes:
    1. `/` — Home / Overview (`Home`)
    2. `/upload` — Upload Data (`Upload`)
    3. `/eda` — EDA Analytics (`BarChart3`)
    4. `/predict` — Fraud Prediction (`ShieldAlert`)
    5. `/graph` — Graph Visualization (`Share2`)
    6. `/explain` — Explainability (`Lightbulb`)
  - Responsive mobile drawer (`shadcn/ui` `Sheet`) for narrow viewports.
- **Top Status Bar (`TopBar`):**
  - Active page title & breadcrumb
  - Live `GET /api/health` pill indicators: GAT Model Status (`Ready` / `Missing`) + Active Dataset Indicator
- **Page Transitions (`Framer Motion`):**
  - Subtle `AnimatePresence` / `motion.div` fade-slide (`duration: 0.2s`) around main page content and staggered `MetricCard` entrance animations (kept lightweight so charts/tables remain snappy).

---

## 2. Page-by-Page Component Architecture

### 2.1 `/` — Home / Overview (`src/app/page.tsx`)
Replaces `streamlit_pages/Home.py`.
- **Components:**
  - Hero header (`FinGuard AI — AI-Powered Fraud Detection & Graph Intelligence Platform`) + subtitle (`An explainable Graph Neural Network platform for identifying suspicious transactions and potential fraud rings.`) + quick links to `/upload`, `/predict`, `/graph`.
  - 3 Problem Statement cards (`False Positives`, `Changing Patterns`, `Lack of Explanation`).
  - Interactive Pipeline Flow diagram (visual SVG/Flex cards replacing ASCII `st.code` blocks for Workflow, Transaction Network, GNN, and XAI).
  - 11 Project Objectives grid + 5-step Dashboard Quickstart + IEEE-CIS Dataset overview.

### 2.2 `/upload` — Upload Data (`src/app/upload/page.tsx`)
Replaces `streamlit_pages/Upload_Data.py`.
- **Components:**
  - `CsvDropzone` (drag-and-drop / file picker for `.csv`, calling `POST /api/datasets/inspect`).
  - `FileInfoMetrics` (Name, Size MB, Type) + `DatasetOverviewMetrics` (Rows, Columns, Missing Values, Duplicate Rows).
  - `ValidationBanner` (`TransactionID` & `isFraud` presence check).
  - `DatasetPreviewTable` (controlled by `Slider` `5..50`).
  - `FraudDistributionCard` (`Recharts` `BarChart` + Fraud/Non-Fraud KPIs).
  - Tabbed inspection (`Column Schema`, `Missing Values Top 30`, `Numeric Summary`).
  - `SaveDatasetPanel` (`Select` target `uploaded_data.csv` vs `processed.csv` + confirmation `Dialog` before overwriting `processed.csv` -> `POST /api/datasets/save`).

### 2.3 `/eda` — EDA Analytics (`src/app/eda/page.tsx`)
Replaces `streamlit_pages/EDA.py`.
- **Controls Bar:** Dataset `Select` (`processed.csv` / `uploaded_data.csv`), Row Sample `Slider` (`1,000–100,000`, debounced), Preview Rows `Slider` (`5–50`).
- **Sections & Chart Mapping (Plotly → Recharts / Tailwind):**
  - Overview KPI cards + Preview `DataTable`
  - Fraud vs Non-Fraud `Recharts` `BarChart` + Imbalance Warning (`< 20%`)
  - Top-30 Missing Values horizontal `Recharts` `BarChart` + Table
  - Data Types `Recharts` `PieChart`
  - Numerical Feature Explorer (`Select` numeric column -> Mean/Median/Min/Max KPIs + 50-bin `Recharts` `BarChart` histogram)
  - Categorical Feature Explorer (`Select` categorical column -> Top-20 `Recharts` `BarChart`, or empty-state notice when 0 categorical columns exist as in `processed.csv`)
  - Correlation Matrix (`HeatmapGrid` component built with Tailwind CSS/SVG color-scaled cells + hover tooltip over the 50-column Pearson matrix returned by `/api/eda/correlation`)
  - `TransactionAmt` KPIs + Histogram (`Recharts`) + Fraud vs Non-Fraud Box Summary (quantile whisker/range chart via `Recharts` `ComposedChart` or custom SVG whisker plot over backend-computed `min, q1, median, q3, max`)
  - `TransactionDT` Histogram (`Recharts`) + High Cardinality Top-30 Table + EDA Summary Card

### 2.4 `/predict` — Fraud Prediction (`src/app/predict/page.tsx`)
Replaces `streamlit_pages/Fraud_Prediction.py`.
- **Controls:** Model readiness badge, Dataset `Select`, Dataset KPIs, Mode `Tabs` (`Single Transaction` | `Multiple Transactions`).
- **Single Mode:**
  - Searchable `Combobox` for `TransactionID` (backed by `/api/transactions/ids?search=...`) or row index input.
  - Selected Transaction Details card (`GET /api/transactions/{id}`).
  - Primary CTA `"Predict Transaction"` -> `POST /api/predict/single` -> Prediction badge (`Fraud` / `Non-Fraud`) + Probability Progress/KPI cards.
- **Multiple Mode:**
  - `Slider` (`1..10,000` with explicit badge noting `1,500`-row GAT batch limit).
  - Primary CTA `"Run Batch Prediction"` -> `POST /api/predict/batch` -> Fraud/Non-Fraud summary counts + Scored Results `DataTable` + `"Download predictions CSV"` (`POST /api/predict/batch/export`).

### 2.5 `/graph` — Graph Visualization (`src/app/graph/page.tsx`)
Replaces `streamlit_pages/Graph_Visualization.py`.
- **Controls:** Dataset `Select`, Entity Relationship `Select` (`card1`, `addr1`, etc.), Transaction Count `Slider` (`10–500`), Layout `Select` (`Force/Spring`, `Circular`, `Kamada-Kawai`, `Shell`).
- **Network Canvas (`ForceGraphCanvas`):**
  - Uses **`react-force-graph-2d`** wrapped in `next/dynamic(..., { ssr: false })` inside a `ResizeObserver`-measured container (because `react-force-graph-2d` requires `window`/HTML5 `<canvas>`).
  - Supports two modes seamlessly:
    - **Dynamic Physics (`Spring`):** `react-force-graph-2d` force simulation (optionally seeded with backend `x, y`).
    - **Fixed Topological Layouts (`Circular`, `Kamada-Kawai`, `Shell`):** Backend returns normalized `fx, fy` coordinates from NetworkX so the canvas renders exact Circular/Kamada-Kawai/Shell geometries while keeping zoom/pan/hover interactivity.
  - Node styling matches Streamlit parity: Non-Fraud = light blue (`#60a5fa`), Fraud = red (`#ef4444`), node radius scaled by degree, hover tooltip showing `TransactionID`, `Status`, and `Connections`.
- **Analytics Panels:**
  - Graph KPIs (`Nodes`, `Edges`, `Connected Components`, `Density`, `Fraud Nodes`, `Non-Fraud Nodes`).
  - Fraud Ring Candidates alert & table (`Total Nodes >= 3` and `Fraud Nodes >= 1`).
  - Highly Connected Transactions (Top 20) & Connected Components (Top 30) tables.
  - `"Download Graph Edges"` button (`GET /api/graph/export`).

### 2.6 `/explain` — Explainability (`src/app/explain/page.tsx`)
Replaces `streamlit_pages/Explainability.py`.
- **Controls:** Dataset `Select`, Model Status badge, Searchable `TransactionID` `Combobox`, Relationship Feature `Select`, Max Local Transactions `Slider` (`5–100`).
- **Local Context Section:**
  - Transaction Details + Ground-Truth `isFraud` badge (`FRAUD` / `NON-FRAUD`).
  - Local Neighborhood `ForceGraphCanvas` (`react-force-graph-2d`, highlighting the target transaction node and fraud neighbors) + Local Graph KPIs (`Local Nodes`, `Local Edges`, `Local Fraud Nodes`).
- **GNNExplainer Action & Results:**
  - Primary CTA `"Generate GNN Explanation"` -> `POST /api/explain/gnn` (with loading skeleton/spinner since CPU GNNExplainer takes a few seconds).
  - Displays GAT Prediction KPIs (`Model Prediction`, `Fraud Probability`, `Non-Fraud Probability`).
  - Displays `Recharts` horizontal `BarChart` + table for **Top Features**, plus tables for **Important Edges** and **Important Neighbors** (and highlights important neighbors/edges in the local graph canvas).
  - Preserves Raw Transaction Features, Local Node Degrees, and Local Edges in clean secondary tabs (fixing the existing UI confusion where raw values were labeled "Important Features").
  - `"Download Explanation CSV"` button.

---

## 3. State, Data Fetching & Error Handling Strategy

- **Server/API Fetching:** Typed client in `src/lib/api.ts` using native `fetch` (or TanStack Query if desired for caching/deduping `GET` requests).
- **Loading States:** `shadcn/ui` `Skeleton` loaders for initial page fetches and explicit button spinner states for heavy actions (`Predict`, `Run Batch`, `Generate GNN Explanation`).
- **Error Handling:** Consistent `ErrorBanner` (`Alert variant="destructive"`) surfacing backend `400`/`404`/`500`/`503` detail messages cleanly without crashing the page.
- **No Auth / No DB:** All state lives in URL query params / React component state and backend in-memory cache + local `dataset/` files, matching current project scope.
