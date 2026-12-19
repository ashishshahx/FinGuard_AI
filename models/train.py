"""
Model Training Pipeline for GNN Fraud Detection

This module provides the training pipeline for:

    - GAT
    - GCN
    - GraphSAGE

Input:
    - Node feature matrix
    - Graph edge connections
    - Fraud labels

Output:
    - Trained GNN model
    - Training loss
    - Validation loss
    - Saved model checkpoint

Task:
    Node Classification

Classes:
    0 -> Non-Fraud
    1 -> Fraud
"""

import sys
from pathlib import Path

import numpy as np
import torch
import torch.nn as nn
import torch.nn.functional as F

from torch_geometric.data import Data
from sklearn.model_selection import train_test_split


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
# Configuration
# ==========================================================

DEVICE = torch.device(
    "cuda" if torch.cuda.is_available() else "cpu"
)

MODEL_NAME = "GAT"

HIDDEN_DIM = 64
OUTPUT_DIM = 2

HEADS = 4
DROPOUT = 0.3

LEARNING_RATE = 0.001
WEIGHT_DECAY = 0.0001

EPOCHS = 100

RANDOM_STATE = 42

MODEL_DIR = PROJECT_ROOT / "saved_models"
MODEL_DIR.mkdir(
    parents=True,
    exist_ok=True
)


# ==========================================================
# Reproducibility
# ==========================================================

torch.manual_seed(RANDOM_STATE)

if torch.cuda.is_available():
    torch.cuda.manual_seed_all(RANDOM_STATE)


# ==========================================================
# Graph Data Preparation
# ==========================================================

def _safe_stratify(labels):
    values = labels.cpu().numpy() if torch.is_tensor(labels) else np.asarray(labels)
    unique, counts = np.unique(values, return_counts=True)
    if len(unique) < 2 or counts.min() < 2:
        return None
    return values


def create_graph_data(
    node_features,
    edge_index,
    labels,
    train_ratio=0.70,
    val_ratio=0.15,
    test_ratio=0.15
):
    """
    Convert node features, graph connections and labels
    into a PyTorch Geometric Data object.

    Parameters
    ----------
    node_features : torch.Tensor
        Node feature matrix.

        Shape:
            [num_nodes, num_features]

    edge_index : torch.Tensor
        Graph connectivity.

        Shape:
            [2, num_edges]

    labels : torch.Tensor
        Node labels.

        Shape:
            [num_nodes]

    Returns
    -------
    Data
        PyTorch Geometric graph data object.
    """

    # ------------------------------------------------------
    # Validate split ratios
    # ------------------------------------------------------

    total_ratio = train_ratio + val_ratio + test_ratio

    if abs(total_ratio - 1.0) > 1e-6:
        raise ValueError(
            "train_ratio + val_ratio + test_ratio must equal 1.0"
        )

    # ------------------------------------------------------
    # Number of nodes
    # ------------------------------------------------------

    num_nodes = node_features.shape[0]

    node_indices = list(range(num_nodes))

    # ------------------------------------------------------
    # Train / Temporary Split
    # ------------------------------------------------------

    train_indices, temp_indices = train_test_split(
        node_indices,
        test_size=(val_ratio + test_ratio),
        random_state=RANDOM_STATE,
        stratify=_safe_stratify(labels)
    )

    # ------------------------------------------------------
    # Validation / Test Split
    # ------------------------------------------------------

    relative_test_ratio = test_ratio / (
        val_ratio + test_ratio
    )

    val_indices, test_indices = train_test_split(
        temp_indices,
        test_size=relative_test_ratio,
        random_state=RANDOM_STATE,
        stratify=_safe_stratify(labels[temp_indices])
    )

    # ------------------------------------------------------
    # Create Boolean Masks
    # ------------------------------------------------------

    train_mask = torch.zeros(
        num_nodes,
        dtype=torch.bool
    )

    val_mask = torch.zeros(
        num_nodes,
        dtype=torch.bool
    )

    test_mask = torch.zeros(
        num_nodes,
        dtype=torch.bool
    )

    train_mask[train_indices] = True
    val_mask[val_indices] = True
    test_mask[test_indices] = True

    # ------------------------------------------------------
    # Create PyTorch Geometric Data
    # ------------------------------------------------------

    data = Data(
        x=node_features,
        edge_index=edge_index,
        y=labels,
        train_mask=train_mask,
        val_mask=val_mask,
        test_mask=test_mask
    )

    return data


# ==========================================================
# Create Model
# ==========================================================

