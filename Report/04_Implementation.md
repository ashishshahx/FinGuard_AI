# Chapter 4: Implementation

## 4.1 Development Environment

FinGuard AI is implemented as a dual-runtime workspace combining a Python `3.11.18` virtual environment (`.venv/`) for machine learning and FastAPI services with a Node.js `v26.15.0` environment (`frontend/`) for the Next.js web application.

- **Backend Startup (from project root):**
  ```powershell
  .\.venv\Scripts\python.exe -m uvicorn backend.main:app --host 127.0.0.1 --port 8000
  ```
- **Frontend Startup (from `frontend/`):**
  ```powershell
  npm run dev
  ```
- **Environment Configuration:** `frontend/.env.local` configures `NEXT_PUBLIC_API_BASE_URL` (defaulting to `http://127.0.0.1:8000` in `frontend/src/lib/constants.ts`), and `GNN_XAI_CORS_ORIGINS` configures allowed CORS origins on the FastAPI server (`backend/core/config.py`).

---

## 4.2 Programming Languages and Frameworks

| Layer | Language | Primary Frameworks & Libraries |
| :--- | :--- | :--- |
| **Frontend UI** | TypeScript (`^5`, `strict: true`), TSX, CSS | Next.js `15.5.29` (App Router + Turbopack), React `19.1.0`, Tailwind CSS `^4`, shadcn/ui, Framer Motion `^15.0.2`, Recharts `^3.11.3`, `react-force-graph-2d ^1.29.3`, Lucide React |
| **Backend API** | Python `3.11.18` | FastAPI `0.167.0`, Uvicorn `0.56.0`, Pydantic `2.14.4`, `python-multipart 0.0.34` |
| **ML, Graph & XAI** | Python `3.11.18` | PyTorch `2.15.0`, PyTorch Geometric `2.8.1`, NetworkX `3.6.1`, Pandas `3.1.2`, NumPy `2.4.6`, scikit-learn `1.9.1` |
| **Legacy UI** | Python `3.11.18` | Streamlit `1.68.0`, Plotly `7.2.0` |

---

## 4.3 Frontend Implementation

The frontend resides in `frontend/src/` and implements six active routes defined in `frontend/src/config/navigation.ts`:

| Route | Nav Label | Workspace Component | Core Implemented Capabilities |
| :--- | :--- | :--- | :--- |
| `/` | Home | `HomeLanding.tsx` | Hero landing section, interactive Safe vs. Flagged preview card, 3-step explainer, 5 feature cards, live workspace dataset count banner, and `CheckFraudModal`. |
| `/prediction` | Check Fraud | `PredictionWorkspace.tsx` | `SinglePredictionPanel` (dataset lookup with search/filter/table + 14-feature manual custom form with "Fill Example Values") and `BatchPredictionPanel` (saved slice or CSV upload up to `1,500` rows + Recharts summary + CSV download). |
| `/upload` | Upload Data | `UploadWorkspace.tsx` | `StoredDatasetsPanel`, `UploadDropzone`, XHR upload progress bar, preview/schema/missingness/numeric tabs (`UploadResultPanel`), and `OverwriteConfirmDialog`. |
| `/eda` | Insights | `EdaWorkspace.tsx` | Dataset & sample-slice selector (`1,000`–`100,000` rows), 4 tabs: Summary & Preview, Fraud & Amounts, Data Quality, and Field Explorer (single-column histogram + interactive Pearson correlation heatmap). |
| `/graph` | Connections | `GraphWorkspace.tsx` | Entity selector (`card1`, `addr1`, etc.), node limit (`25`–`500`), 4 layouts (`spring`, `circular`, `kamada_kawai`, `shell`), search, fraud-only filter, `ForceGraphCanvas`, Selected Payment inspector, and `GraphAnalyticsPanels` (Suspicious Groups, Most Connected, All Groups). |
| `/explainability` | Why Flagged | `ExplainabilityWorkspace.tsx` | Transaction selector/search, entity column, comparison group size (`200`/`400`/`800`/`1,200`), max linked payments, top-`k` (`5`/`10`/`14`), `ExplainSummaryCard`, `ExplainFeatureChart`, local `ForceGraphCanvas`, neighbor/edge/raw-value tabs, and CSV/JSON export. |

### Client-Side Canvas & State Handling

