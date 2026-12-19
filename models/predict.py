"""
Fraud Prediction Pipeline

This module loads a trained GNN model and performs
fraud prediction for transaction nodes.

Supported Models:
    - GAT
    - GCN
    - GraphSAGE

Input:
    - Node features
    - Graph edge connections

Output:
    - Predicted class
    - Fraud probability
    - Non-Fraud probability
    - Prediction label

Classes:
    0 -> Non-Fraud
    1 -> Fraud
"""

import sys
from pathlib import Path

import torch
import torch.nn.functional as F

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
# Load Trained Model
# ==========================================================

def load_trained_model(
    model_path,
    model_name
):
    """
    Load a trained GNN model from a checkpoint.

    Parameters
    ----------
    model_path : str or Path
        Path to the saved .pt model.

    model_name : str
        Model type:
            GAT
            GCN
            GraphSAGE

    Returns
    -------
    model
        Loaded trained model.

    checkpoint
        Saved model configuration.
    """

    model_path = Path(model_path)

    # ------------------------------------------------------
    # Check Model File
    # ------------------------------------------------------

    if not model_path.exists():

        raise FileNotFoundError(
            f"Model file not found:\n{model_path}"
        )

    # ------------------------------------------------------
    # Load Checkpoint
    # ------------------------------------------------------

    checkpoint = torch.load(
        model_path,
        map_location=DEVICE
    )

    model_name = model_name.upper()

    # ------------------------------------------------------
    # Read Configuration
    # ------------------------------------------------------

    input_dim = checkpoint["input_dim"]

    hidden_dim = checkpoint.get(
        "hidden_dim",
        64
    )

    output_dim = checkpoint.get(
        "output_dim",
        2
    )

    dropout = checkpoint.get(
        "dropout",
        0.3
    )

    # ------------------------------------------------------
    # Create Model
    # ------------------------------------------------------

    if model_name == "GAT":

        heads = checkpoint.get(
            "heads",
            4
        )

        model = GATFraudDetector(
            input_dim=input_dim,
            hidden_dim=hidden_dim,
            output_dim=output_dim,
            heads=heads,
            dropout=dropout
        )

    elif model_name == "GCN":

        model = GCNFraudDetector(
            input_dim=input_dim,
            hidden_dim=hidden_dim,
            output_dim=output_dim,
            dropout=dropout
        )

    elif model_name == "GRAPHSAGE":

        model = GraphSAGEFraudDetector(
            input_dim=input_dim,
            hidden_dim=hidden_dim,
            output_dim=output_dim,
            dropout=dropout
        )

    else:

        raise ValueError(
            "Unsupported model. "
            "Choose GAT, GCN or GraphSAGE."
        )

    # ------------------------------------------------------
    # Load Trained Weights
    # ------------------------------------------------------

    model.load_state_dict(
        checkpoint["model_state_dict"]
    )

    # ------------------------------------------------------
    # Move Model to Device
    # ------------------------------------------------------

    model = model.to(DEVICE)

    # ------------------------------------------------------
    # Evaluation Mode
    # ------------------------------------------------------

    model.eval()

    return model, checkpoint


# ==========================================================
# Prepare Graph Data
# ==========================================================

def prepare_graph_data(
    node_features,
    edge_index
):
    """
    Create a PyTorch Geometric Data object.

    Parameters
    ----------
    node_features : torch.Tensor
        Node feature matrix.

    edge_index : torch.Tensor
        Graph connectivity.

    Returns
    -------
    Data
        PyTorch Geometric graph data.
    """

    if not isinstance(
        node_features,
        torch.Tensor
    ):

        node_features = torch.tensor(
            node_features,
            dtype=torch.float32
        )

    if not isinstance(
        edge_index,
        torch.Tensor
    ):

        edge_index = torch.tensor(
            edge_index,
            dtype=torch.long
        )

    # ------------------------------------------------------
    # Correct Data Types
    # ------------------------------------------------------

    node_features = node_features.float()

    edge_index = edge_index.long()

    # ------------------------------------------------------
    # Create Graph Data
    # ------------------------------------------------------

    data = Data(
        x=node_features,
        edge_index=edge_index
    )

    # ------------------------------------------------------
    # Move to Device
    # ------------------------------------------------------

    data = data.to(DEVICE)

    return data


# ==========================================================
# Predict All Nodes
# ==========================================================

def predict_all_nodes(
    model,
    data
):
    """
    Generate fraud predictions for all graph nodes.

    Returns
    -------
    predictions : torch.Tensor
        Predicted class for each node.

    probabilities : torch.Tensor
        Probability for each class.
    """

    model.eval()

    with torch.no_grad():

        # --------------------------------------------------
        # Model Forward Pass
        # --------------------------------------------------

        logits = model(
            data.x,
            data.edge_index
        )

        # --------------------------------------------------
        # Convert Logits to Probabilities
        # --------------------------------------------------

        probabilities = F.softmax(
            logits,
            dim=1
        )

        # --------------------------------------------------
        # Select Highest Probability Class
        # --------------------------------------------------

        predictions = probabilities.argmax(
            dim=1
        )

    return predictions, probabilities


# ==========================================================
# Predict Single Transaction
# ==========================================================

