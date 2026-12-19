# FinGuard AI — Repository Cleanup & Optimization Report

**Date:** 2026-12-19  
**Scope:** Safe removal of verified unused files, orphaned components, dead assets/CSS/exports, empty folders, and unused npm dependencies across the FinGuard AI repository.

---

## 1. Initial Repository Condition

- **Total non-ignored files inspected:** `212` (excluding `.venv/`, `node_modules/`, `.next/`, `__pycache__/`, `.pytest_cache/`)
- **Empty directories detected:** `3` (`frontend/public/images`, `outputs/predictions`, `outputs/reports`) + `assets/logo.png` (`0` bytes, protected placeholder)
- **Git status:** Workspace does not contain a `.git` repository (`fatal: not a git repository`).
- **Key bloat identified:**
  - `3` orphaned legacy frontend components (`OverviewDashboard.tsx`, `Sidebar.tsx`, `SystemReadinessPanel.tsx`) left unused after the landing/header redesign.
  - `5` default `create-next-app` starter SVGs and `1` empty `images/` directory in `frontend/public/`.
  - Unused CSS utility classes/keyframes in `frontend/src/app/globals.css`, unused helper `formatCurrencyLike` in `frontend/src/lib/chart-theme.ts`, and unused metadata (`stepNumber`, `getRouteMeta`) in `frontend/src/config/navigation.ts`.
  - `2` unused direct npm dependencies (`clsx`, `tailwind-merge`) superseded by `cn` (`^0.5.2`) in `frontend/src/lib/utils.ts`.

---

## 2. Total Files Inspected

- **212** non-ignored project files across `frontend/`, `backend/`, `models/`, `graph/`, `explainability/`, `preprocessing/`, `utils/`, `streamlit_pages/`, `dataset/`, `saved_models/`, `outputs/`, `notebooks/`, `docs/`, `Report/`, and root configuration/docs.
- **58** Python files analyzed via AST import graph (`backend/` + ML/graph/preprocessing/utils + Streamlit).
- **All `.ts`/`.tsx`/`.css`/`.mjs` files** in `frontend/` analyzed via import resolution and repo-wide symbol/CSS/asset reference checks.

---

## 3. Files Removed

| File | Original Size | Reason Removed |
|---|---|---|
| `frontend/src/components/overview/OverviewDashboard.tsx` | `30,335` bytes | Orphaned dark-theme dashboard; `/` renders `HomeLanding.tsx` |
| `frontend/src/components/layout/Sidebar.tsx` | `7,708` bytes | Orphaned desktop sidebar; `AppShell.tsx` uses `Header.tsx` + `MobileSidebar.tsx` |
| `frontend/src/components/shared/SystemReadinessPanel.tsx` | `10,647` bytes | Only imported by orphaned `OverviewDashboard.tsx` / `Sidebar.tsx` |
| `frontend/public/file.svg` | `391` bytes | Unused default Next.js template SVG |
| `frontend/public/globe.svg` | `1,035` bytes | Unused default Next.js template SVG |
| `frontend/public/next.svg` | `1,375` bytes | Unused default Next.js template SVG |
| `frontend/public/vercel.svg` | `128` bytes | Unused default Next.js template SVG |
| `frontend/public/window.svg` | `385` bytes | Unused default Next.js template SVG |

**Total files deleted:** `8` files.

---

## 4. Folders Removed

- `frontend/public/images` (empty unused folder)
- `frontend/public` (became empty after removing the 5 unused starter SVGs and `images/`)

**Retained intentionally:** `outputs/predictions/` and `outputs/reports/` are listed in `utils/config.py` (`REQUIRED_DIRECTORIES`), so they were preserved.

---

## 5. Dependencies Removed

- **`frontend/package.json` & `frontend/package-lock.json`:** Uninstalled unused direct dependencies `clsx` (`^2.1.1`) and `tailwind-merge` (`^3.7.3`) via `npm uninstall clsx tailwind-merge --legacy-peer-deps --offline`.
  - `src/lib/utils.ts` uses `cn` (`^0.5.2`) exclusively.
  - `clsx` remains solely as a transitive dependency of `class-variance-authority`; `tailwind-merge` was removed from `node_modules` (`removed 1 package`).
- **`requirements.txt`:** No packages removed; offline/notebook/Streamlit packages (`streamlit`, `plotly`, `seaborn`, `tqdm`, `jupyter`, `ipykernel`, `scipy`, `imbalanced-learn`, `joblib`, `openpyxl`) were retained safely so legacy Streamlit and notebooks remain intact.

---

## 6. Duplicate Code Eliminated

- Removed `OverviewDashboard.tsx` (overlapping with live `HomeLanding.tsx` + `/eda` analytics).
- Removed `Sidebar.tsx` (superseded by `Header.tsx` + `MobileSidebar.tsx`).
- Removed unused `formatCurrencyLike` from `frontend/src/lib/chart-theme.ts` and unused `stepNumber` / `getRouteMeta` from `frontend/src/config/navigation.ts`.
- Removed unused CSS classes and keyframes (`.fg-animate-pop`, `@keyframes pop-in`, `.fg-drift-slower`, `.fg-shadow-sm`, `.fg-shadow-lg`, `.fg-shadow-xl`, `.fg-shadow-dark`, `.fg-radius-asymmetric`) from `frontend/src/app/globals.css`.

