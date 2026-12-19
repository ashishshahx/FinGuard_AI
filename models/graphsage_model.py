"""
GraphSAGE Model for Fraud Detection

This module defines a GraphSAGE model
for transaction-level fraud detection.

Input:
    - Node features
    - Graph edge connections

Output:
    - Fraud / Non-Fraud logits for each transaction node

Architecture:

    Input Features
          ↓
    GraphSAGE Layer 1
          ↓
         ReLU
          ↓
       Dropout
          ↓
    GraphSAGE Layer 2
          ↓
         ReLU
          ↓
       Dropout
          ↓
     Linear Layer
          ↓
    Fraud Logits
"""

import torch
import torch.nn as nn
import torch.nn.functional as F

from torch_geometric.nn import SAGEConv


class GraphSAGEFraudDetector(nn.Module):
    """
    GraphSAGE model for transaction-level fraud detection.

    Parameters
    ----------
    input_dim : int
        Number of features for each transaction node.

    hidden_dim : int
        Number of hidden features used by GraphSAGE layers.

    output_dim : int
        Number of output classes.

        For binary fraud classification:
            2 -> Non-Fraud and Fraud

    dropout : float
        Dropout probability used for regularization.
    """

    def __init__(
        self,
        input_dim,
        hidden_dim=64,
        output_dim=2,
        dropout=0.3
    ):
        super().__init__()

        # Store model configuration
        self.input_dim = input_dim
        self.hidden_dim = hidden_dim
        self.output_dim = output_dim
        self.dropout = dropout

        # --------------------------------------------------
        # First GraphSAGE Layer
        # --------------------------------------------------

        self.sage1 = SAGEConv(
            in_channels=input_dim,
            out_channels=hidden_dim
        )

        # --------------------------------------------------
        # Second GraphSAGE Layer
        # --------------------------------------------------

        self.sage2 = SAGEConv(
            in_channels=hidden_dim,
            out_channels=hidden_dim
        )

        # --------------------------------------------------
        # Final Classification Layer
        # --------------------------------------------------

        self.classifier = nn.Linear(
            hidden_dim,
            output_dim
        )

    def forward(self, x, edge_index):
        """
        Forward pass of the GraphSAGE model.

        Parameters
        ----------
        x : torch.Tensor
            Node feature matrix.

            Shape:
                [num_nodes, input_dim]

        edge_index : torch.Tensor
            Graph connectivity information.

            Shape:
                [2, num_edges]

        Returns
        -------
        torch.Tensor
            Classification logits.

            Shape:
                [num_nodes, output_dim]
        """

        # --------------------------------------------------
        # First GraphSAGE Layer
        # --------------------------------------------------

        x = self.sage1(
            x,
            edge_index
        )

        # Activation function
        x = F.relu(x)

        # Dropout
        x = F.dropout(
            x,
            p=self.dropout,
            training=self.training
        )

        # --------------------------------------------------
        # Second GraphSAGE Layer
        # --------------------------------------------------

        x = self.sage2(
            x,
            edge_index
        )

        # Activation function
        x = F.relu(x)

        # Dropout
        x = F.dropout(
            x,
            p=self.dropout,
            training=self.training
        )

        # --------------------------------------------------
        # Final Classification
        # --------------------------------------------------

        logits = self.classifier(x)

        return logits


def create_graphsage_model(
    input_dim,
    hidden_dim=64,
    output_dim=2,
    dropout=0.3
):
    """
    Create and return a GraphSAGE fraud detection model.
    """

    model = GraphSAGEFraudDetector(
        input_dim=input_dim,
        hidden_dim=hidden_dim,
        output_dim=output_dim,
        dropout=dropout
    )

    return model


def count_parameters(model):
    """
    Count the number of trainable parameters
    in the GraphSAGE model.
    """

    return sum(
        parameter.numel()
        for parameter in model.parameters()
        if parameter.requires_grad
    )


# ==========================================================
# Test the GraphSAGE Model
# ==========================================================

if __name__ == "__main__":

    print("=" * 60)
    print("GraphSAGE Fraud Detection Model Test")
    print("=" * 60)

    # ------------------------------------------------------
    # Model Configuration
    # ------------------------------------------------------

    input_dim = 16
    hidden_dim = 64
    output_dim = 2
    dropout = 0.3

    # ------------------------------------------------------
    # Create Model
    # ------------------------------------------------------

    model = create_graphsage_model(
        input_dim=input_dim,
        hidden_dim=hidden_dim,
        output_dim=output_dim,
        dropout=dropout
    )

    print("\nModel:")
    print(model)

    # ------------------------------------------------------
    # Count Trainable Parameters
    # ------------------------------------------------------

    total_parameters = count_parameters(model)

    print("\nTrainable Parameters:")
    print(total_parameters)

    # ------------------------------------------------------
    # Create Dummy Graph
    # ------------------------------------------------------

    num_nodes = 10
    num_edges = 20

    # Dummy node features
    x = torch.randn(
        num_nodes,
        input_dim
    )

    # Dummy graph connections
    edge_index = torch.randint(
        0,
        num_nodes,
        (2, num_edges)
    )

    # ------------------------------------------------------
    # Evaluation Mode
    # ------------------------------------------------------

    model.eval()

    with torch.no_grad():

        output = model(
            x,
            edge_index
        )

    # ------------------------------------------------------
    # Display Results
    # ------------------------------------------------------

    print("\nInput shape:")
    print(x.shape)

    print("\nEdge index shape:")
    print(edge_index.shape)

    print("\nOutput shape:")
    print(output.shape)

    print("\nOutput:")
    print(output)

    print("\nGraphSAGE model test completed successfully.")