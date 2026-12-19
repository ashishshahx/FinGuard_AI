# Backend & Business Logic Audit

**Architecture Finding:** There is **no separate backend service** (no FastAPI, Flask, Django, WSGI/ASGI server, or REST/GraphQL endpoints). All business logic is implemented as local Python modules invoked either directly by Streamlit page scripts or via CLI `main()` entry points.

---

## 1. Runtime Orchestration Module (`utils/gnn_pipeline.py`)

This 412-line module is the **only bridge** connecting the Streamlit UI (`Fraud_Prediction.py`, `Explainability.py`) and `models/train.py` to the underlying ML/graph modules.

### Constants
- `FEATURE_EXCLUDE = {"TransactionID", "isFraud"}`
- `DEFAULT_SAMPLE_SIZE = 1200`
- `DEFAULT_TRAIN_EPOCHS = 25`
- `MAX_FEATURES = 64`
- `PREFERRED_FEATURES`: 29 prioritized IEEE-CIS numeric column names (`TransactionAmt`, `TransactionDT`, `card1..card5`, `addr1..addr2`, `dist1..dist2`, `C1..C14`, `D1..D15`).

### Functions
1. **`numeric_feature_columns(df)`**: Selects numeric columns excluding `TransactionID` and `isFraud`, prioritizing `PREFERRED_FEATURES` first and capping at `MAX_FEATURES = 64`. Raises `ValueError` if none found.
2. **`sample_from_dataframe(df, sample_size=1200, random_state=42, extra_ids=None)`**: Stratified sampling when `isFraud` has `>1` unique class (`n_fraud = min(len(fraud), max(sample_size // 10, 50))`), ensuring `extra_ids` (e.g., target `TransactionID`) are included and deduplicated.
3. **`load_processed_sample(csv_path, sample_size=1200, ..., max_rows=80000)`**: Reads up to `80,000` rows from CSV and calls `sample_from_dataframe`.
4. **`dataframe_to_pyg(df, feature_columns=None, scaler=None, fit_scaler=False)`**:
   - Synthesizes `TransactionID` / `isFraud=0` if absent.
   - Coerces selected features to `float32`, fills `NaN` with `0.0`, applies `StandardScaler`.
   - Builds undirected `nx.Graph` via `FraudGraphBuilder(relationship_columns=["card1", "addr1"])` (falls back to `("card1", "addr1", "card2")`).
   - Converts edges to bidirectional `edge_index` (`[2, 2*E]`), or self-loops `[i, i]` if zero edges exist.
   - Returns `(Data(x, edge_index, y), scaler, feature_columns, node_ids)`.
5. **`train_processed_dataset(csv_path=None, sample_size=1200, epochs=25)`**:
   - Samples `processed.csv`, builds PyG graph (`70/15/15` stratified split via `create_graph_data`), creates `GATFraudDetector`, trains with class-weighted `nn.CrossEntropyLoss` (`total / (2 * class_count)`) and `Adam(lr=0.001, weight_decay=0.0001)`, saves checkpoint via `save_model()`, then re-loads and appends `feature_columns`, `scaler_mean`, `scaler_scale`, and `relationship_columns` to `saved_models/fraud_gat_model.pt`.
6. **`load_gat_checkpoint(model_path)`**: Loads `.pt` with `weights_only=False`, instantiates `GATFraudDetector` in `.eval()` mode, reconstructs `StandardScaler` from `scaler_mean` / `scaler_scale`.
7. **`score_dataframe(df, model_path)`**: Runs `load_gat_checkpoint` + `dataframe_to_pyg` + `predict_all_nodes`, returning `df` copy with `predicted_class`, `fraud_probability`, `non_fraud_probability`, `prediction_label`, `graph_node_index`.
8. **`score_single_transaction(df, transaction_id, model_path)`**: Calls `score_dataframe` and extracts the matching `TransactionID` row as a Python `dict`.
9. **`explain_transaction(df, transaction_id, model_path, top_k=10)`**: Loads checkpoint, builds PyG `Data`, locates `node_index`, instantiates `FraudGNNExplainer`, runs `explain_node` and `get_prediction`, and extracts `feature_importance`, `edge_importance`, and `important_neighbors`.