---

## 7. Legacy Components Removed vs. Retained

- **Removed:** Orphaned Next.js migration-era UI files (`OverviewDashboard.tsx`, `Sidebar.tsx`, `SystemReadinessPanel.tsx`).
- **Retained (Protected):** `app.py` and `streamlit_pages/*.py` (`6` files) remain intact per `AGENT.md` Section B.3 (`"Preserve all 6 routes, API endpoints, and legacy Streamlit pages"`), along with protected ML/graph/preprocessing modules (`models/`, `graph/`, `explainability/`, `preprocessing/`, `utils/`) per `AGENT.md` Section C.3.

---

## 8. Files Intentionally Retained

- **Trained Model & Datasets:** `saved_models/fraud_gat_model.pt`, `dataset/processed.csv`, `dataset/train_*.csv`, `dataset/test_*.csv`, `dataset/sample_submission.csv`, `outputs/graphs/transaction_graph.gpickle`.
- **Active Frontend & Backend:** All 6 Next.js routes, active components, hooks, `api.ts`, tests, `e2e/browser-qa.mjs`, all 7 FastAPI routers, services, schemas, and `backend/tests/test_api.py`.
- **Brand & Config:** `assets/logo.png` (protected placeholder), `frontend/.env.*`, `frontend/components.json`, `requirements.txt`, `package.json`, `package-lock.json`.
- **Documentation & Notebooks:** `README.md`, `AGENT.md`, `BRANDING_AUDIT.md`, `DEVELOPMENT_CHECKLIST.md`, `docs/*`, `Report/*`, `notebooks/*`.

---

## 9. Space Saved

- **Source & asset files removed:** `52,004` bytes (`~50.8 KB`) across the 8 deleted files + dead CSS/TS trims (`~1.5 KB`).
- **Frontend CSS bundle:** `next build` CSS chunk reduced from `17.3 kB` to `16.9 kB`.
- **Dependencies:** `1` unused package (`tailwind-merge`) removed from `frontend/node_modules/` and `clsx` + `tailwind-merge` removed from direct dependencies in `package.json`.

---

## 10. Tests Executed and Actual Results (Post-Cleanup)

| Check | Command | Actual Result | Status |
|---|---|---|---|
| TypeScript | `Push-Location frontend; npx tsc --noEmit` | Exit `0` (`0` errors) | **PASS** |
| ESLint | `Push-Location frontend; npm run lint` | Exit `0` (`0` errors, `0` warnings) | **PASS** |
| Vitest Unit Tests | `Push-Location frontend; npm test` | `4` test files passed, `15/15` tests passed (`5.79s`) | **PASS** |
| Production Build | `Push-Location frontend; npm run build` | Compiled in `7.4s`, `10/10` static pages (`237 kB` shared, `0` errors) | **PASS** |
| Backend Pytest | `.\.venv\Scripts\python.exe -m pytest backend/tests/test_api.py -v` | `13/13` passed (`16.58s`) | **PASS** |
| Standalone ML Eval | `.\.venv\Scripts\python.exe models/evaluate.py` | Exit `0` (`Evaluation completed successfully.`) | **PASS** |
| Preprocessing Import | `.\.venv\Scripts\python.exe -c "import preprocessing.cleaning as c; print(c.DataLoader.__name__)"` | `CLEANING_IMPORT_OK: DataLoader` (exit `0`) | **PASS** |
| Live Chrome E2E QA | `node e2e/browser-qa.mjs` (`127.0.0.1:8011` + `localhost:3011`) | `3` viewports × `6` routes (`0` overflow), `6` E2E workflows + downloads passed, `0` console/page errors (`1m 15s`) | **PASS** |

---

## 11. Remaining Cleanup Opportunities (Requires Explicit Policy/User Decision)

1. **Legacy Streamlit UI (`app.py`, `streamlit_pages/*.py`, `streamlit` + `plotly` in `requirements.txt`):** Currently kept per `AGENT.md` B.3. Can be archived or removed only if the user decides to retire the standalone Streamlit reference app.
2. **Historical Docs (`docs/technical-audit/`, `docs/migration/`) & Offline Visualizers (`graph/graph_visualizer.py`, `explainability/explanation_visualizer.py`):** Kept as reference/protected modules; can be archived if no longer needed for academic submission.
3. **Unused CSS root variables (`--shadow-sm`, `--shadow-md`, `--shadow-5`, `--radius-asymmetric` in `globals.css`):** Retained conservatively because `--shadow-lg`/`--shadow-xl` matched shadcn Tailwind classes; can be audited individually if desired.
4. **Unused `requirements.txt` entries (`joblib`, `openpyxl`, `imbalanced-learn`, `scipy`):** Retained conservatively pending confirmation that no offline notebook or transitive runtime path requires them.
