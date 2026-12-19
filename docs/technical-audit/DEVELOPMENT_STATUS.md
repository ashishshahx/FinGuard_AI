# Development Status Report

Audit of implementation completeness across all modules in `Fraud-GNN` as verified on `2026-12-11`.

---

## 1. Feature & Module Status Matrix

| Component / Feature | Status | Evidence & Notes |
| :--- | :--- | :--- |
| **Streamlit App Shell & Navigation (`app.py`)** | **Implemented & Working** | Verified serving HTTP `200` on `http://localhost:8501` |
| **Home Page (`streamlit_pages/Home.py`)** | **Implemented & Working** | Static educational content; contains mixed English/Hinglish text |
| **Upload Data Page (`streamlit_pages/Upload_Data.py`)** | **Implemented (with Risk)** | Uploads & previews CSV; allows overwriting `dataset/processed.csv` even if required columns fail validation |
| **EDA Page (`streamlit_pages/EDA.py`)** | **Implemented & Working** | Loads `processed.csv` (`nrows` 1k–100k) and renders 7 Plotly Express charts + summary tables |
| **Fraud Prediction — Single & Batch (`Fraud_Prediction.py` + `utils/gnn_pipeline.py`)** | **Implemented & Working** | Verified end-to-end `score_single_transaction()` against `dataset/processed.csv` and `saved_models/fraud_gat_model.pt`; batch silently caps at 1,500 rows |
| **Graph Visualization Page (`Graph_Visualization.py`)** | **Implemented (Coupled / Uncapped)** | Renders interactive Plotly network and fraud-ring candidates, but duplicates graph construction inline without `FraudGraphBuilder`'s `max_group_size=30` cap |
| **Explainability Page — Local Graph (`Explainability.py`)** | **Partially Implemented** | Displays local single-entity neighborhood and raw feature table before running XAI |
| **Explainability — GNNExplainer (`gnn_explainer.py` + `Explainability.py`)** | **Broken (Runtime Error)** | Verified crash: `RuntimeError: a Tensor with 14 elements cannot be converted to Scalar` at `explainability/gnn_explainer.py:320` |
| **XAI Matplotlib Visualizer (`explanation_visualizer.py`)** | **Implemented (Disconnected & Broken Integration)** | Not wired to UI; expected dict keys mismatch `FraudGNNExplainer` output |
| **GAT Model (`models/gat_model.py`, `models/train.py`, `models/predict.py`)** | **Implemented & Working** | Trained checkpoint `saved_models/fraud_gat_model.pt` (`input_dim=14`) exists and scores transactions |
| **GCN & GraphSAGE Models (`gcn_model.py`, `graphsage_model.py`)** | **Partially Implemented** | Architectures and `create_model()` branches exist, pass dummy forward passes, but are never trained, saved, or selectable in UI |
| **Model Evaluation CLI (`models/evaluate.py`)** | **Broken (`main()`)** | `evaluate.py` `main()` crashes with `size mismatch` (`14` vs hardcoded dummy `16`) |
| **Metrics Utility (`utils/metrics.py`)** | **Implemented (Unused)** | Passes self-test; not imported by `models/evaluate.py` or UI |
| **Graph Builder & Utils (`graph/graph_builder.py`, `graph_utils.py`, `graph_visualizer.py`)** | **Implemented & Working** | `graph_builder.py` used by `gnn_pipeline.py`; `graph_utils.py` & `graph_visualizer.py` only used in `03_Graph_Building.ipynb` |
| **Offline Preprocessing (`preprocessing/*.py`)** | **Partially Implemented / Divergent** | `cleaning.py` has broken `from data_loader` import; `feature_engineering.py` & `encoding.py` use a different schema than `dataset/processed.csv` |
| **Notebooks (`01`–`04`)** | **3 Complete, 1 Incomplete** | `01_EDA`, `02_Feature_Engineering`, `03_Graph_Building` are populated (`02` created `processed.csv`; `03` created `transaction_graph.gpickle`); `04_Model_Training.ipynb` is **incomplete** |
| **Logging & Helpers (`utils/logger.py`, `utils/helper.py`)** | **Implemented (Unused)** | Neither module is imported by any runtime code |
| **HTTP API / Backend Server** | **Missing** | No FastAPI/Flask server exists |
| **Database / ORM** | **Missing** | No database exists; file-based CSV/`.pt`/`.gpickle` storage only |
| **Authentication / Authorization** | **Missing** | No login or access control |
| **Automated Tests & CI/CD** | **Missing** | No `tests/` folder, `pytest` suite, or deployment config |
| **Assets (`assets/logo.png`)** | **Empty / Broken** | `assets/logo.png` is `0` bytes; `assets/images/` is empty |

---

## 2. Unverified Items

- **Full `train_processed_dataset()` Re-training Run:** Not executed during audit to avoid overwriting the existing `saved_models/fraud_gat_model.pt` checkpoint (rule: do not modify existing files/artifacts). Note that inspecting `processed.csv` (20 cols -> 18 numeric features) vs `fraud_gat_model.pt` (`input_dim=14`) confirms the checkpoint was trained on an earlier 14-feature subset.
- **Full `preprocessing/cleaning.py`, `feature_engineering.py`, `data_loader.py` Execution on 590k-row Raw CSVs:** Not executed to avoid creating/overwriting `dataset/cleaned_data.csv`, `dataset/feature_engineered.csv`, or `dataset/processed.csv`.
- **Browser UI Click-Through of All 6 Pages:** HTTP `200` on `app.py` and in-process Python tests of `score_single_transaction()` and `explain_transaction()` were executed; interactive browser clicks across all 6 Streamlit pages were not automated.