---

## 2. GNN Model Architectures (`models/`)

All three models inherit `torch.nn.Module` and output raw logits of shape `[num_nodes, 2]` (class `0 = Non-Fraud`, class `1 = Fraud`):

| Class | File | Architecture | Status |
| :--- | :--- | :--- | :--- |
| `GATFraudDetector` | `models/gat_model.py` | `GATConv(in, hidden=64, heads=4, concat=True)` -> `ELU` -> `Dropout(0.3)` -> `GATConv(256, 64, heads=1, concat=False)` -> `ELU` -> `Dropout(0.3)` -> `Linear(64, 2)` | **Active** (used in `gnn_pipeline.py` & UI) |
| `GCNFraudDetector` | `models/gcn_model.py` | `GCNConv(in, 64)` -> `ReLU` -> `Dropout(0.3)` -> `GCNConv(64, 64)` -> `ReLU` -> `Dropout(0.3)` -> `Linear(64, 2)` | Implemented, **not wired to UI or checkpoint** |
| `GraphSAGEFraudDetector` | `models/graphsage_model.py` | `SAGEConv(in, 64)` -> `ReLU` -> `Dropout(0.3)` -> `SAGEConv(64, 64)` -> `ReLU` -> `Dropout(0.3)` -> `Linear(64, 2)` | Implemented, **not wired to UI or checkpoint** |

### Training, Evaluation & Inference Scripts (`models/`)
- **`models/train.py`**: Provides `create_graph_data()` (stratified 70/15/15 split with `_safe_stratify`), `create_model("GAT"|"GCN"|"GRAPHSAGE", input_dim)`, `train_model()` (tracks `best_val_loss` and restores best `state_dict`), `save_model()`, and `main()` (trains GAT on `processed.csv` with `sample_size=1500, epochs=40`, or falls back to dummy 100-node graph).
- **`models/evaluate.py`**: Provides `load_model()`, `predict()`, `calculate_metrics()` (`accuracy`, `precision`, `recall`, `f1_score`, `auroc`, `confusion_matrix`), `print_evaluation_results()`. `main()` uses dummy `input_dim=16` data against `fraud_gat_model.pt` (which has `input_dim=14`), causing a shape mismatch crash.
- **`models/predict.py`**: Provides `load_trained_model()`, `prepare_graph_data()`, `predict_all_nodes()`, `predict_transaction()`, `predict_with_threshold(threshold=0.50)`. Note: `gnn_pipeline.py` uses `predict_all_nodes()` (`argmax` = `0.50` effective threshold); `predict_with_threshold()` is not exposed in the UI.

---

## 3. Graph Processing (`graph/`)

- **`graph/graph_builder.py` (`FraudGraphBuilder`)**:
  - Default `relationship_columns = ["card1", "DeviceInfo", "addr1"]`; `max_group_size = 30`.
  - Validates `TransactionID` and `isFraud` presence.
  - Builds undirected `nx.Graph` where each row is a node (`node_type="transaction"`, `isFraud`).
  - For each relationship column, groups non-null rows by entity value. Groups with `<2` rows are skipped; groups with `>30` rows connect `transaction_ids[0]` as a star hub to `transaction_ids[1:30]` (dropping edges for members beyond index 29); groups of `2..30` form a complete clique.
  - Edge attributes: `relationship_count` (int) and `shared_entities` (list of `"col=val"` strings).
- **`graph/graph_utils.py` (`GraphUtils`)**: 1,356-line analytics wrapper over `nx.Graph` providing `get_basic_statistics`, `get_fraud_statistics`, `get_node_degrees`, `get_high_degree_nodes`, `get_high_degree_fraud_nodes`, `get_neighbors`, `get_local_subgraph(radius)`, `get_connected_components`, `get_component_summary`, `get_suspicious_components`, `get_edge_relationships`, `get_strong_relationships`, `get_fraud_neighbor_count`, `generate_report`, `save_graph`, `load_graph`.
- **`graph/graph_visualizer.py` (`FraudGraphVisualizer`)**: Matplotlib static graph plotting (`draw_graph`, `draw_local_subgraph`, `draw_component`, `draw_relationship_graph`) and GraphML export (`save_graphml`). Not used by Streamlit.

