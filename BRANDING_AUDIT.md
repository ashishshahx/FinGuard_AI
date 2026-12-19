# Branding Audit Report: GNN-XAI → FinGuard AI

**Audit Date:** 2026-12-11  
**Official Product Name:** **FinGuard AI**  
**Product Category:** AI-Powered Fraud Detection & Graph Intelligence Platform  
**Short Description:** An explainable Graph Neural Network platform for identifying suspicious transactions and potential fraud rings.  
**Frontend Application Name:** FinGuard AI

---

## 1. Repository Naming Audit Summary

An exhaustive scan of the repository (`.py`, `.md`, `.ipynb`, `.gitignore`, `requirements.txt`, `assets/`) identified the following prior branding and metadata:

- **Primary Old Product Names:** `GNN-XAI`, `GNN-XAI Fraud Ring Detection`, `GNN-XAI Fraud Detection`, `GNN-XAI Dashboard`, `Fraud-GNN`, `Fraud-GNN-XAI`
- **Package Metadata Files:** No `package.json` or `pyproject.toml` currently exists in the repository (Phase 2 frontend has not started).
- **Logo / Branding Assets:** `assets/logo.png` exists as a `0`-byte empty placeholder file and is not referenced by `app.py` or `streamlit_pages/*.py`. `assets/images/` is empty.

---

## 2. Inventory of Existing Branding References & Planned Actions

### A. References Updated to `FinGuard AI`

| File | Existing Branding Found | Action Taken / Planned |
| :--- | :--- | :--- |
| `app.py` | Header `GNN-XAI Fraud Ring Detection`, `page_title="GNN-XAI Fraud Detection"`, `st.sidebar.title("🕸️ GNN-XAI")`, `"Fraud Ring Detection System"`, `"GNN-XAI Dashboard"` | Rebrand UI titles, sidebar identity, and navigation group to **FinGuard AI** with official category and description |
| `streamlit_pages/Home.py` | Header `GNN-XAI Fraud Ring Detection`, `st.title("🕸️ GNN-XAI")`, welcome text, footer caption | Rebrand to **FinGuard AI**, official category, and short description |
| `streamlit_pages/Upload_Data.py` | Header `GNN-XAI Fraud Ring Detection`, sidebar `🔍 GNN-XAI`, `GNN-XAI pipeline`, footer | Rebrand UI/header/footer to **FinGuard AI** |
| `streamlit_pages/EDA.py` | Header `GNN-XAI Fraud Ring Detection`, `GNN-XAI Fraud Detection project`, sidebar `🔍 GNN-XAI`, footer | Rebrand UI/header/footer to **FinGuard AI** |
| `streamlit_pages/Fraud_Prediction.py` | Header `GNN-XAI Fraud Ring Detection`, sidebar `🔍 GNN-XAI`, footer | Rebrand UI/header/footer to **FinGuard AI** |
| `streamlit_pages/Graph_Visualization.py` | Header `GNN-XAI Fraud Ring Detection`, `GNN-XAI Fraud Ring Detection project`, sidebar `🔍 GNN-XAI`, footer | Rebrand UI/header/footer to **FinGuard AI** |
| `streamlit_pages/Explainability.py` | Header `GNN-XAI Fraud Ring Detection`, sidebar `🔍 GNN-XAI`, footer | Rebrand UI/header/footer to **FinGuard AI** |
| `README.md` | Title `# 🕸️ GNN-XAI: ...`, prose `GNN-XAI represents...`, `GNN-XAI combines:`, project summary | Rebrand product title, overview, and summary to **FinGuard AI** while preserving technical GNN/GAT/GNNExplainer details |
| `.gitignore` | Header `# GNN-XAI FRAUD RING DETECTION` | Update header comment to `# FINGUARD AI` |
| `backend/__init__.py`, `backend/main.py`, `backend/schemas/__init__.py`, `backend/tests/test_api.py` | Docstrings, startup/shutdown logs, FastAPI `title="GNN-XAI Fraud Ring Detection API"` | Rebrand FastAPI `title`, `description`, logs, and docstrings to **FinGuard AI** (API routes & JSON contracts unchanged) |
| `utils/config.py`, `utils/helper.py`, `utils/logger.py`, `utils/metrics.py` | Module docstrings & console banners (`GNN-XAI PROJECT CONFIGURATION`, `"Testing GNN-XAI Logger"`, `"project": "GNN-XAI"`) | Rebrand project header/print text to **FinGuard AI** without changing symbols or behavior |
| `graph/graph_builder.py`, `graph/graph_utils.py`, `graph/graph_visualizer.py` | Header `Project : GNN-XAI Fraud Ring Detection` | Update header comment to **FinGuard AI** |
| `preprocessing/data_loader.py`, `cleaning.py`, `feature_engineering.py`, `encoding.py` | Header `Project : GNN-XAI Fraud Ring Detection` | Update header comment to **FinGuard AI** |
| `explainability/explanation_visualizer.py` | Header `GNN-XAI: Explainable Graph Neural Network Framework`, `"===== GNN-XAI Explanation ====="` | Update header and report title to **FinGuard AI** |
| `docs/migration/*.md` | `GNN-XAI` product headers and Phase 2 frontend brand specs | Rebrand all Phase 2 specs, titles, and checklist references to **FinGuard AI** |
| `docs/technical-audit/PROJECT_OVERVIEW.md` | Project header `GNN-XAI` | Add official **FinGuard AI** rebranding header/note |

