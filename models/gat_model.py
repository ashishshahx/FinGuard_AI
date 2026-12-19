"""
GAT Model for Fraud Detection

This module defines a Graph Attention Network (GAT)
for transaction-level fraud detection.

Input:
    - Node features
    - Graph edge connections

Output:
    - Fraud / Non-Fraud logits for each transaction node

Architecture:
    Input Features
          ↓
    GAT Layer 1
          ↓
       ELU
          ↓
       Dropout
          ↓
    GAT Layer 2
          ↓
       ELU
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

from torch_geometric.nn import GATConv


class GATFraudDetector(nn.Module):
    """
    Graph Attention Network for transaction-level fraud detection.

    Parameters
    ----------
    input_dim : int
        Number of features for each transaction node.

    hidden_dim : int
        Number of hidden features used by the GAT layers.

    output_dim : int
        Number of output classes.
        For binary fraud classification:
            2 -> Non-Fraud and Fraud

    heads : int
        Number of attention heads in the first GAT layer.

    dropout : float
        Dropout probability used for regularization.
    """

    def __init__(
        self,
        input_dim,
        hidden_dim=64,
        output_dim=2,
        heads=4,
        dropout=0.3
    ):
        super().__init__()

        self.input_dim = input_dim
        self.hidden_dim = hidden_dim
        self.output_dim = output_dim
        self.heads = heads
        self.dropout = dropout

        # ---------------------------------------------------------
        # First GAT Layer
        # ---------------------------------------------------------
        #
        # Each attention head produces hidden_dim features.
        #
        # Example:
        # hidden_dim = 64
        # heads = 4
        #
        # Output dimension:
        # 64 × 4 = 256
        #
        self.gat1 = GATConv(
            in_channels=input_dim,
            out_channels=hidden_dim,
            heads=heads,
            dropout=dropout,
            concat=True
        )

        # ---------------------------------------------------------
        # Second GAT Layer
        # ---------------------------------------------------------
        #
        # First layer output:
        # hidden_dim × heads
        #
        # Second layer combines these attention representations
        # and produces hidden_dim features.
        #
        self.gat2 = GATConv(
            in_channels=hidden_dim * heads,
            out_channels=hidden_dim,
            heads=1,
            dropout=dropout,
            concat=False
        )

        # ---------------------------------------------------------
        # Classification Layer
        # ---------------------------------------------------------
        #
        # hidden representation
        #        ↓
        # Linear layer
        #        ↓
        # 2 output logits
        #
        # Class 0 = Non-Fraud
        # Class 1 = Fraud
        #
        self.classifier = nn.Linear(
            hidden_dim,
            output_dim
        )

    def forward(self, x, edge_index):
        """
        Forward pass through the GAT model.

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
            Class logits for every transaction node.

            Shape:
                [num_nodes, output_dim]
        """

        # ---------------------------------------------------------
        # GAT Layer 1
        # ---------------------------------------------------------

        x = self.gat1(
            x,
            edge_index
        )

        # ELU activation
        x = F.elu(x)

        # Dropout
        x = F.dropout(
            x,
            p=self.dropout,
            training=self.training
        )

        # ---------------------------------------------------------
        # GAT Layer 2
        # ---------------------------------------------------------

        x = self.gat2(
            x,
            edge_index
        )

        # ELU activation
        x = F.elu(x)

        # Dropout
        x = F.dropout(
            x,
            p=self.dropout,
            training=self.training
        )

        # ---------------------------------------------------------
        # Classification
        # ---------------------------------------------------------

        logits = self.classifier(x)

        return logits


def create_gat_model(
    input_dim,
    hidden_dim=64,
    output_dim=2,
    heads=4,
    dropout=0.3
):
    """
    Create and return a GAT fraud detection model.

    This helper function keeps model creation simple
    for training and prediction scripts.
    """

    model = GATFraudDetector(
        input_dim=input_dim,
        hidden_dim=hidden_dim,
        output_dim=output_dim,
        heads=heads,
        dropout=dropout
    )

    return model


def count_parameters(model):
    """
    Count the total number of trainable parameters
    in the model.
    """

    return sum(
        parameter.numel()
        for parameter in model.parameters()
        if parameter.requires_grad
    )


# -------------------------------------------------------------
# Test the model
# -------------------------------------------------------------

if __name__ == "__main__":

    print("=" * 60)
    print("GAT Fraud Detection Model Test")
    print("=" * 60)

    # Example configuration
    input_dim = 16
    hidden_dim = 64
    output_dim = 2
    heads = 4
    dropout = 0.3

    # Create model
    model = create_gat_model(
        input_dim=input_dim,
        hidden_dim=hidden_dim,
        output_dim=output_dim,
        heads=heads,
        dropout=dropout
    )

    print("\nModel:")
    print(model)

    # Count parameters
    total_parameters = count_parameters(model)

    print("\nTrainable Parameters:")
    print(total_parameters)

    # ---------------------------------------------------------
    # Create dummy graph data
    # ---------------------------------------------------------

    num_nodes = 10
    num_edges = 20

    # Random node features
    x = torch.randn(
        num_nodes,
        input_dim
    )

    # Random graph connections
    edge_index = torch.randint(
        0,
        num_nodes,
        (2, num_edges)
    )

    # ---------------------------------------------------------
    # Forward pass
    # ---------------------------------------------------------

    model.eval()

    with torch.no_grad():

        output = model(
            x,
            edge_index
        )

    print("\nInput shape:")
    print(x.shape)

    print("\nEdge index shape:")
    print(edge_index.shape)

    print("\nOutput shape:")
    print(output.shape)

    print("\nOutput:")
    print(output)

    print("\nGAT model test completed successfully.")