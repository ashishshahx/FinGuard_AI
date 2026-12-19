# System Architecture

---

## 1. Architectural Style

The application is a **monolithic, single-process Python Streamlit application** backed by local flat files (`dataset/*.csv`, `saved_models/fraud_gat_model.pt`, `outputs/graphs/transaction_graph.gpickle`).

- **No client-server API boundary:** Browser interactions go over Streamlit's internal WebSocket/HTTP protocol directly to Python page scripts.
- **No persistent database:** Data is read directly from CSV files (`pd.read_csv(..., nrows=...)`) on each page rerun.
- **Model & Pipeline Execution:** On-demand, synchronous, in-process PyTorch + PyTorch Geometric inference and graph construction orchestrated by `utils/gnn_pipeline.py`.

---

## 2. High-Level System Architecture Diagram

```mermaid
flowchart TB
    User["User Browser"] <-->|"HTTP + WebSocket (Port 8501)"| StreamlitServer["Streamlit Server (app.py)"]

    subgraph Frontend["Streamlit Pages (streamlit_pages/)"]
        Home["Home.py"]
        Upload["Upload_Data.py"]
        EDA["EDA.py"]
        PredictUI["Fraud_Prediction.py"]
        GraphUI["Graph_Visualization.py"]
        ExplainUI["Explainability.py"]
    end

    StreamlitServer --> Home
    StreamlitServer --> Upload
    StreamlitServer --> EDA
    StreamlitServer --> PredictUI
    StreamlitServer --> GraphUI
    StreamlitServer --> ExplainUI

    subgraph Orchestration["Pipeline Layer (utils/gnn_pipeline.py)"]
        Sampler["load_processed_sample / sample_from_dataframe"]
        PyGConv["dataframe_to_pyg + StandardScaler"]
        Scorer["score_dataframe / score_single_transaction"]
        ExplainerOrch["explain_transaction"]
        TrainerOrch["train_processed_dataset"]
    end

    subgraph CoreModules["Domain Modules"]
        GraphBuilder["graph/graph_builder.py (FraudGraphBuilder)"]
        GAT["models/gat_model.py (GATFraudDetector)"]
        PredictMod["models/predict.py"]
        TrainMod["models/train.py"]
        XAI["explainability/gnn_explainer.py (FraudGNNExplainer)"]
        Config["utils/config.py (RELATIONSHIP_COLUMNS)"]
    end

    subgraph Storage["Local File Storage"]
        ProcessedCSV[("dataset/processed.csv")]
        UploadedCSV[("dataset/uploaded_data.csv")]
        Checkpoint[("saved_models/fraud_gat_model.pt")]
    end

    Upload -->|"Read/Write CSV"| UploadedCSV
    Upload -->|"Optionally Overwrite"| ProcessedCSV
    EDA -->|"pd.read_csv"| ProcessedCSV
    EDA -->|"pd.read_csv"| UploadedCSV
    GraphUI -->|"pd.read_csv + Inline NetworkX/Plotly"| ProcessedCSV
    GraphUI -->|"pd.read_csv + Inline NetworkX/Plotly"| UploadedCSV

    PredictUI --> Sampler
    PredictUI --> Scorer
    ExplainUI --> Sampler
    ExplainUI --> ExplainerOrch

    Sampler --> ProcessedCSV
    Sampler --> UploadedCSV
    Scorer --> PyGConv
    Scorer --> PredictMod
    Scorer --> Checkpoint
    ExplainerOrch --> PyGConv
    ExplainerOrch --> XAI
    ExplainerOrch --> Checkpoint
    TrainerOrch --> TrainMod
    TrainerOrch --> Checkpoint

    PyGConv --> GraphBuilder
    PyGConv --> Config
    PredictMod --> GAT
    TrainMod --> GAT
    XAI --> GAT
```

---

## 3. Application Execution Flow Diagram

