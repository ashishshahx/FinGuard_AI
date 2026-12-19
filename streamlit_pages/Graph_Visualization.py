"""
===============================================================================
File Name   : Graph_Visualization.py
Project     : FinGuard AI

Description :
    Interactive graph visualization page for FinGuard AI.

Responsibilities:
    1. Load transaction dataset
    2. Select important graph columns
    3. Build transaction relationship graph
    4. Display nodes and edges
    5. Visualize fraud-related nodes
    6. Display graph statistics
    7. Display connected components
    8. Display highly connected entities
    9. Provide interactive Plotly visualization

===============================================================================
"""


# =============================================================================
# IMPORT LIBRARIES
# =============================================================================

from pathlib import Path
import sys

import streamlit as st
import pandas as pd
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

DATASET_DIR = PROJECT_ROOT / "dataset"

GRAPH_DIR = PROJECT_ROOT / "graph"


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
        "Graph Analysis Module"
    )


# =============================================================================
# PAGE HEADER
# =============================================================================

st.markdown(
    '<div class="main-title">🕸️ Graph Visualization</div>',
    unsafe_allow_html=True
)

st.markdown(
    """
    <div class="subtitle">
    Visualize financial transaction relationships as a graph
    to identify connected accounts, devices and possible fraud rings.
    </div>
    """,
    unsafe_allow_html=True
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

        or upload a dataset from:

        `Upload_Data.py`
        """
    )

    st.stop()


# =============================================================================
# DATASET SELECTION
# =============================================================================

st.markdown(
    "## 📂 Dataset"
)


selected_dataset = st.selectbox(
    "Select dataset",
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
        "Loading transaction dataset..."
    ):

        df = pd.read_csv(
            dataset_path,
            nrows=30000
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
# DATASET INFORMATION
# =============================================================================

st.markdown(
    "## 📊 Dataset Information"
)


col1, col2, col3 = st.columns(3)


with col1:

    st.metric(
        "Transactions",
        f"{len(df):,}"
    )


with col2:

    st.metric(
        "Columns",
        f"{len(df.columns):,}"
    )


with col3:

    if "isFraud" in df.columns:

        fraud_count = (
            df["isFraud"] == 1
        ).sum()

        st.metric(
            "Fraud Transactions",
            f"{fraud_count:,}"
        )

    else:

        st.metric(
            "Fraud Transactions",
            "N/A"
        )


# =============================================================================
# FIND POSSIBLE GRAPH COLUMNS
# =============================================================================

st.markdown(
    "## 🔗 Graph Configuration"
)


# These are common entity columns from transaction
# datasets. The code automatically detects which
# columns are actually available.

possible_entity_columns = [

    "card1",
    "card2",
    "card3",
    "card4",
    "card5",
    "card6",

    "DeviceInfo",

    "ProductCD",

    "addr1",
    "addr2",

    "P_emaildomain",
    "R_emaildomain",

    "id_01",
    "id_02",
    "id_03",
    "id_05",
    "id_06",

    "DeviceType"
]


available_entity_columns = [

    column
    for column in possible_entity_columns
    if column in df.columns
]


# =============================================================================
# DEFAULT GRAPH RELATIONSHIP
# =============================================================================

if len(available_entity_columns) == 0:

    st.warning(
        """
        No common graph relationship columns were found.

        The dataset should ideally contain columns such as:

        `card1`, `DeviceInfo`, `P_emaildomain`,
        `addr1`, etc.
        """
    )

    st.stop()


# =============================================================================
# SELECT RELATIONSHIP COLUMN
# =============================================================================

selected_entity = st.selectbox(
    "Select entity used to create connections",
    available_entity_columns
)


st.info(
    f"""
    Graph rule:

    Two transactions will be connected when they
    share the same `{selected_entity}` value.
    """
)


# =============================================================================
# GRAPH SIZE
# =============================================================================

max_transactions = min(
    len(df),
    500
)


number_of_transactions = st.slider(
    "Number of transactions to visualize",
    min_value=10,
    max_value=max_transactions,
    value=min(100, max_transactions),
    step=10
)


# =============================================================================
# SELECT DATA
# =============================================================================

graph_df = (
    df
    .head(number_of_transactions)
    .copy()
)


# =============================================================================
# REMOVE MISSING ENTITY VALUES
# =============================================================================

graph_df = graph_df[
    graph_df[selected_entity]
    .notna()
].copy()


# =============================================================================
# BUILD GRAPH
# =============================================================================

st.markdown(
    "## 🏗️ Building Graph"
)


with st.spinner(
    "Creating transaction relationship graph..."
):

    G = nx.Graph()


    # -------------------------------------------------------------------------
    # Create nodes
    # -------------------------------------------------------------------------

    for index, row in graph_df.iterrows():

        if "TransactionID" in graph_df.columns:

            transaction_id = str(
                row["TransactionID"]
            )

        else:

            transaction_id = str(index)


        # Determine fraud status
        if "isFraud" in graph_df.columns:

            fraud_status = int(
                row["isFraud"]
            )

        else:

            fraud_status = 0


        G.add_node(

            transaction_id,

            fraud=fraud_status,

            entity=str(
                row[selected_entity]
            )

        )


    # -------------------------------------------------------------------------
    # Create edges
    # -------------------------------------------------------------------------

    entity_groups = (
        graph_df
        .groupby(
            selected_entity
        )
    )


    for entity_value, group in entity_groups:

        transaction_ids = []

        for index, row in group.iterrows():

            if "TransactionID" in graph_df.columns:

                transaction_id = str(
                    row["TransactionID"]
                )

            else:

                transaction_id = str(index)

            transaction_ids.append(
                transaction_id
            )


        # Connect transactions sharing
        # the same entity.

        for i in range(
            len(transaction_ids)
        ):

            for j in range(
                i + 1,
                len(transaction_ids)
            ):

                G.add_edge(

                    transaction_ids[i],

                    transaction_ids[j],

                    relationship=str(
                        entity_value
                    )
                )


# =============================================================================
# GRAPH STATISTICS
# =============================================================================

st.markdown(
    "## 📈 Graph Statistics"
)


number_of_nodes = (
    G.number_of_nodes()
)

number_of_edges = (
    G.number_of_edges()
)

number_of_components = (
    nx.number_connected_components(G)
)


if number_of_nodes > 0:

    density = nx.density(G)

else:

    density = 0


col1, col2, col3, col4 = st.columns(4)


with col1:

    st.metric(
        "Nodes",
        f"{number_of_nodes:,}"
    )


with col2:

    st.metric(
        "Edges",
        f"{number_of_edges:,}"
    )


with col3:

    st.metric(
        "Connected Components",
        f"{number_of_components:,}"
    )


with col4:

    st.metric(
        "Graph Density",
        f"{density:.4f}"
    )


# =============================================================================
# FRAUD NODE ANALYSIS
# =============================================================================

fraud_nodes = []


if "isFraud" in graph_df.columns:

    for index, row in graph_df.iterrows():

        if "TransactionID" in graph_df.columns:

            transaction_id = str(
                row["TransactionID"]
            )

        else:

            transaction_id = str(index)


        if int(row["isFraud"]) == 1:

            fraud_nodes.append(
                transaction_id
            )


st.markdown(
    "## 🚨 Fraud Node Analysis"
)


col1, col2 = st.columns(2)


with col1:

    st.metric(
        "Fraud Nodes",
        f"{len(fraud_nodes):,}"
    )


with col2:

    st.metric(
        "Non-Fraud Nodes",
        f"{number_of_nodes - len(fraud_nodes):,}"
    )


# =============================================================================
# HIGHLY CONNECTED NODES
# =============================================================================

st.markdown(
    "## 🔥 Highly Connected Transactions"
)


degree_data = []


for node in G.nodes():

    degree_data.append(
        {
            "TransactionID": node,
            "Connections": G.degree(node)
        }
    )


degree_df = pd.DataFrame(
    degree_data
)


if not degree_df.empty:

    degree_df = (
        degree_df
        .sort_values(
            "Connections",
            ascending=False
        )
        .head(20)
    )


    st.dataframe(
        degree_df,
        use_container_width=True
    )


# =============================================================================
# GRAPH VISUALIZATION
# =============================================================================

st.markdown(
    "## 🕸️ Transaction Network"
)


if number_of_nodes == 0:

    st.warning(
        "No nodes available for visualization."
    )

else:

    # -------------------------------------------------------------------------
    # Network layout
    # -------------------------------------------------------------------------

    layout_type = st.selectbox(
        "Graph Layout",
        [
            "Spring Layout",
            "Circular Layout",
            "Kamada-Kawai Layout",
            "Shell Layout"
        ]
    )


    if layout_type == "Spring Layout":

        positions = nx.spring_layout(
            G,
            seed=42
        )

    elif layout_type == "Circular Layout":

        positions = nx.circular_layout(
            G
        )

    elif layout_type == "Kamada-Kawai Layout":

        positions = nx.kamada_kawai_layout(
            G
        )

    else:

        positions = nx.shell_layout(
            G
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

        line=dict(
            width=1
        ),

        hoverinfo="none",

        mode="lines"
    )


    # -------------------------------------------------------------------------
    # Node coordinates
    # -------------------------------------------------------------------------

    node_x = []

    node_y = []

    node_text = []

    node_color = []

    node_size = []


    for node in G.nodes():

        x, y = positions[node]


        node_x.append(x)

        node_y.append(y)


        fraud_status = (
            G.nodes[node]
            .get("fraud", 0)
        )


        degree = G.degree(node)


        # Hover information

        if fraud_status == 1:

            status = "🚨 FRAUD"

        else:

            status = "✅ NON-FRAUD"


        node_text.append(

            f"""
            Transaction: {node}<br>
            Status: {status}<br>
            Connections: {degree}
            """
        )


        # Use numeric values for Plotly
        # color scale.

        node_color.append(
            fraud_status
        )


        # Highly connected nodes become larger.

        node_size.append(
            10 + (degree * 3)
        )


    node_trace = go.Scatter(

        x=node_x,

        y=node_y,

        mode="markers",

        hoverinfo="text",

        text=node_text,

        marker=dict(

            size=node_size,

            color=node_color,

            colorscale=[
                [0, "lightblue"],
                [1, "red"]
            ],

            showscale=True,

            colorbar=dict(
                title="Fraud"
            ),

            line=dict(
                width=1
            )
        )
    )


    # -------------------------------------------------------------------------
    # Create Plotly Figure
    # -------------------------------------------------------------------------

    fig = go.Figure(

        data=[
            edge_trace,
            node_trace
        ],

        layout=go.Layout(

            title=(
                "Financial Transaction Network"
            ),

            showlegend=False,

            hovermode="closest",

            margin=dict(
                b=20,
                l=20,
                r=20,
                t=50
            ),

            xaxis=dict(
                showgrid=False,
                zeroline=False,
                showticklabels=False
            ),

            yaxis=dict(
                showgrid=False,
                zeroline=False,
                showticklabels=False
            ),

            height=700
        )
    )


    st.plotly_chart(
        fig,
        use_container_width=True
    )


# =============================================================================
# CONNECTED COMPONENT ANALYSIS
# =============================================================================

st.markdown(
    "## 🔗 Connected Components"
)


components = list(
    nx.connected_components(G)
)


component_data = []


for component_number, component in enumerate(
    components,
    start=1
):

    fraud_count = 0


    for node in component:

        if G.nodes[node].get(
            "fraud",
            0
        ) == 1:

            fraud_count += 1


    component_data.append(

        {
            "Component": component_number,

            "Nodes": len(component),

            "Fraud Nodes": fraud_count,

            "Fraud Present": (
                "Yes"
                if fraud_count > 0
                else "No"
            )
        }
    )


component_df = pd.DataFrame(
    component_data
)


if not component_df.empty:

    component_df = (
        component_df
        .sort_values(
            [
                "Fraud Nodes",
                "Nodes"
            ],
            ascending=False
        )
    )


    st.dataframe(
        component_df.head(30),
        use_container_width=True
    )


# =============================================================================
# POSSIBLE FRAUD RING ANALYSIS
# =============================================================================

st.markdown(
    "## 🚨 Possible Fraud Ring Candidates"
)


fraud_ring_candidates = []


for component_number, component in enumerate(
    components,
    start=1
):

    fraud_count = 0


    for node in component:

        if G.nodes[node].get(
            "fraud",
            0
        ) == 1:

            fraud_count += 1


    # A component containing multiple nodes
    # and at least one fraud node is interesting
    # for further investigation.

    if (
        len(component) >= 3
        and fraud_count >= 1
    ):

        fraud_ring_candidates.append(

            {
                "Component": component_number,

                "Total Nodes": len(component),

                "Fraud Nodes": fraud_count,

                "Risk Indicator":
                    "Investigate"
            }
        )


if fraud_ring_candidates:

    fraud_ring_df = pd.DataFrame(
        fraud_ring_candidates
    )

    st.warning(
        f"""
        {len(fraud_ring_candidates)}
        connected component(s) contain multiple
        connected transactions with at least one
        known fraud transaction.

        These are candidates for further
        fraud-ring investigation.
        """
    )


    st.dataframe(
        fraud_ring_df,
        use_container_width=True
    )

else:

    st.info(
        """
        No possible fraud-ring candidate was found
        using the current graph configuration.
        """
    )


# =============================================================================
# DOWNLOAD GRAPH DATA
# =============================================================================

st.markdown(
    "## 💾 Export Graph Data"
)


edge_export = []


for source, target, data in G.edges(
    data=True
):

    edge_export.append(

        {
            "Source": source,

            "Target": target,

            "Relationship": data.get(
                "relationship",
                ""
            )
        }
    )


if edge_export:

    edge_export_df = pd.DataFrame(
        edge_export
    )


    csv_data = edge_export_df.to_csv(
        index=False
    )


    st.download_button(

        label="⬇️ Download Graph Edges",

        data=csv_data,

        file_name="fraud_graph_edges.csv",

        mime="text/csv",

        use_container_width=True
    )

else:

    st.info(
        "No graph edges available for export."
    )


# =============================================================================
# EXPLANATION
# =============================================================================

st.markdown(
    "## 🧠 How to Read This Graph"
)


st.info(
    """
    **Node**
    → A transaction.

    **Edge**
    → Two transactions share the selected entity,
    such as the same card, device or address.

    **Large Node**
    → The transaction has many connections.

    **Fraud Node**
    → The dataset marks the transaction as fraud.

    **Connected Component**
    → A group of transactions connected directly
    or indirectly.

    **Possible Fraud Ring**
    → A connected group containing multiple
    transactions and at least one known fraud node.

    These graph patterns are later provided to the
    Graph Neural Network for learning.
    """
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

    Graph Visualization Module

    </div>
    """,
    unsafe_allow_html=True
)