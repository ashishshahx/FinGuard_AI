# Frontend & UI Deep Audit

**Frontend Technology:** Streamlit `1.68.0` (`app.py` + 6 page scripts in `streamlit_pages/`) + Plotly (`7.2.0`)  
**Other Frontend Technologies:** None. No React, Next.js, HTML templates, JS bundles, or CSS frameworks exist.

---

## 1. Entry Point & Navigation (`app.py`)

- **Page Config:** `st.set_page_config(page_title="GNN-XAI Fraud Detection", page_icon="🕸️", layout="wide", initial_sidebar_state="expanded")`.
- **Startup File Check:** Verifies all 6 files (`Home.py`, `Upload_Data.py`, `EDA.py`, `Fraud_Prediction.py`, `Graph_Visualization.py`, `Explainability.py`) exist under `streamlit_pages/`; otherwise renders `st.error()` and calls `st.stop()`.
- **Navigation API:** Uses `st.Page(...)` and `st.navigation({"GNN-XAI Dashboard": [...]})` under a single group:
  1. `🏠 Home` (`Home.py`, `default=True`)
  2. `📂 Upload Data` (`Upload_Data.py`)
  3. `📊 EDA` (`EDA.py`)
  4. `🚨 Fraud Prediction` (`Fraud_Prediction.py`)
  5. `🕸️ Graph Visualization` (`Graph_Visualization.py`)
  6. `💡 Explainability` (`Explainability.py`)
- **Sidebar Redundancy:** `app.py` renders sidebar branding (`🕸️ GNN-XAI`, `Fraud Ring Detection System`, `Developed by Abhay Raj Vishwakarma`), and 5 of the 6 pages (`Upload_Data.py`, `EDA.py`, `Fraud_Prediction.py`, `Graph_Visualization.py`, `Explainability.py`) also append a duplicate static `### Navigation` / `### Dashboard` markdown list in `with st.sidebar:`.

---

## 2. State Management, Caching, Styling & Responsiveness

- **Session State (`st.session_state`):** **Not used anywhere** in the codebase (`0` occurrences). State does not persist across pages (e.g., uploading a file on `Upload Data` does not pass it to `EDA` unless the user explicitly clicks Save to disk).
- **Caching (`@st.cache_data` / `@st.cache_resource`):** **Not used anywhere.** Every widget change causes a full script rerun that re-reads the CSV from disk via `pd.read_csv(..., nrows=...)` and (on Predict/Explain) reloads `fraud_gat_model.pt` from disk.
- **Custom CSS:** Injected inline via `st.markdown("<style>...</style>", unsafe_allow_html=True)` on 5 pages (`Upload_Data.py`, `EDA.py`, `Fraud_Prediction.py`, `Graph_Visualization.py`, `Explainability.py`) defining `.main-title` (`38px`, weight `700`), `.subtitle` (`18px`, `#666666`, `margin-bottom: 25px`), and unused helper classes `.info-box`, `.fraud-box`, `.explanation-box`.
- **Responsiveness:** Relies on `layout="wide"`, `st.columns(...)`, and `use_container_width=True` on dataframes/charts/buttons. No mobile breakpoints or custom media queries exist.

---

## 3. Page-by-Page Feature Inventory

### Page 1: `Home.py` (474 lines)
- **Type:** Purely static informational page.
- **Widgets / Content:** `st.title`, `st.subheader`, `st.header`, `st.write`, `st.info`, `st.warning` (3-column problem cards: False Positives, Changing Patterns, Lack of Explanation), `st.success`, `st.code` (ASCII workflow, fraud network, GNN, and XAI diagrams), `st.caption`.
- **Data / Backend Calls:** None. Note: contains Hinglish phrases (e.g., `"Simple words mein"`, `"XAI ka kaam"`, `"ko represent kar sakta hai"`).

### Page 2: `Upload_Data.py` (702 lines)
- **Purpose:** Upload a CSV file, inspect its schema/quality, and optionally persist it to `dataset/`.
- **Inputs & Actions:**
  - `st.file_uploader("Choose a CSV file", type=["csv"])`
  - `st.slider("Number of rows to display", 5, 50, value=10, step=5)`
  - `st.selectbox` save mode: `["Do not save", "Save as uploaded_data.csv", "Save as processed.csv"]`
  - `st.button("💾 Save Dataset")`
