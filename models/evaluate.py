"""
Model Evaluation Pipeline for GNN Fraud Detection

This module evaluates trained GNN models using:

    - Accuracy
    - Precision
    - Recall
    - F1-Score
    - AUROC
    - Confusion Matrix
    - Classification Report

Supported Models:

    - GAT
    - GCN
    - GraphSAGE

Task:
    Node Classification

Classes:
    0 -> Non-Fraud
    1 -> Fraud
"""

import sys
from pathlib import Path

import torch
import torch.nn.functional as F

from sklearn.metrics import (
    accuracy_score,
    precision_score,
    recall_score,
    f1_score,
    roc_auc_score,
    confusion_matrix,
    classification_report
)

from torch_geometric.data import Data


# ==========================================================
# Project Path
# ==========================================================

CURRENT_DIR = Path(__file__).resolve().parent
PROJECT_ROOT = CURRENT_DIR.parent

sys.path.append(str(PROJECT_ROOT))


# ==========================================================
# Import Models
# ==========================================================

from models.gat_model import GATFraudDetector
from models.gcn_model import GCNFraudDetector
from models.graphsage_model import GraphSAGEFraudDetector


# ==========================================================
# Device
# ==========================================================

DEVICE = torch.device(
    "cuda" if torch.cuda.is_available() else "cpu"
)


# ==========================================================
# Load Model
# ==========================================================

def load_model(
    model_path,
    model_name,
    input_dim=None
):
    """
    Load a trained GNN model from a checkpoint.

    Parameters
    ----------
    model_path : str or Path
        Path to saved model checkpoint.

    model_name : str
        GAT, GCN or GraphSAGE.

    input_dim : int, optional
        Number of input node features. Defaults to checkpoint["input_dim"].

    Returns
    -------
    model
        Loaded trained model.
    """

    model_name = model_name.upper()
    checkpoint = torch.load(
        model_path,
        map_location=DEVICE,
        weights_only=False,
    )
    resolved_dim = int(input_dim if input_dim is not None else checkpoint["input_dim"])

    if model_name == "GAT":

        model = GATFraudDetector(
            input_dim=resolved_dim,
            hidden_dim=checkpoint.get(
                "hidden_dim",
                64
            ),
            output_dim=checkpoint.get(
                "output_dim",
                2
            ),
            heads=checkpoint.get(
                "heads",
                4
            ),
            dropout=checkpoint.get(
                "dropout",
                0.3
            )
        )

    elif model_name == "GCN":

        model = GCNFraudDetector(
            input_dim=resolved_dim,
            hidden_dim=checkpoint.get(
                "hidden_dim",
                64
            ),
            output_dim=checkpoint.get(
                "output_dim",
                2
            ),
            dropout=checkpoint.get(
                "dropout",
                0.3
            )
        )

    elif model_name == "GRAPHSAGE":

        model = GraphSAGEFraudDetector(
            input_dim=resolved_dim,
            hidden_dim=checkpoint.get(
                "hidden_dim",
                64
            ),
            output_dim=checkpoint.get(
                "output_dim",
                2
            ),
            dropout=checkpoint.get(
                "dropout",
                0.3
            )
        )

    else:

        raise ValueError(
            "Unsupported model. "
            "Choose GAT, GCN or GraphSAGE."
        )

    # ------------------------------------------------------
    # Load Weights
    # ------------------------------------------------------

    model.load_state_dict(
        checkpoint["model_state_dict"]
    )

    model = model.to(DEVICE)

    model.eval()

    return model


# ==========================================================
# Generate Predictions
# ==========================================================

