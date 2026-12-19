# Chapter 3: System Design

## 3.1 Overall System Architecture

FinGuard AI employs a layered client–server architecture separating interactive presentation, REST API orchestration, graph/deep-learning computation, and local filesystem persistence. The complete architecture is depicted in [`diagrams/system_architecture.md`](diagrams/system_architecture.md).

```mermaid
flowchart LR
    Browser["Next.js 15 Frontend (React 19, TypeScript, Tailwind v4)"]
    API["FastAPI Backend (7 Routers, 18 Endpoints, Pydantic v2)"]
    Core["Python ML & Graph Core (PyTorch Geometric GAT, NetworkX, GNNExplainer)"]
    Disk[("Local Filesystem: dataset/*.csv & saved_models/fraud_gat_model.pt")]

    Browser -- "HTTP/JSON & Multipart CSV" --> API
    API -- "Synchronous Threadpool Calls" --> Core
    API -- "Bounded nrows Reads & .bak Backups" --> Disk
    Core -- "Checkpoint Load & Graph Construction" --> Disk
```

1. **Presentation Tier (`frontend/`):** Built with Next.js `15.5.29` (App Router), React `19.1.0`, and TypeScript (`strict: true`). All six active user routes (`/`, `/prediction`, `/upload`, `/eda`, `/graph`, `/explainability`) are rendered inside `AppShell`, which supplies `BackendStatusProvider`, top navigation (`Header`), responsive drawer (`MobileSidebar`), reduced-motion configuration (`<MotionConfig reducedMotion="user">`), and the global `CheckFraudModal`.
2. **Application & API Tier (`backend/`):** Built with FastAPI `0.167.0` and Uvicorn `0.56.0`. It organizes HTTP endpoints across seven routers (`health`, `datasets`, `eda`, `transactions`, `prediction`, `graph`, `explainability`), enforces request/response contracts with Pydantic v2 schemas (`backend/schemas/`), delegates logic to domain services (`backend/services/`), and manages cached state in `AppState` (`backend/core/state.py`).
3. **ML, Graph & Explainability Tier (`models/`, `graph/`, `explainability/`, `preprocessing/`, `utils/`):** Implements `FraudGraphBuilder` and `GraphUtils` (NetworkX), `GATFraudDetector` (2-layer PyTorch Geometric GAT), `FraudGNNExplainer` (`GNNExplainer`), and preprocessing/pipeline helpers (`utils/gnn_pipeline.py`).
4. **Persistence Tier (`dataset/`, `saved_models/`, `outputs/`):** Operates entirely on local CSV, PyTorch `.pt`, and pickle `.gpickle` files without a relational or graph database.
5. **Legacy Reference Tier (`app.py`, `streamlit_pages/`):** Preserves the six original Streamlit pages for offline academic reference.

---

## 3.2 Frontend Architecture

The frontend architecture prioritizes clean domain separation, type safety, and explicit asynchronous UX states:

- **Typed API Layer (`frontend/src/lib/api.ts` & `frontend/src/types/api.ts`):** Every backend endpoint maps to a strongly typed method on `apiClient`. Standard JSON requests use `fetch` with `AbortController` timeouts (`25s` default, `120s` for heavy analytics/inference), while dataset uploads use `XMLHttpRequest` (`uploadWithProgress`) to report real-time byte upload percentages (`0%`–`100%`). All HTTP errors are normalized into `ApiError` instances carrying `status`, `code`, `isNetworkError`, and `isTimeout`.
- **Global Backend Readiness Context (`frontend/src/hooks/useBackendStatus.tsx`):** On application mount, `BackendStatusProvider` concurrently polls `GET /api/health` and `GET /api/datasets` (`8s` timeout) to expose `connectionState` (`"checking" | "connected" | "disconnected"`), model readiness metadata, and available datasets to all workspaces.
- **Route & Rendering Boundaries:**
  - `app/prediction/page.tsx` and `app/explainability/page.tsx` wrap client workspaces (`PredictionWorkspace`, `ExplainabilityWorkspace`) in React `<Suspense>` boundaries because they read URL query parameters (`?dataset=`, `?tx=`, `?entity=`, `?mode=`) via `useSearchParams()`.
  - `ForceGraphCanvas.tsx` dynamically imports `ForceGraphCanvasInner.tsx` with `next/dynamic(..., { ssr: false })` so `react-force-graph-2d` only executes in the browser DOM.
