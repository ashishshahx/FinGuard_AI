# Chapter 1: Introduction

## 1.1 Project Introduction

**FinGuard AI** is an AI-powered financial fraud detection and graph intelligence platform built to identify suspicious payment transactions, uncover connected transaction clusters, and provide interpretable attributions for model decisions. The system models tabular financial payment records as a transaction relationship graph and applies a two-layer **Graph Attention Network (GAT)** (`GATFraudDetector`) alongside **GNNExplainer** (`FraudGNNExplainer`) to score risk and explain why individual transactions are flagged.

The live platform adopts a decoupled web architecture comprising a **Next.js 15** (React 19, TypeScript, Tailwind CSS v4) user interface with six dedicated workspaces (`/`, `/prediction`, `/upload`, `/eda`, `/graph`, `/explainability`) backed by a **FastAPI** REST API (`backend/main.py`) serving PyTorch Geometric, NetworkX, and Pandas analytics. A legacy multi-page **Streamlit** dashboard (`app.py` and `streamlit_pages/`) is also preserved in the repository as an offline reference interface.

---

## 1.2 Background of Financial Fraud Detection

Digital payment ecosystems—spanning e-commerce checkouts, card-not-present payments, and online transfers—process high volumes of transactions where legitimate activity vastly outnumbers fraudulent behavior. In the IEEE-CIS Fraud Detection dataset used as the foundation for FinGuard AI (`dataset/processed.csv`), only `20,663` of `590,540` transactions (`3.499%`) are labeled as fraudulent, while `569,877` (`96.501%`) are legitimate.

Historically, automated fraud detection has relied on two paradigms:

1. **Rule-Based Systems:** Deterministic heuristics (for example, flagging transactions above a fixed amount threshold or from high-risk regions). While transparent, static rules require continuous manual tuning and miss evolving fraud tactics.
2. **Tabular Machine Learning Models:** Algorithms such as Logistic Regression, Random Forests, and Gradient Boosted Decision Trees evaluate each transaction row independently based on tabular features (`TransactionAmt`, card codes, billing region, email domain).

Although tabular classifiers effectively capture individual transaction anomalies, they treat each transaction as an isolated observation (`i.i.d.` assumption) unless extensive manual aggregation features are engineered.

### Why Graph-Based Fraud Detection Is Relevant

Organized financial fraud is inherently relational rather than purely isolated. Fraudsters frequently reuse payment instruments, billing locations, or device footprints across multiple attempts—for instance, testing stolen card credentials across several purchases or sharing billing addresses across coordinated accounts. Representing transactions as a **graph**:

- **Nodes** correspond to individual financial transactions (`TransactionID`), each carrying numeric attribute vectors (payment amount, card attributes, address codes, and frequency-encoded indicators).
- **Edges** connect pairs of transactions that share an entity attribute—specifically shared `card1` or `addr1` values in FinGuard AI's GAT pipeline (`RELATIONSHIP_COLUMNS = ["card1", "addr1"]`), or any analyst-selected entity column in the interactive Graph Explorer.

Within this graph representation, a **Graph Neural Network (GNN)** learns node representations through neighborhood message passing. Specifically, a **Graph Attention Network (GAT)** assigns learnable attention weights to neighboring transactions, enabling the model to weigh relevant linked transactions more strongly than unrelated connections. Furthermore, graph topology enables structural analytics such as connected-component discovery and high-degree hub identification, helping analysts spot candidate fraud clusters rather than reviewing alerts in isolation.

---

## 1.3 Problem Statement

Conventional fraud detection workflows often suffer from three interconnected limitations:

1. **Loss of Relational Context:** Evaluating transactions as independent rows ignores structural links formed when multiple payments share card identifiers or billing addresses.
2. **Severe Class Imbalance:** Fraudulent transactions represent a small minority (`~3.5%` in the IEEE-CIS dataset), which complicates both learning and threshold interpretation.
3. **Opaque Predictions ("Black-Box" Decisions):** Deep neural models that output only a binary label or raw probability score without attribution make it difficult for fraud analysts or reviewers to verify why a payment was flagged, slowing down investigation and reducing trust.

FinGuard AI addresses these issues by unifying tabular preprocessing, shared-entity graph construction, attention-based GNN scoring, interactive network visualization, and post-hoc GNN explainability within an accessible web platform.

---

## 1.4 Motivation

The motivation behind FinGuard AI stems from the need to bridge academic Graph Neural Network research with an intuitive, inspectable software workflow:

- **Relational Signal Utilization:** Leveraging PyTorch Geometric (`GATConv`) to combine intrinsic payment features with neighborhood context from shared card and address links.
- **Analyst-Centric Usability:** Replacing raw Python scripts and notebooks with a structured six-page web application where non-specialist users can upload CSV files, inspect data quality, score single or batch payments, explore linked networks, and read plain-language explanations.
- **Transparency in AI Decisions:** Integrating `GNNExplainer` so every prediction can be accompanied by ranked feature importance magnitudes, influential graph edges, and key neighboring transactions, while honestly distinguishing neural attributions from deterministic graph counts.

---

## 1.5 Project Objectives

Based on the verified implementation, the primary objectives of FinGuard AI are:

1. **Data Preparation & Feature Engineering:** Load and merge IEEE-CIS transaction and identity records (`train_transaction.csv`, `train_identity.csv`), engineer temporal and log-amount features, apply frequency encoding to categorical attributes, and persist a clean numeric dataset (`dataset/processed.csv`).
2. **Transaction Graph Construction:** Model transaction records as an undirected NetworkX graph (`FraudGraphBuilder`) linking transactions that share common entity identifiers (`card1`, `addr1`, or selectable columns) with degree-bounded star-topology protection for large groups.
3. **Graph Neural Network Implementation:** Implement GNN architectures (`GATFraudDetector`, plus `GCNFraudDetector` and `GraphSAGEFraudDetector` baseline modules) using PyTorch Geometric, with `GATFraudDetector` serving as the primary production-scored model (`saved_models/fraud_gat_model.pt`).
4. **Explainable AI Integration:** Implement `FraudGNNExplainer` using PyTorch Geometric's `Explainer` and `GNNExplainer` to compute feature masks, edge masks, and influential neighbor rankings for individual transaction predictions.
5. **Interactive Web Application & REST API:** Expose model inference, Exploratory Data Analysis (EDA), CSV upload validation, interactive 2D force-directed graph visualization, and explainability through a FastAPI backend (`18` endpoints) and a responsive Next.js 15 frontend (`6` routes).
6. **Verification & Quality Assurance:** Validate API contracts, frontend utilities/components, and end-to-end browser workflows through automated testing (`pytest`, `vitest`, Playwright).

---

## 1.6 Proposed Solution

FinGuard AI implements a modular, four-tier architecture:

1. **Offline Data & Training Pipeline (`preprocessing/`, `models/`, `utils/gnn_pipeline.py`):** Produces `dataset/processed.csv` (`590,540` rows × `20` numeric columns) and trains a two-layer `GATFraudDetector` (`14` input features, `hidden_dim=64`, `heads=4`, `dropout=0.3`, `2` output classes) with class-weighted cross-entropy loss and `StandardScaler` normalization persisted inside `saved_models/fraud_gat_model.pt`.
2. **FastAPI Service & Caching Layer (`backend/`):** Preloads the GAT checkpoint into thread-safe `AppState` at startup, enforces streaming upload limits (`200 MB`), validates CSV schemas, reads bounded DataFrame slices (`nrows`), and serves `18` REST endpoints returning structured JSON or downloadable CSVs.
3. **Graph Intelligence & XAI Engine (`graph/`, `explainability/`):** Builds transaction subgraphs dynamically for inference, network visualization, and local entity neighborhoods, and runs `GNNExplainer` (`50` epochs) under a concurrency lock (`explain_lock`).
4. **Next.js 15 Web Application (`frontend/`):** Provides a clean, responsive light-themed dashboard with plain-language navigation (`Home`, `Check Fraud`, `Upload Data`, `Insights`, `Connections`, `Why Flagged`), interactive Recharts charts, and an interactive `react-force-graph-2d` canvas.

---

## 1.7 Project Scope

### In Scope (Implemented)

- Offline preprocessing, cleaning, feature engineering, and encoding utilities for IEEE-CIS-compatible tabular CSV data.
- Pretrained 14-feature `GATFraudDetector` inference across three scoring workflows: single saved transaction lookup, custom 14-feature manual input, and batch scoring (up to `1,500` rows from saved datasets or ad-hoc CSV uploads) with CSV export.
- Interactive EDA covering dataset summaries, missingness, data types, cardinality, `TransactionAmt`/`TransactionDT` histograms, fraud-vs-safe breakdowns, single-column inspection, and Pearson correlation heatmaps (up to `100,000` sampled rows).
- Interactive 2D graph visualization (`10`–`500` nodes) with `spring`, `circular`, `kamada_kawai`, and `shell` layouts, node search, fraud-linked filtering, hub/component/fraud-ring tables, and edge CSV export.
- On-demand `GNNExplainer` attribution with local neighborhood visualization and CSV/JSON report download.

