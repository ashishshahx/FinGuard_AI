# Use Case Diagram — FinGuard AI

This diagram summarizes the implemented user and system actor interactions supported by the current FinGuard AI application.

## Use Case Diagram

```mermaid
flowchart LR
    Analyst(["Fraud Analyst / User"])
    MLAdmin(["ML Engineer / Operator"])

    subgraph FinGuardSystem["FinGuard AI Platform"]
        UC1["UC-1: View Platform Status & Overview (/)"]
        UC2["UC-2: Upload, Validate & Save CSV Datasets (/upload)"]
        UC3["UC-3: Explore Payment Insights & Correlations (/eda)"]
        UC4["UC-4: Check Single Saved Transaction Risk (/prediction)"]
        UC5["UC-5: Score Custom 14-Feature Payment Input (/prediction)"]
        UC6["UC-6: Run Batch Scoring on Dataset or Ad-Hoc CSV (/prediction)"]
        UC7["UC-7: Export Batch Predictions & Full-Row CSV (/prediction)"]
        UC8["UC-8: Explore Transaction Relationship Graph & Fraud Rings (/graph)"]
        UC9["UC-9: Export Graph Edge List CSV (/graph)"]
        UC10["UC-10: Generate GNNExplainer Attribution & Local Subgraph (/explainability)"]
        UC11["UC-11: Export Explanation Report as CSV or JSON (/explainability)"]
        UC12["UC-12: Preprocess Data & Train/Evaluate GNN Offline (CLI / Notebooks)"]
        UC13["UC-13: Inspect Legacy Reference Dashboard (Streamlit app.py)"]
    end

    Analyst --> UC1
    Analyst --> UC2
    Analyst --> UC3
    Analyst --> UC4
    Analyst --> UC5
    Analyst --> UC6
    Analyst --> UC7
    Analyst --> UC8
    Analyst --> UC9
    Analyst --> UC10
    Analyst --> UC11

    MLAdmin --> UC2
    MLAdmin --> UC12
    MLAdmin --> UC13
```

## Implemented Actor Capabilities

- **Fraud Analyst / End User:** Interacts with all six Next.js App Router pages without authentication (no login or role-based access control is implemented in the current release). Every interactive analysis, prediction, graph inspection, and explanation export flow operates directly in the browser against the FastAPI backend.
- **ML Engineer / Operator:** Executes offline preprocessing (`preprocessing/`), notebook workflows (`notebooks/`), model training (`models/train.py` / `utils/gnn_pipeline.py`), CLI evaluation (`models/evaluate.py`), or the legacy Streamlit reference application (`app.py`).
