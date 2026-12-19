# Technology Stack Audit

**Runtime Audited:** Python `3.11.18` (configured in `.venv/` via local conda Python `3.11.18` base)  
**Dependency Manifest:** `requirements.txt` (44 lines; **all versions are unpinned**)

---

## 1. Stack Summary by Layer

| Layer | Technology | Role in Project |
| :--- | :--- | :--- |
| **Language** | Python `3.11.18` | Sole programming language for UI, ML, graph processing, and notebooks |
| **Frontend / App Server** | Streamlit (`1.68.0`) | Multipage web UI (`st.navigation`, `st.Page`), layout, widgets, file upload, CSV downloads, embedded Uvicorn/Tornado server |
| **Interactive Visualization** | Plotly (`7.2.0`) | Interactive bar, pie, histogram, box, correlation heatmap (`plotly.express`), and network scatter graphs (`plotly.graph_objects`) |
| **Static Visualization** | Matplotlib (`3.11.2`), Seaborn (`0.13.2`) | Offline/notebook plots and Matplotlib-based visualizers (`graph_visualizer.py`, `explanation_visualizer.py`); `seaborn` used only in `01_EDA.ipynb` |
| **Deep Learning / GNN** | PyTorch (`2.15.0` CPU), PyTorch Geometric (`2.8.1`) | `GATConv`, `GCNConv`, `SAGEConv`, `Data`, `Explainer`, `GNNExplainer` |
| **Graph Processing** | NetworkX (`3.6.1`) | Transaction graph construction, degree/component analysis, layout calculation (`spring_layout`, `circular_layout`, `kamada_kawai_layout`, `shell_layout`), GraphML export |
| **Tabular Data & ML** | Pandas (`3.1.2`), NumPy (`2.4.6`), Scikit-learn (`1.9.1`) | CSV I/O, aggregations, `LabelEncoder`, `StandardScaler`, `train_test_split`, evaluation metrics |
| **Database / ORM** | **None** | Flat files on disk (`CSV`, `.pt`, `.gpickle`) |
| **Backend API Framework** | **None** | No HTTP API server; Streamlit runs Python modules directly |
| **Authentication** | **None** | No auth/RBAC implemented |
| **Notebooks** | Jupyter (`1.1.1`), IPyKernel (`7.4.0`) | Exploratory analysis, feature engineering, graph prototyping |

---

## 2. Complete Dependency Inventory (`requirements.txt`)

Every entry in `requirements.txt` was checked against all `.py` files and `.ipynb` notebooks for actual imports:

| Package (`requirements.txt`) | Installed Version (`.venv`) | Purpose | Where Used | Essential or Optional |
| :--- | :--- | :--- | :--- | :--- |
| `numpy` | `2.4.6` | Numerical arrays, `log1p`, `inf` handling, metric inputs | `preprocessing/cleaning.py`, `feature_engineering.py`, `encoding.py`, `models/train.py`, `utils/gnn_pipeline.py`, `helper.py`, `metrics.py`, `streamlit_pages/EDA.py`, `Fraud_Prediction.py`, `Explainability.py`, notebooks `01`, `02`, `04` | **Essential** |
| `pandas` | `3.1.2` | CSV loading, DataFrame transforms, summaries | All `preprocessing/*.py`, `graph/*.py`, `explainability/explanation_visualizer.py`, `utils/gnn_pipeline.py`, `metrics.py`, `streamlit_pages/*` (except `Home.py`), all 4 notebooks | **Essential** |
| `scipy` | `1.17.1` | Scientific computing; indirect backend for `scikit-learn` and `nx.kamada_kawai_layout` | **0 direct imports** in `.py` or `.ipynb`; required transitively by `scikit-learn` and `networkx` Kamada-Kawai layout (`Graph_Visualization.py`) | **Transitive / Indirect** |
| `scikit-learn` | `1.9.1` | `LabelEncoder`, `StandardScaler`, `train_test_split`, classification metrics | `preprocessing/encoding.py`, `models/train.py`, `evaluate.py`, `utils/gnn_pipeline.py`, `metrics.py`, `notebooks/04_Model_Training.ipynb` | **Essential** |
| `imbalanced-learn` | `0.14.2` | Imbalanced dataset resampling (e.g., SMOTE mentioned in `README.md`) | **0 imports** anywhere in `.py` or `.ipynb` | **Unused / Optional** |
| `networkx` | `3.6.1` | Graph data structure, connected components, layouts, GraphML | `graph/graph_builder.py`, `graph_utils.py`, `graph_visualizer.py`, `explainability/explanation_visualizer.py`, `streamlit_pages/Graph_Visualization.py`, `Explainability.py`, notebooks `03`, `04` | **Essential** |
| `torch` | `2.15.0` | Tensor ops, `nn.Module`, `Adam`, `CrossEntropyLoss`, checkpoint save/load | `models/*.py`, `explainability/gnn_explainer.py`, `utils/config.py`, `gnn_pipeline.py`, `helper.py`, `notebooks/04_Model_Training.ipynb` | **Essential** |
| `torch-geometric` | `2.8.1` | `GATConv`, `GCNConv`, `SAGEConv`, `Data`, `Explainer`, `GNNExplainer` | `models/*.py`, `explainability/gnn_explainer.py`, `utils/gnn_pipeline.py`, `notebooks/04_Model_Training.ipynb` | **Essential** |
| `matplotlib` | `3.11.2` | Static plotting and PNG figure export | `graph/graph_visualizer.py`, `explainability/explanation_visualizer.py`, all 4 notebooks (not used in Streamlit UI) | **Optional for Dashboard / Essential for Notebooks & Visualizers** |
| `seaborn` | `0.13.2` | Statistical plots (`sns.countplot`, etc.) | **0 `.py` imports**; used only in `notebooks/01_EDA.ipynb` | **Optional (Notebooks only)** |
| `plotly` | `7.2.0` | Interactive charts and network scatter plots in Streamlit | `streamlit_pages/EDA.py`, `Graph_Visualization.py`, `Explainability.py` | **Essential (Frontend)** |
| `streamlit` | `1.68.0` | Web dashboard framework and navigation | `app.py`, all 6 files in `streamlit_pages/` | **Essential (Current Frontend)** |
| `jupyter` | `1.1.1` | Notebook execution environment | `notebooks/*.ipynb` | **Optional (Dev/Research)** |
| `ipykernel` | `7.4.0` | Python Jupyter kernel | `notebooks/*.ipynb` | **Optional (Dev/Research)** |
| `joblib` | `1.6.0` | Serialization utility | **0 imports** anywhere in `.py` or `.ipynb` | **Unused / Optional** |
| `openpyxl` | `3.1.5` | Excel `.xlsx` read/write support | **0 imports** anywhere in `.py` or `.ipynb` | **Unused / Optional** |
| `tqdm` | `4.70.1` | Progress bars | **0 imports** anywhere in `.py` or `.ipynb` | **Unused / Optional** |

---

## 3. Standard Library & Implicit Dependencies

- **Python Standard Library:** `pathlib`, `sys`, `logging`, `pickle`, `json`, `random`, `time`, `typing` (`Dict`, `List`, `Optional`, `Sequence`, `Tuple`, `Any`), `__future__.annotations`.
- **Hardware Acceleration:** `utils/config.py`, `models/train.py`, `models/evaluate.py`, `models/predict.py`, `explainability/gnn_explainer.py`, and `utils/helper.py` check `torch.cuda.is_available()`. On the audited machine (NVIDIA GeForce RTX 3050 Laptop GPU present), `pip install -r requirements.txt` installed the CPU wheel `torch 2.15.0+cpu`, so runtime execution uses `cpu` (`DEVICE = cpu`).

---

## 4. Deployment & Hosting Technologies

- **None configured.** There is no `Dockerfile`, `docker-compose.yml`, `Procfile`, `render.yaml`, `streamlit/config.toml`, GitHub Actions workflow, or cloud IaC file.
- Execution is strictly local via `streamlit run app.py` (which uses Streamlit's internal server—Uvicorn/Tornado—observed binding to `:::8501`).
