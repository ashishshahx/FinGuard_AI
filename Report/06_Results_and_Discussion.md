# Chapter 6: Results and Discussion

## 6.1 Final Application Overview

FinGuard AI operates as a full-stack web application combining a Next.js 15 frontend (`frontend/`) with a FastAPI REST backend (`backend/`) and a PyTorch Geometric Graph Attention Network (`GATFraudDetector`) core. All six interactive workspaces—Home (`/`), Check Fraud (`/prediction`), Upload Data (`/upload`), Insights (`/eda`), Connections (`/graph`), and Why Flagged (`/explainability`)—were exercised live against the preloaded `saved_models/fraud_gat_model.pt` checkpoint and `dataset/processed.csv`.

---

## 6.2 Implemented Features Summary

1. **Home & Readiness Entry (`/`):** Presents platform overview, interactive Safe/Flagged preview card, 3-step guide, feature navigation cards, live dataset readiness indicator, and the `CheckFraudModal` quick-launcher.
2. **CSV Upload & Schema Guard (`/upload`):** Drag-and-drop CSV inspection with streaming `200 MB` limit, schema/dtype/missingness/numeric summary tabs, GAT 14-feature compatibility check, `409` overwrite confirmation, and `.bak` backup creation.
3. **Exploratory Data Analysis (`/eda`):** Sampled slice analytics (`1,000`–`100,000` rows) across 4 tabs: Summary & Preview, Fraud & Amounts, Data Quality, and Field Explorer (single-column distribution + Pearson correlation heatmap).
4. **Fraud Prediction (`/prediction`):** Single saved transaction lookup, manual 14-feature custom scoring, and batch scoring (`1`–`1,500` rows) from either saved datasets or ad-hoc CSV uploads with downloadable prediction CSVs.
5. **Graph Explorer (`/graph`):** Interactive 2D HTML5 `<canvas>` (`react-force-graph-2d`) over `10`–`500` transactions with 4 layouts (`spring`, `circular`, `kamada_kawai`, `shell`), node search, fraud-only filtering, Selected Payment inspector, Suspicious Groups / Most Connected / All Groups tables, and edge CSV download.
6. **GNN Explainability (`/explainability`):** `GNNExplainer` attributions (`200`/`400`/`800`/`1,200` comparison sample sizes), plain-English summary, ranked feature importance chart/table, local entity subgraph, influential neighbors/edges, and CSV/JSON report export.

---

## 6.3 Dataset Processing Results

Direct inspection of `dataset/processed.csv` and live `GET /api/eda/*` execution yielded the following verified figures:

| Metric | Full `dataset/processed.csv` | Runtime EDA Slice (`sample_rows = 20,000`) |
| :--- | :--- | :--- |
| **File Size** | `81.70 MB` (`85,668,080` bytes) | — |
| **Rows × Columns** | `590,540` rows × `20` columns | `20,000` rows × `20` columns |
| **Column Data Types** | `14` `float64`, `6` `int64` (`0` string columns) | `14` `float64`, `6` `int64` |
| **Missing Values** | `0` total missing cells | `0` total missing cells (`0` duplicate rows) |
| **Fraud Records (`isFraud = 1`)** | `20,663` (`3.499%`) | `562` (`2.81%`) |
| **Non-Fraud Records (`isFraud = 0`)** | `569,877` (`96.501%`) | `19,438` (`97.19%`) |
| **`TransactionAmt` Mean / Median** | — (not queried across full file via EDA) | Mean: `129.6812`, Median: `68.95`, Min: `1.533`, Max: `4,039.96` |
| **Fraud vs. Safe Amount (`10k` plot cap)** | — | Safe median `67.95` (`n=9,716`); Fraud median `83.742` (`n=284`) |

---

## 6.4 Live Application Screenshots and Outputs

All seven screenshots below were captured directly from the running FinGuard AI application (`Next.js` dev server connected to `FastAPI` with `processed.csv` and `fraud_gat_model.pt` loaded) via headless Google Chrome (`1280×900` viewport).

### 1. Home Landing Page (`/`)

![FinGuard AI Home Landing Page](screenshots/01_overview.png)

