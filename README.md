````markdown
# 🕸️ FinGuard AI: AI-Powered Fraud Detection & Graph Intelligence Platform

An explainable Graph Neural Network platform for identifying suspicious transactions and potential fraud rings.

The project combines **Graph Neural Networks, Graph Attention Networks (GAT), graph analysis and Explainable AI (XAI)** to detect suspicious transaction relationships and provide an understandable explanation for model predictions.

---

# 📌 Project Overview

Traditional fraud detection systems usually analyze individual transactions.

For example:

```text
Transaction → Fraud / Not Fraud
````

However, organized financial fraud can involve multiple connected entities such as:

* Accounts
* Transactions
* Cards
* Devices
* Addresses
* Email information

Therefore, analyzing only one transaction at a time may miss important relationships.

FinGuard AI represents financial transaction relationships as a **graph**.

```text
Transaction A
      │
      │ shared device
      │
Transaction B
      │
      │ shared account
      │
Transaction C
```

The Graph Neural Network learns information from both:

1. Transaction features
2. Relationships between transactions

The system then uses explainability techniques to help answer:

> Why was this transaction considered suspicious?

---

# 🎯 Project Goal

The main goal of this project is to develop a graph-based fraud detection system that can:

* Detect suspicious transactions
* Identify connected fraud patterns
* Learn relationships between transactions
* Handle highly imbalanced fraud data
* Provide model explanations
* Visualize suspicious transaction networks
* Provide an interactive Streamlit dashboard

---

# ❓ Problem Statement

Financial fraud is often organized and network-based.

Fraudsters may use:

* Multiple accounts
* Shared devices
* Multiple cards
* Common addresses
* Similar transaction patterns

Traditional machine learning models may treat every transaction independently.

This project attempts to use graph relationships to capture additional information about suspicious transaction networks.

---

# 🎯 Objectives

The main objectives of the project are:

1. Load financial transaction data.
2. Clean and preprocess the dataset.
3. Perform exploratory data analysis.
4. Perform feature engineering.
5. Encode categorical features.
6. Convert transaction relationships into a graph.
7. Train Graph Neural Network models.
8. Implement Graph Attention Network (GAT).
9. Handle class imbalance.
10. Evaluate model performance.
11. Implement GNNExplainer.
12. Visualize graph relationships.
13. Build an interactive Streamlit dashboard.

---

# 🧠 Basic Concept

## Traditional Machine Learning

Traditional ML generally works with individual rows:

```text
Transaction 1 → Features → Prediction
Transaction 2 → Features → Prediction
Transaction 3 → Features → Prediction
```

## Graph Neural Network

GNN also considers relationships:

```text
                 Transaction A
                       │
                 shared device
                       │
                       ▼
                 Transaction B
                       │
                 shared card
                       │
                       ▼
                 Transaction C
```

Therefore, the model can use both:

```text
Node Features + Graph Relationships
```

---

# 🕸️ Graph Representation

A graph consists mainly of:

## Nodes

Nodes represent entities or transactions.

Examples:

```text
Transaction
Account
Device
Card
Address
```

## Edges

Edges represent relationships.

Examples:

```text
Same Device
Same Card
Same Address
Same Email
```

Example:

```text
Transaction A
      │
      │ same device
      ▼
Transaction B
      │
      │ same card
      ▼
Transaction C
```

---

# 🤖 Graph Neural Network

A Graph Neural Network learns information from graph structures.

The basic workflow is:

```text
Node Features
      +
Neighbor Information
      +
Graph Structure
      ↓
Graph Neural Network
      ↓
Learned Representation
      ↓
Fraud Prediction
```

---

# 🧠 GAT - Graph Attention Network

The main model used in the project is:

```text
Graph Attention Network
```

GAT uses an attention mechanism to learn the importance of neighboring nodes.

Conceptually:

```text
             Neighbor A
                 │
                 │
                 ▼
             Target Node
                 ▲
                 │
                 │
             Neighbor B