def predict(
    model,
    data,
    mask
):
    """
    Generate predictions for selected nodes.

    Returns
    -------
    y_true
        Actual labels.

    y_pred
        Predicted labels.

    y_probability
        Fraud probability.
    """

    model.eval()

    with torch.no_grad():

        # --------------------------------------------------
        # Forward Pass
        # --------------------------------------------------

        logits = model(
            data.x,
            data.edge_index
        )

        # --------------------------------------------------
        # Convert logits to probabilities
        # --------------------------------------------------

        probabilities = F.softmax(
            logits,
            dim=1
        )

        # --------------------------------------------------
        # Select selected nodes
        # --------------------------------------------------

        selected_probabilities = probabilities[
            mask
        ]

        selected_logits = logits[
            mask
        ]

        selected_labels = data.y[
            mask
        ]

        # --------------------------------------------------
        # Predicted Class
        # --------------------------------------------------

        predictions = selected_logits.argmax(
            dim=1
        )

        # --------------------------------------------------
        # Fraud Probability
        # --------------------------------------------------

        fraud_probability = selected_probabilities[
            :, 1
        ]

    return (
        selected_labels.cpu().numpy(),
        predictions.cpu().numpy(),
        fraud_probability.cpu().numpy()
    )


# ==========================================================
# Calculate Metrics
# ==========================================================

def calculate_metrics(
    y_true,
    y_pred,
    y_probability
):
    """
    Calculate fraud detection evaluation metrics.
    """

    # ------------------------------------------------------
    # Accuracy
    # ------------------------------------------------------

    accuracy = accuracy_score(
        y_true,
        y_pred
    )

    # ------------------------------------------------------
    # Precision
    # ------------------------------------------------------

    precision = precision_score(
        y_true,
        y_pred,
        zero_division=0
    )

    # ------------------------------------------------------
    # Recall
    # ------------------------------------------------------

    recall = recall_score(
        y_true,
        y_pred,
        zero_division=0
    )

    # ------------------------------------------------------
    # F1 Score
    # ------------------------------------------------------

    f1 = f1_score(
        y_true,
        y_pred,
        zero_division=0
    )

    # ------------------------------------------------------
    # AUROC
    # ------------------------------------------------------

    if len(set(y_true)) == 2:

        auroc = roc_auc_score(
            y_true,
            y_probability
        )

    else:

        auroc = float("nan")

    # ------------------------------------------------------
    # Confusion Matrix
    # ------------------------------------------------------

    cm = confusion_matrix(
        y_true,
        y_pred,
        labels=[0, 1]
    )

    return {
        "accuracy": accuracy,
        "precision": precision,
        "recall": recall,
        "f1_score": f1,
        "auroc": auroc,
        "confusion_matrix": cm
    }


# ==========================================================
# Print Evaluation Results
# ==========================================================

def print_evaluation_results(
    metrics,
    y_true,
    y_pred
):
    """
    Print all evaluation results.
    """

    print("\n")
    print("=" * 70)
    print("GNN FRAUD DETECTION - EVALUATION RESULTS")
    print("=" * 70)

    print(
        f"\nAccuracy  : "
        f"{metrics['accuracy']:.4f}"
    )

    print(
        f"Precision : "
        f"{metrics['precision']:.4f}"
    )

    print(
        f"Recall    : "
        f"{metrics['recall']:.4f}"
    )

    print(
        f"F1-Score  : "
        f"{metrics['f1_score']:.4f}"
    )

    if not torch.isnan(
        torch.tensor(metrics["auroc"])
    ):

        print(
            f"AUROC     : "
            f"{metrics['auroc']:.4f}"
        )

    else:

        print(
            "AUROC     : Not available"
        )

    # ------------------------------------------------------
    # Confusion Matrix
    # ------------------------------------------------------

    print("\nConfusion Matrix:")
    print(
        metrics["confusion_matrix"]
    )

    # ------------------------------------------------------
    # Classification Report
    # ------------------------------------------------------

    print("\nClassification Report:")

    print(
        classification_report(
            y_true,
            y_pred,
            labels=[0, 1],
            target_names=[
                "Non-Fraud",
                "Fraud"
            ],
            zero_division=0
        )
    )

    print("=" * 70)


# ==========================================================
# Evaluate Model
# ==========================================================

