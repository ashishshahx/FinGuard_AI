# Sequence Diagram — FinGuard AI

This document provides sequence diagrams for the two primary intelligent workflows in **FinGuard AI**: (1) Single-Transaction Fraud Prediction and (2) GNNExplainer Attribution Generation.

## 1. Single-Transaction Fraud Prediction Sequence

```mermaid
sequenceDiagram
    actor Analyst
    participant UI as SinglePredictionPanel (/prediction)
    participant API as FastAPI (prediction.py -> prediction_service.py)
    participant Cache as AppState (state.py)
    participant Pipe as gnn_pipeline.py & FraudGraphBuilder
    participant GAT as GATFraudDetector (PyTorch)

    Analyst->>UI: Select TransactionID & sample_size, click "Check Fraud Risk"
    UI->>API: POST /api/predict/single {dataset, transaction_id, sample_size}
    API->>Cache: require_model_bundle()
    Cache-->>API: Cached (model, checkpoint, StandardScaler)
    API->>Cache: get_dataset(dataset, nrows=20000)
    Cache-->>API: Cached DataFrame slice
    API->>API: resolve_transaction_row(df, transaction_id)
    API->>Pipe: sample_from_dataframe(df, sample_size, extra_ids=[raw_id])
    Pipe-->>API: Stratified graph_sample DataFrame
    API->>Pipe: score_single_transaction(graph_sample, raw_id, MODEL_PATH, preloaded=bundle)
    Pipe->>Pipe: Extract 14 features, transform with StandardScaler
    Pipe->>Pipe: FraudGraphBuilder(["card1", "addr1"]).build_graph(graph_sample)
    Pipe->>Pipe: Convert NetworkX graph to PyG Data(x, edge_index)
    Pipe->>GAT: model(data.x, data.edge_index) + F.softmax(logits, dim=1)
    GAT-->>Pipe: Class probabilities for all nodes
    Pipe-->>API: {predicted_class, prediction_label, fraud_probability, non_fraud_probability}
    API-->>UI: 200 OK SinglePredictResponse (threshold = 0.50)
    UI-->>Analyst: Render PredictionResultCard (Safe / Fraud, Risk Meter, Link to /explainability)
```

## 2. GNNExplainer Decision Explanation Sequence

```mermaid
sequenceDiagram
    actor Analyst
    participant UI as ExplainabilityWorkspace (/explainability)
    participant API as FastAPI (explainability.py -> explain_service.py)
    participant Cache as AppState (state.py)
    participant Graph as FraudGraphBuilder
    participant XAI as FraudGNNExplainer (PyG GNNExplainer)

    Analyst->>UI: Select TransactionID, entity_column, sample_size, top_k & click "Explain This Decision"
    UI->>API: POST /api/explain {dataset, transaction_id, entity_column, max_neighbors, sample_size, top_k}
    API->>Cache: require_model_bundle() & get_dataset(dataset, nrows=20000)
    Cache-->>API: Cached GAT bundle & DataFrame slice
    API->>API: resolve_transaction_row(df, transaction_id)
    API->>Graph: _build_local_graph_summary(df, selected_row, entity_column, max_neighbors)
    Graph-->>API: Local subgraph nodes, links, spring_layout positions
    API->>API: sample_from_dataframe(df, sample_size, extra_ids=[raw_id])
    API->>XAI: Acquire app_state.explain_lock -> explain_transaction(graph_sample, raw_id, top_k)
    XAI->>XAI: dataframe_to_pyg() with checkpoint 14 features & StandardScaler
    XAI->>XAI: Run GNNExplainer(epochs=50) for target node_index
    XAI-->>API: prediction + top_k feature_importance, edge_importance, important_neighbors
    API->>API: Map internal PyG node indices back to TransactionIDs
    API-->>UI: 200 OK ExplainResponse
    UI-->>Analyst: Render Plain-English Summary, Feature Bar Chart, Local Map & CSV/JSON Export
```

## Concurrency & Caching Behavior

- **Startup Preload:** `GATFraudDetector` is loaded once at backend startup rather than per request.
- **Explainer Mutex:** `app_state.explain_lock` serializes concurrent `POST /api/explain` requests so PyTorch `GNNExplainer` gradient mask optimization on CPU does not contend across simultaneous requests or mutate shared model evaluation state.
