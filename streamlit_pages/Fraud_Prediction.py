"""
===============================================================================
File Name   : Fraud_Prediction.py
Project     : FinGuard AI

Description :
    Streamlit page for fraud prediction.

Responsibilities:
    1. Load processed transaction dataset
    2. Load trained GAT model
    3. Prepare transaction features
    4. Generate fraud predictions
    5. Display fraud probability
    6. Display Fraud / Non-Fraud result
    7. Display prediction summary
    8. Allow prediction results to be downloaded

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

if str(PROJECT_ROOT) not in sys.path:
    sys.path.append(str(PROJECT_ROOT))


def model_file_ready(path: Path) -> bool:
    return path.exists() and path.stat().st_size > 0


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

    .fraud-box {
        padding: 20px;
        border-radius: 12px;
        border: 1px solid #dddddd;
        text-align: center;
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
        "Fraud Prediction Module"
    )


# =============================================================================
# PAGE HEADER
# =============================================================================

st.markdown(
    '<div class="main-title">🚨 Fraud Prediction</div>',
    unsafe_allow_html=True
)

st.markdown(
    """
    <div class="subtitle">
    Use the trained Graph Neural Network to identify potentially
    fraudulent transactions.
    </div>
    """,
    unsafe_allow_html=True
)


# =============================================================================
# MODEL STATUS
# =============================================================================

st.markdown(
    "## 🤖 Model Status"
)


if model_file_ready(MODEL_PATH):

    st.success(
        f"✅ Trained model found: {MODEL_PATH.name}"
    )

else:

    st.warning(
        """
        ⚠️ Trained GAT model was not found.

        Expected location:

        `saved_models/fraud_gat_model.pt`

        First run the model training pipeline.
        """
    )


# =============================================================================
# DATASET SELECTION
# =============================================================================

st.markdown(
    "## 📂 Select Dataset"
)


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


if not available_datasets:

    st.error(
        """
        No dataset found.

        Please create:

        `dataset/processed.csv`

        or upload data using the Upload Data page.
        """
    )

    st.stop()


selected_dataset = st.selectbox(
    "Choose dataset",
    available_datasets
)


# =============================================================================
# LOAD DATASET
# =============================================================================

if selected_dataset == "processed.csv":

    dataset_path = processed_path

else:

    dataset_path = uploaded_path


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
# DATASET INFORMATION
# =============================================================================

st.markdown(
    "## 📊 Dataset Information"
)


col1, col2, col3 = st.columns(3)


with col1:

    st.metric(
        "Total Transactions",
        f"{len(df):,}"
    )


with col2:

    st.metric(
        "Total Features",
        f"{df.shape[1]:,}"
    )


with col3:

    if "isFraud" in df.columns:

        fraud_count = (
            df["isFraud"] == 1
        ).sum()

        st.metric(
            "Known Fraud Records",
            f"{fraud_count:,}"
        )

    else:

        st.metric(
            "Known Fraud Records",
            "N/A"
        )


# =============================================================================
# TRANSACTION SELECTION
# =============================================================================

st.markdown(
    "## 🔎 Select Transaction"
)


transaction_mode = st.radio(
    "Prediction mode",
    [
        "Single Transaction",
        "Multiple Transactions"
    ],
    horizontal=True
)


# =============================================================================
# SINGLE TRANSACTION
# =============================================================================

if transaction_mode == "Single Transaction":

    # -------------------------------------------------------------------------
    # Transaction ID selection
    # -------------------------------------------------------------------------

    if "TransactionID" in df.columns:

        transaction_ids = (
            df["TransactionID"]
            .dropna()
            .tolist()
        )

        selected_transaction = st.selectbox(
            "Select TransactionID",
            transaction_ids
        )


        selected_row = df[
            df["TransactionID"]
            == selected_transaction
        ].copy()


    else:

        selected_index = st.number_input(
            "Select row index",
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


    # -------------------------------------------------------------------------
    # Display selected transaction
    # -------------------------------------------------------------------------

    st.markdown(
        "### Transaction Details"
    )

    st.dataframe(
        selected_row,
        use_container_width=True
    )


    # -------------------------------------------------------------------------
    # Prediction Button
    # -------------------------------------------------------------------------

    predict_button = st.button(
        "🚨 Predict Transaction",
        type="primary",
        use_container_width=True
    )


    if predict_button:

        if not model_file_ready(MODEL_PATH):

            st.error(
                """
                Trained GAT model is not available.

                Train the model first:

                `python models/train.py`
                """
            )

            st.stop()

        try:
            from utils.gnn_pipeline import sample_from_dataframe, score_single_transaction

            if "TransactionID" not in selected_row.columns:
                st.error("TransactionID is required for GAT scoring.")
                st.stop()

            extra_id = [selected_row["TransactionID"].iloc[0]]

            graph_sample = sample_from_dataframe(
                df,
                sample_size=1200,
                extra_ids=extra_id,
            )

            with st.spinner("Running GAT inference on the transaction graph..."):
                result = score_single_transaction(
                    graph_sample,
                    extra_id[0],
                    MODEL_PATH,
                )

            st.success("Prediction completed.")

            col_a, col_b, col_c = st.columns(3)

            with col_a:
                st.metric("Prediction", result["prediction_label"])

            with col_b:
                st.metric(
                    "Fraud Probability",
                    f"{result['fraud_probability'] * 100:.2f}%"
                )

            with col_c:
                st.metric(
                    "Non-Fraud Probability",
                    f"{result['non_fraud_probability'] * 100:.2f}%"
                )

        except Exception as error:
            st.error(f"Prediction failed: {error}")



# =============================================================================
# MULTIPLE TRANSACTIONS
# =============================================================================

else:

    st.markdown(
        "### Select Number of Transactions"
    )


    max_rows = min(
        len(df),
        10000
    )


    number_of_transactions = st.slider(
        "Number of transactions to predict",
        min_value=1,
        max_value=max_rows,
        value=min(100, max_rows),
        step=1
    )


    selected_rows = df.head(
        number_of_transactions
    ).copy()


    st.write(
        f"Selected {len(selected_rows):,} transactions."
    )


    st.dataframe(
        selected_rows.head(20),
        use_container_width=True
    )


    predict_button = st.button(
        "🚨 Run Batch Prediction",
        type="primary",
        use_container_width=True
    )


    if predict_button:

        if not model_file_ready(MODEL_PATH):

            st.error(
                """
                Trained GAT model is not available.

                Train the model first:

                `python models/train.py`
                """
            )

            st.stop()

        try:
            from utils.gnn_pipeline import score_dataframe

            batch_df = selected_rows.head(min(len(selected_rows), 1500)).copy()

            with st.spinner("Running GAT batch inference..."):
                scored = score_dataframe(batch_df, MODEL_PATH)

            st.success("Batch prediction completed.")

            summary = scored["prediction_label"].value_counts()
            st.dataframe(summary.rename("Count"))

            st.dataframe(
                scored[
                    [
                        column
                        for column in [
                            "TransactionID",
                            "prediction_label",
                            "fraud_probability",
                            "isFraud",
                        ]
                        if column in scored.columns
                    ]
                ].head(50),
                use_container_width=True,
            )

            csv_bytes = scored.to_csv(index=False).encode("utf-8")
            st.download_button(
                "Download predictions CSV",
                data=csv_bytes,
                file_name="gnn_fraud_predictions.csv",
                mime="text/csv",
            )

        except Exception as error:
            st.error(f"Batch prediction failed: {error}")



# =============================================================================
# IMPORTANT MODEL INFORMATION
# =============================================================================

st.markdown(
    "## 🧠 How GAT Prediction Works"
)


st.code(
    """