`ForceGraphCanvas.tsx` wraps `ForceGraphCanvasInner.tsx` with `next/dynamic(..., { ssr: false })`. Inside `ForceGraphCanvasInner.tsx`:
- Fixed layouts (`circular`, `kamada_kawai`, `shell`) pin node coordinates (`fx`, `fy`) from the NetworkX positions returned by the backend and set `cooldownTicks={0}` with node dragging disabled; `spring` layout runs `90` D3-force cooldown ticks.
- Custom HTML5 `<canvas>` rendering (`drawNode`) colors fraudulent nodes (`#e11d48`) and safe nodes (`#0284c7`), draws amber/teal rings around target/selected/important nodes, dims unconnected nodes during hover/selection, and exposes zoom-in, zoom-out, fit-view, and clear-selection controls.

---

## 4.4 Backend Implementation

The FastAPI entry point (`backend/main.py`) initializes the application with a lifespan context manager that calls `app_state.load_model()` on startup:

```python
@asynccontextmanager
async def lifespan(_: FastAPI):
    logger.info("Starting FinGuard AI FastAPI backend...")
    bundle = app_state.load_model()
    ...
    yield
```

`AppState` (`backend/core/state.py`) uses a reentrant lock (`threading.RLock`) to manage:
1. **Model Bundle Cache (`_model_bundle`):** Stores `(model, checkpoint, scaler)` keyed by `MODEL_PATH` modification time (`st_mtime`) so restarts or checkpoint swaps refresh automatically without per-request disk loads.
2. **Bounded LRU DataFrame Cache (`_df_cache`):** Stores up to `6` Pandas DataFrames keyed by `(dataset_name, nrows, mtime)`, preventing redundant CSV parsing across rapid EDA/prediction/graph requests and invalidating on dataset save (`invalidate_dataset_cache`).
3. **Explainer Lock (`explain_lock`):** A `threading.Lock` serializing `GNNExplainer` calls.

---

## 4.5 API Implementation

The `7` routers in `backend/routers/` validate query, path, JSON body, and multipart inputs via Pydantic v2 models (`backend/schemas/`) and return serialized JSON or `Response(media_type="text/csv")`. All NumPy/Pandas scalars, `NaN`, and `Inf` values are converted safely to Python primitives (`None` for non-finite values) via `to_python_scalar()` and `dataframe_to_records()` in `backend/services/serializers.py` before JSON encoding.

---

## 4.6 Dataset Upload and Validation

Dataset ingestion in `backend/services/dataset_service.py` and `backend/services/upload_utils.py` executes the following sequence:

1. **Client Pre-Validation (`upload-validation.ts`):** Rejects null selections, non-`.csv` extensions, `0`-byte files, and files larger than `200 MB`.
2. **Streaming Server Read (`read_upload_bytes_limited`):** Reads uploaded streams in `1 MB` chunks (`CHUNK_SIZE_BYTES = 1048576`) and raises `AppError(413, "FILE_TOO_LARGE")` immediately if accumulated bytes exceed `MAX_UPLOAD_BYTES` (`200 MB`), or `400 EMPTY_FILE` if empty.
3. **Parsing & Structural Audit:** Parses bytes via `pd.read_csv(io.BytesIO(raw_bytes))`, checks non-empty rows/columns, inspects dtypes, missingness (`missing_analysis_top30`), `isFraud` class balance, numeric `describe()` stats, and compares columns against `["TransactionID", "isFraud"]` and the loaded GAT checkpoint's `14` `feature_columns`.
4. **Guarded Persistence:** When `save_as != "none"`, overwriting `processed.csv` or an existing `uploaded_data.csv` requires `confirm_overwrite=true` (`409`). Saving as `processed.csv` additionally blocks incomplete required or GAT columns (`400`). Prior to writing, `shutil.copy2` creates `<filename>.bak`, and `app_state.invalidate_dataset_cache(save_as)` clears stale cached slices.

---

## 4.7 Data Preprocessing

The preprocessing subsystem spans offline scripts (`preprocessing/`) and the creation workflow documented in `notebooks/02_Feature_Engineering.ipynb`:

1. **Merging (`preprocessing/data_loader.py`):** `DataLoader.load_data()` reads `train_transaction.csv` and `train_identity.csv` and performs a left join on `TransactionID`.
2. **Cleaning (`preprocessing/cleaning.py`):** `DataCleaner.clean()` executes column validation, duplicate removal, `+/-inf` to `NaN` normalization, `95%` sparsity column dropping, median imputation for `TransactionAmt`, `TransactionID` deduplication, and integer/float memory downcasting.
3. **Feature Engineering & Encoding (`02_Feature_Engineering.ipynb` + `feature_engineering.py` / `encoding.py`):** The operational `dataset/processed.csv` (`590,540` × `20`) was generated by extracting `TransactionHour`, `TransactionDay`, and `TransactionAmtLog`, frequency-encoding `ProductCD`, `card4`, `card6`, `P_emaildomain`, `R_emaildomain`, `DeviceType`, and `DeviceInfo` (`*_freq`), and filling remaining missing numeric values so `processed.csv` contains `0` missing entries.