def evaluate_model(
    model,
    data,
    mask,
    split_name="Test"
):
    """
    Complete model evaluation pipeline.
    """

    print(
        f"\nEvaluating on {split_name} data..."
    )

    # ------------------------------------------------------
    # Predictions
    # ------------------------------------------------------

    (
        y_true,
        y_pred,
        y_probability
    ) = predict(
        model,
        data,
        mask
    )

    # ------------------------------------------------------
    # Metrics
    # ------------------------------------------------------

    metrics = calculate_metrics(
        y_true,
        y_pred,
        y_probability
    )

    # ------------------------------------------------------
    # Display Results
    # ------------------------------------------------------

    print_evaluation_results(
        metrics,
        y_true,
        y_pred
    )

    return metrics


# ==========================================================
# Create Dummy Graph Data
# ==========================================================

def create_dummy_data(input_dim: int = 14):
    """
    Create a dummy graph for testing.

    This is only for testing the evaluation pipeline.
    It is NOT the real fraud dataset.
    """

    num_nodes = 100
    num_edges = 300

    # ------------------------------------------------------
    # Node Features
    # ------------------------------------------------------

    x = torch.randn(
        num_nodes,
        input_dim
    )

    # ------------------------------------------------------
    # Graph Connections
    # ------------------------------------------------------

    edge_index = torch.randint(
        0,
        num_nodes,
        (2, num_edges)
    )

    # ------------------------------------------------------
    # Labels
    # ------------------------------------------------------

    y = torch.randint(
        0,
        2,
        (num_nodes,)
    )

    # ------------------------------------------------------
    # Test Mask
    # ------------------------------------------------------

    test_mask = torch.zeros(
        num_nodes,
        dtype=torch.bool
    )

    test_mask[80:] = True

    data = Data(
        x=x,
        edge_index=edge_index,
        y=y,
        test_mask=test_mask
    )

    return data


# ==========================================================
# Main
# ==========================================================

def main():

    print("=" * 70)
    print("GNN FRAUD DETECTION - MODEL EVALUATION")
    print("=" * 70)

    print(
        f"\nDevice: {DEVICE}"
    )

    # ------------------------------------------------------
    # Configuration
    # ------------------------------------------------------

    model_name = "GAT"

    model_path = (
        PROJECT_ROOT
        / "saved_models"
        / "fraud_gat_model.pt"
    )

    # ------------------------------------------------------
    # Check Model
    # ------------------------------------------------------

    if not model_path.exists():

        print(
            "\nSaved model not found."
        )

        print(
            f"Expected path:\n"
            f"{model_path}"
        )

        print(
            "\nTrain the model first."
        )

        return

    checkpoint = torch.load(
        model_path,
        map_location=DEVICE,
        weights_only=False,
    )
    expected_dim = int(checkpoint.get("input_dim", 14))
    feature_columns = checkpoint.get("feature_columns", [])

    # ------------------------------------------------------
    # Create Dummy Data Matching Checkpoint Schema
    # ------------------------------------------------------

    print(
        "\nCreating dummy graph data matching checkpoint schema..."
    )

    data = create_dummy_data(input_dim=expected_dim)

    data = data.to(DEVICE)

    print(
        f"Node features: "
        f"{data.x.shape}"
    )

    if feature_columns:
        print(
            f"Expected features ({len(feature_columns)}): "
            f"{feature_columns}"
        )

    print(
        f"Edges: "
        f"{data.edge_index.shape}"
    )

    print(
        f"Labels: "
        f"{data.y.shape}"
    )

    # ------------------------------------------------------
    # Load Model
    # ------------------------------------------------------

    model = load_model(
        model_path=model_path,
        model_name=model_name,
        input_dim=expected_dim
    )

    print(
        "\nModel loaded successfully."
    )

    # ------------------------------------------------------
    # Evaluate
    # ------------------------------------------------------

    metrics = evaluate_model(
        model=model,
        data=data,
        mask=data.test_mask,
        split_name="Test"
    )

    # ------------------------------------------------------
    # Finish
    # ------------------------------------------------------

    print(
        "\nEvaluation completed successfully."
    )


# ==========================================================
# Run Main
# ==========================================================

if __name__ == "__main__":
    main()