def create_model(
    model_name,
    input_dim
):
    """
    Create a GNN model according to model_name.

    Supported models:
        - GAT
        - GCN
        - GraphSAGE
    """

    model_name = model_name.upper()

    # ------------------------------------------------------
    # GAT
    # ------------------------------------------------------

    if model_name == "GAT":

        model = GATFraudDetector(
            input_dim=input_dim,
            hidden_dim=HIDDEN_DIM,
            output_dim=OUTPUT_DIM,
            heads=HEADS,
            dropout=DROPOUT
        )

    # ------------------------------------------------------
    # GCN
    # ------------------------------------------------------

    elif model_name == "GCN":

        model = GCNFraudDetector(
            input_dim=input_dim,
            hidden_dim=HIDDEN_DIM,
            output_dim=OUTPUT_DIM,
            dropout=DROPOUT
        )

    # ------------------------------------------------------
    # GraphSAGE
    # ------------------------------------------------------

    elif model_name == "GRAPHSAGE":

        model = GraphSAGEFraudDetector(
            input_dim=input_dim,
            hidden_dim=HIDDEN_DIM,
            output_dim=OUTPUT_DIM,
            dropout=DROPOUT
        )

    else:

        raise ValueError(
            "Unsupported model. "
            "Choose GAT, GCN or GraphSAGE."
        )

    return model


# ==========================================================
# Training Function
# ==========================================================

def train_model(
    model,
    data,
    optimizer,
    criterion,
    epochs=100
):
    """
    Train the GNN model.

    Returns
    -------
    model
        Trained model.
    """

    best_val_loss = float("inf")

    best_model_state = None

    print("\nStarting Training...")
    print("-" * 60)

    for epoch in range(1, epochs + 1):

        # --------------------------------------------------
        # Training Mode
        # --------------------------------------------------

        model.train()

        optimizer.zero_grad()

        # --------------------------------------------------
        # Forward Pass
        # --------------------------------------------------

        output = model(
            data.x,
            data.edge_index
        )

        # --------------------------------------------------
        # Training Loss
        # --------------------------------------------------

        train_loss = criterion(
            output[data.train_mask],
            data.y[data.train_mask]
        )

        # --------------------------------------------------
        # Backpropagation
        # --------------------------------------------------

        train_loss.backward()

        # --------------------------------------------------
        # Update Parameters
        # --------------------------------------------------

        optimizer.step()

        # --------------------------------------------------
        # Validation
        # --------------------------------------------------

        model.eval()

        with torch.no_grad():

            val_output = model(
                data.x,
                data.edge_index
            )

            val_loss = criterion(
                val_output[data.val_mask],
                data.y[data.val_mask]
            )

        # --------------------------------------------------
        # Save Best Model in Memory
        # --------------------------------------------------

        if val_loss.item() < best_val_loss:

            best_val_loss = val_loss.item()

            best_model_state = {
                key: value.detach().cpu().clone()
                for key, value in model.state_dict().items()
            }

        # --------------------------------------------------
        # Calculate Training Accuracy
        # --------------------------------------------------

        train_predictions = output.argmax(
            dim=1
        )

        train_correct = (
            train_predictions[data.train_mask]
            == data.y[data.train_mask]
        ).sum().item()

        train_total = data.train_mask.sum().item()

        train_accuracy = (
            train_correct / train_total
            if train_total > 0
            else 0.0
        )

        # --------------------------------------------------
        # Calculate Validation Accuracy
        # --------------------------------------------------

        val_predictions = val_output.argmax(
            dim=1
        )

        val_correct = (
            val_predictions[data.val_mask]
            == data.y[data.val_mask]
        ).sum().item()

        val_total = data.val_mask.sum().item()

        val_accuracy = (
            val_correct / val_total
            if val_total > 0
            else 0.0
        )

        # --------------------------------------------------
        # Print Progress
        # --------------------------------------------------

        if (
            epoch == 1
            or epoch % 10 == 0
            or epoch == epochs
        ):

            print(
                f"Epoch [{epoch:03d}/{epochs}] | "
                f"Train Loss: {train_loss.item():.4f} | "
                f"Val Loss: {val_loss.item():.4f} | "
                f"Train Acc: {train_accuracy:.4f} | "
                f"Val Acc: {val_accuracy:.4f}"
            )

    # ------------------------------------------------------
    # Restore Best Model
    # ------------------------------------------------------

    if best_model_state is not None:

        model.load_state_dict(
            best_model_state
        )

    print("-" * 60)
    print("Training completed.")

    return model


# ==========================================================
# Save Model
# ==========================================================

def save_model(
    model,
    model_name,
    input_dim
):
    """
    Save trained model checkpoint.
    """

    model_name = model_name.lower()

    model_path = (
        MODEL_DIR
        / f"fraud_{model_name}_model.pt"
    )

    checkpoint = {
        "model_state_dict": model.state_dict(),
        "model_name": model_name,
        "input_dim": input_dim,
        "hidden_dim": HIDDEN_DIM,
        "output_dim": OUTPUT_DIM,
        "dropout": DROPOUT
    }

    # GAT-specific information
    if model_name == "gat":

        checkpoint["heads"] = HEADS

    torch.save(
        checkpoint,
        model_path
    )

    print(
        f"\nModel saved successfully:"
    )

    print(model_path)

    return model_path


# ==========================================================
# Evaluate Basic Accuracy
# ==========================================================