The home page displays the light-themed navigation bar (`Home`, `Check Fraud`, `Upload Data`, `Insights`, `Connections`, `Why Flagged`), the hero call-to-action (`Check Fraud`), and the interactive `Sample Check Preview` toggle demonstrating the risk score layout before users run live checks.

### 2. Upload Data Workspace (`/upload`)

![FinGuard AI Upload Data Workspace](screenshots/02_upload.png)

Shows `processed.csv` (`81.70 MB`) as `Ready` and `uploaded_data.csv` as `Not Uploaded`, alongside a client-validated `qa_sample.csv` (`78 B`) staged in `Preview only` mode prior to inspection.

### 3. Exploratory Data Analysis — Fraud & Amounts and Field Explorer (`/eda`)

![FinGuard AI EDA Fraud and Amounts](screenshots/03_eda_amounts.png)

![FinGuard AI EDA Field Explorer](screenshots/03_eda_correlation.png)

On the `20,000`-row sample of `processed.csv`, the `Fraud & Amounts` tab highlights the `2.81%` fraud imbalance (`562` Fraud vs. `19,438` Non-Fraud), while `Field Explorer` plots `TransactionAmt` (`Mean: 129.68`, `Median: 68.95`, `Min: 1.53`, `Max: 4,039.96`).

### 4. Fraud Prediction Output (`/prediction`)

![FinGuard AI Single Prediction Output](screenshots/04_prediction.png)

Live scoring of `TransactionID 2987000` (`TransactionAmt = $68.5000`, `card1 = 13926`, `Actual Record: Safe`) against a `1,201`-payment sampled graph returned `Result: Suspicious (Fraud)` (`High Risk`) with `56.59%` fraud risk and `43.41%` safe confidence relative to the `50%` threshold.

Additional verified live API prediction runs during this session (`task-146`):
- **Single Known Fraud Transaction (`TransactionID = 2987203`, `actual_label = 1`, `sample_size = 1,200`):** Returned `prediction_label = "Non-Fraud"`, `fraud_probability = 0.3882`, `non_fraud_probability = 0.6118`.
- **Batch Scoring (`count = 100` from `processed.csv`):** Scored `100` transactions in one pass, producing `28` `Fraud` predictions and `72` `Non-Fraud` predictions.

### 5. Graph Explorer Output (`/graph`)

![FinGuard AI Graph Explorer](screenshots/05_graph.png)

Constructing the transaction network for the first `100` records of `processed.csv` linked by `card1` (`spring` layout) yielded **`100` nodes**, **`20` edges**, **`85` connected components**, **`0.40` average degree**, **`0.0040` link density**, and **`0` fraud cases** in that initial 100-row slice, with `2987074` (`3 links`, Safe) highlighted as the top-degree hub.

### 6. Explainability Output (`/explainability`)

![FinGuard AI Explainability Output](screenshots/06_explainability.png)

Running `Explain This Decision` on `TransactionID 2987000` with `sample_size = 400` and `entity_column = "card1"` produced `AI Decision: Safe (Low Risk)` (`31.14%` fraud risk, `68.86%` safe confidence) and a `1`-node local `card1 = 13926` group (`0` links, `0` fraud).

In a separate live API run on a known-fraud transaction (`TransactionID = 2987203`, `sample_size = 400`, `entity_column = "card1"`, `top_k = 5`), `FraudGNNExplainer` returned:
- **Model Prediction (`sample_size = 400`):** `Non-Fraud`, `fraud_probability = 0.3562`, `non_fraud_probability = 0.6438`.
- **Local Entity Group (`card1 = 18268`):** `30` local nodes, `435` local edges, `3` local confirmed fraud cases.
- **Top 5 Feature Attribution Magnitudes (`0..1`):** `R_emaildomain_freq` (`0.6235`), `P_emaildomain_freq` (`0.5866`), `card3` (`0.5484`), `card2` (`0.5422`), `card5` (`0.5107`).
- **Top Influential Neighbor Transactions:** `3002604` (`0.6344`), `2997700` (`0.6252`), `2991485` (`0.6248`).