---

## 4.8 Graph Generation

Both inference (`utils/gnn_pipeline.py`) and interactive network mapping (`backend/services/graph_service.py`) construct graphs through `FraudGraphBuilder` (`graph/graph_builder.py`):

```python
if len(transaction_ids) > self.max_group_size:
    hub = transaction_ids[0]
    for target in transaction_ids[1:self.max_group_size]:
        self._add_or_update_edge(graph, hub, target, column, entity_value)
```

- **Inference Graph:** Uses `RELATIONSHIP_COLUMNS = ["card1", "addr1"]` over a stratified sample (default `1,200` rows), then maps edges into bidirectional PyG `edge_index` tensors.
- **Explorer Graph:** Uses a single analyst-chosen column from `CANDIDATE_ENTITY_COLUMNS` over `df.head(limit)` (`10`–`500` rows), computes layout positions (`spring_layout(seed=42)`, `circular_layout`, `kamada_kawai_layout`, or `shell_layout`), summarizes connected components via `GraphUtils`, and flags candidate fraud rings where `Nodes >= 3` and `Fraud_Nodes >= 1`.

---

## 4.9 GNN / GAT Model Implementation

`GATFraudDetector` (`models/gat_model.py`) is implemented as a `torch.nn.Module`:

```python
self.gat1 = GATConv(in_channels=input_dim, out_channels=hidden_dim, heads=heads, dropout=dropout, concat=True)
self.gat2 = GATConv(in_channels=hidden_dim * heads, out_channels=hidden_dim, heads=1, dropout=dropout, concat=False)
self.classifier = nn.Linear(hidden_dim, output_dim)
```

In `forward(x, edge_index)`, inputs pass through `gat1 -> ELU -> Dropout(0.3) -> gat2 -> ELU -> Dropout(0.3) -> Linear(64, 2)`. At inference time, `load_gat_checkpoint()` (`utils/gnn_pipeline.py`) loads `saved_models/fraud_gat_model.pt` (`weights_only=False`), reconstructs the `GATFraudDetector(input_dim=14, hidden_dim=64, output_dim=2, heads=4, dropout=0.3)`, calls `model.eval()`, and reconstructs the saved `StandardScaler` from `scaler_mean` and `scaler_scale`.

---

## 4.10 Fraud Prediction Implementation

`score_dataframe()` (`utils/gnn_pipeline.py`) executes end-to-end scoring:

1. Reads the exact `14` `feature_columns` stored in the checkpoint: `TransactionAmt`, `card2`, `card3`, `card5`, `addr1`, `addr2`, `TransactionAmtLog`, `ProductCD_freq`, `card4_freq`, `card6_freq`, `P_emaildomain_freq`, `R_emaildomain_freq`, `DeviceType_freq`, `DeviceInfo_freq`.
2. Converts values to `float32`, fills `NaN` with `0.0`, and standardizes features via `scaler.transform(features)`.
3. Builds the transaction graph with `FraudGraphBuilder(["card1", "addr1"])` and converts it to `Data(x, edge_index, y)`.
4. Runs `predict_all_nodes()` (`torch.no_grad()` + `F.softmax(logits, dim=1)`) to compute `predicted_class`, `fraud_probability`, `non_fraud_probability`, and `prediction_label` (`"Fraud"` vs. `"Non-Fraud"`).

---

## 4.11 Graph Visualization

In `/graph`, `GraphWorkspace.tsx` renders:
- Six graph summary `KpiCard`s (`Payments Shown`, `Connections`, `Connected Groups`, `Avg Links Each`, `Fraud Cases`, `Link Density`).
- Interactive `<canvas>` map (`ForceGraphCanvasInner.tsx`) supporting hover tooltips (node degree, shared entity value, edge relationship tags), click-to-inspect, node search zoom, fraud-linked subgraph filtering, and edge CSV export (`fraud_graph_edges.csv`).
- `GraphAnalyticsPanels.tsx` displaying tabbed tables for Suspicious Groups (`fraud_ring_candidates`), Most Connected hubs (`top_degree_nodes`, clickable to focus on the canvas), and All Groups (`components`, capped at top `30`).

---

## 4.12 Explainability Implementation

