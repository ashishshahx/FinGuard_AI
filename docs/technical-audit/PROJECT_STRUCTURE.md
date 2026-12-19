# Project Structure

Complete inventory of all files and directories observed in `c:\Users\Ashish\iashish\Our Project\Codes\Fraud-GNN` as of 2026-12-11.

---

## 1. Directory Tree Overview

```text
Fraud-GNN/
├── .gitignore                          # 225 lines (contains accidental markdown ``` fences)
├── app.py                              # 212 lines - Streamlit multipage entry point
├── README.md                           # 1,008 lines - Academic project documentation
├── requirements.txt                    # 44 lines - Unpinned pip dependencies
├── assets/
│   ├── images/                         # Empty directory
│   └── logo.png                        # 0-byte empty placeholder file
├── dataset/
│   ├── processed.csv                   # 85.67 MB (590,540 rows x 20 cols)
│   ├── sample_submission.csv           # 6.08 MB (Kaggle IEEE-CIS submission template)
│   ├── test_identity.csv               # 25.80 MB (41 cols, hyphenated id-01..id-38)
│   ├── test_transaction.csv            # 613.19 MB (393 cols)
│   ├── train_identity.csv              # 26.53 MB (41 cols, underscored id_01..id_38)
│   └── train_transaction.csv           # 683.35 MB (394 cols)
├── explainability/
│   ├── explanation_visualizer.py       # 818 lines - Matplotlib XAI chart/report generator
│   └── gnn_explainer.py                # 811 lines - PyG GNNExplainer wrapper
├── graph/
│   ├── graph_builder.py                # 756 lines - FraudGraphBuilder (NetworkX)
│   ├── graph_utils.py                  # 1,356 lines - GraphUtils analytics & persistence
│   └── graph_visualizer.py             # 1,209 lines - FraudGraphVisualizer (Matplotlib + GraphML)
├── models/
│   ├── evaluate.py                     # 709 lines - Model loading & evaluation metrics
│   ├── gat_model.py                    # 330 lines - GATFraudDetector
│   ├── gcn_model.py                    # 293 lines - GCNFraudDetector
│   ├── graphsage_model.py              # 304 lines - GraphSAGEFraudDetector
│   ├── predict.py                      # 746 lines - Single & batch GNN inference helpers
│   └── train.py                        # 795 lines - Training loop & checkpoint saving
├── notebooks/
│   ├── 01_EDA.ipynb                    # 43 cells - Exploratory Data Analysis
│   ├── 02_Feature_Engineering.ipynb    # 21 cells - Generates dataset/processed.csv
│   ├── 03_Graph_Building.ipynb         # 47 cells - Generates transaction_graph.gpickle
│   └── 04_Model_Training.ipynb         # 19 cells - Incomplete/unfinished training notebook
├── outputs/
│   ├── graphs/
│   │   └── transaction_graph.gpickle   # 351.84 KB - Pickled 500-node, 6,750-edge NetworkX Graph
│   ├── predictions/                    # Empty directory
│   └── reports/                        # Empty directory
├── preprocessing/
│   ├── cleaning.py                     # 495 lines - DataCleaner
│   ├── data_loader.py                  # 608 lines - DataLoader
│   ├── encoding.py                     # 542 lines - DataEncoder
│   └── feature_engineering.py          # 760 lines - FeatureEngineer
├── saved_models/
│   └── fraud_gat_model.pt              # 89.35 KB - Trained GAT checkpoint (14 input features)
├── streamlit_pages/
│   ├── EDA.py                          # 1,054 lines - Interactive EDA dashboard page
│   ├── Explainability.py               # 1,273 lines - Local graph + GNNExplainer page
│   ├── Fraud_Prediction.py             # 758 lines - Single & batch GAT scoring page
│   ├── Graph_Visualization.py          # 1,260 lines - Plotly network & fraud ring page
│   ├── Home.py                         # 474 lines - Static project overview page
│   └── Upload_Data.py                  # 702 lines - CSV upload, inspection & save page
└── utils/
    ├── config.py                       # 331 lines - Central config constants (mostly unused)
    ├── gnn_pipeline.py                 # 412 lines - End-to-end GAT graph/train/score/explain pipeline
    ├── helper.py                       # 696 lines - General utilities (unused by app)
    ├── logger.py                       # 477 lines - Central logger (unused by app)
    └── metrics.py                      # 541 lines - FraudMetrics class (unused by app)