---

## 3. References Intentionally Preserved (Technical & Safety Reasons)

| Reference | Location | Reason Preserved |
| :--- | :--- | :--- |
| **`GNN`, `GAT`, `GCN`, `GraphSAGE`, `GNNExplainer`, `Graph Neural Network`, `Graph Attention Network`** | Across `models/`, `explainability/`, `streamlit_pages/`, `README.md`, `docs/` | Technical ML architecture and XAI methodology names, NOT product branding |
| **Python modules, classes & functions** (`GATFraudDetector`, `FraudGNNExplainer`, `FraudGraphBuilder`, `GraphUtils`, `utils/gnn_pipeline.py`) | Core ML & graph packages | Renaming modules/classes/functions would break imports and is prohibited |
| **Trained model checkpoint & dataset paths** (`saved_models/fraud_gat_model.pt`, `dataset/processed.csv`, `outputs/graphs/transaction_graph.gpickle`) | `saved_models/`, `dataset/`, `outputs/` | Must not modify or rename trained checkpoints or datasets |
| **API route paths & JSON contracts** (`/api/health`, `/api/datasets/*`, `/api/eda/*`, `/api/transactions/*`, `/api/predict/*`, `/api/graph/*`, `/api/explain`) | `backend/routers/*.py`, `backend/schemas/*.py` | Must not alter API contracts |
| **Environment variable `GNN_XAI_CORS_ORIGINS`** | `backend/core/config.py:67` | Preserved for backward compatibility with existing environment configurations |
| **Internal logger/log file identifiers** (`gnn_xai_backend`, `logs/gnn_xai.log`) | `backend/core/logging.py:9`, `utils/logger.py:34` | Internal technical log identifiers |
| **Executed Jupyter notebook cell outputs & legacy paths** (`D:\Project\Fraud-GNN-XAI`, `GNN-XAI Model Training`) | `notebooks/01_EDA.ipynb`–`04_Model_Training.ipynb` | Executed notebook outputs reflect historical runs; modifying `.ipynb` files risks corrupting recorded notebook state |
| **Workspace folder name (`Fraud-GNN`)** | Filesystem root `c:\Users\Ashish\iashish\Our Project\Codes\Fraud-GNN` | Active workspace folder path on disk |
| **Empty placeholder `assets/logo.png`** | `assets/logo.png` (0 bytes) | Per safety rules, no random/unrelated replacement logo was generated |

---

## 4. Verification Results

1. **Repository Re-Scan (`GNN-XAI`, `GNN_XAI`, `gnn-xai`, `gnn_xai`, `Fraud-GNN-XAI`):**
   - **0** remaining occurrences in active UI (`app.py`, `streamlit_pages/*.py`), `README.md`, `.gitignore`, `backend/main.py`, `models/`, `graph/`, `preprocessing/`, or `explainability/`.
   - Remaining matches are strictly the intentional preservations listed in Section 3 (`GNN_XAI_CORS_ORIGINS` in `backend/core/config.py`, `gnn_xai_backend` in `backend/core/logging.py`, `logs/gnn_xai.log` in `utils/logger.py`, historical audit notes in `BRANDING_AUDIT.md` / `docs/`, and executed notebook history in `notebooks/*.ipynb`).
2. **Technical Terminology Check:** `GAT`, `GNN`, `GCN`, `GraphSAGE`, `GNNExplainer`, `Graph Neural Network`, and `Graph Attention Network` remain preserved across all technical files and descriptions.
3. **Python Syntax Compilation:** `app.py`, all 6 `streamlit_pages/*.py`, and all `backend/**/*.py` compiled cleanly via `py_compile`.
4. **Backend Test Suite:** `.\.venv\Scripts\python.exe -m pytest backend/tests/test_api.py -v` -> **9 passed in 10.99s** (zero failures).
5. **Git Status:** No `.git` directory exists in this workspace, so `git diff` is not applicable; all modified files are enumerated in Section 2 above.
6. **Checklist Update:** Updated `docs/migration/MIGRATION_CHECKLIST.md` (`DEVELOPMENT_CHECKLIST.md` does not exist in this repository).
7. **Safety Confirmation:** `saved_models/fraud_gat_model.pt`, `dataset/*.csv`, API routes/contracts, ML logic, and Streamlit app structure remain intact; Phase 2 frontend development has not started.
