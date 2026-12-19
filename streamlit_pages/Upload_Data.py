"""
===============================================================================
File Name   : Upload_Data.py
Project     : FinGuard AI

Description :
    Streamlit page for uploading and inspecting fraud detection datasets.

Responsibilities:
    1. Upload CSV file
    2. Validate uploaded dataset
    3. Display dataset shape
    4. Display dataset preview
    5. Display column information
    6. Display missing values
    7. Display fraud distribution
    8. Allow user to save uploaded dataset
===============================================================================
"""


# =============================================================================
# IMPORT LIBRARIES
# =============================================================================

from pathlib import Path

import streamlit as st
import pandas as pd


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

DATASET_DIR.mkdir(
    parents=True,
    exist_ok=True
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

    .info-box {
        padding: 15px;
        border-radius: 10px;
        border: 1px solid #dddddd;
        margin-bottom: 15px;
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
        ### Navigation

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
        "AI-Powered Fraud Detection & Graph Intelligence Platform"
    )


# =============================================================================
# PAGE HEADER
# =============================================================================

st.markdown(
    '<div class="main-title">📂 Upload Transaction Data</div>',
    unsafe_allow_html=True
)

st.markdown(
    """
    <div class="subtitle">
    Upload a CSV transaction dataset and inspect it before
    sending it through the fraud detection pipeline.
    </div>
    """,
    unsafe_allow_html=True
)


# =============================================================================
# INFORMATION
# =============================================================================

st.info(
    """
    Upload a CSV file containing transaction information.

    For the IEEE-CIS dataset, the main transaction file is:
    train_transaction.csv

    The dataset can contain the `TransactionID` and `isFraud`
    columns used by the FinGuard AI pipeline.
    """
)


# =============================================================================
# FILE UPLOADER
# =============================================================================

st.markdown(
    "## 📤 Select CSV File"
)

uploaded_file = st.file_uploader(
    "Choose a CSV file",
    type=["csv"],
    help="Upload a CSV transaction dataset."
)


# =============================================================================
# IF FILE IS UPLOADED
# =============================================================================

if uploaded_file is not None:

    # -------------------------------------------------------------------------
    # Display File Information
    # -------------------------------------------------------------------------

    st.success(
        f"File uploaded successfully: "
        f"{uploaded_file.name}"
    )

    file_size_mb = (
        uploaded_file.size
        / (1024 * 1024)
    )

    col1, col2, col3 = st.columns(3)

    with col1:

        st.metric(
            "File Name",
            uploaded_file.name
        )

    with col2:

        st.metric(
            "File Size",
            f"{file_size_mb:.2f} MB"
        )

    with col3:

        st.metric(
            "File Type",
            "CSV"
        )


    # -------------------------------------------------------------------------
    # Read CSV
    # -------------------------------------------------------------------------

    try:

        with st.spinner(
            "Reading dataset..."
        ):

            df = pd.read_csv(
                uploaded_file
            )

        st.success(
            "Dataset loaded successfully."
        )


    except Exception as error:

        st.error(
            f"Unable to read CSV file: {error}"
        )

        st.stop()


    # =========================================================================
    # DATASET OVERVIEW
    # =========================================================================

    st.markdown(
        "## 📊 Dataset Overview"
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
            "Rows",
            f"{rows:,}"
        )

    with col2:

        st.metric(
            "Columns",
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


    # =========================================================================
    # DATASET PREVIEW
    # =========================================================================

    st.markdown(
        "## 👀 Dataset Preview"
    )

    preview_rows = st.slider(
        "Number of rows to display",
        min_value=5,
        max_value=50,
        value=10,
        step=5
    )

    st.dataframe(
        df.head(preview_rows),
        use_container_width=True
    )


    # =========================================================================
    # COLUMN INFORMATION
    # =========================================================================

    st.markdown(
        "## 📋 Column Information"
    )

    column_info = pd.DataFrame(
        {
            "Column": df.columns,

            "Data Type": [
                str(dtype)
                for dtype in df.dtypes
            ],

            "Missing Values": [
                df[col].isnull().sum()
                for col in df.columns
            ],

            "Unique Values": [
                df[col].nunique()
                for col in df.columns
            ]
        }
    )

    st.dataframe(
        column_info,
        use_container_width=True
    )


    # =========================================================================
    # REQUIRED COLUMN VALIDATION
    # =========================================================================

    st.markdown(
        "## 🔎 Dataset Validation"
    )

    required_columns = [
        "TransactionID",
        "isFraud"
    ]

    missing_required_columns = [
        column
        for column in required_columns
        if column not in df.columns
    ]

    if len(missing_required_columns) == 0:

        st.success(
            "✅ Required columns are available."
        )

        st.write(
            "Required columns:"
        )

        st.code(
            ", ".join(required_columns)
        )

    else:

        st.warning(
            "Some required columns are missing."
        )

        st.write(
            "Missing columns:"
        )

        st.code(
            ", ".join(
                missing_required_columns
            )
        )


    # =========================================================================
    # FRAUD DISTRIBUTION
    # =========================================================================

    if "isFraud" in df.columns:

        st.markdown(
            "## 🚨 Fraud Distribution"
        )

        fraud_counts = (
            df["isFraud"]
            .value_counts()
            .sort_index()
        )

        fraud_col1, fraud_col2 = st.columns(2)

        with fraud_col1:

            st.dataframe(
                fraud_counts.rename(
                    "Count"
                )
            )

        with fraud_col2:

            st.bar_chart(
                fraud_counts
            )


        # ---------------------------------------------------------------------
        # Fraud Percentage
        # ---------------------------------------------------------------------

        total_records = len(df)

        fraud_records = (
            df["isFraud"] == 1
        ).sum()

        non_fraud_records = (
            df["isFraud"] == 0
        ).sum()

        if total_records > 0:

            fraud_percentage = (
                fraud_records
                / total_records
            ) * 100

            non_fraud_percentage = (
                non_fraud_records
                / total_records
            ) * 100

            col1, col2 = st.columns(2)

            with col1:

                st.metric(
                    "Fraud Transactions",
                    f"{fraud_records:,}",
                    f"{fraud_percentage:.2f}%"
                )

            with col2:

                st.metric(
                    "Non-Fraud Transactions",
                    f"{non_fraud_records:,}",
                    f"{non_fraud_percentage:.2f}%"
                )


    else:

        st.info(
            """
            `isFraud` column is not available, so
            fraud distribution cannot be calculated.
            """
        )


    # =========================================================================
    # MISSING VALUE ANALYSIS
    # =========================================================================

    st.markdown(
        "## 🧹 Missing Value Analysis"
    )

    missing_df = pd.DataFrame(
        {
            "Column": df.columns,

            "Missing Values": [
                df[col].isnull().sum()
                for col in df.columns
            ]
        }
    )

    missing_df["Missing Percentage"] = (
        missing_df["Missing Values"]
        / len(df)
        * 100
    )

    missing_df = (
        missing_df
        .sort_values(
            "Missing Values",
            ascending=False
        )
    )

    st.dataframe(
        missing_df.head(30),
        use_container_width=True
    )


    # =========================================================================
    # SAVE DATASET
    # =========================================================================

    st.markdown(
        "## 💾 Save Dataset"
    )

    save_option = st.selectbox(
        "Select how you want to save the uploaded file",

        [
            "Do not save",
            "Save as uploaded_data.csv",
            "Save as processed.csv"
        ]
    )


    if save_option != "Do not save":

        if st.button(
            "💾 Save Dataset",
            use_container_width=True
        ):

            try:

                if save_option == "Save as uploaded_data.csv":

                    save_path = (
                        DATASET_DIR
                        / "uploaded_data.csv"
                    )

                else:

                    save_path = (
                        DATASET_DIR
                        / "processed.csv"
                    )


                # Save dataframe
                df.to_csv(
                    save_path,
                    index=False
                )


                st.success(
                    f"Dataset saved successfully:\n"
                    f"{save_path}"
                )


            except Exception as error:

                st.error(
                    f"Unable to save dataset: {error}"
                )


    # =========================================================================
    # DATASET SUMMARY
    # =========================================================================

    st.markdown(
        "## 📝 Dataset Summary"
    )

    numeric_columns = (
        df.select_dtypes(
            include="number"
        ).columns
    )

    categorical_columns = (
        df.select_dtypes(
            exclude="number"
        ).columns
    )

    col1, col2 = st.columns(2)

    with col1:

        st.metric(
            "Numeric Columns",
            len(numeric_columns)
        )

    with col2:

        st.metric(
            "Categorical Columns",
            len(categorical_columns)
        )


    # =========================================================================
    # NUMERIC SUMMARY
    # =========================================================================

    if len(numeric_columns) > 0:

        st.markdown(
            "### 📈 Numeric Feature Summary"
        )

        st.dataframe(
            df[numeric_columns]
            .describe()
            .T,
            use_container_width=True
        )


# =============================================================================
# NO FILE UPLOADED
# =============================================================================

else:

    st.markdown(
        "## 📂 No Dataset Uploaded"
    )

    st.info(
        """
        Please upload a CSV file using the uploader above.

        After uploading, this page will show:

        • Dataset preview

        • Dataset dimensions

        • Column information

        • Missing values

        • Duplicate rows

        • Fraud distribution

        • Required-column validation

        • Numeric feature summary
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

    Data Upload & Validation Module

    </div>
    """,
    unsafe_allow_html=True
)