### Out of Scope (Not Implemented)

- Real-time streaming payment gateway integration (Kafka/webhooks) or sub-millisecond production payment blocking.
- User authentication, role-based access control (RBAC), or persistent relational/graph database storage (Neo4j, PostgreSQL).
- Automated online model retraining from the web UI or live model drift monitoring.

---

## 1.8 Key Features

- **Dual-Mode Fraud Scoring:** Score either an existing transaction by `TransactionID`, a manually entered 14-feature payment vector, or a batch CSV file up to `1,500` rows per run (`POST /api/predict/*`).
- **Safe CSV Upload & Validation:** Client- and server-side validation for `.csv` extension, non-empty content, `200 MB` streaming size cap, GAT 14-feature compatibility checks, `409` overwrite confirmation, and automatic `.bak` backups.
- **Interactive Network Explorer:** Dynamic NetworkX graph construction over selectable entity columns (`card1`, `addr1`, `card2`, etc.) rendered via client-side `react-force-graph-2d` with zoom, fit, node selection, and candidate fraud-ring tables.
- **GNNExplainer Attribution & Provenance Disclosure:** Ranked top-`k` feature importance magnitudes (`0..1`), edge importance, influential neighbor transactions, local subgraph map, and explicit disclosure of sample size (`200`–`1,200`) and unsigned attribution semantics.
- **Downloadable Reports:** RFC-4180 CSV exports for batch predictions (including full original columns on ad-hoc uploads), graph edge lists, and explanation CSV/JSON bundles.

---

## 1.9 Advantages of the Proposed System

1. **Captures Relational Fraud Patterns:** Unlike purely row-wise classifiers, `GATFraudDetector` aggregates neighborhood signals across transactions sharing `card1` or `addr1` attributes.
2. **Scalable Edge Construction Guard:** `FraudGraphBuilder` converts entity groups larger than `30` nodes into a star topology (`max_group_size = 30`), preventing quadratic (`O(n^2)`) edge explosions on common attribute values.
3. **Transparent and Honest Explainability:** `ExplainSummaryCard` and `ExplainFeatureChart` present `GNNExplainer` outputs clearly as unsigned magnitude scores (`0..1`) and separate neural scores from deterministic local group counts.
4. **Memory-Safe Local Execution:** Bounded `nrows` reads (`20,000`–`100,000`), LRU DataFrame caching (`max_cached_frames = 6`), and 1 MB chunked upload validation keep resource usage practical on standard developer hardware.
5. **Accessible User Experience:** Non-technical labels (*Check Fraud*, *Insights*, *Connections*, *Why Flagged*) paired with explicit loading, offline-backend, and validation states lower the barrier to exploring GNN fraud analytics.

---

## 1.10 Limitations and Assumptions

1. **Sampled Subgraph Context:** For computational efficiency on CPU, live inference (`default sample_size = 1,200`), graph visualization (`10`–`500` nodes), and explainability (`200`–`1,200` nodes) operate on bounded dataset slices/samples rather than the entire `590,540`-row graph simultaneously. Consequently, a transaction's predicted probability can vary slightly when evaluated under different sample sizes (for example, `400` vs. `1,200`).
2. **Checkpoint Schema Coupling:** `saved_models/fraud_gat_model.pt` is bound to a specific `14`-feature schema and `StandardScaler` statistics; datasets missing any of those `14` numeric columns cannot be scored by the GAT checkpoint.
3. **Binary Classification Threshold:** Risk classification uses a single fixed threshold (`FRAUD_THRESHOLD = 0.50`) separating `Low Risk` (`< 0.50`) and `High Risk` (`>= 0.50`); no intermediate risk tier is implemented.
4. **Unsigned Explanations:** `GNNExplainer` with `node_mask_type="attributes"` produces non-negative magnitude weights (`0..1`) indicating feature/edge influence strength rather than signed (`+/-`) directional causality.
5. **Stateless Filesystem Storage:** Prediction and explanation results are not persisted in a database across restarts; only uploaded datasets (when explicitly saved) and `.bak` backups are written to disk.
6. **Academic Prototype Boundary:** As stated in the project documentation, FinGuard AI is an academic and research platform using the public IEEE-CIS dataset and is not a drop-in replacement for a regulated production banking fraud engine.