```

*(Excluded from tree: `.venv/` virtual environment created during setup verification, and `__pycache__/` bytecode directories containing legacy `.cpython-310.pyc`, `.cpython-311.pyc`, and `.cpython-313.pyc` artifacts.)*

---

## 2. Detailed File & Module Inventory

### Root Files

| File | Size / Lines | Purpose | Notes |
| :--- | :--- | :--- | :--- |
| `app.py` | 4,767 B / 212 lines | Main Streamlit application entry point; sets page config, validates existence of all 6 pages in `streamlit_pages/`, configures sidebar branding, and runs `st.navigation(pages)` | Only file calling `st.set_page_config()` |
| `requirements.txt` | 500 B / 44 lines | Pip dependency list | Unpinned versions; includes 5 unused packages (`scipy` direct, `imbalanced-learn`, `joblib`, `openpyxl`, `tqdm`) |
| `README.md` | 17,029 B / 1,008 lines | Comprehensive project narrative, architecture diagrams, setup instructions | Wrapped in a ````markdown` fence |
| `.gitignore` | 5,298 B / 225 lines | Git ignore rules for Python caches, `.venv/`, `.env`, large CSVs, `.pt`/`.pkl`, outputs | Wrapped in ````gitignore` fences on lines 1 and 225 (breaks real `.gitignore` parsing if Git is initialized); references `.gitkeep` files that do not exist |

### `streamlit_pages/`

| File | Size / Lines | Key Purpose |
| :--- | :--- | :--- |
| `Home.py` | 10,351 B / 474 lines | Static educational/conceptual introduction to GNN, GAT, XAI, and dashboard usage |
| `Upload_Data.py` | 15,315 B / 702 lines | Upload CSV (`st.file_uploader`), validate `TransactionID`/`isFraud`, preview, analyze missingness, optionally save as `uploaded_data.csv` or overwrite `processed.csv` |
| `EDA.py` | 21,262 B / 1,054 lines | Interactive exploratory analysis on `processed.csv` or `uploaded_data.csv` (`nrows` slider 1,000–100,000) with Plotly charts |
| `Fraud_Prediction.py` | 16,092 B / 758 lines | Single-transaction and batch GAT scoring via `utils.gnn_pipeline` and CSV download |
| `Graph_Visualization.py` | 23,938 B / 1,260 lines | Builds single-attribute NetworkX similarity graph (up to 500 rows), computes components/fraud-ring candidates, renders Plotly network, exports edges CSV |
| `Explainability.py` | 25,099 B / 1,273 lines | Displays local entity neighborhood graph, raw feature values, and triggers `utils.gnn_pipeline.explain_transaction()` |

### `utils/`

| File | Size / Lines | Key Classes / Functions | Active Usage |
| :--- | :--- | :--- | :--- |
| `config.py` | 7,568 B / 331 lines | Path constants, `RELATIONSHIP_COLUMNS = ["card1", "addr1"]`, model/training hyperparameters, `create_directories()`, `validate_config()` | Only `RELATIONSHIP_COLUMNS` is imported (by `utils/gnn_pipeline.py`) |
| `gnn_pipeline.py` | 12,517 B / 412 lines | `numeric_feature_columns`, `sample_from_dataframe`, `load_processed_sample`, `dataframe_to_pyg`, `train_processed_dataset`, `load_gat_checkpoint`, `score_dataframe`, `score_single_transaction`, `explain_transaction` | **Core runtime orchestrator** used by `models/train.py`, `Fraud_Prediction.py`, `Explainability.py` |
| `helper.py` | 14,303 B / 696 lines | `set_seed`, `check_file`, `check_directory`, `save_json`, `load_json`, `tensor_to_numpy`, `numpy_to_tensor`, `get_device`, `Timer`, `safe_percentage`, `get_file_size` | **Unused** by all other modules |
| `logger.py` | 10,068 B / 477 lines | `get_logger`, `LOGS_DIR` (`logs/gnn_xai.log`), training/prediction/graph/explanation log helpers | **Unused** by all other modules (modules define local `logging.getLogger(__name__)`) |
| `metrics.py` | 12,440 B / 541 lines | `FraudMetrics`, `calculate_metrics`, `print_metrics` | **Unused** by `models/evaluate.py` and UI pages |

### `models/`

| File | Size / Lines | Key Classes / Functions | Active Usage |
| :--- | :--- | :--- | :--- |
| `gat_model.py` | 7,466 B / 330 lines | `GATFraudDetector`, `create_gat_model`, `count_parameters` | Used by `gnn_pipeline.py`, `train.py`, `evaluate.py`, `predict.py` |
| `gcn_model.py` | 6,474 B / 293 lines | `GCNFraudDetector`, `create_gcn_model`, `count_parameters` | Imported in `train.py`, `evaluate.py`, `predict.py`; never instantiated in active GAT workflow |
| `graphsage_model.py` | 6,934 B / 304 lines | `GraphSAGEFraudDetector`, `create_graphsage_model`, `count_parameters` | Imported in `train.py`, `evaluate.py`, `predict.py`; never instantiated in active GAT workflow |
| `train.py` | 18,857 B / 795 lines | `create_graph_data`, `create_model`, `train_model`, `save_model`, `evaluate_accuracy`, `main` | Called by `gnn_pipeline.py`; runnable as CLI script |
| `evaluate.py` | 15,603 B / 709 lines | `load_model`, `predict`, `calculate_metrics`, `print_evaluation_results`, `evaluate_model`, `main` | Standalone CLI script (not called by UI) |
| `predict.py` | 16,789 B / 746 lines | `load_trained_model`, `prepare_graph_data`, `predict_all_nodes`, `predict_transaction`, `predict_with_threshold`, `main` | `predict_all_nodes` & `predict_transaction` imported by `gnn_pipeline.py` |

### `graph/`

| File | Size / Lines | Key Classes / Functions | Active Usage |
| :--- | :--- | :--- | :--- |
| `graph_builder.py` | 19,262 B / 756 lines | `FraudGraphBuilder` (`build_graph`, `graph_statistics`, `fraud_statistics`, star-cap `max_group_size=30`) | Used by `utils/gnn_pipeline.py` and `03_Graph_Building.ipynb` |
| `graph_utils.py` | 33,286 B / 1,356 lines | `GraphUtils` (degree analysis, components, suspicious components, strong relationships, fraud neighbor counts, save/load pickle) | Used by `03_Graph_Building.ipynb` only (not by Streamlit UI) |
| `graph_visualizer.py` | 30,953 B / 1,209 lines | `FraudGraphVisualizer` (Matplotlib graph plotting, GraphML export) | Used by `03_Graph_Building.ipynb` only |

### `preprocessing/`

| File | Size / Lines | Key Classes / Functions | Active Usage |
| :--- | :--- | :--- | :--- |
| `data_loader.py` | 15,591 B / 608 lines | `DataLoader` (merges `train_transaction.csv` + `train_identity.csv` into `processed.csv` without feature engineering) | Imported by `cleaning.py` (broken import path); standalone |
| `cleaning.py` | 14,600 B / 495 lines | `DataCleaner` (dedup, `inf` -> `NaN`, drop >95% missing cols, median fill `TransactionAmt`, downcast dtypes, save `cleaned_data.csv`) | Standalone; not used by UI or notebooks |
| `feature_engineering.py` | 22,885 B / 760 lines | `FeatureEngineer` (amount, time, card, device, email, frequency, interaction features -> `feature_engineered.csv`) | Standalone; schema differs from `processed.csv` |
| `encoding.py` | 14,885 B / 542 lines | `DataEncoder` (`LabelEncoder` per categorical column, unseen -> `-1`, pickle save/load `saved_models/encoders.pkl`) | Standalone; not used by UI or `processed.csv` |

### `explainability/`

| File | Size / Lines | Key Classes / Functions | Active Usage |
| :--- | :--- | :--- | :--- |
| `gnn_explainer.py` | 19,627 B / 811 lines | `FraudGNNExplainer` (PyG `Explainer` + `GNNExplainer(epochs=50)`), `print_explanation` | Used by `utils/gnn_pipeline.py` (`explain_transaction`) |
| `explanation_visualizer.py` | 19,747 B / 818 lines | `ExplanationVisualizer` (Matplotlib bar/graph PNGs + text summary) | Standalone; dict keys do not match `FraudGNNExplainer` output |

### `notebooks/`

| Notebook | Cells / Size | Purpose & State |
| :--- | :--- | :--- |
| `01_EDA.ipynb` | 43 cells / 454.8 KB | Executed EDA on raw `train_transaction.csv` and `train_identity.csv` (cells 27, 28, 30 unexecuted) |
| `02_Feature_Engineering.ipynb` | 21 cells / 86.7 KB | Executed pipeline that generated `dataset/processed.csv` (20 columns, frequency-encoded categoricals) |
| `03_Graph_Building.ipynb` | 47 cells / 1.53 MB | Executed graph build on first 500 rows; generated `outputs/graphs/transaction_graph.gpickle` |
| `04_Model_Training.ipynb` | 19 cells / 26.4 KB | **Unfinished**; stops mid-way at mapping `transaction_to_index` before model instantiation or training |

### Unused, Empty, Duplicate, or Legacy Artifacts

1. **`assets/logo.png` (0 bytes)** and **`assets/images/` (empty)** — placeholder assets never referenced in code.
2. **`outputs/predictions/`** and **`outputs/reports/`** — empty directories.
3. **`utils/helper.py`, `utils/logger.py`, `utils/metrics.py`** — complete utility modules never imported by the application.
4. **Unused `preprocessing/` pipeline files** — `cleaning.py`, `feature_engineering.py`, `encoding.py` form a separate offline pipeline that does not match `notebooks/02_Feature_Engineering.ipynb` / `dataset/processed.csv`.
5. **Legacy `__pycache__/*.pyc`** — leftover bytecode from Python `3.10`, `3.11`, and `3.13` runs.
6. **`dataset/test_transaction.csv`, `dataset/test_identity.csv`, `dataset/sample_submission.csv`** — raw Kaggle test/submission files never referenced anywhere in code.