- **Design System (`frontend/src/app/globals.css`):** Uses Tailwind CSS v4 tokens in a crisp light palette (`--background: #fafbfe`, `--card: #ffffff`, `--primary: #0f766e`, `--destructive: #e11d48`) paired with `Plus Jakarta Sans` and `JetBrains Mono` fonts and `@media (prefers-reduced-motion: reduce)` overrides.

---

## 3.3 Backend Architecture

The FastAPI backend (`backend/main.py`) follows a strict four-layer internal design:

1. **Application Lifecycle & Middleware:** A `@asynccontextmanager` lifespan hook preloads `saved_models/fraud_gat_model.pt` into `app_state` at server startup. `CORSMiddleware` permits cross-origin requests from `http://localhost:3000` and `http://127.0.0.1:3000` (configurable via `GNN_XAI_CORS_ORIGINS`).
2. **Routers (`backend/routers/`):** Define HTTP paths, query/form/JSON parameter bounds (`Query`, `Form`, `File`), and Pydantic `response_model` annotations. Route handlers are synchronous `def` functions so FastAPI offloads CPU-bound Pandas/NetworkX/PyTorch operations onto worker threads rather than stalling the async event loop.
3. **Domain Services (`backend/services/`):** Encapsulate business rules:
   - `dataset_service.py`: Dataset listing, schema inspection, GAT compatibility verification, `.bak` backups.
   - `eda_service.py`: Summary statistics, `50`-bin histograms, fraud-vs-non-fraud box statistics, Pearson correlation matrices.
   - `transaction_service.py`: Paginated browsing, search, and type-resilient `TransactionID` resolution (`resolve_transaction_row`).
   - `prediction_service.py`: Single lookup, custom 14-feature scoring, saved-slice batch scoring, and ad-hoc CSV batch scoring/export.
   - `graph_service.py`: NetworkX graph construction, layout coordinate generation, component/hub/fraud-ring analytics, and CSV edge export.
   - `explain_service.py`: Local entity subgraph construction and thread-serialized `GNNExplainer` execution.
4. **Shared Core (`backend/core/`):** Holds configuration constants (`config.py`), `AppState` caching (`state.py`), `AppError` envelopes and global exception handlers (`exceptions.py`), and structured server logging (`logging.py`).

---

## 3.4 GNN / GAT Model Architecture

FinGuard AI implements three PyTorch Geometric node-classification architectures in `models/` (`GATFraudDetector`, `GCNFraudDetector`, and `GraphSAGEFraudDetector`), with **`GATFraudDetector`** (`models/gat_model.py`) serving as the active production model.

### `GATFraudDetector` Layer Topology

```mermaid
flowchart TD
    In["Node Features X: [N, 14] + Edge Index: [2, E]"] --> GAT1["GATConv Layer 1: in=14, out=64, heads=4, concat=True, dropout=0.3 -> [N, 256]"]
    GAT1 --> ELU1["ELU Activation + Dropout (p=0.3)"]
    ELU1 --> GAT2["GATConv Layer 2: in=256, out=64, heads=1, concat=False, dropout=0.3 -> [N, 64]"]
    GAT2 --> ELU2["ELU Activation + Dropout (p=0.3)"]
    ELU2 --> Linear["Linear Classifier: in=64, out=2 -> Logits [N, 2]"]
    Linear --> Softmax["F.softmax(logits, dim=1) -> P(Non-Fraud), P(Fraud)"]
```