- **Displayed Outputs:**
  - File metrics (Name, Size MB, Type) and dataset metrics (Rows, Columns, Missing Values, Duplicate Rows)
  - DataFrame preview, column metadata table (`Column`, `Data Type`, `Missing Values`, `Unique Values`)
  - Required column check (`TransactionID`, `isFraud`)
  - Fraud distribution table + `st.bar_chart` + Fraud/Non-Fraud count & percentage metrics
  - Missing values table (top 30 columns)
  - Numeric/Categorical column counts + `df[numeric_columns].describe().T`
- **Disk Side Effects:** Writes `dataset/uploaded_data.csv` or overwrites `dataset/processed.csv` via `df.to_csv(..., index=False)`.

### Page 3: `EDA.py` (1,054 lines)
- **Purpose:** Interactive exploratory analysis on `dataset/processed.csv` or `dataset/uploaded_data.csv`.
- **Inputs:**
  - `st.selectbox("Choose dataset", available_datasets)`
  - `st.slider("Rows to load for EDA", 1000, 100000, value=20000, step=1000)`
  - `st.slider("Number of rows", 5, 50, value=10, step=5)`
  - `st.selectbox("Select numerical feature", numeric_columns)`
  - `st.selectbox("Select categorical feature", categorical_columns)`
- **Charts & Tables (Plotly Express + DataFrames):**
  1. Overview metrics (`Total Rows`, `Total Columns`, `Missing Values`, `Duplicate Rows`) + preview table
  2. Fraud vs Non-Fraud `px.bar` chart + metrics + imbalance warning (`fraud_percentage < 20`)
  3. Missing value top-30 table + horizontal `px.bar`
  4. Data type `px.pie` chart
  5. Numerical feature summary metrics (`Mean`, `Median`, `Minimum`, `Maximum`) + `px.histogram(nbins=50)`
  6. Categorical feature top-20 `px.bar`
  7. Correlation matrix `px.imshow` (capped at first 50 numeric columns)
  8. `TransactionAmt` metrics + `px.histogram(nbins=50)` + `px.box` Fraud vs Non-Fraud (sampled to 10,000 rows, `random_state=42`)
  9. `TransactionDT` `px.histogram(nbins=50)`
  10. High-cardinality top-30 table + 2-column EDA summary

### Page 4: `Fraud_Prediction.py` (758 lines)
- **Purpose:** Run trained GAT inference on a single transaction or a batch of transactions.
- **Model & Data Loading:** Checks `saved_models/fraud_gat_model.pt` exists and `size > 0`; loads first `20,000` rows of `processed.csv` or `uploaded_data.csv`.
- **Inputs & Actions:**
  - `st.selectbox("Choose dataset", ...)`
  - `st.radio("Prediction mode", ["Single Transaction", "Multiple Transactions"], horizontal=True)`
  - Single mode: `st.selectbox("Select TransactionID", ...)` (or `st.number_input` row index if no `TransactionID`) + `st.button("🚨 Predict Transaction", type="primary")`
  - Batch mode: `st.slider("Number of transactions to predict", 1, min(len(df), 10000), value=min(100, max_rows))` + `st.button("🚨 Run Batch Prediction", type="primary")`
- **Backend / Pipeline Calls:**
  - Single mode: `sample_from_dataframe(df, sample_size=1200, extra_ids=[tx_id])` -> `score_single_transaction(graph_sample, tx_id, MODEL_PATH)` -> displays 3 `st.metric` cards (`Prediction`, `Fraud Probability`, `Non-Fraud Probability`).
  - Batch mode: silently truncates `selected_rows` to `1500` rows (`selected_rows.head(min(len(selected_rows), 1500))`) -> `score_dataframe(batch_df, MODEL_PATH)` -> displays value counts, top 50 scored rows, and `st.download_button("Download predictions CSV", file_name="gnn_fraud_predictions.csv")`.
- **Static Educational Section:** Renders an ASCII GAT flow diagram and hardcoded `output_example` DataFrame (`Example-1..3`).

### Page 5: `Graph_Visualization.py` (1,260 lines)
- **Purpose:** Construct and interactively visualize a transaction similarity network using Plotly.
- **Data Loading:** Loads `nrows=30000` from `processed.csv` or `uploaded_data.csv`.
- **Inputs & Actions:**
  - `st.selectbox("Choose dataset")`
  - `st.selectbox("Select entity used to create connections", available_entity_columns)` (filters 18 known IEEE-CIS columns)
  - `st.slider("Number of transactions to visualize", 10, min(len(df), 500), value=100, step=10)`
  - `st.selectbox("Graph Layout", ["Spring Layout", "Circular Layout", "Kamada-Kawai Layout", "Shell Layout"])`
  - `st.download_button("⬇️ Download Graph Edges", file_name="fraud_graph_edges.csv")`
