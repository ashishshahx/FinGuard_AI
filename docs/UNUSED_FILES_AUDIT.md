# FinGuard AI — Unused Files & Dependency Audit

**Audit Date:** 2026-12-19  
**Total Non-Ignored Files Inspected:** `212` (excluding `.venv/`, `node_modules/`, `.next/`, `__pycache__/`, `.pytest_cache/`)  
**Empty Directories Found:** `3` (`frontend/public/images`, `outputs/predictions`, `outputs/reports`) + `assets/` (`logo.png` 0-byte placeholder)

---

## 1. Classification Legend

- **SAFE TO REMOVE:** Conclusively verified unused via import graph, grep across all source/config/test files, and CSS/asset usage checks; not protected by `AGENT.md` or task rules.
- **DUPLICATE:** Redundant utility, dependency, or overlapping component superseded by an active implementation.
- **LEGACY:** Older standalone interface or offline script preserved for reference or protected by `AGENT.md` B.3 / C.3.
- **KEEP:** Actively used at runtime, required by build/test/config, or protected artifact/documentation.
- **NEEDS INVESTIGATION:** Indirect/transitive or offline notebook usage; retained safely without deletion.

---

## 2. File & Directory Classification Table

| File / Directory | Purpose | Current Usage | Classification | Action | Risk |
|---|---|---|---|---|---|
| `frontend/src/components/overview/OverviewDashboard.tsx` | Previous dark-theme dashboard component (`30,335 B`) | Unreferenced; `app/page.tsx` renders `HomeLanding.tsx` | DUPLICATE | SAFE TO REMOVE (Remove) | Low |
| `frontend/src/components/layout/Sidebar.tsx` | Previous collapsible sidebar component (`7,708 B`) | Unreferenced; `AppShell.tsx` uses `Header.tsx` + `MobileSidebar.tsx` | DUPLICATE | SAFE TO REMOVE (Remove) | Low |
| `frontend/src/components/shared/SystemReadinessPanel.tsx` | Health card & dialog component (`10,647 B`) | Only imported by orphaned `OverviewDashboard.tsx` / `Sidebar.tsx` | LEGACY | SAFE TO REMOVE (Remove) | Low |
| `frontend/public/file.svg` | Default Next.js starter SVG (`391 B`) | Zero references in codebase | SAFE TO REMOVE | Remove | Low |
| `frontend/public/globe.svg` | Default Next.js starter SVG (`1,035 B`) | Zero references in codebase | SAFE TO REMOVE | Remove | Low |
| `frontend/public/next.svg` | Default Next.js starter SVG (`1,375 B`) | Zero references in codebase | SAFE TO REMOVE | Remove | Low |
| `frontend/public/vercel.svg` | Default Next.js starter SVG (`128 B`) | Zero references in codebase | SAFE TO REMOVE | Remove | Low |
| `frontend/public/window.svg` | Default Next.js starter SVG (`385 B`) | Zero references in codebase | SAFE TO REMOVE | Remove | Low |
| `frontend/public/images/` | Empty asset directory | Empty, unreferenced | SAFE TO REMOVE | Remove | Low |
| `frontend/src/app/globals.css` (`.fg-animate-pop`, `@keyframes pop-in`, `.fg-drift-slower`, `.fg-radius-asymmetric`, `--radius-asymmetric`, `.fg-shadow-*`, `--shadow-*`) | Unused CSS classes/tokens from earlier theme draft | Zero references in `frontend/src/` | SAFE TO REMOVE | Remove unused CSS rules | Low |
| `frontend/src/lib/chart-theme.ts` (`formatCurrencyLike`) | Unused number formatting helper | Zero references in `frontend/src/` | SAFE TO REMOVE | Remove unused export | Low |
| `frontend/src/config/navigation.ts` (`stepNumber`, `getRouteMeta`) | Unused route metadata field & helper | Only used by orphaned `Sidebar.tsx` / `OverviewDashboard.tsx` | SAFE TO REMOVE | Remove unused symbols | Low |
| `frontend/package.json` (`clsx`, `tailwind-merge`) | Direct npm dependencies | Replaced by `cn` (`^0.5.2`) in `src/lib/utils.ts`; zero direct imports | DUPLICATE | SAFE TO REMOVE (`npm uninstall`) | Low |
| `frontend/package.json` (`shadcn`, `tw-animate-css`) | Tailwind v4 CSS imports | Actively imported via `@import` in `globals.css` | KEEP | Keep | Low |
| `frontend/src/app/**`, `frontend/src/components/**` (active), `frontend/src/hooks/**`, `frontend/src/lib/**`, `frontend/src/types/**` | Active 6-route Next.js UI & API client | Active runtime + tests | KEEP | Keep | — |
| `frontend/e2e/browser-qa.mjs`, `frontend/src/**/*.test.*` | Playwright E2E & Vitest suites | Active test verification | KEEP | Keep | — |
| `backend/**` (all routers, schemas, services, core, tests) | FastAPI REST backend & pytest suite | Active runtime + 13/13 tests | KEEP | Keep | — |
| `models/gat_model.py`, `models/train.py`, `models/predict.py`, `utils/gnn_pipeline.py`, `utils/config.py`, `graph/graph_builder.py`, `graph/graph_utils.py`, `explainability/gnn_explainer.py` | Core GAT, graph, and XAI engine | Imported at runtime by `backend/` & protected (`AGENT.md` C.3) | KEEP | Keep | — |
| `models/gcn_model.py`, `models/graphsage_model.py`, `models/evaluate.py` | Alternative GNN architectures & eval CLI | Standalone CLI / protected (`AGENT.md` C.3) | LEGACY | KEEP | — |
| `graph/graph_visualizer.py`, `explainability/explanation_visualizer.py` | Offline Matplotlib/Plotly visualizers | Offline scripts / protected (`AGENT.md` C.3) | LEGACY | KEEP | — |
| `preprocessing/*` (`cleaning.py`, `data_loader.py`, `encoding.py`, `feature_engineering.py`) | Offline dataset preprocessing pipeline | Offline scripts / protected (`AGENT.md` C.3) | LEGACY | KEEP | — |
| `utils/helper.py`, `utils/logger.py`, `utils/metrics.py` | Offline logging, helper & metric utilities | Offline utilities / protected (`AGENT.md` C.3) | LEGACY | KEEP | — |
| `app.py`, `streamlit_pages/*.py` (6 files) | Standalone Streamlit dashboard | Alternate legacy UI; protected by `AGENT.md` B.3 | LEGACY | KEEP (Protected by `AGENT.md` B.3) | Medium |
| `saved_models/fraud_gat_model.pt` | Trained 14-feature GAT checkpoint (`89,349 B`) | Active inference checkpoint (Strict Read-Only) | KEEP | Keep | — |
| `dataset/*.csv` (`processed.csv`, `train_*`, `test_*`, `sample_submission.csv`) | Training, test, and processed IEEE-CIS CSVs | Active & historical datasets (Strict Read-Only) | KEEP | Keep | — |
| `outputs/graphs/transaction_graph.gpickle`, `outputs/predictions/`, `outputs/reports/` | Graph artifact & `utils/config.py` `REQUIRED_DIRECTORIES` | Created/referenced by `utils/config.py` | KEEP | Keep | — |
| `assets/logo.png` (0 bytes) | Brand placeholder asset | Explicitly protected in `AGENT.md` C.4 (`assets/logo.png`) | KEEP | Keep | — |
| `notebooks/*.ipynb` (`01`–`04`) | Offline EDA, feature engineering, graph & training notebooks | Historical notebooks | LEGACY | KEEP | — |
| `docs/technical-audit/*`, `docs/migration/*` | Pre-migration audit & migration specs | Historical documentation (`BUG-08`) | LEGACY | KEEP | — |
| `docs/FRONTEND_BACKEND_INTEGRATION_AUDIT.md`, `docs/FINAL_INTEGRATION_REPORT.md` | Active integration & QA reports | Current audit deliverables | KEEP | Keep | — |
| `Report/**` (chapters, `diagrams/`, `screenshots/`) | Academic project report & visuals | Project documentation deliverable | KEEP | Keep | — |
| `README.md`, `AGENT.md`, `BRANDING_AUDIT.md`, `DEVELOPMENT_CHECKLIST.md`, `.gitignore` | Core repo & agent governance docs | Essential project documentation | KEEP | Keep | — |
| `requirements.txt` (`scipy`, `imbalanced-learn`, `seaborn`, `plotly`, `streamlit`, `jupyter`, `ipykernel`, `joblib`, `openpyxl`, `tqdm`) | Python dependencies | Used by Streamlit/notebooks or transitive ML stack (`scipy` in `torch_geometric`/`sklearn`) | NEEDS INVESTIGATION | KEEP (Retain for Streamlit/notebooks & transitive safety) | Medium |
