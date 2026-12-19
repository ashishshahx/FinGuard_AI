"""
===============================================================================
File Name   : graph_builder.py
Project     : FinGuard AI

Purpose:
    Convert transaction data into a graph representation for
    Graph Neural Network (GNN) based fraud detection.

Main Responsibilities:
    1. Identify transaction records.
    2. Create transaction nodes.
    3. Create relationships between transactions.
    4. Use shared entities such as:
           - Card
           - Device
           - Address
    5. Store node features.
    6. Store fraud labels.
    7. Return a NetworkX graph.

Important:
    This file focuses on GRAPH CONSTRUCTION only.

    It does NOT:
        - Clean raw data
        - Train GNN models
        - Perform XAI
        - Make final fraud predictions

===============================================================================
"""

from pathlib import Path
import logging
from typing import List, Optional

import pandas as pd
import networkx as nx


# =============================================================================
# LOGGING CONFIGURATION
# =============================================================================

logging.basicConfig(
    level=logging.WARNING,
    format="%(asctime)s | %(levelname)s | %(message)s"
)

logger = logging.getLogger(__name__)
logger.setLevel(logging.WARNING)


# =============================================================================
# GRAPH BUILDER CLASS
# =============================================================================

class FraudGraphBuilder:
    """
    Build a transaction relationship graph for fraud detection.

    Graph Design
    ------------
    Each transaction is represented as a node.

    Two transaction nodes are connected when they share
    one or more selected entity attributes.

    Example:

        Transaction A ── Device X ── Transaction B

    Internally, the graph stores the relationship as:

        Transaction A ───────────── Transaction B

    The shared entity information is stored as edge attributes.
    """

    def __init__(
        self,
        relationship_columns: Optional[List[str]] = None
    ) -> None:

        """
        Initialize the graph builder.

        Parameters
        ----------
        relationship_columns : list[str], optional

            Columns that will be used to identify relationships
            between transactions.

            Example:
                ["card1", "DeviceInfo", "addr1"]

            If None is provided, the builder automatically checks
            for commonly available relationship columns.
        """

        # ---------------------------------------------------------------------
        # Default relationship columns
        # ---------------------------------------------------------------------

        if relationship_columns is None:

            relationship_columns = [
                "card1",
                "DeviceInfo",
                "addr1"
            ]

        self.relationship_columns = relationship_columns
        self.max_group_size = 30

        logger.info(
            "Graph builder initialized."
        )

        logger.info(
            "Relationship columns: %s",
            self.relationship_columns
        )


    # =========================================================================
    # VALIDATE INPUT DATA
    # =========================================================================

    @staticmethod
    def _validate_dataframe(
        df: pd.DataFrame
    ) -> None:

        """
        Validate the input DataFrame.

        The graph builder requires:

            TransactionID
            isFraud

        and at least one relationship column.
        """

        if df is None:

            raise ValueError(
                "Input DataFrame cannot be None."
            )


        if df.empty:

            raise ValueError(
                "Input DataFrame is empty."
            )


        # ---------------------------------------------------------------------
        # Required transaction identifier
        # ---------------------------------------------------------------------

        if "TransactionID" not in df.columns:

            raise ValueError(
                "Required column 'TransactionID' "
                "is missing from the dataset."
            )


        # ---------------------------------------------------------------------
        # Fraud target
        # ---------------------------------------------------------------------

        if "isFraud" not in df.columns:

            raise ValueError(
                "Required target column 'isFraud' "
                "is missing from the dataset."
            )


    # =========================================================================
    # FIND AVAILABLE RELATIONSHIP COLUMNS
    # =========================================================================

    def _get_available_relationship_columns(
        self,
        df: pd.DataFrame
    ) -> List[str]:

        """
        Find relationship columns that actually exist
        in the provided DataFrame.

        This is important because different versions or
        preprocessing stages may contain different columns.
        """

        available_columns = [
            column
            for column in self.relationship_columns
            if column in df.columns
        ]

        if not available_columns:

            raise ValueError(
                "None of the selected relationship columns "
                "were found in the dataset."
            )

        logger.info(
            "Available relationship columns: %s",
            available_columns
        )

        return available_columns


    # =========================================================================
    # ADD TRANSACTION NODES
    # =========================================================================

    @staticmethod
    def _add_transaction_nodes(
        graph: nx.Graph,
        df: pd.DataFrame
    ) -> None:

        """
        Add every transaction as a graph node.

        Node attributes include:

            TransactionID
            isFraud

        Other numerical features can be added later
        during feature engineering / PyTorch Geometric conversion.
        """

        for _, row in df.iterrows():

            transaction_id = row["TransactionID"]

            fraud_label = row["isFraud"]


            graph.add_node(
                transaction_id,

                node_type="transaction",

                isFraud=int(fraud_label)
            )


        logger.info(
            "Transaction nodes added: %d",
            graph.number_of_nodes()
        )


    # =========================================================================
    # CREATE EDGES USING SHARED ENTITIES
    # =========================================================================

    def _add_relationship_edges(
        self,
        graph: nx.Graph,
        df: pd.DataFrame,
        relationship_columns: List[str]
    ) -> None:

        """
        Create edges between transactions that share
        the same relationship entity.

        Example:

            Transaction 1001 -> card1 = 1234
            Transaction 1002 -> card1 = 1234

        Therefore:

            1001 <--------> 1002

        The edge stores:

            shared_entities
            relationship_count
        """

        # ---------------------------------------------------------------------
        # Process each relationship column independently
        # ---------------------------------------------------------------------

        for column in relationship_columns:

            logger.info(
                "Processing relationship column: %s",
                column
            )


            # -----------------------------------------------------------------
            # Group transactions having the same value
            # -----------------------------------------------------------------

            grouped = (
                df[
                    [
                        "TransactionID",
                        column
                    ]
                ]
                .dropna()
                .groupby(column)
            )


            # -----------------------------------------------------------------
            # Process each shared entity group
            # -----------------------------------------------------------------

            for entity_value, group in grouped:

                transaction_ids = (
                    group["TransactionID"]
                    .tolist()
                )


                # -------------------------------------------------------------
                # Ignore entities connected to only one transaction.
                #
                # One transaction alone cannot create a relationship.
                # -------------------------------------------------------------

                if len(transaction_ids) < 2:

                    continue

                # Large shared-entity groups become a star so the
                # graph does not explode into a complete clique.
                if len(transaction_ids) > self.max_group_size:
                    hub = transaction_ids[0]
                    for target in transaction_ids[1:self.max_group_size]:
                        self._add_or_update_edge(
                            graph,
                            hub,
                            target,
                            column,
                            entity_value,
                        )
                    continue

                for i in range(len(transaction_ids)):
                    for j in range(i + 1, len(transaction_ids)):
                        self._add_or_update_edge(
                            graph,
                            transaction_ids[i],
                            transaction_ids[j],
                            column,
                            entity_value,
                        )


        logger.info(
            "Relationship edges created: %d",
            graph.number_of_edges()
        )


    @staticmethod
    def _add_or_update_edge(
        graph: nx.Graph,
        source,
        target,
        column: str,
        entity_value,
    ) -> None:
        if graph.has_edge(source, target):
            graph[source][target]["relationship_count"] += 1
            graph[source][target]["shared_entities"].append(
                f"{column}={entity_value}"
            )
            return

        graph.add_edge(
            source,
            target,
            relationship_count=1,
            shared_entities=[f"{column}={entity_value}"],
        )

    # =========================================================================
    # BUILD GRAPH
    # =========================================================================

    def build_graph(
        self,
        df: pd.DataFrame
    ) -> nx.Graph:

        """
        Build and return the transaction graph.

        Parameters
        ----------
        df : pandas.DataFrame
            Cleaned/processed transaction dataset.

        Returns
        -------
        networkx.Graph
            Transaction relationship graph.
        """

        logger.info(
            "Starting graph construction..."
        )


        # ---------------------------------------------------------------------
        # Validate DataFrame
        # ---------------------------------------------------------------------

        self._validate_dataframe(df)


        # ---------------------------------------------------------------------
        # Find relationship columns
        # ---------------------------------------------------------------------

        available_columns = (
            self._get_available_relationship_columns(df)
        )


        # ---------------------------------------------------------------------
        # Create undirected graph
        # ---------------------------------------------------------------------

        graph = nx.Graph()


        # ---------------------------------------------------------------------
        # Add transaction nodes
        # ---------------------------------------------------------------------

        self._add_transaction_nodes(
            graph,
            df
        )


        # ---------------------------------------------------------------------
        # Add relationship edges
        # ---------------------------------------------------------------------

        self._add_relationship_edges(
            graph,
            df,
            available_columns
        )


        logger.info(
            "Graph construction completed."
        )


        logger.info(
            "Final Nodes: %d",
            graph.number_of_nodes()
        )


        logger.info(
            "Final Edges: %d",
            graph.number_of_edges()
        )


        return graph


    # =========================================================================
    # GRAPH STATISTICS
    # =========================================================================

    @staticmethod
    def graph_statistics(
        graph: nx.Graph
    ) -> dict:

        """
        Calculate basic graph statistics.

        Returns:
            Dictionary containing:

                nodes
                edges
                density
                connected_components
        """

        if graph is None:

            raise ValueError(
                "Graph cannot be None."
            )


        statistics = {

            "nodes":
                graph.number_of_nodes(),

            "edges":
                graph.number_of_edges(),

            "density":
                nx.density(graph),

            "connected_components":
                nx.number_connected_components(graph)
        }


        return statistics


    # =========================================================================
    # FRAUD NODE STATISTICS
    # =========================================================================

    @staticmethod
    def fraud_statistics(
        graph: nx.Graph
    ) -> dict:

        """
        Calculate fraud-related graph statistics.
        """

        fraud_nodes = 0

        non_fraud_nodes = 0


        for node, attributes in graph.nodes(
            data=True
        ):

            fraud_label = attributes.get(
                "isFraud",
                0
            )


            if fraud_label == 1:

                fraud_nodes += 1

            else:

                non_fraud_nodes += 1


        return {

            "fraud_nodes":
                fraud_nodes,

            "non_fraud_nodes":
                non_fraud_nodes
        }