- **Important Coupling Issue:** Does **not** use `graph/graph_builder.py` (`FraudGraphBuilder`) or `graph/graph_utils.py` (`GraphUtils`). Instead, builds an inline `nx.Graph` with `O(k^2)` pairwise cliques per entity group (with no `max_group_size` star cap) and computes `nx.density`, `nx.number_connected_components`, degree table, and fraud-ring candidates (`len(component) >= 3 and fraud_count >= 1`) directly in the page script.
- **Note on `processed.csv`:** Because `processed.csv` frequency-encoded categorical columns (`DeviceInfo_freq`, `P_emaildomain_freq`, etc.) and dropped string columns (`DeviceInfo`, `P_emaildomain`, `card4`, `card6`), the only entity columns available in `processed.csv` are numeric ones like `card1`, `card2`, `card3`, `card5`, `addr1`, `addr2`.

### Page 6: `Explainability.py` (1,273 lines)
- **Purpose:** Inspect a transaction's local single-entity neighborhood and trigger PyG `GNNExplainer`.
- **Data Loading:** Loads `nrows=20000` from `processed.csv` or `uploaded_data.csv`; dropdown shows first `500` unique `TransactionID`s.
- **Inputs & Actions:**
  - `st.selectbox("Choose dataset")`
  - `st.selectbox("TransactionID", transaction_ids[:500])` (or row index fallback)
  - `st.selectbox("Relationship feature", available_entity_columns)`
  - `st.slider("Maximum local transactions", 5, min(100, max(len(local_df), 5)), value=min(30, ...), step=5)`
  - `st.button("💡 Generate GNN Explanation", type="primary")`
  - `st.download_button("⬇️ Download Feature Explanation", file_name="transaction_explanation.csv")`
- **Verified Runtime Behavior & Discrepancies:**
  1. Before clicking the button, the page displays **raw transaction feature values** (`selected_row` transposed as `Feature` / `Value`), **node degrees** (`Connections`), and **all local clique edges** under headings `"Important Features"`, `"Important Nodes"`, `"Important Edges"`—which are **not** XAI outputs yet.
  2. Clicking `"💡 Generate GNN Explanation"` calls `utils.gnn_pipeline.explain_transaction(graph_sample, target_id, MODEL_PATH, top_k=10)` on a 400-node sample, which currently **crashes inside `explainability/gnn_explainer.py:320`** (`RuntimeError: a Tensor with 14 elements cannot be converted to Scalar`) and displays `st.error("Explanation failed: ...")`.
  3. Clicking `"⬇️ Download Feature Explanation"` exports the raw `Feature`/`Value` table (`feature_df`), **not** the GNNExplainer importance output.

---

## 4. Migration Mapping: Streamlit vs Business Logic

| Concern | Currently in Streamlit (`streamlit_pages/`) | Reusable Backend Module | Required for React/Next.js Migration |
| :--- | :--- | :--- | :--- |
| **Static Educational Content** | `Home.py`, diagram blocks in `Fraud_Prediction.py` / `Explainability.py` | None | Recreate in Next.js/React marketing/docs views or omit |
| **File Upload & Dataset Registry** | `Upload_Data.py` (`pd.read_csv`, validation, disk write) | None (`preprocessing/data_loader.py` is for raw Kaggle merge) | Build FastAPI upload/validation/dataset-listing endpoints |
| **EDA Aggregations** | `EDA.py` (pandas stats + Plotly Express charts) | None | Move summary/histogram/correlation computations to backend JSON endpoints; render with Recharts |
| **Single & Batch GAT Scoring** | `Fraud_Prediction.py` (sampling + UI) | `utils/gnn_pipeline.py` (`score_single_transaction`, `score_dataframe`) | Wrap `gnn_pipeline` functions in FastAPI endpoints (with cached model loading) |
| **Graph Visualization & Fraud Rings** | `Graph_Visualization.py` (inline NetworkX + Plotly) | `graph/graph_builder.py`, `graph/graph_utils.py` | Replace inline page logic with `FraudGraphBuilder` + `GraphUtils` API returning nodes/edges JSON; render in React (e.g., React Flow / Cytoscape / Sigma / D3) |
| **Explainability (XAI)** | `Explainability.py` (inline local graph + button calling `explain_transaction`) | `utils/gnn_pipeline.py` (`explain_transaction`), `explainability/gnn_explainer.py` | Fix `get_feature_importance()` tensor bug first, then expose `/api/explain` JSON endpoint |
