# Chapter 2: System Requirement and Analysis

## 2.1 Existing System

Traditional fraud analysis workflows—and the earlier prototype state of this project—typically exhibit one of two forms:

1. **Row-Independent Tabular Scoring Systems:** Conventional classifiers examine each payment record as an isolated feature vector. Detecting coordinated fraud requires manual SQL joins or hand-crafted rolling window aggregations prior to inference.
2. **Monolithic Script/Notebook or Single-Process Prototype Dashboards:** In the project's initial architecture (preserved in `app.py` and `streamlit_pages/`), data loading, EDA plotting, PyTorch model loading, graph construction, and `GNNExplainer` execution ran inside a single Python Streamlit process. Each page reran Python script logic top-to-bottom on user interaction, without typed REST contracts, incremental upload size guards, or responsive multi-client web separation.

---

## 2.2 Limitations of Existing Approaches

| Aspect | Limitation in Existing / Legacy Approaches | Impact on Fraud Analysis |
| :--- | :--- | :--- |
| **Relational Modeling** | Independent row scoring ignores shared cards (`card1`) and billing addresses (`addr1`). | Harder to detect multi-transaction fraud clusters and linked accounts. |
| **Explainability** | Standard deep networks or unannotated alerts lack feature and neighbor attribution. | Analysts cannot trace why a transaction triggered a risk alert. |
| **UI & API Coupling** | Tightly coupled Streamlit scripts reload state across reruns and lack reusable REST endpoints. | Difficult to integrate external tools, enforce typed schemas, or test API contracts independently. |
| **Upload Safety** | Direct disk writes without size streaming caps or overwrite confirmation risk corrupting `processed.csv`. | Accidental overwrite of the primary dataset or unbounded memory spikes on large uploads. |
| **Graph Serialization** | Mixed `float`/`int` ID formatting in NetworkX caused frontend graph renderer mismatches. | Canvas visualization crashes (`node not found`) on unnormalized IDs. |

---

## 2.3 Proposed System

FinGuard AI resolves these limitations by implementing a decoupled client–server web platform around a graph-based deep learning core:

- **Decoupled Architecture:** A Next.js 15 TypeScript frontend communicates over typed REST/JSON and multipart endpoints with a FastAPI backend (`18` endpoints across `7` routers).
- **Preloaded Caching & Bounded Reads:** FastAPI preloads `saved_models/fraud_gat_model.pt` once at startup and caches bounded Pandas DataFrame slices (`max_cached_frames = 6`) in thread-safe `AppState`.
- **Graph Attention Scoring:** Transactions are embedded into a shared-entity graph (`card1`, `addr1`) via `FraudGraphBuilder`, normalized with the checkpoint's `StandardScaler`, and scored by `GATFraudDetector`.
- **Safe File Ingestion:** `upload_utils.py` reads uploads in `1 MB` chunks, aborts above `200 MB` (`413 FILE_TOO_LARGE`), validates CSV structure and GAT 14-feature compatibility, requires `confirm_overwrite=true` (`409`) before overwriting stored datasets, and writes `.bak` backups.
- **Interactive Visualization & XAI:** `react-force-graph-2d` renders canonicalized node/link graphs (`canonical_node_id`), while `FraudGNNExplainer` generates feature/edge/neighbor attributions under `explain_lock`.

---

## 2.4 Functional Requirements

The following functional requirements are derived directly from the implemented backend routers and frontend workspaces:

| ID | Module | Functional Requirement | Verification Basis |
| :--- | :--- | :--- | :--- |
| **FR-01** | Health & Readiness | The system shall expose server health, available CSV datasets, and loaded GAT checkpoint metadata (`input_dim`, `hidden_dim`, `heads`, `feature_columns`). | `GET /api/health`, `useBackendStatus.tsx` |
| **FR-02** | Dataset Listing | The system shall report availability and byte/MB sizes for allowed datasets (`processed.csv`, `uploaded_data.csv`). | `GET /api/datasets`, `StoredDatasetsPanel.tsx` |
| **FR-03** | CSV Upload & Inspection | The system shall accept `.csv` files up to `200 MB`, validate non-empty CSV structure and GAT compatibility, and return row/column counts, preview rows, column dtypes, missingness, and numeric summaries. | `POST /api/datasets/upload`, `UploadWorkspace.tsx` |
| **FR-04** | Safe Dataset Persistence | The system shall support preview-only mode (`save_as="none"`) as well as saving to `uploaded_data.csv` or `processed.csv` with explicit overwrite confirmation (`409`), GAT schema enforcement on `processed.csv` (`400`), and `.bak` backup creation. | `dataset_service.py`, `OverwriteConfirmDialog.tsx` |
| **FR-05** | Exploratory Data Analysis | The system shall compute dataset summaries, `isFraud` balance, `TransactionAmt` and `TransactionDT` histograms, fraud-vs-non-fraud box statistics, missingness, dtypes, cardinality, single-column distributions, and Pearson correlation matrices on sampled slices (`100`–`100,000` rows). | `GET /api/eda/*`, `EdaWorkspace.tsx` |
| **FR-06** | Transaction Browsing | The system shall provide paginated transaction listing (`1`–`200` per page) with `TransactionID` substring search, fraud label filtering, and single-record inspection. | `GET /api/transactions`, `GET /api/transactions/{id}` |
| **FR-07** | Single & Custom Fraud Scoring | The system shall score either an existing transaction (by `TransactionID` or `row_index`) or a custom 14-feature payment vector inside a sampled transaction graph (`10`–`5,000` nodes) using threshold `0.50`. | `POST /api/predict/single`, `POST /api/predict/custom` |
| **FR-08** | Batch Scoring & Export | The system shall score up to `1,500` transactions from a saved dataset or an ad-hoc uploaded CSV file and export results (including full original columns on uploaded batch CSVs) as downloadable CSV files. | `POST /api/predict/batch`, `/batch/upload`, `/batch/export`, `/batch/upload/export` |
| **FR-09** | Graph Exploration & Rings | The system shall construct a NetworkX graph over a selected entity column (`10`–`500` rows), compute layouts (`spring`, `circular`, `kamada_kawai`, `shell`), identify top-degree nodes, connected components, and candidate fraud rings (`nodes >= 3` and `fraud_nodes >= 1`), and export edges as CSV. | `GET /api/graph/network`, `GET /api/graph/export` |
| **FR-10** | GNN Explainability | The system shall run `GNNExplainer` for a selected `TransactionID` (`sample_size` `20`–`1,500`, `top_k` `1`–`64`), returning predicted probabilities, top-`k` feature/edge/neighbor attributions, a local entity subgraph, and CSV/JSON export. | `POST /api/explain`, `ExplainabilityWorkspace.tsx` |

---

## 2.5 Non-Functional Requirements

| Category | Requirement | Implemented Mechanism |
| :--- | :--- | :--- |
| **Performance** | Avoid per-request model deserialization and full-dataset disk scans during interactive requests. | Startup GAT preloading (`lifespan`), LRU DataFrame slice cache (`max_cached_frames=6`), bounded `nrows` (`20,000`–`100,000`), and `max_group_size=30` star-graph cap. |
| **Reliability & Concurrency** | Prevent event-loop blocking and concurrent PyG mask corruption during CPU-heavy ML calls. | Synchronous `def` FastAPI routes executed in threadpool; `threading.RLock` in `AppState` and `explain_lock` around `GNNExplainer`. |
| **Security & Input Safety** | Protect server storage, memory, and internal diagnostics from malformed inputs or leaks. | `ALLOWED_DATASETS` allowlist, `1 MB` chunked `200 MB` upload cap, `.csv` extension check, finite-number checks, `.bak` backups, and `500` exception redaction (`details: null` to clients). |
| **Usability & Accessibility** | Provide a responsive, readable UI across mobile, tablet, and desktop viewports with keyboard/motion support. | Tailwind CSS v4 responsive grid, mobile drawer (`MobileSidebar`), skip-to-content link, `aria-label` attributes, `<MotionConfig reducedMotion="user">`, and `prefers-reduced-motion` CSS rules. |
| **Maintainability** | Separate UI presentation, API contracts, domain services, and core ML modules cleanly. | Modular `frontend/src/`, `backend/{core,routers,schemas,services}/`, and `utils/`/`models/`/`graph/`/`explainability/`. |

---

## 2.6 Hardware Requirements

The following table distinguishes between the **verified environment** used during development/testing and **recommended minimum hardware** for smooth local execution.