```

The model learns which neighboring information is more useful for prediction.

---

# 🔍 Explainable AI

Fraud detection is a sensitive application.

A prediction alone may not be enough.

For example:

```text
Prediction:

Transaction 123 → Fraud
```

An analyst may ask:

```text
Why?
```

The explainability component attempts to provide useful information about the prediction.

---

# 💡 GNNExplainer

GNNExplainer is used to explain GNN predictions.

Conceptually:

```text
                  GNN / GAT
                      │
                      ▼
               Fraud Prediction
                      │
                      ▼
                GNNExplainer
                      │
          ┌───────────┼───────────┐
          ▼           ▼           ▼
        Nodes        Edges      Features
          │           │           │
          └───────────┼───────────┘
                      ▼
                 Explanation
```

The explanation can help identify important graph components associated with a prediction.

---

# 📊 Dataset

The project is designed around the:

**IEEE-CIS Fraud Detection Dataset**

The expected dataset files are:

```text
dataset/
│
├── train_transaction.csv
├── train_identity.csv
└── processed.csv
```

## train_transaction.csv

Contains transaction-related information.

## train_identity.csv

Contains identity/device-related information.

## processed.csv

Contains the processed dataset generated during preprocessing.

> Dataset files are not included in the Git repository if they are too large or subject to dataset licensing restrictions.

---

# 🔄 Complete Project Workflow

The complete project pipeline is:

```text
                DATASET
                   │
                   ▼
             DATA LOADING
                   │
                   ▼
             DATA CLEANING
                   │
                   ▼
          FEATURE ENGINEERING
                   │
                   ▼
                ENCODING
                   │
                   ▼
            GRAPH BUILDING
                   │
                   ▼
            GRAPH PROCESSING
                   │
                   ▼
             GNN / GAT MODEL
                   │
                   ▼
            FRAUD PREDICTION
                   │
                   ▼
              EVALUATION
                   │
                   ▼
             GNNEXPLAINER
                   │
                   ▼
              EXPLANATION
                   │
                   ▼
          STREAMLIT DASHBOARD
```

---

# 📁 Project Structure

```text
Fraud-GNN/  (FinGuard AI)
│
├── app.py
├── requirements.txt
├── README.md
├── .gitignore
│
├── dataset/
│   ├── train_transaction.csv
│   ├── train_identity.csv
│   └── processed.csv
│
├── notebooks/
│   ├── 01_EDA.ipynb
│   ├── 02_Feature_Engineering.ipynb
│   ├── 03_Graph_Building.ipynb
│   └── 04_Model_Training.ipynb
│
├── preprocessing/
│   ├── data_loader.py
│   ├── cleaning.py
│   ├── feature_engineering.py
│   └── encoding.py
│
├── graph/
│   ├── graph_builder.py
│   ├── graph_utils.py
│   └── graph_visualizer.py
│
├── models/
│   ├── gat_model.py
│   ├── graphsage_model.py
│   ├── gcn_model.py
│   ├── train.py
│   ├── evaluate.py
│   └── predict.py
│
├── explainability/
│   ├── gnn_explainer.py
│   └── explanation_visualizer.py
│
├── utils/
│   ├── metrics.py
│   ├── config.py
│   ├── helper.py
│   └── logger.py
│
├── saved_models/
│   └── fraud_gat_model.pt
│
├── outputs/
│   ├── graphs/
│   ├── reports/
│   └── predictions/
│
├── assets/
│   ├── images/
│   └── logo.png
│
└── streamlit_pages/
    ├── Home.py
    ├── Upload_Data.py
    ├── EDA.py
    ├── Fraud_Prediction.py
    ├── Graph_Visualization.py
    └── Explainability.py