Transaction Dataset
        │
        ▼
Feature Engineering
        │
        ▼
Graph Construction
        │
        ▼
Node Features + Edges
        │
        ▼
GAT Model
        │
        ▼
Node Embeddings
        │
        ▼
Fraud Probability
        │
        ▼
Fraud / Non-Fraud
    """,
    language="text"
)


# =============================================================================
# PREDICTION INTERPRETATION
# =============================================================================

st.markdown(
    "## 📌 Prediction Interpretation"
)


col1, col2 = st.columns(2)


with col1:

    st.markdown(
        """
        ### 🚨 Fraud

        A transaction is flagged when the model's
        fraud probability crosses the configured
        classification threshold.
        """
    )


with col2:

    st.markdown(
        """
        ### ✅ Non-Fraud

        A transaction is classified as non-fraud
        when its predicted probability remains below
        the configured threshold.
        """
    )


# =============================================================================
# WHY GRAPH INFORMATION MATTERS
# =============================================================================

st.markdown(
    "## 🕸️ Why GNN is Used"
)


st.info(
    """
    A traditional ML model mainly looks at the features
    of one transaction.

    A Graph Neural Network can additionally use relationships
    between connected entities.

    For example:

    Transaction A
          ↓
       Device X
          ↓
    Transaction B
          ↓
       Account Y
          ↓
    Transaction C

    Such connected patterns can provide useful information
    for fraud-ring analysis.
    """
)


# =============================================================================
# PREDICTION OUTPUT FORMAT
# =============================================================================

st.markdown(
    "## 📋 Prediction Output"
)


output_example = pd.DataFrame(
    {
        "TransactionID": [
            "Example-1",
            "Example-2",
            "Example-3"
        ],

        "Fraud Probability": [
            0.91,
            0.12,
            0.76
        ],

        "Prediction": [
            "Fraud",
            "Non-Fraud",
            "Fraud"
        ]
    }
)


st.dataframe(
    output_example,
    use_container_width=True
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

    Fraud Prediction Module

    </div>
    """,
    unsafe_allow_html=True
)