---

## 6.5 Important Observations

1. **Sample-Size Sensitivity Between Prediction and Explainability:** Comparing `04_prediction.png` (`TransactionID 2987000` scored `56.59%` Fraud at `sample_size = 1,200`) with `06_explainability.png` (`31.14%` Safe at `sample_size = 400`), and likewise `TransactionID 2987203` (`38.82%` at `1,200` vs. `35.62%` at `400`), empirically confirms that GNN node probabilities depend on the sampled neighborhood graph (`card1`/`addr1` connections present in that sample). FinGuard AI exposes the `Comparison Group Size` selector (`200`–`1,200`) in `/explainability` so analysts can align explanation context with `/prediction` (`1,200`).
2. **Error Cases on Individual Samples:** In the observed sample runs, the saved 14-feature GAT checkpoint produced both a false positive (`2987000`, actual `0`, scored `56.59%`) and a false negative (`2987203`, actual `1`, scored `38.82%`). Because `train_processed_dataset()` trains on a stratified `1,500`-node sample for `40` epochs with inverse-frequency class weights (`~13.8x` weight on minority fraud cases), higher fraud recall sensitivity on sampled graphs can increase false positives on legitimate transactions—consistent with the `28/100` predicted fraud rate observed in the 100-row batch check.
3. **Zero-Missingness Preprocessed Schema:** `processed.csv` has `0` missing values and `0` string categorical columns because categorical attributes were frequency-encoded (`*_freq`) offline prior to serving.

---

## 6.6 Model Evaluation Metrics Status

### Real-Dataset Evaluation Metrics & Confusion Matrix: **Not Persisted / Unavailable**

Inspection of `saved_models/fraud_gat_model.pt`, `outputs/reports/`, and all Jupyter notebooks (`01_EDA.ipynb`–`04_Model_Training.ipynb`) confirms that **no historical training-run accuracy, precision, recall, F1-score, AUROC, or confusion matrix on `dataset/processed.csv` is saved in the repository**. Furthermore, `saved_models/fraud_gat_model.pt` does not store `train_mask`, `val_mask`, or `test_mask` indices, so an exact out-of-sample split evaluation cannot be reconstructed without retraining (which is prohibited on the protected model artifact).

### Synthetic Pipeline Smoke Evaluation (`models/evaluate.py`)

Executing `.\.venv\Scripts\python.exe models/evaluate.py` verifies checkpoint loading (`14` input features) against a **synthetic random dummy graph** (`100` random Gaussian feature nodes, `300` random edges, `50/50` random binary labels, `20`-node test mask). Its observed output—included solely as pipeline verification, **not** as real fraud detection accuracy—was:

| Metric | Synthetic Dummy Value |
| :--- | :--- |
| **Accuracy** | `0.5000` |
| **Precision** | `0.4286` |
| **Recall** | `0.3333` |
| **F1-Score** | `0.3750` |
| **AUROC** | `0.4848` |
| **Confusion Matrix (`[[TN, FP], [FN, TP]]`)** | `[[7, 4], [6, 3]]` (`n = 20` dummy test nodes) |

---

## 6.7 System Limitations and Discussion of Achieved Objectives

- **Objectives Achieved:** All architectural and functional objectives—offline IEEE-CIS preprocessing, shared-entity graph construction (`FraudGraphBuilder`), 2-layer GAT inference (`GATFraudDetector`), `GNNExplainer` attribution (`FraudGNNExplainer`), 18-endpoint FastAPI REST API, and 6-route Next.js 15 web application—are implemented and verified end-to-end.
- **Unresolved Technical Items:** As documented in Chapter 5, `frontend/` currently exhibits `3` TypeScript errors in two unused legacy components (`Sidebar.tsx` and `OverviewDashboard.tsx`) that block `npm run build`, and no persisted real-dataset test metrics exist in the repository for the saved checkpoint.
- **Academic & Practical Readiness:** The platform clearly demonstrates graph-based fraud detection, interactive link inspection, and transparent explainability, while honestly disclosing its sampling bounds, binary threshold (`0.50`), and unsigned attribution semantics.
