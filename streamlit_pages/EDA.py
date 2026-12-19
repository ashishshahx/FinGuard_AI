"""
===============================================================================
File Name   : EDA.py
Project     : FinGuard AI

Description :
    Interactive Exploratory Data Analysis (EDA) page for FinGuard AI.

Responsibilities:
    1. Load transaction dataset
    2. Display dataset overview
    3. Analyze fraud distribution
    4. Analyze missing values
    5. Analyze numerical features
    6. Analyze categorical features
    7. Display correlation analysis
    8. Display transaction statistics
    9. Provide interactive visualizations
===============================================================================
"""


# =============================================================================
# IMPORT LIBRARIES
# =============================================================================

from pathlib import Path

import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px


# =============================================================================
# PROJECT PATH
# =============================================================================

# EDA.py location:
#
# Fraud-GNN/
# └── streamlit_pages/
#     └── EDA.py
#
# parent.parent = Fraud-GNN/

PROJECT_ROOT = (
    Path(__file__)
    .resolve()
    .parent
    .parent
)

DATASET_DIR = PROJECT_ROOT / "dataset"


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
        "Exploratory Data Analysis"
    )


# =============================================================================
# PAGE HEADER
# =============================================================================

st.markdown(
    '<div class="main-title">📊 Exploratory Data Analysis</div>',
    unsafe_allow_html=True
)

st.markdown(
    """
    <div class="subtitle">
    Explore transaction data, fraud patterns, missing values,
    numerical features and relationships between variables.
    </div>
    """,
    unsafe_allow_html=True
)


# =============================================================================
# FIND DATASET
# =============================================================================

processed_path = (
    DATASET_DIR / "processed.csv"
)

uploaded_path = (
    DATASET_DIR / "uploaded_data.csv"
)


# =============================================================================
# DATASET SELECTION
# =============================================================================

