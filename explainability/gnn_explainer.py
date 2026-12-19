"""
GNN Explainer for Fraud Detection

This module provides explainability for trained GNN models
using GNNExplainer.

Purpose:
    Explain why a transaction was classified as:
        0 -> Non-Fraud
        1 -> Fraud

GNNExplainer can identify:

    1. Important node features
    2. Important graph edges
    3. Local graph structure

Input:
    - Trained GNN model
    - Node features
    - Graph edge_index
    - Target transaction node

Output:
    - Feature importance
    - Edge importance
    - Important neighboring nodes
    - Explanation summary
"""

import sys
from pathlib import Path

import torch
import torch.nn.functional as F

from torch_geometric.explain import (
    Explainer,
    GNNExplainer
)


# ==========================================================
# Project Path
# ==========================================================

CURRENT_DIR = Path(__file__).resolve().parent
PROJECT_ROOT = CURRENT_DIR.parent

sys.path.append(str(PROJECT_ROOT))


# ==========================================================
# Device
# ==========================================================

DEVICE = torch.device(
    "cuda" if torch.cuda.is_available() else "cpu"
)


# ==========================================================
# GNN Explainer Class
# ==========================================================

class FraudGNNExplainer:
    """
    Explain predictions made by a trained GNN model.

    Parameters
    ----------
    model : torch.nn.Module
        Trained GNN model.

    feature_names : list, optional
        Names of node features.
    """

    def __init__(
        self,
        model,
        feature_names=None
    ):
        self.model = model

        self.model = self.model.to(
            DEVICE
        )

        self.model.eval()

        self.feature_names = feature_names

        # --------------------------------------------------
        # Create PyG Explainer
        # --------------------------------------------------

        self.explainer = Explainer(
            model=self.model,
            algorithm=GNNExplainer(
                epochs=50
            ),
            explanation_type="model",
            node_mask_type="attributes",
            edge_mask_type="object",
            model_config=dict(
                mode="multiclass_classification",
                task_level="node",
                return_type="raw"
            )
        )

    # ======================================================
    # Generate Explanation
    # ======================================================

    def explain_node(
        self,
        x,
        edge_index,
        node_index
    ):
        """
        Generate explanation for a specific transaction node.

        Parameters
        ----------
        x : torch.Tensor
            Node feature matrix.

        edge_index : torch.Tensor
            Graph connectivity.

        node_index : int
            Target transaction node.

        Returns
        -------
        explanation
            PyG explanation object.
        """

        # --------------------------------------------------
        # Convert tensors to correct device
        # --------------------------------------------------

        x = x.to(DEVICE)
        edge_index = edge_index.to(DEVICE)

        # --------------------------------------------------
        # Validate node index
        # --------------------------------------------------

        if node_index < 0:

            raise ValueError(
                "node_index cannot be negative."
            )

        if node_index >= x.shape[0]:

            raise IndexError(
                f"node_index {node_index} "
                f"is outside the graph."
            )

        # --------------------------------------------------
        # Generate explanation
        # --------------------------------------------------

        explanation = self.explainer(
            x=x,
            edge_index=edge_index,
            index=node_index
        )

        return explanation

    # ======================================================
    # Get Prediction
    # ======================================================

    def get_prediction(
        self,
        x,
        edge_index,
        node_index
    ):
        """
        Get model prediction for a transaction.
        """

        x = x.to(DEVICE)
        edge_index = edge_index.to(DEVICE)

        self.model.eval()

        with torch.no_grad():

            logits = self.model(
                x,
                edge_index
            )

            probabilities = F.softmax(
                logits,
                dim=1
            )

            node_probability = probabilities[
                node_index
            ]

            predicted_class = torch.argmax(
                node_probability
            ).item()

        fraud_probability = (
            node_probability[1].item()
        )

        if predicted_class == 1:

            label = "Fraud"

        else:

            label = "Non-Fraud"

        return {
            "node_index": node_index,
            "predicted_class": predicted_class,
            "label": label,
            "non_fraud_probability": (
                node_probability[0].item()
            ),
            "fraud_probability": fraud_probability
        }

    # ======================================================
    # Feature Importance
    # ======================================================

    def get_feature_importance(
        self,
        explanation,
        top_k=10
    ):
        """
        Extract the most important node features.

        Returns
        -------
        list
            Feature importance ranking.
        """

        if explanation.node_mask is None:

            return []

        # --------------------------------------------------
        # Node feature mask
        # --------------------------------------------------

        node_mask = explanation.node_mask

        # --------------------------------------------------
        # Get target node mask
        # --------------------------------------------------

        if node_mask.dim() == 2:

            # If mask contains importance
            # for every node
            target_index = explanation.index
            if torch.is_tensor(target_index) and target_index.numel() == 1:
                target_index = int(target_index.item())

            target_node = node_mask[target_index]

        else:

            target_node = node_mask

        # --------------------------------------------------
        # Convert importance to CPU 1D tensor
        # --------------------------------------------------

        importance = target_node.detach().cpu()
        if importance.dim() > 1:
            importance = importance.reshape(-1)

        # --------------------------------------------------
        # Feature Names
        # --------------------------------------------------

        num_features = importance.shape[-1]

        if self.feature_names is not None:

            names = self.feature_names

        else:

            names = [
                f"feature_{i}"
                for i in range(num_features)
            ]

        # --------------------------------------------------
        # Sort features
        # --------------------------------------------------

        sorted_indices = torch.argsort(
            importance,
            descending=True
        )

        results = []

        for index in sorted_indices[:top_k]:

            feature_index = index.item()

            results.append(
                {
                    "feature_index": feature_index,
                    "feature_name": names[
                        feature_index
                    ],
                    "importance": importance[
                        feature_index
                    ].item()
                }
            )

        return results

    # ======================================================
    # Edge Importance
    # ======================================================

    def get_edge_importance(
        self,
        explanation,
        edge_index,
        top_k=10
    ):
        """
        Extract the most important graph edges.
        """

        if explanation.edge_mask is None:

            return []

        edge_mask = (
            explanation.edge_mask
            .detach()
            .cpu()
        )

        edge_index_cpu = (
            edge_index.detach()
            .cpu()
        )

        sorted_indices = torch.argsort(
            edge_mask,
            descending=True
        )

        results = []

        for index in sorted_indices[:top_k]:

            edge_index_position = (
                index.item()
            )

            source_node = (
                edge_index_cpu[
                    0,
                    edge_index_position
                ].item()
            )

            target_node = (
                edge_index_cpu[
                    1,
                    edge_index_position
                ].item()
            )

            results.append(
                {
                    "source_node": source_node,
                    "target_node": target_node,
                    "importance": edge_mask[
                        edge_index_position
                    ].item()
                }
            )

        return results

    # ======================================================
    # Important Neighbors
    # ======================================================

    def get_important_neighbors(
        self,
        explanation,
        edge_index,
        node_index,
        top_k=10
    ):
        """
        Find important neighboring nodes connected
        to the target transaction.
        """

        if explanation.edge_mask is None:

            return []

        edge_mask = (
            explanation.edge_mask
            .detach()
            .cpu()
        )

        edge_index_cpu = (
            edge_index.detach()
            .cpu()
        )

        neighbors = []

        for edge_position in range(
            edge_index_cpu.shape[1]
        ):

            source = (
                edge_index_cpu[
                    0,
                    edge_position
                ].item()
            )

            target = (
                edge_index_cpu[
                    1,
                    edge_position
                ].item()
            )

            importance = (
                edge_mask[
                    edge_position
                ].item()
            )

            # --------------------------------------------------
            # Check whether target node is involved
            # --------------------------------------------------

            if source == node_index:

                neighbors.append(
                    {
                        "neighbor_node": target,
                        "importance": importance
                    }
                )

            elif target == node_index:

                neighbors.append(
                    {
                        "neighbor_node": source,
                        "importance": importance
                    }
                )

        # --------------------------------------------------
        # Sort by importance
        # --------------------------------------------------

        neighbors.sort(
            key=lambda item: item["importance"],
            reverse=True
        )

        return neighbors[:top_k]

    # ======================================================
    # Generate Full Explanation
    # ======================================================

    def generate_explanation(
        self,
        x,
        edge_index,
        node_index,
        top_k=10
    ):
        """
        Generate a complete explanation for one node.

        Returns
        -------
        dict
            Prediction + feature + edge explanation.
        """

        # --------------------------------------------------
        # Prediction
        # --------------------------------------------------

        prediction = self.get_prediction(
            x=x,
            edge_index=edge_index,
            node_index=node_index
        )

        # --------------------------------------------------
        # Generate GNN Explanation
        # --------------------------------------------------

        explanation = self.explain_node(
            x=x,
            edge_index=edge_index,
            node_index=node_index
        )

        # --------------------------------------------------
        # Feature Importance
        # --------------------------------------------------

        feature_importance = (
            self.get_feature_importance(
                explanation,
                top_k=top_k
            )
        )

        # --------------------------------------------------
        # Edge Importance
        # --------------------------------------------------

        edge_importance = (
            self.get_edge_importance(
                explanation,
                edge_index,
                top_k=top_k
            )
        )

        # --------------------------------------------------
        # Important Neighbors
        # --------------------------------------------------

        important_neighbors = (
            self.get_important_neighbors(
                explanation,
                edge_index,
                node_index,
                top_k=top_k
            )
        )

        # --------------------------------------------------
        # Final Result
        # --------------------------------------------------

        result = {
            "prediction": prediction,
            "feature_importance": feature_importance,
            "edge_importance": edge_importance,
            "important_neighbors": important_neighbors,
            "explanation_object": explanation
        }

        return result