def predict_transaction(
    model,
    data,
    node_index
):
    """
    Predict fraud status for one transaction node.

    Parameters
    ----------
    model : torch.nn.Module
        Trained GNN model.

    data : Data
        Graph data.

    node_index : int
        Index of the transaction node.

    Returns
    -------
    result : dict
        Prediction information.
    """

    # ------------------------------------------------------
    # Validate Node Index
    # ------------------------------------------------------

    if node_index < 0:

        raise ValueError(
            "node_index cannot be negative."
        )

    if node_index >= data.x.shape[0]:

        raise IndexError(
            f"node_index {node_index} is outside "
            f"the graph."
        )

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
        # Probability
        # --------------------------------------------------

        probabilities = F.softmax(
            logits,
            dim=1
        )

        node_probability = probabilities[
            node_index
        ]

        # --------------------------------------------------
        # Prediction
        # --------------------------------------------------

        predicted_class = torch.argmax(
            node_probability
        ).item()

    # ------------------------------------------------------
    # Extract Probabilities
    # ------------------------------------------------------

    non_fraud_probability = (
        node_probability[0].item()
    )

    fraud_probability = (
        node_probability[1].item()
    )

    # ------------------------------------------------------
    # Prediction Label
    # ------------------------------------------------------

    if predicted_class == 1:

        prediction_label = "Fraud"

    else:

        prediction_label = "Non-Fraud"

    # ------------------------------------------------------
    # Result
    # ------------------------------------------------------

    result = {
        "node_index": node_index,
        "prediction": predicted_class,
        "label": prediction_label,
        "non_fraud_probability": non_fraud_probability,
        "fraud_probability": fraud_probability
    }

    return result


# ==========================================================
# Predict With Threshold
# ==========================================================

def predict_with_threshold(
    model,
    data,
    node_index,
    threshold=0.50
):
    """
    Predict fraud using a custom probability threshold.

    Parameters
    ----------
    threshold : float
        Fraud probability threshold.

        Example:
            0.50 -> standard threshold
            0.70 -> stricter fraud flag
            0.30 -> more sensitive fraud flag

    Returns
    -------
    result : dict
        Prediction result.
    """

    if not 0.0 <= threshold <= 1.0:

        raise ValueError(
            "Threshold must be between 0 and 1."
        )

    model.eval()

    with torch.no_grad():

        logits = model(
            data.x,
            data.edge_index
        )

        probabilities = F.softmax(
            logits,
            dim=1
        )

        fraud_probability = probabilities[
            node_index,
            1
        ].item()

    # ------------------------------------------------------
    # Apply Threshold
    # ------------------------------------------------------

    if fraud_probability >= threshold:

        predicted_class = 1
        prediction_label = "Fraud"

    else:

        predicted_class = 0
        prediction_label = "Non-Fraud"

    return {
        "node_index": node_index,
        "prediction": predicted_class,
        "label": prediction_label,
        "fraud_probability": fraud_probability,
        "threshold": threshold
    }


# ==========================================================
# Create Dummy Graph
# ==========================================================

def create_dummy_data(
    input_dim=16
):
    """
    Create a dummy graph for testing.

    This is NOT the real project dataset.
    """

    num_nodes = 20
    num_edges = 50

    # ------------------------------------------------------
    # Dummy Node Features
    # ------------------------------------------------------

    x = torch.randn(
        num_nodes,
        input_dim
    )

    # ------------------------------------------------------
    # Dummy Graph Connections
    # ------------------------------------------------------

    edge_index = torch.randint(
        0,
        num_nodes,
        (2, num_edges)
    )

    return prepare_graph_data(
        node_features=x,
        edge_index=edge_index
    )


# ==========================================================
# Main
# ==========================================================

def main():

    print("=" * 70)
    print("GNN FRAUD DETECTION - PREDICTION")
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
            f"Expected path:\n{model_path}"
        )

        print(
            "\nTrain the model first using train.py."
        )

        return

    # ------------------------------------------------------
    # Load Model
    # ------------------------------------------------------

    model, checkpoint = load_trained_model(
        model_path=model_path,
        model_name=model_name
    )

    print(
        "\nModel loaded successfully."
    )

    print(
        f"Model type: "
        f"{checkpoint['model_name']}"
    )

    print(
        f"Input features: "
        f"{checkpoint['input_dim']}"
    )

    # ------------------------------------------------------
    # Create Dummy Graph
    # ------------------------------------------------------

    data = create_dummy_data(
        input_dim=checkpoint["input_dim"]
    )

    # ------------------------------------------------------
    # Predict All Nodes
    # ------------------------------------------------------

    predictions, probabilities = (
        predict_all_nodes(
            model,
            data
        )
    )

    print(
        "\nAll-node predictions:"
    )

    print(
        predictions.cpu().numpy()
    )

    # ------------------------------------------------------
    # Single Transaction Prediction
    # ------------------------------------------------------

    node_index = 0

    result = predict_transaction(
        model=model,
        data=data,
        node_index=node_index
    )

    print(
        "\nSingle Transaction Prediction"
    )

    print("-" * 50)

    print(
        f"Node Index          : "
        f"{result['node_index']}"
    )

    print(
        f"Prediction           : "
        f"{result['prediction']}"
    )

    print(
        f"Label                : "
        f"{result['label']}"
    )

    print(
        f"Non-Fraud Probability: "
        f"{result['non_fraud_probability']:.4f}"
    )

    print(
        f"Fraud Probability    : "
        f"{result['fraud_probability']:.4f}"
    )

    # ------------------------------------------------------
    # Threshold Prediction
    # ------------------------------------------------------

    threshold_result = predict_with_threshold(
        model=model,
        data=data,
        node_index=node_index,
        threshold=0.50
    )

    print(
        "\nThreshold-Based Prediction"
    )

    print("-" * 50)

    print(
        f"Threshold            : "
        f"{threshold_result['threshold']:.2f}"
    )

    print(
        f"Fraud Probability    : "
        f"{threshold_result['fraud_probability']:.4f}"
    )

    print(
        f"Prediction           : "
        f"{threshold_result['label']}"
    )

    print("\nPrediction completed successfully.")


# ==========================================================
# Run Main
# ==========================================================

if __name__ == "__main__":
    main()