```

---

# 📂 Folder Responsibilities

## preprocessing/

Responsible for preparing raw data.

```text
data_loader.py
```

Loads:

```text
train_transaction.csv
train_identity.csv
```

and merges them using:

```text
TransactionID
```

---

```text
cleaning.py
```

Responsible for:

* Missing values
* Duplicate values
* Invalid values
* Data cleaning

---

```text
feature_engineering.py
```

Creates useful features from the raw dataset.

---

```text
encoding.py
```

Converts categorical data into numerical representation.

---

# 🕸️ graph/

Responsible for creating and managing graph structures.

## graph_builder.py

Converts processed transaction data into a graph.

Example:

```text
Transaction A
      │
      │ same device
      ▼
Transaction B
```

---

## graph_utils.py

Contains helper functions for graph operations.

---

## graph_visualizer.py

Creates visual representations of the transaction graph.

---

# 🤖 models/

Contains machine learning and GNN models.

## gat_model.py

Graph Attention Network model.

---

## gcn_model.py

Graph Convolutional Network model.

---

## graphsage_model.py

GraphSAGE model.

---

## train.py

Responsible for:

* Training
* Loss calculation
* Optimization
* Model saving

---

## evaluate.py

Responsible for evaluating the trained model.

---

## predict.py

Responsible for generating predictions for new data.

---

# 💡 explainability/

Responsible for explaining GNN predictions.

## gnn_explainer.py

Implements GNN explanation functionality.

---

## explanation_visualizer.py

Visualizes explanation results.

---

# 🛠️ utils/

Contains reusable project utilities.

## config.py

Stores project configuration.

## metrics.py

Contains evaluation metrics.

## helper.py

Contains general helper functions.

## logger.py

Handles application logging.

---

# 🌐 Streamlit Dashboard

The project includes an interactive Streamlit dashboard.

The dashboard contains:

```text
Home
 │
 ├── Upload Data
 │
 ├── EDA
 │
 ├── Fraud Prediction
 │
 ├── Graph Visualization
 │
 └── Explainability
```

---

# 🏠 Home

Provides:

* Project overview
* Project objectives
* Workflow
* Technology stack
* GNN explanation
* XAI explanation

---

# 📂 Upload Data

Allows the user to load/upload transaction data.

---

# 📊 EDA

Provides information such as:

* Dataset shape
* Missing values
* Feature distributions
* Fraud distribution
* Basic statistics

---

# 🚨 Fraud Prediction

Uses the trained GNN model to generate fraud predictions.

---

# 🕸️ Graph Visualization

Displays transaction relationships as a graph.

---

# 💡 Explainability

Displays information generated by the explainability component.

---

# 📈 Evaluation Metrics

The project can evaluate the model using:

* AUROC
* Precision
* Recall
* F1-score
* Confusion Matrix

For fraud detection, precision and recall should be interpreted together with the class distribution and operational context.

---

# ⚖️ Class Imbalance

Fraud datasets generally contain far fewer fraudulent transactions than legitimate transactions.

This creates a class imbalance problem.

The project can use techniques such as:

```text
Weighted Loss
```

and, where appropriate:

```text
SMOTE
```

The choice depends on how the graph data and training setup are constructed.

---

# 🧪 Models

The project contains multiple GNN architectures:

```text
GCN
 │
 ├── Basic graph convolution
 │
GAT
 │
 ├── Attention-based graph learning
 │
GraphSAGE
 │
 └── Neighbor aggregation
