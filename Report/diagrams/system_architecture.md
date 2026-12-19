# System Architecture Diagram — FinGuard AI

This document presents the layered system architecture of **FinGuard AI**, mapped directly to the implemented Next.js frontend, FastAPI backend, Python ML/Graph/Explainability core, and local filesystem storage.

## Architecture Diagram

```mermaid
flowchart TB
    subgraph ClientLayer["Presentation Layer — Next.js 15 App Router (Port 3000)"]
        UI_Shell["AppShell, Header, MobileSidebar, CheckFraudModal"]
        Routes["6 Routes: /, /prediction, /upload, /eda, /graph, /explainability"]
        ClientAPI["Typed API Client (frontend/src/lib/api.ts)"]
        StateHook["BackendStatusProvider & useBackendStatus Hook"]
        Charts["Recharts Visualizations & ForceGraphCanvas (react-force-graph-2d)"]
    end

    subgraph APILayer["Application & API Layer — FastAPI (Port 8000)"]
        MainApp["FastAPI App (backend/main.py) + CORS + Global Error Handlers"]
        Routers["7 Routers / 18 REST Endpoints: health, datasets, eda, transactions, prediction, graph, explainability"]
        Schemas["Pydantic v2 Request & Response Schemas (backend/schemas/)"]
        Services["Domain Services (backend/services/) + Serializers + Chunked Upload Limiter"]
        AppState["Thread-Safe AppState Cache (GAT Bundle + Bounded LRU DataFrame Slices)"]
    end

    subgraph MLLayer["ML, Graph & Explainability Core (Python 3.11)"]
        Pipeline["utils/gnn_pipeline.py (Sampling, Tensor Prep, Scoring, Explain Wrapper)"]
        GraphCore["graph/graph_builder.py (FraudGraphBuilder) & graph_utils.py (GraphUtils)"]
        GATModel["models/gat_model.py (GATFraudDetector: 2-Layer GATConv + Linear)"]
        XAI["explainability/gnn_explainer.py (FraudGNNExplainer via PyG GNNExplainer)"]
        Preproc["preprocessing/ (data_loader.py, cleaning.py, feature_engineering.py, encoding.py)"]
    end

    subgraph StorageLayer["Local Filesystem Storage (No SQL/NoSQL Database)"]
        RawCSV["dataset/train_transaction.csv & train_identity.csv"]
        ProcCSV["dataset/processed.csv (590,540 rows x 20 cols)"]
        UpCSV["dataset/uploaded_data.csv & *.bak Backups (Optional)"]
        ModelFile["saved_models/fraud_gat_model.pt (14-Feature Checkpoint + StandardScaler)"]
        GraphCache["outputs/graphs/transaction_graph.gpickle (Offline Notebook Artifact)"]
    end

    subgraph LegacyLayer["Legacy Offline Reference UI"]
        Streamlit["app.py + streamlit_pages/ (6 Streamlit Pages)"]
    end

    UI_Shell --> Routes
    Routes --> Charts
    Routes --> StateHook
    StateHook --> ClientAPI
    Routes --> ClientAPI
    ClientAPI -- "HTTP / JSON & Multipart CSV" --> MainApp
    MainApp --> Routers
    Routers --> Schemas
    Routers --> Services
    Services --> AppState
    Services --> Pipeline
    Services --> GraphCore
    Pipeline --> GraphCore
    Pipeline --> GATModel
    Pipeline --> XAI
    AppState -- "Preloads at Startup" --> ModelFile
    AppState -- "Bounded nrows Reads" --> ProcCSV
    AppState -- "Bounded nrows Reads" --> UpCSV
    Services -- "Validated Write + .bak" --> ProcCSV
    Services -- "Validated Write + .bak" --> UpCSV
    Preproc -- "Offline Preparation" --> RawCSV
    Preproc -- "Generates" --> ProcCSV
    Streamlit -. "Directly Imports Core Modules" .-> Pipeline
    Streamlit -. "Reads" .-> GraphCache
```

## Architectural Highlights

1. **Decoupled Client–Server Separation:** The Next.js 15 TypeScript frontend communicates exclusively with the FastAPI backend via `apiClient` (`frontend/src/lib/api.ts`) over HTTP/JSON and multipart form uploads.
2. **Startup Model Preloading & Slice Caching:** `AppState` (`backend/core/state.py`) preloads `saved_models/fraud_gat_model.pt` once during FastAPI lifespan startup and caches up to 6 bounded Pandas DataFrame slices in an LRU `OrderedDict` keyed by `(dataset_name, nrows, file_mtime)`.
3. **Synchronous CPU-Bound ML Execution:** FastAPI route handlers are defined as synchronous `def` functions so FastAPI executes Pandas, NetworkX, and PyTorch CPU workloads on AnyIO worker threads without blocking the async event loop.
4. **Filesystem Persistence:** No SQL or NoSQL database is used; datasets (`processed.csv`, `uploaded_data.csv`) and the trained checkpoint (`fraud_gat_model.pt`) reside on disk with `.bak` overwrite backups.
5. **Legacy Streamlit Reference:** The original Streamlit dashboard (`app.py` and `streamlit_pages/`) remains preserved as an offline reference sharing the same underlying `utils/`, `graph/`, and `explainability/` modules.