st.markdown(
    "## 📂 Select Dataset"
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


# If no processed dataset exists
if not available_datasets:

    st.warning(
        """
        No dataset found.

        Please first create:

        `dataset/processed.csv`

        or upload a dataset from the Upload Data page.
        """
    )

    st.stop()


selected_dataset = st.selectbox(
    "Choose dataset",
    available_datasets
)


# =============================================================================
# LOAD SELECTED DATASET
# =============================================================================

if selected_dataset == "processed.csv":

    dataset_path = processed_path

else:

    dataset_path = uploaded_path


try:

    with st.spinner(
        "Loading dataset..."
    ):

        sample_rows = st.slider(
            "Rows to load for EDA",
            min_value=1000,
            max_value=100000,
            value=20000,
            step=1000,
            help="The full IEEE-CIS table has hundreds of thousands of rows. Loading a sample keeps the page responsive."
        )

        df = pd.read_csv(
            dataset_path,
            nrows=sample_rows
        )

except Exception as error:

    st.error(
        f"Unable to load dataset: {error}"
    )

    st.stop()


st.success(
    f"Dataset loaded: {selected_dataset}"
)


# =============================================================================
# DATASET OVERVIEW
# =============================================================================

st.markdown(
    "## 📋 Dataset Overview"
)

rows = df.shape[0]

columns = df.shape[1]

missing_values = (
    df.isnull()
    .sum()
    .sum()
)

duplicate_rows = (
    df.duplicated()
    .sum()
)


col1, col2, col3, col4 = st.columns(4)


with col1:

    st.metric(
        "Total Rows",
        f"{rows:,}"
    )


with col2:

    st.metric(
        "Total Columns",
        f"{columns:,}"
    )


with col3:

    st.metric(
        "Missing Values",
        f"{missing_values:,}"
    )


with col4:

    st.metric(
        "Duplicate Rows",
        f"{duplicate_rows:,}"
    )


# =============================================================================
# DATA PREVIEW
# =============================================================================

st.markdown(
    "## 👀 Dataset Preview"
)

preview_size = st.slider(
    "Number of rows",
    min_value=5,
    max_value=50,
    value=10,
    step=5
)

st.dataframe(
    df.head(preview_size),
    use_container_width=True
)


# =============================================================================
# FRAUD ANALYSIS
# =============================================================================

if "isFraud" in df.columns:

    st.markdown(
        "## 🚨 Fraud Analysis"
    )

    fraud_counts = (
        df["isFraud"]
        .value_counts()
        .sort_index()
    )


    # -------------------------------------------------------------------------
    # Fraud Labels
    # -------------------------------------------------------------------------

    fraud_labels = []

    for value in fraud_counts.index:

        if value == 0:

            fraud_labels.append(
                "Non-Fraud"
            )

        elif value == 1:

            fraud_labels.append(
                "Fraud"
            )

        else:

            fraud_labels.append(
                str(value)
            )


    fraud_chart_df = pd.DataFrame(
        {
            "Class": fraud_labels,
            "Count": fraud_counts.values
        }
    )


    # -------------------------------------------------------------------------
    # Fraud Count Chart
    # -------------------------------------------------------------------------

    fig_fraud = px.bar(
        fraud_chart_df,
        x="Class",
        y="Count",
        title="Fraud vs Non-Fraud Transactions",
        text="Count"
    )

    fig_fraud.update_layout(
        xaxis_title="Transaction Class",
        yaxis_title="Number of Transactions"
    )

    st.plotly_chart(
        fig_fraud,
        use_container_width=True
    )


    # -------------------------------------------------------------------------
    # Fraud Percentage
    # -------------------------------------------------------------------------

    total_transactions = len(df)

    fraud_transactions = (
        df["isFraud"] == 1
    ).sum()

    non_fraud_transactions = (
        df["isFraud"] == 0
    ).sum()


    if total_transactions > 0:

        fraud_percentage = (
            fraud_transactions
            / total_transactions
            * 100
        )

        non_fraud_percentage = (
            non_fraud_transactions
            / total_transactions
            * 100
        )

        col1, col2 = st.columns(2)

        with col1:

            st.metric(
                "Fraud Transactions",
                f"{fraud_transactions:,}",
                f"{fraud_percentage:.2f}%"
            )

        with col2:

            st.metric(
                "Non-Fraud Transactions",
                f"{non_fraud_transactions:,}",
                f"{non_fraud_percentage:.2f}%"
            )


    # -------------------------------------------------------------------------
    # Imbalance Warning
    # -------------------------------------------------------------------------

    if fraud_percentage < 20:

        st.warning(
            """
            ⚠️ The dataset is highly imbalanced.

            Fraud transactions represent a relatively small
            portion of the dataset. This is important when
            training the GNN model.
            """
        )


else:

    st.info(
        """
        `isFraud` column is not available.

        Fraud distribution analysis cannot be performed.
        """
    )


# =============================================================================
# MISSING VALUE ANALYSIS
# =============================================================================

st.markdown(
    "## 🧹 Missing Value Analysis"
)

missing_data = pd.DataFrame(
    {
        "Column": df.columns,

        "Missing Values": [
            df[column].isnull().sum()
            for column in df.columns
        ]
    }
)

missing_data["Missing Percentage"] = (
    missing_data["Missing Values"]
    / len(df)
    * 100
)

missing_data = (
    missing_data
    .sort_values(
        "Missing Values",
        ascending=False
    )
)


# Show top 30 columns
missing_display = (
    missing_data
    .head(30)
)


st.dataframe(
    missing_display,
    use_container_width=True
)


# =============================================================================
# MISSING VALUE CHART
# =============================================================================

missing_chart_data = (
    missing_display[
        missing_display["Missing Values"] > 0
    ]
)


if not missing_chart_data.empty:

    fig_missing = px.bar(
        missing_chart_data,
        x="Missing Values",
        y="Column",
        orientation="h",
        title="Top Columns with Missing Values"
    )

    st.plotly_chart(
        fig_missing,
        use_container_width=True
    )

else:

    st.success(
        "No missing values found."
    )


# =============================================================================
# DATA TYPES
# =============================================================================

st.markdown(
    "## 🔤 Data Type Analysis"
)

dtype_counts = (
    df.dtypes
    .astype(str)
    .value_counts()
    .reset_index()
)

dtype_counts.columns = [
    "Data Type",
    "Count"
]


fig_dtype = px.pie(
    dtype_counts,
    names="Data Type",
    values="Count",
    title="Distribution of Data Types"
)

st.plotly_chart(
    fig_dtype,
    use_container_width=True
)


# =============================================================================
# NUMERICAL FEATURES
# =============================================================================

st.markdown(
    "## 🔢 Numerical Feature Analysis"
)

numeric_columns = (
    df.select_dtypes(
        include=np.number
    )
    .columns
    .tolist()
)


if len(numeric_columns) == 0:

    st.info(
        "No numerical columns found."
    )

else:

    selected_numeric = st.selectbox(
        "Select numerical feature",
        numeric_columns
    )


    # -------------------------------------------------------------------------
    # Statistics
    # -------------------------------------------------------------------------

    st.markdown(
        "### 📈 Statistical Summary"
    )

    numeric_stats = (
        df[selected_numeric]
        .describe()
    )

    col1, col2, col3, col4 = st.columns(4)


    with col1:

        st.metric(
            "Mean",
            f"{numeric_stats['mean']:.4f}"
        )


    with col2:

        st.metric(
            "Median",
            f"{df[selected_numeric].median():.4f}"
        )


    with col3:

        st.metric(
            "Minimum",
            f"{numeric_stats['min']:.4f}"
        )


    with col4:

        st.metric(
            "Maximum",
            f"{numeric_stats['max']:.4f}"
        )


    # -------------------------------------------------------------------------
    # Histogram
    # -------------------------------------------------------------------------

    fig_hist = px.histogram(
        df,
        x=selected_numeric,
        nbins=50,
        title=f"Distribution of {selected_numeric}"
    )

    st.plotly_chart(
        fig_hist,
        use_container_width=True
    )


# =============================================================================
# CATEGORICAL FEATURES
# =============================================================================

st.markdown(
    "## 🔤 Categorical Feature Analysis"
)

categorical_columns = (
    df.select_dtypes(
        exclude=np.number
    )
    .columns
    .tolist()
)


if len(categorical_columns) == 0:

    st.info(
        "No categorical columns found."
    )

else:

    selected_categorical = st.selectbox(
        "Select categorical feature",
        categorical_columns
    )


    category_counts = (
        df[selected_categorical]
        .astype(str)
        .value_counts()
        .head(20)
        .reset_index()
    )

    category_counts.columns = [
        selected_categorical,
        "Count"
    ]


    fig_category = px.bar(
        category_counts,
        x=selected_categorical,
        y="Count",
        title=f"Top Categories: {selected_categorical}"
    )

    st.plotly_chart(
        fig_category,
        use_container_width=True
    )


# =============================================================================
# CORRELATION ANALYSIS
# =============================================================================

st.markdown(
    "## 🔗 Correlation Analysis"
)

# Limit correlation to numerical columns
# because categorical/string columns cannot
# directly be used in Pearson correlation.

correlation_columns = numeric_columns[:50]


if len(correlation_columns) >= 2:

    correlation_matrix = (
        df[correlation_columns]
        .corr()
    )


    fig_corr = px.imshow(
        correlation_matrix,
        title="Feature Correlation Matrix",
        text_auto=False,
        aspect="auto"
    )


    st.plotly_chart(
        fig_corr,
        use_container_width=True
    )


else:

    st.info(
        "At least two numerical features are required."
    )


# =============================================================================
# TRANSACTION AMOUNT ANALYSIS
# =============================================================================

if "TransactionAmt" in df.columns:

    st.markdown(
        "## 💰 Transaction Amount Analysis"
    )


    transaction_amount = (
        df["TransactionAmt"]
        .dropna()
    )


    col1, col2, col3, col4 = st.columns(4)


    with col1:

        st.metric(
            "Average Amount",
            f"{transaction_amount.mean():.2f}"
        )


    with col2:

        st.metric(
            "Median Amount",
            f"{transaction_amount.median():.2f}"
        )


    with col3:

        st.metric(
            "Minimum Amount",
            f"{transaction_amount.min():.2f}"
        )


    with col4:

        st.metric(
            "Maximum Amount",
            f"{transaction_amount.max():.2f}"
        )


    # -------------------------------------------------------------------------
    # Transaction Amount Distribution
    # -------------------------------------------------------------------------

    fig_amount = px.histogram(
        df,
        x="TransactionAmt",
        nbins=50,
        title="Transaction Amount Distribution"
    )

    st.plotly_chart(
        fig_amount,
        use_container_width=True
    )


# =============================================================================
# FRAUD VS TRANSACTION AMOUNT
# =============================================================================

if (
    "TransactionAmt" in df.columns
    and "isFraud" in df.columns
):

    st.markdown(
        "## 🚨 Fraud vs Transaction Amount"
    )


    # Sample data for performance
    # Large datasets can make interactive
    # plots slow.

    plot_df = df[
        [
            "TransactionAmt",
            "isFraud"
        ]
    ].dropna()


    if len(plot_df) > 10000:

        plot_df = plot_df.sample(
            10000,
            random_state=42
        )


    plot_df["Fraud Status"] = (
        plot_df["isFraud"]
        .map(
            {
                0: "Non-Fraud",
                1: "Fraud"
            }
        )
    )


    fig_amount_fraud = px.box(
        plot_df,
        x="Fraud Status",
        y="TransactionAmt",
        title="Transaction Amount: Fraud vs Non-Fraud"
    )


    st.plotly_chart(
        fig_amount_fraud,
        use_container_width=True
    )


# =============================================================================
# TRANSACTION TIME ANALYSIS
# =============================================================================

if "TransactionDT" in df.columns:

    st.markdown(
        "## ⏱️ Transaction Time Analysis"
    )


    fig_time = px.histogram(
        df,
        x="TransactionDT",
        nbins=50,
        title="Transaction Time Distribution"
    )


    st.plotly_chart(
        fig_time,
        use_container_width=True
    )


# =============================================================================
# HIGH CARDINALITY FEATURES
# =============================================================================

st.markdown(
    "## 🔍 High Cardinality Features"
)

cardinality_df = pd.DataFrame(
    {
        "Column": df.columns,

        "Unique Values": [
            df[column].nunique()
            for column in df.columns
        ]
    }
)

cardinality_df = (
    cardinality_df
    .sort_values(
        "Unique Values",
        ascending=False
    )
)


st.dataframe(
    cardinality_df.head(30),
    use_container_width=True
)


# =============================================================================
# DATASET SUMMARY
# =============================================================================

st.markdown(
    "## 📝 EDA Summary"
)

summary_col1, summary_col2 = st.columns(2)


with summary_col1:

    st.write(
        f"""
        **Dataset:** `{selected_dataset}`

        **Rows:** {rows:,}

        **Columns:** {columns:,}

        **Missing Values:** {missing_values:,}

        **Duplicate Rows:** {duplicate_rows:,}

        **Numerical Features:** {len(numeric_columns)}

        **Categorical Features:** {len(categorical_columns)}
        """
    )


with summary_col2:

    if "isFraud" in df.columns:

        st.write(
            f"""
            **Fraud Transactions:** {fraud_transactions:,}

            **Non-Fraud Transactions:** {non_fraud_transactions:,}

            **Fraud Percentage:** {fraud_percentage:.2f}%

            **Class Imbalance:** {"High" if fraud_percentage < 20 else "Moderate/Low"}
            """
        )

    else:

        st.write(
            """
            Fraud information is not available
            because the `isFraud` column is missing.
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

    Exploratory Data Analysis Module

    </div>
    """,
    unsafe_allow_html=True
)