# =============================================================================
# TEST / DEMONSTRATION
# =============================================================================

def main():

    """
    Test the FraudGraphBuilder using a small sample dataset.

    This function is only for testing.

    The actual project pipeline will later pass
    cleaned and feature-engineered data here.
    """

    # -------------------------------------------------------------------------
    # Sample transaction data
    # -------------------------------------------------------------------------

    sample_data = pd.DataFrame({

        "TransactionID": [
            1001,
            1002,
            1003,
            1004,
            1005
        ],

        "card1": [
            1111,
            1111,
            2222,
            3333,
            3333
        ],

        "DeviceInfo": [
            "Device_A",
            "Device_A",
            "Device_B",
            "Device_C",
            "Device_C"
        ],

        "addr1": [
            10,
            10,
            20,
            30,
            30
        ],

        "isFraud": [
            1,
            1,
            0,
            0,
            1
        ]
    })


    # -------------------------------------------------------------------------
    # Create graph builder
    # -------------------------------------------------------------------------

    builder = FraudGraphBuilder(

        relationship_columns=[
            "card1",
            "DeviceInfo",
            "addr1"
        ]
    )


    # -------------------------------------------------------------------------
    # Build graph
    # -------------------------------------------------------------------------

    graph = builder.build_graph(
        sample_data
    )


    # -------------------------------------------------------------------------
    # Display graph statistics
    # -------------------------------------------------------------------------

    statistics = (
        builder.graph_statistics(graph)
    )

    fraud_stats = (
        builder.fraud_statistics(graph)
    )


    print("\n")
    print("=" * 70)
    print("GRAPH STATISTICS")
    print("=" * 70)

    for key, value in statistics.items():

        print(
            f"{key}: {value}"
        )


    print("\n")
    print("=" * 70)
    print("FRAUD STATISTICS")
    print("=" * 70)

    for key, value in fraud_stats.items():

        print(
            f"{key}: {value}"
        )


    # -------------------------------------------------------------------------
    # Display nodes
    # -------------------------------------------------------------------------

    print("\n")
    print("=" * 70)
    print("GRAPH NODES")
    print("=" * 70)

    for node, attributes in graph.nodes(
        data=True
    ):

        print(
            node,
            attributes
        )


    # -------------------------------------------------------------------------
    # Display edges
    # -------------------------------------------------------------------------

    print("\n")
    print("=" * 70)
    print("GRAPH EDGES")
    print("=" * 70)

    for source, target, attributes in graph.edges(
        data=True
    ):

        print(
            source,
            "<---->",
            target,
            attributes
        )


# =============================================================================
# PROGRAM ENTRY POINT
# =============================================================================

if __name__ == "__main__":

    main()