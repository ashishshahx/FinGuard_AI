"""
===============================================================================
File Name   : graph_utils.py
Project     : FinGuard AI

Purpose:
    Provide utility functions for analyzing, validating and working
    with the transaction graph created by graph_builder.py.

Main Responsibilities:
    1. Validate the graph.
    2. Calculate graph statistics.
    3. Analyze fraud and non-fraud nodes.
    4. Calculate node degrees.
    5. Find highly connected transactions.
    6. Find connected components.
    7. Find suspicious/fraud-related subgraphs.
    8. Extract a local neighborhood around a transaction.
    9. Prepare basic graph information for visualization.
    10. Save and load graphs.

Important:
    This file DOES NOT:
        - Build the original graph from CSV.
        - Train GNN models.
        - Perform XAI.
        - Make final fraud predictions.

    Graph construction belongs to:
        graph_builder.py

    Visualization belongs to:
        graph_visualizer.py
===============================================================================
"""

from pathlib import Path
from typing import Dict, List, Optional, Tuple

import logging
import pickle

import networkx as nx
import pandas as pd


# =============================================================================
# LOGGING CONFIGURATION
# =============================================================================

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(message)s"
)

logger = logging.getLogger(__name__)


# =============================================================================
# GRAPH UTILS CLASS
# =============================================================================

