"""
===============================================================================
File Name   : Explainability.py
Project     : FinGuard AI

Description :
    Interactive explainability page for the Fraud GNN project.

    This module helps answer:

        "Why did the GNN model flag this transaction?"

Responsibilities:
    1. Load processed transaction data
    2. Load trained GAT model
    3. Select a transaction
    4. Display transaction information
    5. Display graph neighborhood
    6. Display important features
    7. Display important connected nodes
    8. Display important edges
    9. Prepare GNNExplainer explanation
   10. Visualize explanation
   11. Export explanation results

===============================================================================
"""


# =============================================================================
# IMPORT LIBRARIES
# =============================================================================

from pathlib import Path
import sys

import streamlit as st
import pandas as pd
import numpy as np
import networkx as nx
import plotly.graph_objects as go


# =============================================================================
# PROJECT PATH
# =============================================================================

PROJECT_ROOT = (
    Path(__file__)
    .resolve()
    .parent
    .parent
)

DATASET_DIR = (
    PROJECT_ROOT / "dataset"
)

MODEL_DIR = (
    PROJECT_ROOT / "saved_models"
)

MODEL_PATH = (
    MODEL_DIR / "fraud_gat_model.pt"
)


# =============================================================================
# ADD PROJECT ROOT TO PYTHON PATH
# =============================================================================

if str(PROJECT_ROOT) not in sys.path:

    sys.path.append(
        str(PROJECT_ROOT)
    )


# =============================================================================
# CUSTOM CSS
# =============================================================================

st.markdown(
    """
    <style>

    .main-title {
        font-size: 30px;
        line-height: 38px;
        font-weight: 700;
        letter-spacing: -0.025em;
    }

    .subtitle {
        font-size: 17px;
        line-height: 28px;
        font-weight: 400;
        color: #666666;
        margin-bottom: 25px;
    }

    .explanation-box {
        padding: 20px;
        border-radius: 12px;
        border: 1px solid #dddddd;
        margin-top: 10px;
        margin-bottom: 10px;
    }

    </style>
    """,
    unsafe_allow_html=True
)


# =============================================================================
# SIDEBAR
# =============================================================================

with st.sidebar:

    st.title("🔍 FinGuard AI")

    st.markdown("---")

    st.markdown(
        """
        ### Dashboard

        🏠 Home

        📂 Upload Data

        📊 EDA

        🚨 Fraud Prediction

        🕸️ Graph Visualization

        💡 Explainability
        """
    )

    st.markdown("---")

    st.caption(
        "GNN Explainability Module"
    )


# =============================================================================
# PAGE HEADER
# =============================================================================

st.markdown(
    '<div class="main-title">💡 GNN Explainability</div>',
    unsafe_allow_html=True
)

st.markdown(
    """
    <div class="subtitle">
    Understand why the Graph Neural Network considers a transaction
    suspicious by examining important nodes, edges and features.
    </div>
    """,
    unsafe_allow_html=True
)


# =============================================================================
# EXPLAINABILITY CONCEPT
# =============================================================================

with st.expander(
    "🧠 What does Explainability mean?",
    expanded=True
):

    st.write(
        """
        A normal machine learning model may simply say:

        **"This transaction is fraud."**

        But a fraud analyst needs more information:

        **"Why was this transaction flagged?"**

        GNNExplainer helps identify which parts of the graph
        were most important for the model's prediction.

        These can include:

        • Important transaction nodes

        • Important connections/edges

        • Important input features

        • Important local graph structure
        """
    )


# =============================================================================
# DATASET SEARCH
# =============================================================================

processed_path = (
    DATASET_DIR / "processed.csv"
)

uploaded_path = (
    DATASET_DIR / "uploaded_data.csv"
)


available_datasets = []


if processed_path.exists():

    available_datasets.append(
        "processed.csv"
    )


if uploaded_path.exists():

    available_datasets.append(
        "uploaded_data.csv"
    )


# =============================================================================
# CHECK DATASET
# =============================================================================

if not available_datasets:

    st.error(
        """
        No dataset found.

        Please create:

        `dataset/processed.csv`

        or upload data from:

        `Upload_Data.py`
        """
    )

    st.stop()


# =============================================================================
# DATASET SELECTION
# =============================================================================

st.markdown(
    "## 📂 Select Dataset"
)


selected_dataset = st.selectbox(
    "Choose dataset",
    available_datasets
)


if selected_dataset == "processed.csv":

    dataset_path = processed_path

else:

    dataset_path = uploaded_path


# =============================================================================
# LOAD DATASET
# =============================================================================

try:

    with st.spinner(
        "Loading dataset..."
    ):

        df = pd.read_csv(
            dataset_path,
            nrows=20000
        )

except Exception as error:

    st.error(
        f"Unable to load dataset: {error}"
    )

    st.stop()