```mermaid
flowchart TD
    Start["streamlit run app.py"] --> ConfigPage["app.py: st.set_page_config()"]
    ConfigPage --> CheckPages{"All 6 page files exist in streamlit_pages/?"}
    CheckPages -- No --> ErrorStop["st.error() + st.stop()"]
    CheckPages -- Yes --> Nav["st.navigation(pages).run()"]

    Nav --> PageRoute{"Selected Page"}
    PageRoute --> Home["Home.py: Render static markdown/diagrams"]
    PageRoute --> Upload["Upload_Data.py: Upload CSV -> Inspect -> Save CSV"]
    PageRoute --> EDA["EDA.py: Select CSV + nrows -> Render Plotly EDA"]
    PageRoute --> Graph["Graph_Visualization.py: Select CSV + entity + N<=500 -> Build nx.Graph -> Plotly network"]
    PageRoute --> Pred["Fraud_Prediction.py: Select CSV + mode -> Click Predict"]
    PageRoute --> Exp["Explainability.py: Select CSV + TX ID + entity -> Local Graph -> Click Explain"]

    Pred --> SampleGraph["sample_from_dataframe (<=1200 rows + target ID)"]
    SampleGraph --> LoadCkpt["torch.load(fraud_gat_model.pt)"]
    LoadCkpt --> BuildPyG["FraudGraphBuilder (card1, addr1) + StandardScaler -> PyG Data"]
    BuildPyG --> Forward["GATFraudDetector.forward(x, edge_index) -> softmax"]
    Forward --> DisplayPred["Render metrics / table / CSV download"]

    Exp --> SampleExp["sample_from_dataframe (<=400 rows + target ID)"]
    SampleExp --> LoadCkpt2["torch.load(fraud_gat_model.pt) + dataframe_to_pyg"]
    LoadCkpt2 --> RunXAI["FraudGNNExplainer (50 epochs GNNExplainer)"]
    RunXAI --> BugNode["Currently raises RuntimeError in get_feature_importance()"]
```

---

## 4. Frontend–Backend Communication Diagram

Because Streamlit renders UI and executes Python on the server in the same process, there is **no REST/JSON API boundary**. Every user widget interaction triggers a full Python script rerun over Streamlit's WebSocket session:

```mermaid
sequenceDiagram
    actor User
    participant Browser as Streamlit React Client (Browser)
    participant Server as Streamlit Python Runtime (app.py + Page Script)
    participant Pipeline as utils/gnn_pipeline.py
    participant FS as Local Disk (CSV / .pt)

    User->>Browser: Open http://localhost:8501
    Browser->>Server: WebSocket session connect
    Server->>Browser: Render Home.py UI state

    User->>Browser: Navigate to "Fraud Prediction" & click "Predict Transaction"
    Browser->>Server: Widget event (rerun script)
    Server->>FS: pd.read_csv(dataset_path, nrows=20000)
    FS-->>Server: DataFrame (20,000 rows)
    Server->>Pipeline: sample_from_dataframe() + score_single_transaction()
    Pipeline->>FS: torch.load("saved_models/fraud_gat_model.pt")
    FS-->>Pipeline: state_dict + feature_columns + scaler stats
    Pipeline->>Pipeline: FraudGraphBuilder.build_graph() -> PyG Data -> GAT forward()
    Pipeline-->>Server: Prediction dict {prediction_label, fraud_probability, ...}
    Server-->>Browser: Updated DOM delta (st.metric widgets)
```

---

## 5. Offline Training & Preprocessing Flow (CLI / Notebooks)

```mermaid
flowchart LR
    RawTx[("train_transaction.csv (394 cols)")] --> NB02["notebooks/02_Feature_Engineering.ipynb"]
    RawId[("train_identity.csv (41 cols)")] --> NB02
    NB02 -->|"Left join on TransactionID + freq encoding"| Processed[("dataset/processed.csv (590,540 x 20)")]
    Processed -->|"python models/train.py"| TrainPipeline["utils.gnn_pipeline.train_processed_dataset(sample=1500, epochs=40)"]
    TrainPipeline --> SavedModel[("saved_models/fraud_gat_model.pt")]

    RawTx --> NB03["notebooks/03_Graph_Building.ipynb"]
    RawId --> NB03
    NB03 -->|"First 500 rows + FraudGraphBuilder"| GPickle[("outputs/graphs/transaction_graph.gpickle")]
```

*(Note: `preprocessing/data_loader.py`, `cleaning.py`, `feature_engineering.py`, and `encoding.py` represent a separate, disconnected offline pipeline that is not what produced `dataset/processed.csv`.)*