- **Verified Checkpoint Parameters (`saved_models/fraud_gat_model.pt`):**
  - `input_dim = 14` (derived from `feature_columns`)
  - `hidden_dim = 64`
  - `output_dim = 2` (`0` = Non-Fraud, `1` = Fraud)
  - `heads = 4` (first `GATConv` concatenates 4 attention heads into `256` channels; second `GATConv` uses `1` head with `concat=False` yielding `64` channels)
  - `dropout = 0.3`
  - Total trainable parameters verified in checkpoint `state_dict`: **`21,058`** parameters across `10` parameter tensors.
- **Training Objective (`utils/gnn_pipeline.py`):** Uses `torch.optim.Adam(lr=0.001, weight_decay=0.0001)` with inverse-frequency class-weighted `nn.CrossEntropyLoss(weight=class_weights)` (`class_weights = total / (2.0 * class_count)`) to counter fraud class imbalance, restoring the checkpoint state with minimum validation loss over a stratified `70% / 15% / 15%` (`train / val / test`) split.

---

## 3.5 Graph Construction Methodology

Graph construction is handled deterministically by `FraudGraphBuilder` (`graph/graph_builder.py`) and analyzed by `GraphUtils` (`graph/graph_utils.py`):

1. **Node Representation:** Each row in the selected transaction slice becomes an undirected node keyed by `TransactionID`, storing attributes `node_type="transaction"` and `isFraud` (`0` or `1`).
2. **Edge Creation via Shared Entities:** For each column in `relationship_columns` (`["card1", "addr1"]` during GAT inference; user-selected `entity_column` in Graph Explorer):
   - Null values are excluded (`dropna()`), and transactions are grouped by identical entity values.
   - Groups of size `< 2` create no edges.
   - **Degree-Bounded Star Guard (`max_group_size = 30`):** When a single entity value appears in `<= 30` transactions, all pairwise undirected edges `(i, j)` are added. When a group exceeds `30` transactions, `FraudGraphBuilder` connects the first transaction (`hub = transaction_ids[0]`) to `transaction_ids[1:30]` in a star topology to prevent quadratic edge explosion.
   - Multiple shared attributes between the same pair increment `relationship_count` and append `"column=value"` strings to `shared_entities`.
3. **PyTorch Geometric Conversion (`dataframe_to_pyg`):** NetworkX edges `(u, v)` are mapped to zero-based node indices `[0..N-1]` as bidirectional edges `[u->v, v->u]` in `edge_index` (`torch.long`). If a sample has zero shared-entity edges, self-loops `([0..N-1], [0..N-1])` are inserted so message passing remains valid.
4. **Canonical Node ID Normalization (`serializers.py`):** `canonical_node_id()` strips trailing `.0` from integer-valued floats before JSON serialization so `graph.nodes[i].id` and `graph.links[j].source/target` match strictly in `react-force-graph-2d`.

---

## 3.6 Data Preprocessing Architecture

Offline preprocessing (`preprocessing/` and `notebooks/02_Feature_Engineering.ipynb`) transforms the raw IEEE-CIS tables into `dataset/processed.csv`:

1. **Merging (`data_loader.py`):** Performs a left join (`how="left"`, `on="TransactionID"`) of `train_transaction.csv` (`590,540` × `394`) and `train_identity.csv` (`144,233` × `41`), yielding `590,540` × `434`.
2. **Cleaning (`cleaning.py`):** Validates required columns, drops exact duplicate rows, converts `+/-inf` to `NaN`, drops columns exceeding `95%` missingness, imputes `TransactionAmt` with median values, enforces unique `TransactionID`s, and downcasts numeric types.
3. **Feature Engineering & Frequency Encoding (`02_Feature_Engineering.ipynb`):** Selects `20` compact columns, derives `TransactionHour` (`(TransactionDT // 3600) % 24`), `TransactionDay` (`TransactionDT // 86400`), and `TransactionAmtLog` (`np.log1p(TransactionAmt)`), and replaces `7` categorical attributes (`ProductCD`, `card4`, `card6`, `P_emaildomain`, `R_emaildomain`, `DeviceType`, `DeviceInfo`) with corpus frequency counts (`*_freq`), resulting in `590,540` rows × `20` numeric columns with `0` missing values.
4. **Runtime Feature Scaling (`utils/gnn_pipeline.py`):** Extracts the `14` checkpoint `feature_columns`, coerces non-numeric values with `fillna(0.0)`, and applies the checkpoint's stored `StandardScaler` (`scaler_mean`, `scaler_scale`).

