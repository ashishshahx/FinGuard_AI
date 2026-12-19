# Data Flow Diagram — FinGuard AI

This document presents Level-0 (Context) and Level-1 Data Flow Diagrams (DFDs) representing how transaction CSV data, graph structures, model weights, and attribution outputs move through **FinGuard AI**.

## Level-0 Context DFD

```mermaid
flowchart LR
    User(["User / Analyst"]) -- "CSV Files, Transaction IDs, 14-Feature Inputs, Filter Params" --> System["FinGuard AI Platform (Next.js + FastAPI + GAT Core)"]
    System -- "EDA Metrics, Fraud Probabilities, Interactive Graphs, Explanations, CSV/JSON Exports" --> User
    DataStore[("Local Filesystem: dataset/*.csv & saved_models/fraud_gat_model.pt")] <--> System
```

## Level-1 Detailed Data Flow Diagram

```mermaid
flowchart TD
    User(["User / Browser"])

    subgraph Processes["Core Processing Modules"]
        P1["1.0 Upload & Schema Validator (dataset_service.py)"]
        P2["2.0 EDA Aggregator (eda_service.py)"]
        P3["3.0 Transaction Graph Builder (graph_builder.py / graph_service.py)"]
        P4["4.0 PyG Tensor & Scaler Prep (utils/gnn_pipeline.py)"]
        P5["5.0 GAT Inference Engine (GATFraudDetector)"]
        P6["6.0 GNNExplainer Attribution Engine (FraudGNNExplainer)"]
    end

    D1[("D1: dataset/processed.csv & uploaded_data.csv")]
    D2[("D2: saved_models/fraud_gat_model.pt")]
    D3[("D3: AppState In-Memory LRU & Model Cache")]

    User -- "CSV Multipart Upload" --> P1
    P1 -- "Stream Check <= 200 MB + Validation Report" --> User
    P1 -- "Validated Bytes + .bak Backup" --> D1
    P1 -- "Invalidate Cache" --> D3

    D1 -- "Bounded nrows Slice" --> D3
    D2 -- "Checkpoint + StandardScaler Stats" --> D3

    User -- "dataset, sample_rows, column" --> P2
    D3 -- "Cached DataFrame Slice" --> P2
    P2 -- "Summary, Histograms, Boxplots, Pearson Matrix" --> User

    User -- "dataset, entity_column, limit, layout" --> P3
    D3 -- "Cached DataFrame Slice" --> P3
    P3 -- "Nodes, Edges, Layouts, Components, Fraud Ring Candidates" --> User

    User -- "TransactionID / 14 Features / Ad-hoc CSV" --> P4
    D3 -- "Background Sample + Scaler" --> P4
    P4 -- "PyG Data(x=[N,14], edge_index=[2,E])" --> P5
    D3 -- "Preloaded GAT Weights" --> P5
    P5 -- "Probabilities & Binary Label (Threshold 0.50)" --> User

    User -- "TransactionID, sample_size, max_neighbors, top_k" --> P6
    P4 -- "PyG Graph Tensors" --> P6
    P3 -- "Local Subgraph Around Entity" --> P6
    D3 -- "Preloaded GAT Model" --> P6
    P6 -- "Feature Masks, Edge Masks, Neighbors, Local Map" --> User
```

## Data Transformation Summary

1. **Tabular CSV to Bounded Slice:** `AppState.get_dataset()` reads `nrows` from disk (`20,000` default for prediction/transactions/EDA, up to `100,000` for EDA, `30,000` for graph explorer) to keep CPU latency and memory bounded.
2. **DataFrame to NetworkX Graph:** `FraudGraphBuilder` groups transactions sharing non-null values in `card1` and `addr1` (for GAT inference) or a user-selected `entity_column` (for Graph Explorer), capping groups larger than `30` nodes into a star topology around the first transaction to avoid quadratic clique blowup.
3. **Graph & Features to PyTorch Geometric `Data`:** `dataframe_to_pyg()` extracts the checkpoint's `14` numeric `feature_columns`, imputes `NaN` with `0.0`, applies the checkpoint's `StandardScaler` (`scaler_mean`, `scaler_scale`), and builds bidirectional `edge_index` tensors (adding self-loops if no edges exist).
4. **Logits to Predictions & Attributions:** `GATFraudDetector` outputs `[N, 2]` logits converted via `F.softmax` into `[non_fraud_probability, fraud_probability]`. `FraudGNNExplainer` optimizes `node_mask` (`attributes`) and `edge_mask` (`object`) over `50` epochs to rank influential features, edges, and neighbors.