---

## 4. Explainability (`explainability/`)

- **`explainability/gnn_explainer.py` (`FraudGNNExplainer`)**:
  - Wraps `torch_geometric.explain.Explainer` with `GNNExplainer(epochs=50)`, `explanation_type="model"`, `node_mask_type="attributes"`, `edge_mask_type="object"`, `model_config=dict(mode="multiclass_classification", task_level="node", return_type="raw")`.
  - Methods: `explain_node()`, `get_prediction()`, `get_feature_importance()`, `get_edge_importance()`, `get_important_neighbors()`, `generate_explanation()`.
  - **Known Bug:** `get_feature_importance()` fails with `RuntimeError` when `node_mask[explanation.index]` retains a leading batch dimension `[1, num_features]`.
- **`explainability/explanation_visualizer.py` (`ExplanationVisualizer`)**: Generates Matplotlib PNG charts (`plot_feature_importance`, `plot_edge_importance`, `plot_important_neighbors`, `plot_local_explanation_graph`, `plot_prediction_summary`, `create_explanation_report`, `create_text_summary`). Not wired to UI, and its expected dictionary keys (`feature`, `source`, `target`, `neighbor`, `predicted_label`) mismatch `FraudGNNExplainer`'s returned keys (`feature_name`, `source_node`, `target_node`, `neighbor_node`, `label`).

---

## 5. Offline Preprocessing Pipeline (`preprocessing/`)

- **`data_loader.py` (`DataLoader`)**: Left-joins `train_transaction.csv` and `train_identity.csv` on `TransactionID` and writes `dataset/processed.csv`.
- **`cleaning.py` (`DataCleaner`)**: Drops duplicates, replaces `+/-inf` with `NaN`, drops columns `>95%` missing, median-imputes `TransactionAmt`, deduplicates `TransactionID`, downcasts `int64`/`float64`, writes `dataset/cleaned_data.csv`. *(Broken package import: `from data_loader import DataLoader`.)*
- **`feature_engineering.py` (`FeatureEngineer`)**: Creates `Amount_Log`, `Amount_Category`, `Transaction_Hour`, `Transaction_Day`, `Is_Night`, `Card_Missing_Count`, `Card_ID`, `Card_Frequency`, `High_Frequency_Card`, `Device_Frequency`, `High_Frequency_Device`, `Email_Missing_Count`, `Email_Domain_Match`, `Product_Frequency`, `Address_Frequency`, `Card_Address_ID`, `Card_Address_Frequency`, `Amount_Per_Card_Frequency`, `Card_Device_ID`, `Card_Device_Frequency` -> `dataset/feature_engineered.csv`.
- **`encoding.py` (`DataEncoder`)**: Fits per-column `LabelEncoder` (`MISSING` for NaNs, `-1` for unseen at transform time), persists to `saved_models/encoders.pkl`.

---

## 6. Configuration, Logging, Security & Validation

- **Configuration (`utils/config.py`):** Defines central constants (`INPUT_DIM=16`, `HIDDEN_DIM=64`, `GAT_HEADS=4`, `DROPOUT=0.3`, `EPOCHS=100`, `EXPLAINER_EPOCHS=200`, `FRAUD_THRESHOLD=0.50`, `RELATIONSHIP_COLUMNS=["card1", "addr1"]`), but `models/train.py`, `models/evaluate.py`, and `explainability/gnn_explainer.py` hardcode their own constants locally instead of importing from `utils/config.py`.
- **Logging (`utils/logger.py`):** Configures a file+console logger (`logs/gnn_xai.log`), but **no module imports it**. Individual modules call `logging.basicConfig(...)` and `logging.getLogger(__name__)`.
- **Security & Auth:** No authentication, authorization, CSRF, rate limiting, or secret management exists. Note: `torch.load(..., weights_only=False)` is used on local `.pt` checkpoints (`utils/gnn_pipeline.py`), and `pickle.load` on `.gpickle`/`.pkl` files (`graph_utils.py`, `encoding.py`), which should only be run on trusted local artifacts.
- **Validation:** Input DataFrames are validated for required columns (`TransactionID`, `isFraud`, numeric columns) via explicit checks raising `ValueError`/`KeyError`.