| Resource | Verified Execution Environment | Minimum Recommended (CPU Mode) | Optional / Recommended for Retraining |
| :--- | :--- | :--- | :--- |
| **Processor (CPU)** | Local Windows x64 CPU (exact CPU model not logged by repository) | 4-core modern x64 CPU (Intel Core i5 / AMD Ryzen 5 or equivalent) | 8+ core CPU |
| **Memory (RAM)** | Sufficient to hold `processed.csv` (`81.70 MB`) slices and PyTorch/Next.js processes | 8 GB RAM | 16 GB+ RAM (especially if loading full `651.69 MB` `train_transaction.csv`) |
| **Storage (Disk)** | Local NTFS filesystem (`~1.4 GB` total raw + processed CSVs; `~89 KB` model) | 5 GB free disk space | 10 GB+ SSD space for raw Kaggle datasets and experiments |
| **GPU (CUDA)** | Not required at runtime (verified tests ran on `Device: cpu`) | None required (CPU inference supported) | NVIDIA CUDA-compatible GPU (optional; `utils/config.py` auto-detects CUDA) |

---

## 2.7 Software Requirements

All software and package versions below are verified directly from the project's `.venv`, `frontend/package.json`, `requirements.txt`, and local runtime environment:

### Verified Runtime & Development Environment

| Component | Verified Version / Tool | Source |
| :--- | :--- | :--- |
| **Operating System** | Windows (`win32`) | `pytest` output |
| **Python** | `3.11.18` (`.venv`) | `.venv` runtime check |
| **Node.js** | `v26.15.0` | Local Node runtime check |
| **Next.js / React** | Next.js `15.5.29` (Turbopack), React `19.1.0`, TypeScript `^5` | `frontend/package.json` |
| **FastAPI Stack** | FastAPI `0.167.0`, Uvicorn `0.56.0`, Pydantic `2.14.4`, `python-multipart 0.0.34` | `.venv` metadata |
| **ML & Graph Stack** | PyTorch `2.15.0`, PyTorch Geometric `2.8.1`, NetworkX `3.6.1`, scikit-learn `1.9.1`, `imbalanced-learn 0.14.2` | `.venv` metadata |
| **Data & Legacy UI Stack** | Pandas `3.1.2`, NumPy `2.4.6`, Streamlit `1.68.0`, Plotly `7.2.0`, Matplotlib `3.11.2`, Seaborn `0.13.2` | `.venv` metadata |
| **Testing & QA Tools** | pytest `9.2.0`, httpx `0.29.0`, Vitest `^5.1.2`, Testing Library (`@testing-library/react ^16.3.3`), Playwright Core `^1.66.0`, Google Chrome / Microsoft Edge | `.venv` & `frontend/package.json` |

---

## 2.8 Technology Stack

| Layer | Technologies Used | Purpose in FinGuard AI |
| :--- | :--- | :--- |
| **Frontend Framework** | Next.js 15 (App Router, Turbopack), React 19, TypeScript (`strict: true`) | Six-route SPA/SSR web interface and typed API client |
| **UI & Styling** | Tailwind CSS v4, shadcn/ui (`@base-ui/react`), Lucide React, Framer Motion | Crisp light design system, accessible dialogs/tables, reduced-motion transitions |
| **Visualization** | Recharts `^3.11.3`, `react-force-graph-2d ^1.29.3` | EDA histograms/bar/pie charts, correlation heatmap, 2D canvas network graphs |
| **Backend API** | FastAPI, Uvicorn, Pydantic v2 | Synchronous REST endpoints, schema validation, CORS, chunked upload handling |
| **Deep Learning / GNN** | PyTorch, PyTorch Geometric (`GATConv`, `GCNConv`, `SAGEConv`, `Explainer`, `GNNExplainer`) | Graph neural inference and node/edge/feature attribution |
| **Graph & Data Processing** | NetworkX, Pandas, NumPy, scikit-learn (`StandardScaler`) | Shared-entity graph construction, layout coordinates, preprocessing, scaling |
| **Legacy UI (Optional)** | Streamlit, Plotly | Preserved offline reference dashboard (`app.py`) |

---

## 2.9 Feasibility Analysis

### Technical Feasibility

FinGuard AI is technically feasible and already operational on standard CPU hardware. PyTorch Geometric (`GATConv`, `GNNExplainer`), NetworkX, Pandas, FastAPI, and Next.js are mature open-source technologies. Key technical bottlenecks—such as loading `590,540` rows on every request or quadratic clique creation on high-frequency `card1` values—are mitigated in the implementation through `nrows` slicing, LRU DataFrame caching, startup model preloading, and `max_group_size = 30` star-graph bounding.

