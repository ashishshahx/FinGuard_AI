# Code Quality, Bugs, Risks & Performance Report

**Audit Rule:** Every item below is explicitly categorized as **Verified** (observed directly via execution or static code inspection) or **Potential Concern** (architectural/runtime risk inferred from code). No source files were modified.

---

## 1. Verified Bugs & Runtime Failures

### 1.1 `GNNExplainer` Feature Importance Crash (Blocks XAI Feature)
- **Location:** `explainability/gnn_explainer.py:272-320` (`FraudGNNExplainer.get_feature_importance`)
- **Verified Error:**
  - Standalone `explainability/gnn_explainer.py`: `RuntimeError: a Tensor with 16 elements cannot be converted to Scalar`
  - Real pipeline `utils.gnn_pipeline.explain_transaction()`: `RuntimeError: a Tensor with 14 elements cannot be converted to Scalar`
- **Root Cause:** PyG's `Explainer` sets `explanation.index` as a 1-element tensor (e.g., `tensor([0])`), so indexing `node_mask[explanation.index]` produces a 2D tensor of shape `[1, num_features]` instead of `[num_features]`. Calling `torch.argsort(importance, descending=True)` sorts along the last dimension leaving shape `[1, num_features]`, and iterating `for index in sorted_indices[:top_k]: index.item()` passes a 1D tensor of 14/16 elements to `.item()`.
- **Impact:** Clicking **"💡 Generate GNN Explanation"** in `streamlit_pages/Explainability.py` always fails and displays an error banner.

### 1.2 `models/evaluate.py` `main()` Shape Mismatch Crash
- **Location:** `models/evaluate.py:537, 624-678`
- **Verified Error:** `RuntimeError: Error(s) in loading state_dict for GATFraudDetector: size mismatch for gat1.lin.weight: copying a param with shape torch.Size([256, 14]) from checkpoint, the shape in current model is torch.Size([256, 16]).`
- **Root Cause:** `create_dummy_data()` hardcodes `input_dim = 16`, while `saved_models/fraud_gat_model.pt` was saved with `input_dim = 14`. `load_model()` requires `input_dim` as a parameter instead of reading `checkpoint["input_dim"]` like `models/predict.py` does.

### 1.3 `preprocessing/cleaning.py` Broken Package Import
- **Location:** `preprocessing/cleaning.py:40` (`from data_loader import DataLoader`)
- **Verified Error:** `ModuleNotFoundError: No module named 'data_loader'` when imported from project root (`import preprocessing.cleaning`). Works only if executed directly with `preprocessing/` on `sys.path`.

### 1.4 Incompatible Dictionary Schemas Between `FraudGNNExplainer` and `ExplanationVisualizer`
- **Locations:** `explainability/gnn_explainer.py` vs `explainability/explanation_visualizer.py`
- **Verified Mismatch:**
  - `FraudGNNExplainer.get_feature_importance()` returns `"feature_name"`, while `ExplanationVisualizer.plot_feature_importance()` requires `"feature"`.
  - `FraudGNNExplainer.get_edge_importance()` returns `"source_node"`, `"target_node"`, while `ExplanationVisualizer.plot_edge_importance()` requires `"source"`, `"target"`.
  - `FraudGNNExplainer.get_important_neighbors()` returns `"neighbor_node"`, while `ExplanationVisualizer.plot_important_neighbors()` requires `"neighbor"`.
  - `FraudGNNExplainer.get_prediction()` returns `"label"`, while `ExplanationVisualizer.plot_prediction_summary()` reads `"predicted_label"`.
- **Impact:** Passing `FraudGNNExplainer` output to `ExplanationVisualizer` raises `ValueError` / loses prediction labels.

### 1.5 `.gitignore` Wrapped in Markdown Code Fences
- **Location:** `.gitignore:1` (` ```gitignore `) and `.gitignore:225` (` ``` `)
- **Impact:** Literal backtick lines break `.gitignore` syntax if Git is initialized in this directory.

### 1.6 Notebook `03_Graph_Building.ipynb` Wrong Keyword Argument
- **Location:** `notebooks/03_Graph_Building.ipynb` cells `[24]` and `[25]`
- **Verified Mismatch:** Calls `graph_utils.get_high_degree_nodes(minimum_degree=5)` and `get_high_degree_fraud_nodes(minimum_degree=2)`, whereas `graph/graph_utils.py:400-440` defines parameter `top_n: int = 20` (no `minimum_degree` parameter).

---

## 2. Misleading / Incomplete UI & Pipeline Behaviors (Verified)

