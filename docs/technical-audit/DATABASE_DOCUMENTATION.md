# Data & Storage Audit

**Database Engine / ORM:** **None.** The project uses **local filesystem storage** (CSV files, PyTorch `.pt` checkpoint, and Python `pickle` `.gpickle` files). There is no SQL/NoSQL database, schema migration tool, or CRUD persistence layer.

---

## 1. Storage Inventory (`dataset/`, `saved_models/`, `outputs/`)

| Artifact Path | Format | Size | Rows / Elements | Produced By | Consumed By |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `dataset/train_transaction.csv` | CSV | 683.35 MB | 394 columns (raw Kaggle IEEE-CIS) | External download (Kaggle) | `01_EDA.ipynb`, `02_Feature_Engineering.ipynb`, `03_Graph_Building.ipynb`, `data_loader.py` |
| `dataset/train_identity.csv` | CSV | 26.53 MB | 41 columns (`id_01..id_38`, `DeviceType`, `DeviceInfo`) | External download (Kaggle) | `01_EDA.ipynb`, `02_Feature_Engineering.ipynb`, `03_Graph_Building.ipynb`, `data_loader.py` |
| `dataset/test_transaction.csv` | CSV | 613.19 MB | 393 columns (no `isFraud`) | External download (Kaggle) | **Unused** |
| `dataset/test_identity.csv` | CSV | 25.80 MB | 41 columns (`id-01..id-38`) | External download (Kaggle) | **Unused** |
| `dataset/sample_submission.csv` | CSV | 6.08 MB | 2 columns (`TransactionID`, `isFraud`) | External download (Kaggle) | **Unused** |
| `dataset/processed.csv` | CSV | 85.67 MB | **590,540 rows × 20 numeric cols** | `notebooks/02_Feature_Engineering.ipynb` | `EDA.py`, `Fraud_Prediction.py`, `Graph_Visualization.py`, `Explainability.py`, `models/train.py`, `utils/gnn_pipeline.py`, `04_Model_Training.ipynb` |
| `dataset/uploaded_data.csv` | CSV | Dynamic (not present) | User-defined CSV | `streamlit_pages/Upload_Data.py` ("Save as uploaded_data.csv") | `EDA.py`, `Fraud_Prediction.py`, `Graph_Visualization.py`, `Explainability.py` |
| `saved_models/fraud_gat_model.pt` | PyTorch Checkpoint | 89.35 KB | GAT weights (`input_dim=14`) + scaler stats | `utils/gnn_pipeline.train_processed_dataset()` | `utils/gnn_pipeline.py`, `Fraud_Prediction.py`, `Explainability.py`, `models/evaluate.py`, `models/predict.py` |
| `outputs/graphs/transaction_graph.gpickle` | Pickle (`nx.Graph`) | 351.84 KB | 500 nodes, 6,750 edges | `notebooks/03_Graph_Building.ipynb` | `notebooks/04_Model_Training.ipynb` (unfinished) |

---

## 2. Actual Schema of `dataset/processed.csv`

Verified directly from `dataset/processed.csv` (590,540 rows, 20 columns, all numeric):