### Economic Feasibility

All frameworks, libraries, and runtimes used in FinGuard AI (Python, PyTorch, PyTorch Geometric, FastAPI, Next.js, Recharts, `react-force-graph-2d`) are free and open-source, requiring zero software licensing fees. Because both inference (`~21,058` GAT parameters) and 50-epoch `GNNExplainer` explanations run on a standard CPU workstation using the publicly available IEEE-CIS dataset, no paid cloud GPU clusters or commercial database licenses are needed for academic deployment and demonstration.

### Operational Feasibility

Operational usability is high because the application requires only two local startup commands (FastAPI via Uvicorn on port `8000` and Next.js on port `3000`) and presents workflows in plain domain language (*Check Fraud*, *Upload Data*, *Insights*, *Connections*, *Why Flagged*). Built-in readiness checks, explicit error banners when the backend is offline, and one-click CSV/JSON export make the platform practical for analysts and evaluators without Python coding knowledge.

---

## 2.10 User Requirements

1. **Zero-Code Interaction:** Analysts should be able to test transactions, upload CSVs, explore graphs, and inspect fraud explanations entirely through the browser UI.
2. **Clear Risk Communication:** Predictions must display an unambiguous decision (`Fraud` / `Safe`, `High Risk` / `Low Risk`), probability percentages, and the decision cutoff (`50%`).
3. **Explainable Context:** Users need plain-language summaries alongside ranked feature and neighbor influence scores, plus clear visual distinction between safe and fraudulent nodes on graph maps.
4. **Data Protection:** Uploading a CSV to preview or run batch scoring must not silently overwrite `dataset/processed.csv` without explicit confirmation and backup.
5. **Exportability:** Analysts must be able to download batch scoring outputs, graph edge lists, and individual transaction explanation reports for offline review.

---

## 2.11 System Constraints

1. **Dataset Schema Constraint:** Automated GAT scoring requires the exact `14` numeric columns stored in `saved_models/fraud_gat_model.pt` (`TransactionAmt`, `card2`, `card3`, `card5`, `addr1`, `addr2`, `TransactionAmtLog`, `ProductCD_freq`, `card4_freq`, `card6_freq`, `P_emaildomain_freq`, `R_emaildomain_freq`, `DeviceType_freq`, `DeviceInfo_freq`).
2. **Upload & Batch Limits:** `MAX_UPLOAD_BYTES = 200 MB`; `MAX_BATCH_PREDICT_ROWS = 1,500`; `MAX_EDA_ROWS = 100,000`; `Graph Explorer` node limit is `10`–`500`.
3. **Single-Process In-Memory State:** `AppState` caches the model and up to `6` DataFrame slices in process memory; there is no shared external cache (such as Redis) or multi-worker synchronization.
4. **CORS Configuration:** By default, FastAPI permits origins `http://localhost:3000` and `http://127.0.0.1:3000` unless overridden via `GNN_XAI_CORS_ORIGINS`.

---

## 2.12 Dataset Requirements and Assumptions

1. **Primary Dataset Format:** Comma-Separated Values (`.csv`) UTF-8 files modeled after the IEEE-CIS Fraud Detection schema.
2. **Current Verified Dataset (`dataset/processed.csv`):** Contains `590,540` rows and `20` numeric columns (`14` `float64`, `6` `int64`), `0` missing values, and binary `isFraud` labels (`569,877` `0` / `20,663` `1`).
3. **Identifier & Target Assumptions:**
   - `TransactionID` uniquely identifies transactions (or synthetic IDs are generated when absent in graph/pipeline helpers).
   - `isFraud` (`0` = Non-Fraud, `1` = Fraud) is optional for inference-only ad-hoc batch uploads (`dataframe_to_pyg()` defaults missing `isFraud` to `0`) and required when saving as `processed.csv`.
4. **Relationship Assumption:** Graph construction assumes that shared non-null values of `card1` and `addr1` (or user-selected entity columns in Graph Explorer) represent meaningful behavioral/identity links between transactions.
5. **Time Offset Assumption:** `TransactionDT` represents a relative time delta in seconds rather than an absolute calendar timestamp; therefore, calendar-specific inferences (such as weekend flags) are intentionally omitted.
