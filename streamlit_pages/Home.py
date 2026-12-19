
"""
===============================================================================
File Name : Home.py
Project   : FinGuard AI

Purpose:
    Main dashboard/home page of the project.

IMPORTANT:
    st.set_page_config() yahan mat likhna.
    Ye sirf app.py mein rahega.
===============================================================================
"""

import streamlit as st


# =============================================================================
# HEADER
# =============================================================================

st.title("🕸️ FinGuard AI")

st.subheader(
    "AI-Powered Fraud Detection & Graph Intelligence Platform"
)

st.write(
    """
    Welcome to FinGuard AI — an explainable Graph Neural Network
    platform for identifying suspicious transactions and potential
    fraud rings.

    This platform uses Graph Neural Networks (GNNs) to analyze
    relationships between financial transactions and detect
    suspicious fraud patterns.

    The system also uses explainability techniques to help
    understand why a transaction was considered suspicious.
    """
)


# =============================================================================
# PROJECT OVERVIEW
# =============================================================================

st.markdown("---")

st.header("🎯 Project Overview")

st.write(
    """
    Traditional fraud detection models generally analyze
    individual transactions.

    However, organized fraud can involve multiple connected
    transactions, accounts, cards, devices and other entities.

    Our project represents these relationships as a graph.

    A Graph Neural Network then learns information from:

    • Transaction features
    • Connected transactions
    • Graph structure
    • Relationships between entities
    """
)


# =============================================================================
# SIMPLE EXPLANATION
# =============================================================================

st.header("💡 Project Simple Explanation")

st.info(
    """
    Simple words mein:

    Normal Machine Learning:

        Transaction → Fraud / Not Fraud


    Our GNN approach:

        Transaction
             ↓
        Connected Transactions
             ↓
        Card / Device / Address / Email
             ↓
        Transaction Network
             ↓
        GNN / GAT
             ↓
        Fraud Prediction


    XAI ka kaam:

        "Model ne is transaction ko suspicious
         kyu maana?"
    """
)


# =============================================================================
# PROBLEM STATEMENT
# =============================================================================

st.markdown("---")

st.header("❓ Problem Statement")

st.write(
    """
    Financial fraud may involve a group of connected
    transactions rather than a single transaction.

    For example, several transactions may use the same
    device, card information, address or email domain.

    Therefore, transaction relationships can provide
    additional information for fraud detection.
    """
)


# =============================================================================
# THREE MAIN PROBLEMS
# =============================================================================

st.subheader("Three Major Problems")

col1, col2, col3 = st.columns(3)


with col1:

    st.warning(
        """
        ### ⚠️ False Positives

        Genuine transactions may sometimes
        be incorrectly flagged as fraudulent.
        """
    )


with col2:

    st.warning(
        """
        ### 🔄 Changing Patterns

        Fraudsters can change their behavior
        and transaction patterns.
        """
    )


with col3:

    st.warning(
        """
        ### ❓ Lack of Explanation

        Analysts need to understand why
        a model generated a prediction.
        """
    )


# =============================================================================
# PROJECT OBJECTIVES
# =============================================================================

st.markdown("---")

st.header("🎯 Project Objectives")

objectives = [
    "Load financial transaction data.",
    "Clean and preprocess the data.",
    "Perform feature engineering.",
    "Encode categorical features.",
    "Build a transaction graph.",
    "Train Graph Neural Network models.",
    "Use GAT for fraud detection.",
    "Handle class imbalance.",
    "Evaluate model performance.",
    "Use GNNExplainer for explainability.",
    "Build an interactive Streamlit dashboard."
]


for i, objective in enumerate(objectives, 1):

    st.write(
        f"**{i}.** {objective}"
    )


# =============================================================================
# PROJECT WORKFLOW
# =============================================================================

st.markdown("---")

st.header("🔄 Project Workflow")

st.code(
    """
Dataset
   ↓
Data Loading
   ↓
Data Cleaning
   ↓
Feature Engineering
   ↓
Encoding
   ↓
Graph Building
   ↓
GAT / GNN Model
   ↓
Fraud Prediction
   ↓
Model Evaluation
   ↓
GNNExplainer
   ↓
Explanation
   ↓
Streamlit Dashboard
    """,
    language="text"
)


# =============================================================================
# GRAPH CONCEPT
# =============================================================================

st.markdown("---")

st.header("🕸️ How the Graph Works")

st.write(
    """
    Financial transactions ko graph ke form mein represent
    kiya ja sakta hai.

    Graph ke do main components hain:
    """
)


graph_col1, graph_col2 = st.columns(2)


with graph_col1:

    st.success(
        """
        ### 🔵 Node

        Node kisi transaction ya entity
        ko represent kar sakta hai.

        Examples:

        • Transaction
        • Account
        • Device
        • Card
        • Address
        """
    )


with graph_col2:

    st.info(
        """
        ### 🔗 Edge

        Edge do nodes ke beech relationship
        represent karta hai.

        Example:

        Transaction A
              │
              │ Same Device
              │
        Transaction B
        """
    )


# =============================================================================
# GRAPH EXAMPLE
# =============================================================================

st.subheader("Example Fraud Network")

st.code(
    """
                 Device-101
                 /        \\
                /          \\
               ▼            ▼
        Transaction-A   Transaction-B
               │            │
               ▼            ▼
           Account-X     Account-Y
               │
               ▼
        Transaction-C
    """,
    language="text"
)


# =============================================================================
# GNN
# =============================================================================

st.markdown("---")

st.header("🤖 Graph Neural Network")

st.write(
    """
    A Graph Neural Network learns from both node features
    and the structure of the transaction network.
    """
)

st.code(
    """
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
    """,
    language="text"
)


# =============================================================================
# GAT
# =============================================================================

st.header("🧠 Graph Attention Network (GAT)")

st.write(
    """
    The main model used in this project is a Graph Attention
    Network. GAT learns how important each neighboring
    transaction is when making a prediction.
    """
)

st.info(
    """
    Simple idea:

    Target transaction looks at connected transactions
    (same device, card, address, etc.) and gives more
    weight to neighbors that are more useful for detecting
    fraud.
    """
)


# =============================================================================
# EXPLAINABILITY
# =============================================================================

st.markdown("---")

st.header("💡 Explainable AI")

st.write(
    """
    A fraud score alone is often not enough. Analysts also
    need to understand why a transaction was flagged.
    """
)

st.code(
    """
Prediction:

Transaction 123 → Fraud

Question:

Why?

Answer from XAI:

• Important features
• Important neighboring transactions
• Important graph connections
    """,
    language="text"
)


# =============================================================================
# HOW TO USE
# =============================================================================

st.markdown("---")

st.header("🚀 How to Use This Dashboard")

st.write(
    """
    1. **Upload Data** — load a CSV transaction file.
    2. **EDA** — inspect fraud rate, missing values and features.
    3. **Fraud Prediction** — score transactions with the GAT model.
    4. **Graph Visualization** — view transaction relationships.
    5. **Explainability** — inspect why a prediction was made.
    """
)


# =============================================================================
# DATASET NOTE
# =============================================================================

st.markdown("---")

st.header("📊 Dataset")

st.write(
    """
    This project is designed around the IEEE-CIS Fraud
    Detection dataset.

    Expected files:

    • `dataset/train_transaction.csv`
    • `dataset/train_identity.csv`
    • `dataset/processed.csv`
    """
)


# =============================================================================
# FOOTER
# =============================================================================

st.markdown("---")

st.caption(
    "FinGuard AI"
)

