
"""
===============================================================================
File Name   : app.py
Project     : FinGuard AI

Description:
    Main Streamlit application.

    This file controls navigation between all Streamlit pages.

Pages:
    1. Home
    2. Upload Data
    3. EDA
    4. Fraud Prediction
    5. Graph Visualization
    6. Explainability
===============================================================================
"""

# =============================================================================
# IMPORT LIBRARIES
# =============================================================================

from pathlib import Path
import streamlit as st


# =============================================================================
# PAGE CONFIGURATION
# =============================================================================

# IMPORTANT:
# st.set_page_config() sirf main app.py mein rakho.
# Baaki pages mein isko mat rakho.

st.set_page_config(
    page_title="FinGuard AI",
    page_icon="🕸️",
    layout="wide",
    initial_sidebar_state="expanded"
)


# =============================================================================
# PROJECT PATH
# =============================================================================

# Current app.py ka folder
PROJECT_ROOT = Path(__file__).resolve().parent

# streamlit_pages folder
STREAMLIT_PAGES = PROJECT_ROOT / "streamlit_pages"


# =============================================================================
# CHECK PAGE FILES
# =============================================================================

required_pages = [
    "Home.py",
    "Upload_Data.py",
    "EDA.py",
    "Fraud_Prediction.py",
    "Graph_Visualization.py",
    "Explainability.py"
]


# Check karta hai ki saari page files exist karti hain ya nahi.

missing_pages = [
    page
    for page in required_pages
    if not (STREAMLIT_PAGES / page).exists()
]


# Agar koi file missing hai to error show hoga.

if missing_pages:

    st.error(
        "Some Streamlit page files are missing:"
    )

    for page in missing_pages:

        st.write(
            f"❌ {page}"
        )

    st.stop()


# =============================================================================
# SIDEBAR INFORMATION
# =============================================================================

st.sidebar.title("🕸️ FinGuard AI")

st.sidebar.caption(
    "AI-Powered Fraud Detection & Graph Intelligence Platform"
)

st.sidebar.markdown("---")

st.sidebar.write(
    """
    **FinGuard AI**

    An explainable Graph Neural Network platform for identifying
    suspicious transactions and potential fraud rings.
    """
)

st.sidebar.markdown("---")

st.sidebar.caption(
    "Developed by Abhay Raj Vishwakarma"
)


# =============================================================================
# CREATE NAVIGATION
# =============================================================================

# st.Page()
# ---------------------------------------------------------------------------
# Har Python file ko Streamlit page banata hai.

home_page = st.Page(
    str(STREAMLIT_PAGES / "Home.py"),
    title="Home",
    icon="🏠",
    default=True
)


upload_page = st.Page(
    str(STREAMLIT_PAGES / "Upload_Data.py"),
    title="Upload Data",
    icon="📂"
)


eda_page = st.Page(
    str(STREAMLIT_PAGES / "EDA.py"),
    title="EDA",
    icon="📊"
)


fraud_prediction_page = st.Page(
    str(STREAMLIT_PAGES / "Fraud_Prediction.py"),
    title="Fraud Prediction",
    icon="🚨"
)


graph_page = st.Page(
    str(STREAMLIT_PAGES / "Graph_Visualization.py"),
    title="Graph Visualization",
    icon="🕸️"
)


explainability_page = st.Page(
    str(STREAMLIT_PAGES / "Explainability.py"),
    title="Explainability",
    icon="💡"
)


# =============================================================================
# NAVIGATION GROUP
# =============================================================================

pages = {

    "FinGuard AI": [

        home_page,

        upload_page,

        eda_page,

        fraud_prediction_page,

        graph_page,

        explainability_page
    ]
}


# =============================================================================
# RUN NAVIGATION
# =============================================================================

navigation = st.navigation(
    pages
)


# =============================================================================
# RUN SELECTED PAGE
# =============================================================================

navigation.run()