```

The project focuses primarily on GAT for the fraud detection workflow.

---

# 💻 Installation

## 1. Clone the Repository

```bash
git clone <YOUR_GITHUB_REPOSITORY_URL>
```

Go inside the project:

```bash
cd Fraud-GNN
```

---

# 🐍 2. Create Virtual Environment

Windows:

```bash
python -m venv .venv
```

Activate:

```bash
.venv\Scripts\activate
```

---

# 📦 3. Install Dependencies

```bash
pip install -r requirements.txt
```

---

# 📁 4. Add Dataset

Place the dataset files inside:

```text
dataset/
```

Expected structure:

```text
dataset/
├── train_transaction.csv
└── train_identity.csv
```

---

# 🧹 5. Process the Dataset

Run the preprocessing workflow/notebooks.

The final processed dataset should be available as:

```text
dataset/processed.csv
```

---

# 🧠 6. Train the Model

The model training workflow is available in:

```text
models/train.py
```

or:

```text
notebooks/04_Model_Training.ipynb
```

After training, the model can be saved inside:

```text
saved_models/
```

Example:

```text
saved_models/fraud_gat_model.pt
```

---

# 🌐 7. Run Streamlit (Legacy Reference UI)

From the project root:

```bash
streamlit run app.py
```

The application will open in your browser.

---

# ⚡ 8. Run FastAPI Backend + Next.js Frontend (FinGuard AI SaaS UI)

1. Start the FastAPI backend from the project root:

```powershell
.\.venv\Scripts\python.exe -m uvicorn backend.main:app --host 127.0.0.1 --port 8000
```

2. Start the Next.js frontend in a second terminal:

```powershell
cd frontend
npm run dev
```

Open `http://localhost:3000` (see `docs/migration/FRONTEND_SETUP.md` and `frontend/README.md` for full setup, API integration, and test commands).

---

# 🚀 Application Flow

After starting the application:

```text
Home
  ↓
Upload Data
  ↓
EDA
  ↓
Graph Visualization
  ↓
Fraud Prediction
  ↓
Explainability
```

---

# 🧪 Development Environment

The project can be developed using:

* Python
* VS Code
* Jupyter Notebook
* Google Colab
* Git
* GitHub

---

# 🛠️ Technology Stack

| Category         | Technology                  |
| ---------------- | --------------------------- |
| Programming      | Python                      |
| Data Processing  | Pandas, NumPy               |
| Machine Learning | Scikit-learn                |
| Graph Processing | NetworkX                    |
| Deep Learning    | PyTorch                     |
| GNN              | PyTorch Geometric           |
| Models           | GCN, GAT, GraphSAGE         |
| Explainability   | GNNExplainer                |
| Visualization    | Matplotlib, Seaborn, Plotly |
| Dashboard        | Streamlit                   |
| Version Control  | Git, GitHub                 |

---

# 🔐 Privacy and Security

This project is intended for academic, research and demonstration purposes.

The project does not require real customer financial information.

Real banking/customer data should not be uploaded to the public application.

---

# ⚠️ Project Limitations

The project has several limitations:

1. The dataset may not represent every real-world fraud pattern.
2. Graph construction depends on the selected relationship features.
3. GNN performance depends on data quality and graph quality.
4. Class imbalance can affect evaluation.
5. Explainability methods provide model explanations but do not automatically establish real-world causality.
6. The project is not a direct replacement for a production banking fraud system.

---

# 🔮 Future Improvements

Possible future improvements include:

* Temporal Graph Neural Networks
* Dynamic transaction graphs
* Real-time fraud detection
* More sophisticated fraud-ring discovery
* Graph-level fraud detection
* Advanced anomaly detection
* Better graph construction strategies
* Model monitoring
* Model drift detection
* Advanced XAI methods
* Cloud deployment
* API-based inference
* Analyst feedback integration

---

# 👨‍💻 Author

**Abhay Raj Vishwakarma**

B.Tech - Artificial Intelligence & Machine Learning

Project:

**FinGuard AI — AI-Powered Fraud Detection & Graph Intelligence Platform**

---

# 📌 Project Status

```text
Project Type : Academic / Research Project

Domain       : Artificial Intelligence
               Machine Learning
               Graph Neural Networks
               Explainable AI
               Financial Fraud Detection

Status       : Development
```

---

# ⭐ Summary

FinGuard AI combines:

```text
Financial Transaction Data
          +
Graph Representation
          +
Graph Neural Networks
          +
Graph Attention Network
          +
Explainable AI
          +
Streamlit
```

to create an explainable graph-based fraud detection framework.

The key idea is:

```text
Don't look at only one transaction.

Look at the transaction
and its relationships.
```

This allows the project to study suspicious transaction networks rather than relying only on isolated transaction-level information.

```
```