st.success(
    f"Dataset loaded successfully: {selected_dataset}"
)


# =============================================================================
# MODEL STATUS
# =============================================================================

st.markdown(
    "## 🤖 Model Status"
)


if MODEL_PATH.exists() and MODEL_PATH.stat().st_size > 0:

    st.success(
        f"✅ Trained model found: `{MODEL_PATH.name}`"
    )

else:

    st.warning(
        """
        ⚠️ Trained GAT model was not found.

        Expected location:

        `saved_models/fraud_gat_model.pt`

        Train the model before running actual
        GNNExplainer analysis.
        """
    )


# =============================================================================
# SELECT TRANSACTION
# =============================================================================

st.markdown(
    "## 🔎 Select Transaction to Explain"
)


if "TransactionID" in df.columns:

    transaction_ids = (
        df["TransactionID"]
        .dropna()
        .unique()
        .tolist()[:500]
    )


    selected_transaction = st.selectbox(
        "TransactionID",
        transaction_ids
    )


    selected_row = df[
        df["TransactionID"]
        == selected_transaction
    ].copy()


else:

    selected_index = st.number_input(
        "Transaction row index",
        min_value=0,
        max_value=max(len(df) - 1, 0),
        value=0,
        step=1
    )


    selected_row = (
        df.iloc[
            [selected_index]
        ]
        .copy()
    )


# =============================================================================
# TRANSACTION DETAILS
# =============================================================================

st.markdown(
    "## 📋 Transaction Details"
)


st.dataframe(
    selected_row,
    use_container_width=True
)


# =============================================================================
# ACTUAL LABEL
# =============================================================================

actual_label = None


if "isFraud" in selected_row.columns:

    actual_label = int(
        selected_row["isFraud"]
        .iloc[0]
    )


col1, col2 = st.columns(2)


with col1:

    if actual_label == 1:

        st.error(
            "🚨 Dataset Label: FRAUD"
        )

    elif actual_label == 0:

        st.success(
            "✅ Dataset Label: NON-FRAUD"
        )

    else:

        st.info(
            "Dataset label unavailable."
        )


with col2:

    st.info(
        """
        The dataset label is the known ground-truth
        label. It is different from the GNN's prediction.
        """
    )


# =============================================================================
# GRAPH ENTITY SELECTION
# =============================================================================

st.markdown(
    "## 🔗 Select Graph Relationship"
)


possible_entity_columns = [

    "card1",
    "card2",
    "card3",
    "card4",
    "card5",
    "card6",

    "DeviceInfo",

    "addr1",
    "addr2",

    "P_emaildomain",
    "R_emaildomain",

    "DeviceType"
]


available_entity_columns = [

    column
    for column in possible_entity_columns
    if column in df.columns
]


if not available_entity_columns:

    st.warning(
        """
        No common graph relationship columns were found.

        Graph explanation requires relationship information
        such as card, device, address or email domain.
        """
    )

    st.stop()


selected_entity = st.selectbox(
    "Relationship feature",
    available_entity_columns
)


# =============================================================================
# BUILD LOCAL GRAPH
# =============================================================================

st.markdown(
    "## 🕸️ Local Transaction Graph"
)


# Get selected entity value

target_entity_value = (
    selected_row[selected_entity]
    .iloc[0]
)


if pd.isna(target_entity_value):

    st.warning(
        f"""
        Selected transaction does not contain a value
        for `{selected_entity}`.
        """
    )

    local_df = selected_row.copy()

else:

    # Find transactions that share the same entity.

    local_df = df[
        df[selected_entity]
        == target_entity_value
    ].copy()


# Limit graph size

max_neighbors = st.slider(
    "Maximum local transactions",
    min_value=5,
    max_value=min(100, max(len(local_df), 5)),
    value=min(30, max(len(local_df), 5)),
    step=5
)


local_df = local_df.head(
    max_neighbors
)


# =============================================================================
# BUILD LOCAL NETWORKX GRAPH
# =============================================================================

G = nx.Graph()


for index, row in local_df.iterrows():

    if "TransactionID" in local_df.columns:

        transaction_id = str(
            row["TransactionID"]
        )

    else:

        transaction_id = str(index)


    if "isFraud" in local_df.columns:

        fraud_status = int(
            row["isFraud"]
        )

    else:

        fraud_status = 0


    G.add_node(

        transaction_id,

        fraud=fraud_status
    )


# Connect transactions sharing entity

transaction_nodes = list(
    G.nodes()
)


for i in range(
    len(transaction_nodes)
):

    for j in range(
        i + 1,
        len(transaction_nodes)
    ):

        G.add_edge(

            transaction_nodes[i],

            transaction_nodes[j],

            relationship=str(
                target_entity_value
            )
        )


