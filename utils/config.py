"""
Project Configuration Module

This file contains centralized configuration settings
for the FinGuard AI platform.

Project:
FinGuard AI — AI-Powered Fraud Detection & Graph Intelligence Platform
"""

from pathlib import Path
import torch


# ============================================================
# 1. PROJECT PATHS
# ============================================================

# Project root directory
PROJECT_ROOT = Path(__file__).resolve().parent.parent


# Dataset directory
DATASET_DIR = PROJECT_ROOT / "dataset"


# Output directories
OUTPUTS_DIR = PROJECT_ROOT / "outputs"

GRAPHS_DIR = OUTPUTS_DIR / "graphs"
REPORTS_DIR = OUTPUTS_DIR / "reports"
PREDICTIONS_DIR = OUTPUTS_DIR / "predictions"


# Model directory
SAVED_MODELS_DIR = PROJECT_ROOT / "saved_models"


# Assets directory
ASSETS_DIR = PROJECT_ROOT / "assets"


# ============================================================
# 2. DATASET FILES
# ============================================================

TRANSACTION_FILE = DATASET_DIR / "train_transaction.csv"

IDENTITY_FILE = DATASET_DIR / "train_identity.csv"

PROCESSED_FILE = DATASET_DIR / "processed.csv"


# ============================================================
# 3. GRAPH CONFIGURATION
# ============================================================

# Transaction relationship columns
#
# Transactions sharing these attributes can be connected
# in the transaction graph.

RELATIONSHIP_COLUMNS = [
    "card1",
    "addr1",
]


# Maximum number of transactions used for quick graph testing
GRAPH_SAMPLE_SIZE = 500


# ============================================================
# 4. MODEL CONFIGURATION
# ============================================================

# Default GNN model
MODEL_NAME = "GAT"


# Supported models
SUPPORTED_MODELS = [
    "GAT",
    "GCN",
    "GraphSAGE",
]


# Input dimension
#
# This is only a placeholder for testing.
# In the final pipeline, it should be derived from
# the actual processed feature matrix.

INPUT_DIM = 16


# Hidden layer size
HIDDEN_DIM = 64


# Number of output classes
#
# 0 = Non-Fraud
# 1 = Fraud

OUTPUT_DIM = 2


# GAT attention heads
GAT_HEADS = 4


# Dropout probability
DROPOUT = 0.3


# ============================================================
# 5. TRAINING CONFIGURATION
# ============================================================

# Learning rate
LEARNING_RATE = 0.001


# L2 regularization
WEIGHT_DECAY = 0.0001


# Number of training epochs
EPOCHS = 100


# Random seed
RANDOM_STATE = 42


# ============================================================
# 6. DATA SPLIT CONFIGURATION
# ============================================================

TRAIN_RATIO = 0.70

VALIDATION_RATIO = 0.15

TEST_RATIO = 0.15


# ============================================================
# 7. PREDICTION CONFIGURATION
# ============================================================

# Default fraud classification threshold

FRAUD_THRESHOLD = 0.50


# ============================================================
# 8. EXPLAINABILITY CONFIGURATION
# ============================================================

# Number of training epochs for GNNExplainer
EXPLAINER_EPOCHS = 200


# Number of important features/neighbors to display
TOP_K_EXPLANATIONS = 10


# ============================================================
# 9. DEVICE CONFIGURATION
# ============================================================

# Automatically use GPU if CUDA is available.
# Otherwise use CPU.

DEVICE = torch.device(
    "cuda" if torch.cuda.is_available() else "cpu"
)


# ============================================================
# 10. VISUALIZATION CONFIGURATION
# ============================================================

FIGURE_WIDTH = 10

FIGURE_HEIGHT = 8

FIGURE_DPI = 300


# ============================================================
# 11. CREATE REQUIRED DIRECTORIES
# ============================================================

REQUIRED_DIRECTORIES = [
    OUTPUTS_DIR,
    GRAPHS_DIR,
    REPORTS_DIR,
    PREDICTIONS_DIR,
    SAVED_MODELS_DIR,
    ASSETS_DIR,
]


def create_directories():
    """
    Create project directories if they do not already exist.
    """

    for directory in REQUIRED_DIRECTORIES:
        directory.mkdir(
            parents=True,
            exist_ok=True
        )


# ============================================================
# 12. CONFIGURATION SUMMARY
# ============================================================

def print_config():
    """
    Print important project configuration settings.
    """

    print("=" * 60)
    print("FinGuard AI PROJECT CONFIGURATION")
    print("=" * 60)

    print(f"Project Root       : {PROJECT_ROOT}")
    print(f"Dataset Directory  : {DATASET_DIR}")

    print(f"Transaction File   : {TRANSACTION_FILE}")
    print(f"Identity File      : {IDENTITY_FILE}")
    print(f"Processed File     : {PROCESSED_FILE}")

    print("-" * 60)

    print(f"Model              : {MODEL_NAME}")
    print(f"Supported Models   : {SUPPORTED_MODELS}")
    print(f"Input Dimension    : {INPUT_DIM}")
    print(f"Hidden Dimension   : {HIDDEN_DIM}")
    print(f"Output Dimension   : {OUTPUT_DIM}")
    print(f"GAT Heads          : {GAT_HEADS}")
    print(f"Dropout            : {DROPOUT}")

    print("-" * 60)

    print(f"Learning Rate      : {LEARNING_RATE}")
    print(f"Weight Decay       : {WEIGHT_DECAY}")
    print(f"Epochs             : {EPOCHS}")
    print(f"Random State       : {RANDOM_STATE}")

    print("-" * 60)

    print(f"Train Ratio        : {TRAIN_RATIO}")
    print(f"Validation Ratio   : {VALIDATION_RATIO}")
    print(f"Test Ratio         : {TEST_RATIO}")

    print("-" * 60)

    print(f"Fraud Threshold    : {FRAUD_THRESHOLD}")
    print(f"Explainer Epochs   : {EXPLAINER_EPOCHS}")
    print(f"Top-K Explanations : {TOP_K_EXPLANATIONS}")

    print("-" * 60)

    print(f"Device             : {DEVICE}")

    print("=" * 60)


# ============================================================
# 13. VALIDATE CONFIGURATION
# ============================================================

def validate_config():
    """
    Validate important configuration values.
    """

    total_ratio = (
        TRAIN_RATIO
        + VALIDATION_RATIO
        + TEST_RATIO
    )

    if abs(total_ratio - 1.0) > 1e-6:
        raise ValueError(
            "Train, validation and test ratios "
            "must sum to 1.0"
        )

    if MODEL_NAME not in SUPPORTED_MODELS:
        raise ValueError(
            f"Unsupported model: {MODEL_NAME}. "
            f"Choose from {SUPPORTED_MODELS}"
        )

    if OUTPUT_DIM != 2:
        raise ValueError(
            "OUTPUT_DIM must be 2 for "
            "binary fraud classification."
        )

    if not 0 < FRAUD_THRESHOLD < 1:
        raise ValueError(
            "FRAUD_THRESHOLD must be between 0 and 1."
        )

    print("Configuration validation passed.")


# ============================================================
# 14. MAIN
# ============================================================

def main():

    create_directories()

    validate_config()

    print_config()


if __name__ == "__main__":
    main()