1. **`Explainability.py` Export & Pre-Click Sections:** Sections titled `"Important Features"`, `"Important Nodes"`, `"Important Edges"` and the `"Download Feature Explanation"` button display/export **raw transaction feature values and local graph degrees**, not GNNExplainer importance scores.
2. **`Fraud_Prediction.py` Silent Batch Cap:** Slider allows selecting up to `10,000` transactions, but line 550 silently truncates to `1,500` (`selected_rows.head(min(len(selected_rows), 1500))`) without informing the user.
3. **`Fraud_Prediction.py` & `utils/gnn_pipeline.py` Non-Deterministic Transductive Context:** Single-transaction scoring creates a random 1,200-row sample (`sample_from_dataframe`) around the target transaction; changing sample composition changes neighbors and therefore changes GAT predictions.
4. **Preprocessing Pipeline vs `processed.csv` Mismatch:** `preprocessing/feature_engineering.py` creates columns like `Amount_Log`, `Transaction_Hour`, `Card_Frequency`, whereas `dataset/processed.csv` (generated by `notebooks/02_Feature_Engineering.ipynb`) has `TransactionAmtLog`, `TransactionHour`, `ProductCD_freq`, etc. Furthermore, `saved_models/fraud_gat_model.pt` expects 14 specific columns (`feature_columns`), while `train_processed_dataset()` on the current `processed.csv` would select 18 columns.
5. **Duplicate Sidebar Navigation:** `app.py` uses `st.navigation()`, and 5 page scripts render a redundant static text list of page names in `with st.sidebar:`.
6. **Empty Placeholder Asset:** `assets/logo.png` is `0` bytes.
7. **Notebook `04_Model_Training.ipynb` Incomplete:** Stops at cell 17 (`transaction_to_index`) with no model training cells.

---

## 3. Performance Bottlenecks (Verified & Potential Concerns)

1. **No Caching on CSV Loading or Model Loading (`@st.cache_data` / `@st.cache_resource` absent):**
   - `EDA.py`, `Fraud_Prediction.py`, `Graph_Visualization.py`, and `Explainability.py` re-read 20,000–30,000 rows from the 85.7 MB `processed.csv` on **every** widget interaction.
   - `load_gat_checkpoint()` reloads `fraud_gat_model.pt` from disk on every Predict/Explain click.
2. **O(N²) Clique Edge Generation in UI Pages:**
   - `streamlit_pages/Graph_Visualization.py:524-542` and `streamlit_pages/Explainability.py:611-629` generate all `k*(k-1)/2` edges per shared entity group without the `max_group_size = 30` star-hub cap implemented in `graph/graph_builder.py`. On `Graph_Visualization.py` (up to 500 nodes sharing common `addr1` or `card1`), this can generate tens of thousands of edges and slow down `nx.spring_layout` / `kamada_kawai_layout`.
3. **Slow Row-by-Row `df.iterrows()`:** Used in `graph/graph_builder.py:246`, `Graph_Visualization.py:450`, and `Explainability.py:572`.
4. **Full-Graph `df.duplicated().sum()` on Every Rerun:** Called in `EDA.py:264` and `Upload_Data.py:260` on up to 100,000 rows × 20–434 columns.
5. **Synchronous GNNExplainer Blocking:** Running 50 epochs of GNNExplainer on CPU inside a Streamlit request blocks the user session.

---

## 4. Security & Reliability Concerns

1. **Unsafe Deserialization (`torch.load(..., weights_only=False)` & `pickle.load`):**
   - `utils/gnn_pipeline.py:274, 286` uses `weights_only=False`; `models/evaluate.py:112` and `models/predict.py:111` use default `torch.load()` (which fails in PyTorch 2.6+ if `weights_only=True` blocks non-tensor objects, or executes arbitrary code if `weights_only=False` is used on untrusted `.pt` files).
   - `graph/graph_utils.py:1040` and `preprocessing/encoding.py:444` use `pickle.load()`.
2. **Unrestricted Disk Overwrite via UI:** `Upload_Data.py:566-576` allows any user to overwrite `dataset/processed.csv` or `dataset/uploaded_data.csv` with no authentication, file size guard beyond Streamlit defaults, or schema validation enforcement (missing `TransactionID`/`isFraud` only shows a `st.warning()`, it does not block saving).
3. **No Authentication / Access Control:** Anyone who can reach port `8501` (currently bound on network IP as well as localhost) can inspect data, overwrite datasets, and run inference.
4. **Unpinned `requirements.txt`:** Packages have no version bounds, which already resulted in `numpy 2.4.6` / `pandas 3.1.2` / `torch 2.15.0` / `streamlit 1.68.0` being resolved at install time and risks breaking APIs over time.
5. **Config & Logging Fragmentation:** `utils/config.py` and `utils/logger.py` are largely bypassed by hardcoded constants (`EPOCHS=40`, `EXPLAINER_EPOCHS=50` vs `config.py`'s `100` and `200`) and ad-hoc `logging.basicConfig()` calls.

---

## 5. Testing Coverage Summary

- **Automated Unit / Integration Tests:** `0` test files (`0%` automated test coverage).
- **Module `__main__` Smoke Scripts:** 9 of 11 tested scripts exited `0`; 2 failed (`models/evaluate.py`, `explainability/gnn_explainer.py`).
- **End-to-End Pipeline Smoke Checks:** `score_single_transaction()` passed; `explain_transaction()` failed; `import preprocessing.cleaning` failed.