# =============================================================================
# GRAPH STATISTICS
# =============================================================================

col1, col2, col3 = st.columns(3)


with col1:

    st.metric(
        "Local Nodes",
        f"{G.number_of_nodes():,}"
    )


with col2:

    st.metric(
        "Local Edges",
        f"{G.number_of_edges():,}"
    )


with col3:

    local_fraud_nodes = sum(
        G.nodes[node].get("fraud", 0)
        for node in G.nodes()
    )

    st.metric(
        "Local Fraud Nodes",
        f"{local_fraud_nodes:,}"
    )


# =============================================================================
# VISUALIZE LOCAL GRAPH
# =============================================================================

if G.number_of_nodes() > 0:

    positions = nx.spring_layout(
        G,
        seed=42
    )


    # -------------------------------------------------------------------------
    # Edge coordinates
    # -------------------------------------------------------------------------

    edge_x = []

    edge_y = []


    for source, target in G.edges():

        x0, y0 = positions[source]

        x1, y1 = positions[target]


        edge_x.extend(
            [
                x0,
                x1,
                None
            ]
        )

        edge_y.extend(
            [
                y0,
                y1,
                None
            ]
        )


    edge_trace = go.Scatter(

        x=edge_x,

        y=edge_y,

        mode="lines",

        line=dict(
            width=1
        ),

        hoverinfo="none"
    )


    # -------------------------------------------------------------------------
    # Node coordinates
    # -------------------------------------------------------------------------

    node_x = []

    node_y = []

    node_text = []

    node_colors = []


    for node in G.nodes():

        x, y = positions[node]


        node_x.append(x)

        node_y.append(y)


        fraud_status = (
            G.nodes[node]
            .get("fraud", 0)
        )


        degree = G.degree(node)


        if fraud_status == 1:

            status = "FRAUD"

            node_colors.append(
                1
            )

        else:

            status = "NON-FRAUD"

            node_colors.append(
                0
            )


        node_text.append(

            f"""
            Transaction: {node}<br>
            Status: {status}<br>
            Connections: {degree}
            """
        )


    node_trace = go.Scatter(

        x=node_x,

        y=node_y,

        mode="markers",

        text=node_text,

        hoverinfo="text",

        marker=dict(

            size=15,

            color=node_colors,

            colorscale=[
                [0, "lightblue"],
                [1, "red"]
            ],

            showscale=True,

            colorbar=dict(
                title="Fraud"
            )
        )
    )


    fig = go.Figure(

        data=[
            edge_trace,
            node_trace
        ],

        layout=go.Layout(

            title=(
                "Local Transaction Neighborhood"
            ),

            showlegend=False,

            hovermode="closest",

            height=600,

            xaxis=dict(
                showgrid=False,
                zeroline=False,
                showticklabels=False
            ),

            yaxis=dict(
                showgrid=False,
                zeroline=False,
                showticklabels=False
            )
        )
    )


    st.plotly_chart(
        fig,
        use_container_width=True
    )


# =============================================================================
# IMPORTANT FEATURES
# =============================================================================

st.markdown(
    "## 🎯 Important Features"
)


st.write(
    """
    GNNExplainer can identify which input features contributed
    most to a prediction.

    Until the trained GNNExplainer output is connected,
    the table below shows the selected transaction's
    available feature values.
    """
)


feature_values = []


for column in selected_row.columns:

    value = selected_row[column].iloc[0]


    feature_values.append(

        {
            "Feature": column,

            "Value": str(value)
        }
    )


feature_df = pd.DataFrame(
    feature_values
)


st.dataframe(
    feature_df,
    use_container_width=True
)


# =============================================================================
# NODE IMPORTANCE
# =============================================================================

st.markdown(
    "## 🟢 Important Nodes"
)


node_importance = []


for node in G.nodes():

    degree = G.degree(node)

    fraud_status = (
        G.nodes[node]
        .get("fraud", 0)
    )


    node_importance.append(

        {
            "Node": node,

            "Connections": degree,

            "Known Fraud": (
                "Yes"
                if fraud_status == 1
                else "No"
            )
        }
    )


node_importance_df = pd.DataFrame(
    node_importance
)


if not node_importance_df.empty:

    node_importance_df = (
        node_importance_df
        .sort_values(
            "Connections",
            ascending=False
        )
    )


    st.dataframe(
        node_importance_df,
        use_container_width=True
    )


# =============================================================================
# EDGE IMPORTANCE
# =============================================================================

st.markdown(
    "## 🔗 Important Edges"
)


edge_importance = []


for source, target, data in G.edges(
    data=True
):

    edge_importance.append(

        {
            "Source": source,

            "Target": target,

            "Relationship": data.get(
                "relationship",
                ""
            )
        }
    )


