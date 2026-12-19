# Setup and Execution Documentation

---

## 1. Prerequisites

- **OS:** Windows (audited on Windows PowerShell 5.1)
- **Python:** Python `3.10`–`3.12` recommended for `torch` + `torch-geometric` compatibility (verified working on **Python `3.11.18`**; system Python `3.15` / conda `3.14` are too new for standard PyG ecosystems).
- **Dataset Files (`dataset/`):**
  - Already present on disk: `processed.csv` (85.67 MB), `train_transaction.csv`, `train_identity.csv`, `test_transaction.csv`, `test_identity.csv`, `sample_submission.csv`.
- **Pre-trained Model (`saved_models/`):**
  - Already present on disk: `saved_models/fraud_gat_model.pt` (89.35 KB).

---

## 2. Environment Setup & Dependency Installation

From the project root (`c:\Users\Ashish\iashish\Our Project\Codes\Fraud-GNN`):

```powershell
# 1. Create a Python 3.11 virtual environment (adjust path to your Python 3.11 binary)
C:\Users\Ashish\anaconda3\envs\booksenv\python.exe -m venv .venv

# 2. Install dependencies from requirements.txt
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

> **Note:** `requirements.txt` contains unpinned package names and installs CPU PyTorch (`2.15.0+cpu` at audit time) plus Jupyter packages (`jupyter`, `ipykernel`). For CUDA GPU support, install PyTorch from the official PyTorch CUDA index before `requirements.txt`.

---

## 3. Environment Variables & Database Initialization

- **Environment Variables:** None required. No `.env`, `.env.example`, or `.streamlit/secrets.toml` is read by the application.
- **Database Initialization:** None required. All storage is file-based under `dataset/`, `saved_models/`, and `outputs/`.
- **Directory Initialization (Optional):**

```powershell
.\.venv\Scripts\python.exe utils\config.py
```

---

## 4. Running the Application

Start the Streamlit dashboard from the project root:

```powershell
.\.venv\Scripts\streamlit.exe run app.py --server.headless true --server.port 8501
```

Verified accessible URLs:
- **Local URL:** `http://localhost:8501`
- **Health Endpoint:** `http://localhost:8501/_stcore/health` (returns HTTP `200`)

---

## 5. Offline Training, Evaluation & Preprocessing Commands

### Train GAT Model on `dataset/processed.csv`
```powershell
.\.venv\Scripts\python.exe models\train.py
```
*(Trains `GATFraudDetector` via `utils.gnn_pipeline.train_processed_dataset` using a 1,500-row stratified sample for 40 epochs and writes `saved_models/fraud_gat_model.pt`.)*

### Evaluate Saved Model (Standalone Script)
```powershell
.\.venv\Scripts\python.exe models\evaluate.py
```
> **Verified Current Failure:** Fails with `RuntimeError` because `models/evaluate.py` hardcodes `input_dim=16` in `create_dummy_data()` while `saved_models/fraud_gat_model.pt` has `input_dim=14`.

### Run Inference Script Test
```powershell
.\.venv\Scripts\python.exe models\predict.py
```
*(Verified exit code `0` against `saved_models/fraud_gat_model.pt` using dummy data matching `checkpoint["input_dim"]`.)*

---

## 6. Running Existing Validation / Self-Tests

There is **no `pytest` or `unittest` suite**. Individual modules provide `if __name__ == "__main__": main()` smoke tests:

| Command | Audited Result | Notes |
| :--- | :--- | :--- |
| `.\.venv\Scripts\python.exe utils\config.py` | **PASS (exit 0)** | Creates directories & validates config |
| `.\.venv\Scripts\python.exe utils\metrics.py` | **PASS (exit 0)** | Tests `FraudMetrics` on dummy arrays |
| `.\.venv\Scripts\python.exe models\gat_model.py` | **PASS (exit 0)** | Forward pass on dummy graph (`input_dim=16`) |
| `.\.venv\Scripts\python.exe models\gcn_model.py` | **PASS (exit 0)** | Forward pass on dummy graph |
| `.\.venv\Scripts\python.exe models\graphsage_model.py` | **PASS (exit 0)** | Forward pass on dummy graph |
| `.\.venv\Scripts\python.exe graph\graph_builder.py` | **PASS (exit 0)** | Builds 5-node sample graph |
| `.\.venv\Scripts\python.exe graph\graph_utils.py` | **PASS (exit 0)** | Runs graph statistics & component queries |
| `.\.venv\Scripts\python.exe preprocessing\encoding.py` | **PASS (exit 0)** | Tests `DataEncoder` on 5-row DataFrame |
| `.\.venv\Scripts\python.exe models\predict.py` | **PASS (exit 0)** | Loads `fraud_gat_model.pt` & scores dummy graph |
| `.\.venv\Scripts\python.exe models\evaluate.py` | **FAIL (exit 1)** | `size mismatch` (`14` vs `16`) |
| `.\.venv\Scripts\python.exe explainability\gnn_explainer.py` | **FAIL (exit 1)** | `RuntimeError` at line 320 |

---

## 7. Build & Deployment Status

- **Build Step:** None (pure Python / interpreted Streamlit app).
- **Production Deployment:** Not configured (no Dockerfile, process manager, reverse proxy, or cloud manifest).