| # | Column | Origin / Transformation (`02_Feature_Engineering.ipynb`) | Used as GAT Model Feature? |
| :--- | :--- | :--- | :--- |
| 1 | `TransactionID` | Raw ID (primary transaction key) | No (excluded via `FEATURE_EXCLUDE`) |
| 2 | `TransactionDT` | Raw time offset (seconds) | Excluded by `14`-feature checkpoint (kept in `PREFERRED_FEATURES`, wait: **excluded from checkpoint's 14 features**—see note below) |
| 3 | `TransactionAmt` | Raw transaction amount | **Yes (1)** |
| 4 | `isFraud` | Target binary label (`0` / `1`) | No (label column) |
| 5 | `card1` | Raw card identifier 1 | Used for graph edges (`RELATIONSHIP_COLUMNS`); **not in checkpoint's 14 `feature_columns`** |
| 6 | `card2` | Raw card identifier 2 | **Yes (2)** |
| 7 | `card3` | Raw card identifier 3 | **Yes (3)** |
| 8 | `card5` | Raw card identifier 5 | **Yes (4)** |
| 9 | `addr1` | Raw address identifier 1 | **Yes (5)** & graph edges (`RELATIONSHIP_COLUMNS`) |
| 10 | `addr2` | Raw address identifier 2 | **Yes (6)** |
| 11 | `TransactionHour` | Derived `(TransactionDT // 3600) % 24` | Not in checkpoint's 14 features |
| 12 | `TransactionDay` | Derived `TransactionDT // 86400` | Not in checkpoint's 14 features |
| 13 | `TransactionAmtLog` | Derived `np.log1p(TransactionAmt)` | **Yes (7)** |
| 14 | `ProductCD_freq` | Frequency-encoded `ProductCD` | **Yes (8)** |
| 15 | `card4_freq` | Frequency-encoded `card4` | **Yes (9)** |
| 16 | `card6_freq` | Frequency-encoded `card6` | **Yes (10)** |
| 17 | `P_emaildomain_freq` | Frequency-encoded `P_emaildomain` | **Yes (11)** |
| 18 | `R_emaildomain_freq` | Frequency-encoded `R_emaildomain` | **Yes (12)** |
| 19 | `DeviceType_freq` | Frequency-encoded `DeviceType` | **Yes (13)** |
| 20 | `DeviceInfo_freq` | Frequency-encoded `DeviceInfo` | **Yes (14)** |

> **Audit Note:** Notice that `saved_models/fraud_gat_model.pt` stores `feature_columns` with 14 features (`['TransactionAmt', 'card2', 'card3', 'card5', 'addr1', 'addr2', 'TransactionAmtLog', 'ProductCD_freq', 'card4_freq', 'card6_freq', 'P_emaildomain_freq', 'R_emaildomain_freq', 'DeviceType_freq', 'DeviceInfo_freq']`), whereas running `utils/gnn_pipeline.train_processed_dataset()` today against the current `processed.csv` would select all **18** numeric columns (excluding `TransactionID` and `isFraud`). This indicates `fraud_gat_model.pt` was trained on a slightly earlier feature selection (excluding `TransactionDT`, `card1`, `TransactionHour`, `TransactionDay`). Because `score_dataframe()` and `explain_transaction()` read `feature_columns` from the checkpoint itself, inference remains compatible with the saved 14-feature model.

---

## 3. Logical Data & Graph Model (ER / Graph Diagram)

Even without a relational database, the project enforces an implicit data and graph schema:

```mermaid
erDiagram
    TRANSACTION {
        int TransactionID PK
        int isFraud
        float TransactionAmt
        float TransactionDT
        float card1
        float card2
        float card3
        float card5
        float addr1
        float addr2
        float TransactionAmtLog
        float ProductCD_freq
        float card4_freq
        float card6_freq
        float P_emaildomain_freq
        float R_emaildomain_freq
        float DeviceType_freq
        float DeviceInfo_freq
    }

    SHARED_ENTITY_EDGE {
        int source_TransactionID FK
        int target_TransactionID FK
        int relationship_count
        list shared_entities
    }

    MODEL_CHECKPOINT {
        string model_name
        int input_dim
        int hidden_dim
        int output_dim
        int heads
        float dropout
        list feature_columns
        list scaler_mean
        list scaler_scale
        list relationship_columns
        dict model_state_dict
    }

    TRANSACTION ||--o{ SHARED_ENTITY_EDGE : "connects via card1 / addr1"
    TRANSACTION }o--|| MODEL_CHECKPOINT : "scored using feature_columns + scaler"
```

---

## 4. CRUD Operations & Persistence Behavior

- **Create / Update:**
  - `Upload_Data.py` writes `dataset/uploaded_data.csv` or overwrites `dataset/processed.csv` directly via `df.to_csv(..., index=False)` with **no backup, versioning, or schema lock**.
  - `utils/gnn_pipeline.train_processed_dataset()` overwrites `saved_models/fraud_gat_model.pt`.
- **Read:**
  - UI pages read bounded slices (`nrows=20000` in `EDA.py` default, `Fraud_Prediction.py`, `Explainability.py`; `nrows=30000` in `Graph_Visualization.py`; `max_rows=80000` in `utils/gnn_pipeline.load_processed_sample()`).
- **Delete:** No delete operations exist in the UI or backend modules.
- **Backup & Migration Strategy:** None exists.