edge_importance_df = pd.DataFrame(
    edge_importance
)


if not edge_importance_df.empty:

    st.dataframe(
        edge_importance_df,
        use_container_width=True
    )

else:

    st.info(
        "No connected edges found."
    )


# =============================================================================
# GNNEXPLAINER STATUS
# =============================================================================

st.markdown(
    "## 🧠 GNNExplainer"
)


if not MODEL_PATH.exists():

    st.warning(
        """
        The trained GAT model is not available yet.

        Expected:

        `saved_models/fraud_gat_model.pt`

        Train the GAT model before generating
        model-based explanations.
        """
    )

else:

    st.success(
        "✅ Trained GAT model is available."
    )


# =============================================================================
# EXPLANATION BUTTON
# =============================================================================

explain_button = st.button(
    "💡 Generate GNN Explanation",
    type="primary",
    use_container_width=True
)


if explain_button:

    # ========================================================================
    # MODEL CHECK
    # ========================================================================

    if not MODEL_PATH.exists() or MODEL_PATH.stat().st_size == 0:

        st.error(
            """
            Cannot generate a model explanation because
            the trained GAT model is missing.

            Please run:

            `python models/train.py`
            """
        )

    elif "TransactionID" not in selected_row.columns:

        st.error("TransactionID is required for GNNExplainer.")

    else:

        try:
            from utils.gnn_pipeline import explain_transaction, sample_from_dataframe

            target_id = selected_row["TransactionID"].iloc[0]
            graph_sample = sample_from_dataframe(
                df,
                sample_size=400,
                extra_ids=[target_id],
            )

            with st.spinner("Running GNNExplainer on the local transaction graph..."):
                explanation = explain_transaction(
                    graph_sample,
                    target_id,
                    MODEL_PATH,
                    top_k=10,
                )

            prediction = explanation["prediction"]
            st.success("GNNExplainer completed.")

            col_a, col_b, col_c = st.columns(3)
            with col_a:
                st.metric("Model Prediction", prediction["label"])
            with col_b:
                st.metric(
                    "Fraud Probability",
                    f"{prediction['fraud_probability'] * 100:.2f}%",
                )
            with col_c:
                st.metric(
                    "Non-Fraud Probability",
                    f"{prediction['non_fraud_probability'] * 100:.2f}%",
                )

            st.markdown("### Top Features")
            st.dataframe(
                pd.DataFrame(explanation["feature_importance"]),
                use_container_width=True,
            )

            st.markdown("### Important Edges")
            st.dataframe(
                pd.DataFrame(explanation["edge_importance"]),
                use_container_width=True,
            )

            st.markdown("### Important Neighbors")
            st.dataframe(
                pd.DataFrame(explanation["important_neighbors"]),
                use_container_width=True,
            )

        except Exception as error:
            st.error(f"Explanation failed: {error}")


# =============================================================================
# EXPLANATION SUMMARY
# =============================================================================

st.markdown(
    "## 📝 Explanation Summary"
)


st.info(
    f"""
    **Transaction:** {
        selected_transaction
        if "TransactionID" in df.columns
        else "Selected Row"
    }

    **Relationship Used:** {
        selected_entity
    }

    **Connected Transactions:** {
        G.number_of_nodes()
    }

    **Connections:** {
        G.number_of_edges()
    }

    The local graph shows transactions connected through
    the selected relationship feature.

    The final GNNExplainer output will identify the
    subgraph and feature information that most strongly
    contributed to the GAT prediction.
    """
)


# =============================================================================
# DOWNLOAD EXPLANATION DATA
# =============================================================================

st.markdown(
    "## 💾 Export Explanation"
)


explanation_export = feature_df.copy()


explanation_csv = (
    explanation_export
    .to_csv(index=False)
)


st.download_button(

    label="⬇️ Download Feature Explanation",

    data=explanation_csv,

    file_name="transaction_explanation.csv",

    mime="text/csv",

    use_container_width=True
)


# =============================================================================
# HOW GNNEXPLAINER WORKS
# =============================================================================

st.markdown(
    "## 🔬 How GNNExplainer Works"
)


st.code(
    """
Transaction Graph
       │
       ▼
    GAT Model
       │
       ▼
Fraud Prediction
       │
       ▼
  GNNExplainer
       │
       ├───────────────┐
       ▼               ▼
Important Nodes   Important Edges
       │               │
       └───────┬───────┘
               ▼
       Important Features
               │
               ▼
       Human Understandable
          Explanation
    """,
    language="text"
)


# =============================================================================
# FOOTER
# =============================================================================

st.markdown(
    """
    <br>
    <hr>

    <div style="text-align:center; color:#777777;">

    <b>FinGuard AI</b>

    <br>

    Explainability Module

    </div>
    """,
    unsafe_allow_html=True
)