class GraphUtils:
    """
    Utility class for analyzing and managing transaction graphs.

    The graph is expected to be a NetworkX graph where:

        Node
        ----
        Represents a transaction.

        Node attributes
        ---------------
        TransactionID
        node_type
        isFraud

        Edge
        ----
        Represents a relationship between two transactions.

        Edge attributes
        ---------------
        relationship_count
        shared_entities
    """

    # =========================================================================
    # INITIALIZATION
    # =========================================================================

    def __init__(
        self,
        graph: nx.Graph
    ) -> None:

        """
        Initialize GraphUtils.

        Parameters
        ----------
        graph : nx.Graph
            NetworkX transaction graph.
        """

        self.graph = graph

        self.validate_graph()

        logger.info(
            "GraphUtils initialized successfully."
        )

    # =========================================================================
    # GRAPH VALIDATION
    # =========================================================================

    def validate_graph(self) -> None:
        """
        Validate the basic structure of the graph.

        Checks:
            1. Graph is not None.
            2. Graph contains nodes.
            3. Nodes contain required fraud information.
        """

        # ---------------------------------------------------------------------
        # Check graph object
        # ---------------------------------------------------------------------

        if self.graph is None:

            raise ValueError(
                "Graph cannot be None."
            )

        # ---------------------------------------------------------------------
        # Check whether graph contains nodes
        # ---------------------------------------------------------------------

        if self.graph.number_of_nodes() == 0:

            raise ValueError(
                "Graph does not contain any nodes."
            )

        # ---------------------------------------------------------------------
        # Check required node attributes
        # ---------------------------------------------------------------------

        missing_fraud_attribute = []

        for node, attributes in self.graph.nodes(
            data=True
        ):

            if "isFraud" not in attributes:

                missing_fraud_attribute.append(
                    node
                )

        if missing_fraud_attribute:

            logger.warning(
                "%d nodes do not contain 'isFraud' attribute.",
                len(missing_fraud_attribute)
            )

        logger.info(
            "Graph validation completed."
        )

    # =========================================================================
    # BASIC GRAPH STATISTICS
    # =========================================================================

    def get_basic_statistics(self) -> Dict:
        """
        Return basic graph statistics.

        Returns
        -------
        dict
            Contains:

                nodes
                edges
                density
                connected_components
                average_degree
        """

        number_of_nodes = (
            self.graph.number_of_nodes()
        )

        number_of_edges = (
            self.graph.number_of_edges()
        )

        # ---------------------------------------------------------------------
        # Average degree
        #
        # Degree = number of edges connected to a node.
        # ---------------------------------------------------------------------

        if number_of_nodes > 0:

            average_degree = (
                sum(
                    degree
                    for _, degree
                    in self.graph.degree()
                )
                / number_of_nodes
            )

        else:

            average_degree = 0.0

        statistics = {

            "nodes":
                number_of_nodes,

            "edges":
                number_of_edges,

            "density":
                nx.density(self.graph),

            "connected_components":
                nx.number_connected_components(
                    self.graph
                ),

            "average_degree":
                round(
                    average_degree,
                    4
                )
        }

        return statistics

    # =========================================================================
    # FRAUD STATISTICS
    # =========================================================================

    def get_fraud_statistics(self) -> Dict:
        """
        Calculate fraud and non-fraud node statistics.

        Returns
        -------
        dict
            Fraud-related statistics.
        """

        fraud_nodes = 0

        non_fraud_nodes = 0

        unknown_nodes = 0

        # ---------------------------------------------------------------------
        # Iterate over graph nodes
        # ---------------------------------------------------------------------

        for node, attributes in self.graph.nodes(
            data=True
        ):

            fraud_label = attributes.get(
                "isFraud",
                None
            )

            if fraud_label == 1:

                fraud_nodes += 1

            elif fraud_label == 0:

                non_fraud_nodes += 1

            else:

                unknown_nodes += 1

        total_known = (
            fraud_nodes +
            non_fraud_nodes
        )

        if total_known > 0:

            fraud_rate = (
                fraud_nodes /
                total_known
            ) * 100

        else:

            fraud_rate = 0.0

        return {

            "fraud_nodes":
                fraud_nodes,

            "non_fraud_nodes":
                non_fraud_nodes,

            "unknown_nodes":
                unknown_nodes,

            "fraud_rate_percentage":
                round(
                    fraud_rate,
                    4
                )
        }

    # =========================================================================
    # NODE DEGREE ANALYSIS
    # =========================================================================

    def get_node_degrees(
        self
    ) -> pd.DataFrame:
        """
        Calculate degree information for every node.

        Degree tells us how many neighboring transactions
        are connected to a transaction.

        Returns
        -------
        pandas.DataFrame
            Node degree table.
        """

        records = []

        for node in self.graph.nodes():

            attributes = (
                self.graph.nodes[node]
            )

            degree = (
                self.graph.degree(node)
            )

            fraud_label = attributes.get(
                "isFraud",
                None
            )

            records.append({

                "TransactionID":
                    node,

                "Degree":
                    degree,

                "isFraud":
                    fraud_label
            })

        degree_df = pd.DataFrame(
            records
        )

        # ---------------------------------------------------------------------
        # Sort highly connected nodes first
        # ---------------------------------------------------------------------

        degree_df = degree_df.sort_values(
            by="Degree",
            ascending=False
        )

        degree_df = degree_df.reset_index(
            drop=True
        )

        return degree_df

    # =========================================================================
    # HIGHLY CONNECTED TRANSACTIONS
    # =========================================================================

    def get_high_degree_nodes(
        self,
        top_n: int = 20
    ) -> pd.DataFrame:
        """
        Return the most highly connected transactions.

        Parameters
        ----------
        top_n : int
            Number of transactions to return.

        Returns
        -------
        pandas.DataFrame
            Top highly connected transactions.
        """

        if top_n <= 0:

            raise ValueError(
                "top_n must be greater than 0."
            )

        degree_df = (
            self.get_node_degrees()
        )

        return degree_df.head(
            top_n
        )

    # =========================================================================
    # FRAUD HIGH-DEGREE NODES
    # =========================================================================

    def get_high_degree_fraud_nodes(
        self,
        top_n: int = 20
    ) -> pd.DataFrame:
        """
        Find highly connected fraudulent transactions.

        This can be useful for investigating potential
        fraud clusters or fraud rings.
        """

        degree_df = (
            self.get_node_degrees()
        )

        fraud_degree_df = degree_df[
            degree_df["isFraud"] == 1
        ]

        return fraud_degree_df.head(
            top_n
        )

    # =========================================================================
    # NEIGHBOR INFORMATION
    # =========================================================================

    def get_neighbors(
        self,
        transaction_id
    ) -> List:
        """
        Return transactions directly connected to
        a given transaction.

        Parameters
        ----------
        transaction_id
            Transaction node ID.

        Returns
        -------
        list
            Neighbor transaction IDs.
        """

        if transaction_id not in self.graph:

            raise KeyError(
                f"Transaction {transaction_id} "
                "does not exist in the graph."
            )

        return list(
            self.graph.neighbors(
                transaction_id
            )
        )

    # =========================================================================
    # LOCAL SUBGRAPH
    # =========================================================================

    def get_local_subgraph(
        self,
        transaction_id,
        radius: int = 1
    ) -> nx.Graph:
        """
        Extract a local neighborhood around a transaction.

        Parameters
        ----------
        transaction_id
            Starting transaction.

        radius : int
            Number of graph hops.

            radius=1
                Direct neighbors.

            radius=2
                Neighbors + neighbors of neighbors.

        Returns
        -------
        nx.Graph
            Local subgraph.
        """

        if transaction_id not in self.graph:

            raise KeyError(
                f"Transaction {transaction_id} "
                "does not exist in the graph."
            )

        if radius < 0:

            raise ValueError(
                "radius cannot be negative."
            )

        # ---------------------------------------------------------------------
        # Find nodes within specified distance
        # ---------------------------------------------------------------------

        nodes = nx.single_source_shortest_path_length(
            self.graph,
            transaction_id,
            cutoff=radius
        ).keys()

        # ---------------------------------------------------------------------
        # Create a subgraph
        # ---------------------------------------------------------------------

        local_graph = self.graph.subgraph(
            nodes
        ).copy()

        return local_graph

    # =========================================================================
    # CONNECTED COMPONENTS
    # =========================================================================

    def get_connected_components(
        self
    ) -> List[List]:
        """
        Find all connected components in the graph.

        A connected component is a group of nodes where
        each node is connected directly or indirectly
        to other nodes in that group.

        Returns
        -------
        list[list]
            List of connected components.
        """

        components = list(
            nx.connected_components(
                self.graph
            )
        )

        # ---------------------------------------------------------------------
        # Sort largest components first
        # ---------------------------------------------------------------------

        components.sort(
            key=len,
            reverse=True
        )

        return components

    # =========================================================================
    # COMPONENT SUMMARY
    # =========================================================================

    def get_component_summary(
        self
    ) -> pd.DataFrame:
        """
        Create a summary of connected components.

        Returns
        -------
        pandas.DataFrame
            Component-level statistics.
        """

        components = (
            self.get_connected_components()
        )

        records = []

        for component_id, component_nodes in enumerate(
            components,
            start=1
        ):

            fraud_count = 0

            non_fraud_count = 0

            for node in component_nodes:

                fraud_label = (
                    self.graph.nodes[node]
                    .get("isFraud", None)
                )

                if fraud_label == 1:

                    fraud_count += 1

                elif fraud_label == 0:

                    non_fraud_count += 1

            total_nodes = len(
                component_nodes
            )

            if total_nodes > 0:

                fraud_rate = (
                    fraud_count /
                    total_nodes
                ) * 100

            else:

                fraud_rate = 0.0

            records.append({

                "Component_ID":
                    component_id,

                "Nodes":
                    total_nodes,

                "Edges":
                    self.graph.subgraph(
                        component_nodes
                    ).number_of_edges(),

                "Fraud_Nodes":
                    fraud_count,

                "Non_Fraud_Nodes":
                    non_fraud_count,

                "Fraud_Rate":
                    round(
                        fraud_rate,
                        4
                    )
            })

        return pd.DataFrame(
            records
        )

    # =========================================================================
    # FRAUD COMPONENTS
    # =========================================================================

    def get_suspicious_components(
        self,
        minimum_fraud_nodes: int = 1
    ) -> List[List]:
        """
        Find connected components containing
        at least a specified number of fraud nodes.

        Parameters
        ----------
        minimum_fraud_nodes : int
            Minimum number of fraud nodes required.

        Returns
        -------
        list[list]
            Suspicious connected components.
        """

        if minimum_fraud_nodes < 1:

            raise ValueError(
                "minimum_fraud_nodes must be >= 1."
            )

        suspicious_components = []

        components = (
            self.get_connected_components()
        )

        for component in components:

            fraud_count = 0

            for node in component:

                fraud_label = (
                    self.graph.nodes[node]
                    .get("isFraud", None)
                )

                if fraud_label == 1:

                    fraud_count += 1

            if fraud_count >= minimum_fraud_nodes:

                suspicious_components.append(
                    component
                )

        return suspicious_components

    # =========================================================================
    # EDGE RELATIONSHIP ANALYSIS
    # =========================================================================

    def get_edge_relationships(
        self
    ) -> pd.DataFrame:
        """
        Convert graph edges into a DataFrame.

        Useful for understanding why two transactions
        are connected.

        Returns
        -------
        pandas.DataFrame
            Edge relationship information.
        """

        records = []

        for source, target, attributes in (
            self.graph.edges(
                data=True
            )
        ):

            records.append({

                "Source":
                    source,

                "Target":
                    target,

                "Relationship_Count":
                    attributes.get(
                        "relationship_count",
                        0
                    ),

                "Shared_Entities":
                    attributes.get(
                        "shared_entities",
                        []
                    )
            })

        return pd.DataFrame(
            records
        )

    # =========================================================================
    # STRONG RELATIONSHIPS
    # =========================================================================

    def get_strong_relationships(
        self,
        minimum_relationship_count: int = 2
    ) -> pd.DataFrame:
        """
        Find edges where transactions share multiple
        relationship attributes.

        Example:

            Same card
            +
            Same device

        would create a stronger relationship than
        sharing only one attribute.

        Parameters
        ----------
        minimum_relationship_count : int
            Minimum number of shared relationships.

        Returns
        -------
        pandas.DataFrame
            Strong transaction relationships.
        """

        if minimum_relationship_count < 1:

            raise ValueError(
                "minimum_relationship_count "
                "must be >= 1."
            )

        edge_df = (
            self.get_edge_relationships()
        )

        if edge_df.empty:

            return edge_df

        strong_edges = edge_df[
            edge_df["Relationship_Count"]
            >= minimum_relationship_count
        ]

        return strong_edges.reset_index(
            drop=True
        )

    # =========================================================================
    # FRAUD NEIGHBOR ANALYSIS
    # =========================================================================

    def get_fraud_neighbor_count(
        self
    ) -> pd.DataFrame:
        """
        Calculate how many fraudulent neighbors
        each transaction has.

        This can be useful for fraud-ring analysis.

        Returns
        -------
        pandas.DataFrame
            Transaction-level fraud neighbor information.
        """

        records = []

        for node in self.graph.nodes():

            neighbors = list(
                self.graph.neighbors(
                    node
                )
            )

            fraud_neighbors = 0

            for neighbor in neighbors:

                fraud_label = (
                    self.graph.nodes[neighbor]
                    .get("isFraud", 0)
                )

                if fraud_label == 1:

                    fraud_neighbors += 1

            current_label = (
                self.graph.nodes[node]
                .get("isFraud", None)
            )

            records.append({

                "TransactionID":
                    node,

                "isFraud":
                    current_label,

                "Total_Neighbors":
                    len(neighbors),

                "Fraud_Neighbors":
                    fraud_neighbors
            })

        result_df = pd.DataFrame(
            records
        )

        result_df = result_df.sort_values(
            by="Fraud_Neighbors",
            ascending=False
        )

        return result_df.reset_index(
            drop=True
        )

    # =========================================================================
    # GRAPH SUMMARY REPORT
    # =========================================================================

    def generate_report(self) -> Dict:
        """
        Generate a complete graph summary report.

        Returns
        -------
        dict
            Basic + fraud statistics.
        """

        report = {

            "graph_statistics":
                self.get_basic_statistics(),

            "fraud_statistics":
                self.get_fraud_statistics()
        }

        return report

    # =========================================================================
    # SAVE GRAPH
    # =========================================================================

    def save_graph(
        self,
        file_path: str = "outputs/graphs/fraud_graph.pkl"
    ) -> None:
        """
        Save the NetworkX graph to a pickle file.

        Parameters
        ----------
        file_path : str
            Destination path.
        """

        path = Path(
            file_path
        )

        # ---------------------------------------------------------------------
        # Create parent directory if necessary
        # ---------------------------------------------------------------------

        path.parent.mkdir(
            parents=True,
            exist_ok=True
        )

        # ---------------------------------------------------------------------
        # Save graph
        # ---------------------------------------------------------------------

        with open(
            path,
            "wb"
        ) as file:

            pickle.dump(
                self.graph,
                file
            )

        logger.info(
            "Graph saved successfully: %s",
            path
        )

    # =========================================================================
    # LOAD GRAPH
    # =========================================================================

    @staticmethod
    def load_graph(
        file_path: str
    ) -> nx.Graph:
        """
        Load a previously saved NetworkX graph.

        Parameters
        ----------
        file_path : str
            Location of saved graph.

        Returns
        -------
        nx.Graph
            Loaded graph.
        """

        path = Path(
            file_path
        )

        if not path.exists():

            raise FileNotFoundError(
                f"Graph file not found: {path}"
            )

        with open(
            path,
            "rb"
        ) as file:

            graph = pickle.load(
                file
            )

        logger.info(
            "Graph loaded successfully: %s",
            path
        )

        return graph