# ==========================================================
# Print Explanation
# ==========================================================

def print_explanation(
    result
):
    """
    Print explanation in a human-readable format.
    """

    prediction = result["prediction"]

    print("\n")
    print("=" * 70)
    print("GNN FRAUD EXPLANATION")
    print("=" * 70)

    print(
        f"\nNode Index: "
        f"{prediction['node_index']}"
    )

    print(
        f"Prediction: "
        f"{prediction['label']}"
    )

    print(
        f"Non-Fraud Probability: "
        f"{prediction['non_fraud_probability']:.4f}"
    )

    print(
        f"Fraud Probability: "
        f"{prediction['fraud_probability']:.4f}"
    )

    # ------------------------------------------------------
    # Feature Importance
    # ------------------------------------------------------

    print("\nTop Important Features")
    print("-" * 50)

    for item in result[
        "feature_importance"
    ]:

        print(
            f"{item['feature_name']:<25} "
            f"{item['importance']:.4f}"
        )

    # ------------------------------------------------------
    # Edge Importance
    # ------------------------------------------------------

    print("\nTop Important Edges")
    print("-" * 50)

    for item in result[
        "edge_importance"
    ]:

        print(
            f"{item['source_node']} "
            f"<-> "
            f"{item['target_node']} "
            f"| Importance: "
            f"{item['importance']:.4f}"
        )

    # ------------------------------------------------------
    # Important Neighbors
    # ------------------------------------------------------

    print("\nImportant Neighboring Transactions")
    print("-" * 50)

    for item in result[
        "important_neighbors"
    ]:

        print(
            f"Neighbor Node: "
            f"{item['neighbor_node']} "
            f"| Importance: "
            f"{item['importance']:.4f}"
        )

    print("\n" + "=" * 70)