`FraudGNNExplainer` (`explainability/gnn_explainer.py`) wraps PyTorch Geometric's `Explainer`:

```python
self.explainer = Explainer(
    model=self.model,
    algorithm=GNNExplainer(epochs=50),
    explanation_type="model",
    node_mask_type="attributes",
    edge_mask_type="object",
    model_config=dict(
        mode="multiclass_classification",
        task_level="node",
        return_type="raw",
    ),
)
```

For a requested `TransactionID`, `explain_single_transaction()` (`backend/services/explain_service.py`) returns:
1. Model prediction probabilities on the sampled PyG graph (`sample_size` selectable from `200`, `400`, `800`, `1,200`).
2. Ranked `feature_importance` magnitudes (`0..1`) from `explanation.node_mask[node_index]`.
3. Ranked `edge_importance` and `important_neighbors` from `explanation.edge_mask`, enriched with real `TransactionID`s.
4. Deterministic `local_graph` around the selected `entity_column` (`max_neighbors` up to `100`).
5. Client-side CSV (`transaction_explanation_<id>.csv`) and JSON (`transaction_explanation_<id>.json`) downloads (`csv-export.ts`).

---

## 4.13 Frontend–Backend Integration

Integration is centralized in `frontend/src/lib/api.ts` and verified across unit and E2E layers:
- Deep-link navigation connects workflows seamlessly: `/prediction` (`PredictionResultCard` and `BatchPredictionPanel`) and `/graph` (`Selected Payment` inspector) construct URLs such as `/explainability?dataset=processed.csv&tx=2987000&entity=card1`, which `ExplainabilityWorkspace` reads on mount to trigger `POST /api/explain` automatically.
- All user-visible error paths map backend `AppError` JSON envelopes cleanly to `ErrorBanner` alerts with retry actions.

---

## 4.14 Important Modules and Responsibilities

| File Path | Primary Responsibility |
| :--- | :--- |
| `backend/main.py` | FastAPI initialization, lifespan model preload, CORS, router registration |
| `backend/core/state.py` | Thread-safe `AppState` (GAT checkpoint cache, LRU DataFrame slice cache, `explain_lock`) |
| `backend/core/exceptions.py` | `AppError` class and safe HTTP error redaction handlers |
| `utils/gnn_pipeline.py` | Stratified sampling, `dataframe_to_pyg()`, GAT training, checkpoint loading, scoring, explain wrapper |
| `models/gat_model.py` | `GATFraudDetector` 2-layer PyG Graph Attention Network |
| `graph/graph_builder.py` | `FraudGraphBuilder` shared-entity graph builder with `max_group_size=30` star cap |
| `graph/graph_utils.py` | `GraphUtils` degree, component, neighborhood, and fraud statistics |
| `explainability/gnn_explainer.py` | `FraudGNNExplainer` wrapping PyG `GNNExplainer` |
| `frontend/src/lib/api.ts` | Typed `fetch` and `XMLHttpRequest` client for all 18 endpoints |
| `frontend/src/components/graph/ForceGraphCanvasInner.tsx` | Client-only 2D HTML5 `<canvas>` graph renderer and controls |

---

## 4.15 Important Implementation Decisions

1. **Star-Topology Group Capping (`max_group_size = 30`):** Prevents common `card1` or `addr1` values from generating dense cliques (`O(n^2)` edges) that would slow down NetworkX layouts and PyTorch Geometric message passing.
2. **Checkpoint-Embedded Feature & Scaler Metadata:** Storing `feature_columns`, `scaler_mean`, `scaler_scale`, and `relationship_columns` directly inside `fraud_gat_model.pt` ensures inference uses the exact `14` features and scaling statistics the model was trained on, even though `processed.csv` has `20` total columns (`18` excluding `TransactionID` and `isFraud`).
3. **Synchronous Route Handlers + Thread Locks:** Defining ML/Pandas endpoints as `def` allows FastAPI's AnyIO worker pool to keep the server responsive, while `explain_lock` prevents concurrent `GNNExplainer` optimizations from colliding.
4. **Canonical ID Serialization (`canonical_node_id`):** Normalizes float-formatted IDs (e.g., `2987002.0` → `"2987002"`) to prevent link-endpoint lookup failures in `d3-force` / `react-force-graph-2d`.
5. **Sample-Size Transparency in Explainability:** Exposing `200`, `400`, `800`, and `1,200` sample sizes in `/explainability` and explaining their effect in `ExplainSummaryCard` prevents confusion when an explanation run (`400` default) differs slightly from a prediction run (`1,200` default).