---

## 3.7 Transaction Processing and Fraud Prediction Workflows

As illustrated in [`diagrams/system_workflow.md`](diagrams/system_workflow.md) and [`diagrams/sequence_diagram.md`](diagrams/sequence_diagram.md):

1. **Single Lookup Scoring (`POST /api/predict/single`):** Loads up to `DEFAULT_PREDICT_ROWS = 20,000` rows, locates the target `TransactionID` (or `row_index`), draws a deterministic stratified background graph (`sample_from_dataframe`, default `1,200` rows with `random_state=42`, guaranteeing inclusion of the target via `extra_ids`), builds the `card1`/`addr1` graph, runs `GATFraudDetector` in `eval()` mode, applies `F.softmax(logits, dim=1)`, and classifies using `FRAUD_THRESHOLD = 0.50`.
2. **Custom 14-Feature Scoring (`POST /api/predict/custom`):** Validates all `14` numeric inputs (`math.isfinite`), constructs a synthetic transaction row (filling non-model columns with `0.0`), appends it to a `sample_size - 1` background sample, and runs graph-contextualized GAT inference.
3. **Batch Scoring (`POST /api/predict/batch` & `/batch/upload`):** Reads the first `min(count, 1500)` rows from a saved dataset or uploaded CSV, validates the `14` GAT features, scores all nodes in a single graph forward pass, and supports full-row CSV export (`/batch/export`, `/batch/upload/export`).

---

## 3.8 Explainability Workflow

As shown in [`diagrams/sequence_diagram.md`](diagrams/sequence_diagram.md):

1. **Local Entity Subgraph (`_build_local_graph_summary`):** Independently constructs a deterministic neighborhood graph of up to `max_neighbors` (`5`–`100`, default `30`) transactions sharing the target transaction's `entity_column` value, computing Spring layout coordinates (`seed=42`) and confirmed past fraud counts.
2. **GNNExplainer Optimization (`explain_transaction`):** Acquires `app_state.explain_lock`, samples `sample_size` (`20`–`1,500`, default `400`) transactions including the target, converts to PyG tensors, and runs PyTorch Geometric's `Explainer` with `GNNExplainer(epochs=50)`, `explanation_type="model"`, `node_mask_type="attributes"`, `edge_mask_type="object"`, and `mode="multiclass_classification"`.
3. **ID Mapping & Provenance:** Maps PyG node indices back to real `TransactionID`s for edges and neighbors, returning top-`k` (`1`–`64`, default `10`) unsigned attribution magnitudes (`0..1`).

---

## 3.9 API Communication Architecture

All `18` FastAPI endpoints are grouped under `/api/*` using JSON payloads (`application/json`), multipart uploads (`multipart/form-data`), or CSV downloads (`text/csv`):

