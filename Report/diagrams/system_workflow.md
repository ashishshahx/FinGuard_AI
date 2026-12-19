# System Workflow Diagram — FinGuard AI

This document illustrates the end-to-end operational workflow of **FinGuard AI**, spanning offline data preparation and model training through interactive runtime analytics, fraud prediction, graph exploration, and GNNExplainer attribution.

## End-to-End Workflow Diagram

```mermaid
flowchart TD
    Start(["Start: IEEE-CIS Raw CSVs"]) --> Merge["Offline Data Loading & Left Join on TransactionID (data_loader.py / Notebook 02)"]
    Merge --> Clean["Cleaning & Feature Engineering (TransactionHour, TransactionDay, TransactionAmtLog, *_freq)"]
    Clean --> SavedProc["Saved Dataset: dataset/processed.csv (590,540 rows x 20 cols)"]
    SavedProc --> OfflineTrain["Offline GAT Training (train_processed_dataset in utils/gnn_pipeline.py)"]
    OfflineTrain --> SavedModel["Saved Checkpoint: saved_models/fraud_gat_model.pt (14 features + StandardScaler)"]

    SavedProc --> Startup["FastAPI Startup Lifespan: Preload GAT Model into AppState"]
    SavedModel --> Startup

    Startup --> UserEntry["User Opens Next.js Web Interface (http://localhost:3000)"]
    UserEntry --> Home["/ Home: Overview & Check Fraud Modal"]

    Home --> Upload["/upload: CSV Drag-and-Drop, Size Check (<= 200 MB), Schema Inspection, Optional Save + .bak"]
    Upload --> SavedProc

    Home --> EDA["/eda: Sampled Slice (1,000-100,000 rows) -> Summary, Distributions, Missingness, Pearson Correlation"]

    Home --> Predict["/prediction: Fraud Scoring Workspace"]
    Predict --> SingleLookup["Single Lookup: Select TransactionID -> Stratified Sample (1,200) -> Build Graph -> GAT Score"]
    Predict --> CustomInput["Custom Input: Enter 14 GAT Features -> Append to Background Sample -> GAT Score"]
    Predict --> BatchScore["Batch Mode: Saved Slice or Ad-hoc CSV Upload (<= 1,500 rows) -> GAT Batch Score + CSV Export"]

    Home --> GraphExp["/graph: Select Entity Column (card1, addr1, etc.) & Limit (10-500) -> NetworkX Graph + Layout -> Interactive Canvas"]

    SingleLookup --> Explain["/explainability: Select TransactionID & Sample Size (200-1,200) -> FraudGNNExplainer (50 epochs)"]
    GraphExp --> Explain
    Explain --> ExplainOut["Feature Importance (0..1), Edge & Neighbor Attributions, Local Subgraph, CSV/JSON Export"]
```

## Workflow Notes

- **Offline vs. Runtime Boundary:** Merging the raw IEEE-CIS files (`train_transaction.csv` and `train_identity.csv`) and training `GATFraudDetector` occur offline prior to serving. The live web platform loads the resulting `processed.csv` and `fraud_gat_model.pt` artifacts.
- **Graph-Contextualized Scoring:** Even for single-transaction or custom-input prediction, `predict_single` and `predict_custom_features` construct a local graph sample (default `1,200` transactions) using `RELATIONSHIP_COLUMNS = ["card1", "addr1"]` so the 2-layer GAT aggregates neighborhood attention rather than scoring an isolated vector.
- **Decision Threshold:** Predictions apply the binary threshold `FRAUD_THRESHOLD = 0.50` defined in `utils/config.py` (`Fraud / High Risk` if `fraud_probability >= 0.50`, otherwise `Non-Fraud / Low Risk`).