def evaluate_accuracy(
    model,
    data,
    mask,
    split_name
):
    """
    Calculate classification accuracy
    for a selected data split.
    """

    model.eval()

    with torch.no_grad():

        output = model(
            data.x,
            data.edge_index
        )

        predictions = output.argmax(
            dim=1
        )

        correct = (
            predictions[mask]
            == data.y[mask]
        ).sum().item()

        total = mask.sum().item()

        accuracy = (
            correct / total
            if total > 0
            else 0.0
        )

    print(
        f"{split_name} Accuracy: "
        f"{accuracy:.4f}"
    )

    return accuracy


# ==========================================================
# Dummy Data Generator
# ==========================================================

def create_dummy_data():
    """
    Create a small dummy graph for testing.

    This function is only for checking whether
    the training pipeline works correctly.

    It is NOT the real project dataset.
    """

    num_nodes = 100
    input_dim = 16
    num_edges = 300

    # ------------------------------------------------------
    # Random Node Features
    # ------------------------------------------------------

    x = torch.randn(
        num_nodes,
        input_dim
    )

    # ------------------------------------------------------
    # Random Graph Connections
    # ------------------------------------------------------

    edge_index = torch.randint(
        0,
        num_nodes,
        (2, num_edges)
    )

    # ------------------------------------------------------
    # Random Fraud Labels
    # ------------------------------------------------------

    y = torch.randint(
        0,
        2,
        (num_nodes,)
    )

    return x, edge_index, y


# ==========================================================
# Main Training Pipeline
# ==========================================================

def main():

    print("=" * 70)
    print("GNN FRAUD DETECTION - TRAINING PIPELINE")
    print("=" * 70)

    processed_path = PROJECT_ROOT / "dataset" / "processed.csv"

    if processed_path.exists():
        from utils.gnn_pipeline import train_processed_dataset

        print(f"\nDevice: {DEVICE}")
        print("Training GAT on a stratified sample of processed.csv")
        model_path = train_processed_dataset(
            csv_path=processed_path,
            sample_size=1500,
            epochs=40,
        )
        print(f"\nSaved checkpoint: {model_path}")
        print("=" * 70)
        print("TRAINING PIPELINE COMPLETED")
        print("=" * 70)
        return

    print("\nprocessed.csv not found. Falling back to dummy graph data...")

    x, edge_index, y = create_dummy_data()

    print(f"Node features: {x.shape}")
    print(f"Edge index: {edge_index.shape}")
    print(f"Labels: {y.shape}")

    # ------------------------------------------------------
    # Create PyG Data
    # ------------------------------------------------------

    data = create_graph_data(
        node_features=x,
        edge_index=edge_index,
        labels=y
    )

    # ------------------------------------------------------
    # Move Data to Device
    # ------------------------------------------------------

    data = data.to(DEVICE)

    print("\nGraph Data:")
    print(data)

    print(
        f"\nTraining nodes: "
        f"{data.train_mask.sum().item()}"
    )

    print(
        f"Validation nodes: "
        f"{data.val_mask.sum().item()}"
    )

    print(
        f"Testing nodes: "
        f"{data.test_mask.sum().item()}"
    )

    # ------------------------------------------------------
    # Determine Input Dimension
    # ------------------------------------------------------

    input_dim = data.x.shape[1]

    print(
        f"\nInput feature dimension: "
        f"{input_dim}"
    )

    # ------------------------------------------------------
    # Create Model
    # ------------------------------------------------------

    model = create_model(
        model_name=MODEL_NAME,
        input_dim=input_dim
    )

    model = model.to(DEVICE)

    print("\nModel:")
    print(model)

    # ------------------------------------------------------
    # Loss Function
    # ------------------------------------------------------

    criterion = nn.CrossEntropyLoss()

    # ------------------------------------------------------
    # Optimizer
    # ------------------------------------------------------

    optimizer = torch.optim.Adam(
        model.parameters(),
        lr=LEARNING_RATE,
        weight_decay=WEIGHT_DECAY
    )

    # ------------------------------------------------------
    # Train
    # ------------------------------------------------------

    model = train_model(
        model=model,
        data=data,
        optimizer=optimizer,
        criterion=criterion,
        epochs=EPOCHS
    )

    # ------------------------------------------------------
    # Evaluate
    # ------------------------------------------------------

    print("\nFinal Evaluation")
    print("-" * 60)

    evaluate_accuracy(
        model,
        data,
        data.train_mask,
        "Train"
    )

    evaluate_accuracy(
        model,
        data,
        data.val_mask,
        "Validation"
    )

    evaluate_accuracy(
        model,
        data,
        data.test_mask,
        "Test"
    )

    # ------------------------------------------------------
    # Save Model
    # ------------------------------------------------------

    save_model(
        model=model,
        model_name=MODEL_NAME,
        input_dim=input_dim
    )

    print("\n" + "=" * 70)
    print("TRAINING PIPELINE COMPLETED")
    print("=" * 70)


# ==========================================================
# Run Main
# ==========================================================

if __name__ == "__main__":
    main()