| Router | Method & Endpoint | Request Input | Response Model / Output |
| :--- | :--- | :--- | :--- |
| `health` | `GET /api/health` | — | `HealthResponse` (datasets, model status, metadata) |
| `datasets` | `GET /api/datasets` | — | `DatasetListResponse` |
| `datasets` | `POST /api/datasets/upload` | Multipart `file`, `save_as`, `confirm_overwrite`, `preview_rows` | `DatasetUploadResponse` |
| `eda` | `GET /api/eda/summary` | Query `dataset`, `sample_rows`, `preview_rows` | `EDASummaryResponse` |
| `eda` | `GET /api/eda/distributions` | Query `dataset`, `sample_rows` | `EDADistributionsResponse` |
| `eda` | `GET /api/eda/correlation` | Query `dataset`, `sample_rows`, `max_columns` | `EDACorrelationResponse` |
| `eda` | `GET /api/eda/feature` | Query `column`, `dataset`, `sample_rows`, `bins` | `EDAFeatureResponse` |
| `transactions` | `GET /api/transactions` | Query `dataset`, `page`, `page_size`, `search`, `fraud_only` | `TransactionListResponse` |
| `transactions` | `GET /api/transactions/{transaction_id}` | Path `transaction_id`, Query `dataset` | `TransactionDetailResponse` |
| `prediction` | `POST /api/predict/single` | JSON `SinglePredictRequest` | `SinglePredictResponse` |
| `prediction` | `POST /api/predict/custom` | JSON `CustomPredictRequest` | `SinglePredictResponse` |
| `prediction` | `POST /api/predict/batch` | JSON `BatchPredictRequest` | `BatchPredictResponse` |
| `prediction` | `POST /api/predict/batch/upload` | Multipart `file`, `count` | `BatchPredictResponse` |
| `prediction` | `POST /api/predict/batch/upload/export` | Multipart `file`, `count` | `text/csv` attachment |
| `prediction` | `POST /api/predict/batch/export` | JSON `BatchPredictRequest` | `text/csv` attachment |
| `graph` | `GET /api/graph/network` | Query `dataset`, `entity_column`, `limit`, `layout` | `GraphNetworkResponse` |
| `graph` | `GET /api/graph/export` | Query `dataset`, `entity_column`, `limit` | `text/csv` attachment |
| `explainability` | `POST /api/explain` | JSON `ExplainRequest` | `ExplainResponse` |

---

## 3.10 Data Flow and Component Relationships

Detailed Level-0 and Level-1 Data Flow Diagrams are documented in [`diagrams/data_flow_diagram.md`](diagrams/data_flow_diagram.md), and module-level dependency relationships are documented in [`diagrams/component_diagram.md`](diagrams/component_diagram.md). Across the codebase, dependency direction is strictly acyclic:

`frontend/src/*` → (HTTP) → `backend/routers/*` → `backend/services/*` → `backend/core/*` + `utils/gnn_pipeline.py` → `models/*` + `graph/*` + `explainability/*`.

---

## 3.11 Error Handling and Security Considerations

1. **Structured Error Envelopes (`backend/core/exceptions.py`):** All handled `AppError`, `HTTPException`, `RequestValidationError` (`422`), and unhandled `500` errors return a uniform JSON structure: `{"error": {"code": ..., "message": ..., "details": ...}}`. Unhandled exceptions log full tracebacks server-side while returning `details: null` and a generic message to clients.
2. **Path Traversal & File Allowlisting:** Dataset queries only accept names in `ALLOWED_DATASETS = ("processed.csv", "uploaded_data.csv")`, preventing arbitrary filesystem reads.
3. **Incremental Upload Limiting (`upload_utils.py`):** Reads uploaded files in `1 MB` chunks and aborts immediately with `413 FILE_TOO_LARGE` if total bytes exceed `200 MB`, avoiding full-file memory buffering.
4. **Overwrite Protection & Backups:** Overwriting `processed.csv` or an existing `uploaded_data.csv` requires `confirm_overwrite=true` (otherwise HTTP `409 OVERWRITE_CONFIRMATION_REQUIRED`), enforces the `14`-feature GAT schema on `processed.csv` (`400 INCOMPATIBLE_GAT_SCHEMA`), and writes a `.bak` backup before replacement.
5. **Trust Boundary Note:** As an academic single-tenant prototype, the application does not implement user authentication, HTTPS termination, or rate limiting; sensitive real-world banking credentials or PII must not be uploaded.