# ==========================================================
# Dummy Graph
# ==========================================================

def create_dummy_data(
    input_dim=16
):
    """
    Create a dummy graph for testing.
    """

    num_nodes = 20
    num_edges = 50

    x = torch.randn(
        num_nodes,
        input_dim
    )

    edge_index = torch.randint(
        0,
        num_nodes,
        (2, num_edges)
    )

    return (
        x.to(DEVICE),
        edge_index.to(DEVICE)
    )


# ==========================================================
# Main
# ==========================================================

def main():

    print("=" * 70)
    print("GNN EXPLAINABILITY TEST")
    print("=" * 70)

    print(
        f"\nDevice: {DEVICE}"
    )

    # ------------------------------------------------------
    # Import GAT Model
    # ------------------------------------------------------

    from models.gat_model import (
        GATFraudDetector
    )

    # ------------------------------------------------------
    # Configuration
    # ------------------------------------------------------

    input_dim = 16

    model = GATFraudDetector(
        input_dim=input_dim,
        hidden_dim=64,
        output_dim=2,
        heads=4,
        dropout=0.3
    )

    model = model.to(DEVICE)

    model.eval()

    # ------------------------------------------------------
    # Dummy Graph
    # ------------------------------------------------------

    x, edge_index = create_dummy_data(
        input_dim=input_dim
    )

    # ------------------------------------------------------
    # Feature Names
    # ------------------------------------------------------

    feature_names = [
        f"feature_{i}"
        for i in range(input_dim)
    ]

    # ------------------------------------------------------
    # Create Explainer
    # ------------------------------------------------------

    explainer = FraudGNNExplainer(
        model=model,
        feature_names=feature_names
    )

    # ------------------------------------------------------
    # Target Node
    # ------------------------------------------------------

    node_index = 0

    # ------------------------------------------------------
    # Generate Explanation
    # ------------------------------------------------------

    result = explainer.generate_explanation(
        x=x,
        edge_index=edge_index,
        node_index=node_index,
        top_k=5
    )

    # ------------------------------------------------------
    # Print Explanation
    # ------------------------------------------------------

    print_explanation(
        result
    )

    print(
        "\nGNN explanation test completed successfully."
    )


# ==========================================================
# Run Main
# ==========================================================

if __name__ == "__main__":
    main()