# =============================================================================
# TEST FUNCTION
# =============================================================================

def main():
    """
    Test GraphUtils with a small example graph.

    This function is for development/testing only.
    """

    # -------------------------------------------------------------------------
    # Create sample graph
    # -------------------------------------------------------------------------

    graph = nx.Graph()


    # -------------------------------------------------------------------------
    # Add sample transaction nodes
    # -------------------------------------------------------------------------

    graph.add_node(
        1001,
        node_type="transaction",
        isFraud=1
    )

    graph.add_node(
        1002,
        node_type="transaction",
        isFraud=1
    )

    graph.add_node(
        1003,
        node_type="transaction",
        isFraud=0
    )

    graph.add_node(
        1004,
        node_type="transaction",
        isFraud=0
    )

    graph.add_node(
        1005,
        node_type="transaction",
        isFraud=1
    )


    # -------------------------------------------------------------------------
    # Add sample relationships
    # -------------------------------------------------------------------------

    graph.add_edge(
        1001,
        1002,
        relationship_count=2,
        shared_entities=[
            "card1=1111",
            "DeviceInfo=Device_A"
        ]
    )

    graph.add_edge(
        1002,
        1003,
        relationship_count=1,
        shared_entities=[
            "addr1=10"
        ]
    )

    graph.add_edge(
        1003,
        1004,
        relationship_count=1,
        shared_entities=[
            "addr1=20"
        ]
    )

    graph.add_edge(
        1004,
        1005,
        relationship_count=2,
        shared_entities=[
            "card1=3333",
            "DeviceInfo=Device_C"
        ]
    )


    # -------------------------------------------------------------------------
    # Initialize utility class
    # -------------------------------------------------------------------------

    utils = GraphUtils(
        graph
    )


    # -------------------------------------------------------------------------
    # Basic statistics
    # -------------------------------------------------------------------------

    print("\n")
    print("=" * 70)
    print("BASIC GRAPH STATISTICS")
    print("=" * 70)

    print(
        utils.get_basic_statistics()
    )


    # -------------------------------------------------------------------------
    # Fraud statistics
    # -------------------------------------------------------------------------

    print("\n")
    print("=" * 70)
    print("FRAUD STATISTICS")
    print("=" * 70)

    print(
        utils.get_fraud_statistics()
    )


    # -------------------------------------------------------------------------
    # Node degrees
    # -------------------------------------------------------------------------

    print("\n")
    print("=" * 70)
    print("NODE DEGREE ANALYSIS")
    print("=" * 70)

    print(
        utils.get_node_degrees()
    )


    # -------------------------------------------------------------------------
    # High-degree nodes
    # -------------------------------------------------------------------------

    print("\n")
    print("=" * 70)
    print("HIGH-DEGREE TRANSACTIONS")
    print("=" * 70)

    print(
        utils.get_high_degree_nodes(
            top_n=5
        )
    )


    # -------------------------------------------------------------------------
    # Fraud high-degree nodes
    # -------------------------------------------------------------------------

    print("\n")
    print("=" * 70)
    print("HIGH-DEGREE FRAUD TRANSACTIONS")
    print("=" * 70)

    print(
        utils.get_high_degree_fraud_nodes(
            top_n=5
        )
    )


    # -------------------------------------------------------------------------
    # Neighbor analysis
    # -------------------------------------------------------------------------

    print("\n")
    print("=" * 70)
    print("NEIGHBORS OF TRANSACTION 1001")
    print("=" * 70)

    print(
        utils.get_neighbors(
            1001
        )
    )


    # -------------------------------------------------------------------------
    # Connected components
    # -------------------------------------------------------------------------

    print("\n")
    print("=" * 70)
    print("CONNECTED COMPONENTS")
    print("=" * 70)

    components = (
        utils.get_connected_components()
    )

    for index, component in enumerate(
        components,
        start=1
    ):

        print(
            f"Component {index}: {component}"
        )


    # -------------------------------------------------------------------------
    # Component summary
    # -------------------------------------------------------------------------

    print("\n")
    print("=" * 70)
    print("COMPONENT SUMMARY")
    print("=" * 70)

    print(
        utils.get_component_summary()
    )


    # -------------------------------------------------------------------------
    # Suspicious components
    # -------------------------------------------------------------------------

    print("\n")
    print("=" * 70)
    print("SUSPICIOUS COMPONENTS")
    print("=" * 70)

    suspicious = (
        utils.get_suspicious_components(
            minimum_fraud_nodes=1
        )
    )

    for component in suspicious:

        print(
            component
        )


    # -------------------------------------------------------------------------
    # Edge relationships
    # -------------------------------------------------------------------------

    print("\n")
    print("=" * 70)
    print("EDGE RELATIONSHIPS")
    print("=" * 70)

    print(
        utils.get_edge_relationships()
    )


    # -------------------------------------------------------------------------
    # Strong relationships
    # -------------------------------------------------------------------------

    print("\n")
    print("=" * 70)
    print("STRONG RELATIONSHIPS")
    print("=" * 70)

    print(
        utils.get_strong_relationships(
            minimum_relationship_count=2
        )
    )


    # -------------------------------------------------------------------------
    # Fraud neighbor count
    # -------------------------------------------------------------------------

    print("\n")
    print("=" * 70)
    print("FRAUD NEIGHBOR ANALYSIS")
    print("=" * 70)

    print(
        utils.get_fraud_neighbor_count()
    )


# =============================================================================
# PROGRAM ENTRY POINT
# =============================================================================

if __name__ == "__main__":

    main()