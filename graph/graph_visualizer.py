"""
===============================================================================
File Name   : graph_visualizer.py
Project     : FinGuard AI

Purpose:
    Visualize the transaction graph created by graph_builder.py.

Main Responsibilities:
    1. Draw the complete transaction graph.
    2. Highlight fraud and non-fraud transactions.
    3. Visualize local neighborhoods.
    4. Visualize suspicious components.
    5. Display relationship information.
    6. Save graph visualizations as image files.
    7. Create graph summaries for investigation.

Important:
    This file DOES NOT:
        - Build the graph from CSV.
        - Clean data.
        - Train GNN models.
        - Perform XAI.

    Graph construction:
        graph_builder.py

    Graph analysis:
        graph_utils.py

    Graph visualization:
        graph_visualizer.py
===============================================================================
"""

from pathlib import Path
from typing import Optional, Tuple

import logging

import matplotlib.pyplot as plt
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
# GRAPH VISUALIZER CLASS
# =============================================================================

class FraudGraphVisualizer:
    """
    Visualize a transaction relationship graph.

    Expected graph structure:

        Node
        ----
        Transaction

        Node attributes:
            isFraud
            node_type

        Edge attributes:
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
        Initialize the graph visualizer.

        Parameters
        ----------
        graph : nx.Graph
            NetworkX transaction graph.
        """

        if graph is None:

            raise ValueError(
                "Graph cannot be None."
            )

        if graph.number_of_nodes() == 0:

            raise ValueError(
                "Graph does not contain any nodes."
            )

        self.graph = graph

        logger.info(
            "Graph visualizer initialized."
        )

        logger.info(
            "Nodes: %d | Edges: %d",
            graph.number_of_nodes(),
            graph.number_of_edges()
        )

    # =========================================================================
    # CREATE GRAPH LAYOUT
    # =========================================================================

    @staticmethod
    def create_layout(
        graph: nx.Graph,
        seed: int = 42
    ) -> dict:
        """
        Create a stable graph layout.

        Spring layout positions connected nodes closer together.

        Parameters
        ----------
        graph : nx.Graph
            Graph to visualize.

        seed : int
            Random seed for reproducible layout.

        Returns
        -------
        dict
            Node positions.
        """

        if graph.number_of_nodes() == 0:

            return {}

        positions = nx.spring_layout(
            graph,
            seed=seed
        )

        return positions

    # =========================================================================
    # GET NODE TYPES
    # =========================================================================

    def get_node_groups(
        self
    ) -> Tuple[list, list]:

        """
        Separate graph nodes into fraud and non-fraud groups.

        Returns
        -------
        tuple
            (fraud_nodes, non_fraud_nodes)
        """

        fraud_nodes = []

        non_fraud_nodes = []

        for node, attributes in self.graph.nodes(
            data=True
        ):

            fraud_label = attributes.get(
                "isFraud",
                0
            )

            if fraud_label == 1:

                fraud_nodes.append(
                    node
                )

            else:

                non_fraud_nodes.append(
                    node
                )

        return (
            fraud_nodes,
            non_fraud_nodes
        )

    # =========================================================================
    # DRAW COMPLETE GRAPH
    # =========================================================================

    def draw_graph(
        self,
        figsize: Tuple[int, int] = (14, 10),
        node_size: int = 300,
        with_labels: bool = False,
        save_path: Optional[str] = None,
        title: str = "Transaction Relationship Graph"
    ) -> None:

        """
        Draw the complete transaction graph.

        Fraud nodes and non-fraud nodes are displayed separately.

        Parameters
        ----------
        figsize : tuple
            Figure size.

        node_size : int
            Size of graph nodes.

        with_labels : bool
            Whether TransactionID labels should be displayed.

        save_path : str, optional
            File path where the figure should be saved.

        title : str
            Figure title.
        """

        logger.info(
            "Creating complete graph visualization..."
        )

        # ---------------------------------------------------------------------
        # Create layout
        # ---------------------------------------------------------------------

        positions = self.create_layout(
            self.graph
        )

        # ---------------------------------------------------------------------
        # Separate fraud/non-fraud nodes
        # ---------------------------------------------------------------------

        fraud_nodes, non_fraud_nodes = (
            self.get_node_groups()
        )

        # ---------------------------------------------------------------------
        # Create figure
        # ---------------------------------------------------------------------

        plt.figure(
            figsize=figsize
        )

        # ---------------------------------------------------------------------
        # Draw edges first
        # ---------------------------------------------------------------------

        nx.draw_networkx_edges(
            self.graph,
            positions,
            alpha=0.30
        )

        # ---------------------------------------------------------------------
        # Draw non-fraud nodes
        # ---------------------------------------------------------------------

        nx.draw_networkx_nodes(
            self.graph,
            positions,
            nodelist=non_fraud_nodes,
            node_size=node_size
        )

        # ---------------------------------------------------------------------
        # Draw fraud nodes
        # ---------------------------------------------------------------------

        nx.draw_networkx_nodes(
            self.graph,
            positions,
            nodelist=fraud_nodes,
            node_size=node_size,
            node_shape="s"
        )

        # ---------------------------------------------------------------------
        # Optional node labels
        # ---------------------------------------------------------------------

        if with_labels:

            nx.draw_networkx_labels(
                self.graph,
                positions,
                font_size=8
            )

        # ---------------------------------------------------------------------
        # Title
        # ---------------------------------------------------------------------

        plt.title(
            title,
            fontsize=16
        )

        plt.axis(
            "off"
        )

        plt.tight_layout()

        # ---------------------------------------------------------------------
        # Save figure if path provided
        # ---------------------------------------------------------------------

        if save_path is not None:

            self._save_figure(
                save_path
            )

        plt.show()

        plt.close()

        logger.info(
            "Graph visualization completed."
        )

    # =========================================================================
    # DRAW LOCAL SUBGRAPH
    # =========================================================================

    def draw_local_subgraph(
        self,
        transaction_id,
        radius: int = 1,
        figsize: Tuple[int, int] = (12, 9),
        node_size: int = 500,
        with_labels: bool = True,
        save_path: Optional[str] = None
    ) -> None:

        """
        Visualize the neighborhood around one transaction.

        Parameters
        ----------
        transaction_id
            Starting transaction.

        radius : int
            Number of graph hops to include.

        figsize : tuple
            Figure size.

        node_size : int
            Node size.

        with_labels : bool
            Show TransactionID labels.

        save_path : str, optional
            Save visualization to this location.
        """

        if transaction_id not in self.graph:

            raise KeyError(
                f"Transaction {transaction_id} "
                "does not exist in graph."
            )

        if radius < 0:

            raise ValueError(
                "radius cannot be negative."
            )

        # ---------------------------------------------------------------------
        # Find local nodes
        # ---------------------------------------------------------------------

        local_nodes = nx.single_source_shortest_path_length(
            self.graph,
            transaction_id,
            cutoff=radius
        ).keys()

        # ---------------------------------------------------------------------
        # Create local subgraph
        # ---------------------------------------------------------------------

        local_graph = self.graph.subgraph(
            local_nodes
        ).copy()

        # ---------------------------------------------------------------------
        # Create layout
        # ---------------------------------------------------------------------

        positions = self.create_layout(
            local_graph
        )

        # ---------------------------------------------------------------------
        # Separate fraud/non-fraud
        # ---------------------------------------------------------------------

        fraud_nodes = []

        non_fraud_nodes = []

        for node, attributes in local_graph.nodes(
            data=True
        ):

            if attributes.get(
                "isFraud",
                0
            ) == 1:

                fraud_nodes.append(
                    node
                )

            else:

                non_fraud_nodes.append(
                    node
                )

        # ---------------------------------------------------------------------
        # Create figure
        # ---------------------------------------------------------------------

        plt.figure(
            figsize=figsize
        )

        # ---------------------------------------------------------------------
        # Draw edges
        # ---------------------------------------------------------------------

        nx.draw_networkx_edges(
            local_graph,
            positions,
            alpha=0.40
        )

        # ---------------------------------------------------------------------
        # Draw non-fraud nodes
        # ---------------------------------------------------------------------

        nx.draw_networkx_nodes(
            local_graph,
            positions,
            nodelist=non_fraud_nodes,
            node_size=node_size
        )

        # ---------------------------------------------------------------------
        # Draw fraud nodes
        # ---------------------------------------------------------------------

        nx.draw_networkx_nodes(
            local_graph,
            positions,
            nodelist=fraud_nodes,
            node_size=node_size,
            node_shape="s"
        )

        # ---------------------------------------------------------------------
        # Highlight selected transaction
        # ---------------------------------------------------------------------

        nx.draw_networkx_nodes(
            local_graph,
            positions,
            nodelist=[transaction_id],
            node_size=node_size * 2,
            node_shape="*"
        )

        # ---------------------------------------------------------------------
        # Labels
        # ---------------------------------------------------------------------

        if with_labels:

            nx.draw_networkx_labels(
                local_graph,
                positions,
                font_size=9
            )

        plt.title(
            f"Local Transaction Neighborhood: "
            f"{transaction_id}"
        )

        plt.axis(
            "off"
        )

        plt.tight_layout()

        if save_path is not None:

            self._save_figure(
                save_path
            )

        plt.show()

        plt.close()

        logger.info(
            "Local subgraph visualization completed."
        )

    # =========================================================================
    # DRAW CONNECTED COMPONENT
    # =========================================================================

    def draw_component(
        self,
        component_nodes,
        figsize: Tuple[int, int] = (12, 9),
        node_size: int = 500,
        with_labels: bool = True,
        save_path: Optional[str] = None
    ) -> None:

        """
        Draw a specific connected component.

        Parameters
        ----------
        component_nodes : iterable
            Nodes belonging to the component.

        figsize : tuple
            Figure size.

        node_size : int
            Node size.

        with_labels : bool
            Show node labels.

        save_path : str, optional
            Save visualization.
        """

        component_nodes = list(
            component_nodes
        )

        if not component_nodes:

            raise ValueError(
                "Component contains no nodes."
            )

        # ---------------------------------------------------------------------
        # Create subgraph
        # ---------------------------------------------------------------------

        component_graph = (
            self.graph.subgraph(
                component_nodes
            ).copy()
        )

        # ---------------------------------------------------------------------
        # Layout
        # ---------------------------------------------------------------------

        positions = self.create_layout(
            component_graph
        )

        # ---------------------------------------------------------------------
        # Separate fraud nodes
        # ---------------------------------------------------------------------

        fraud_nodes = []

        non_fraud_nodes = []

        for node, attributes in (
            component_graph.nodes(
                data=True
            )
        ):

            if attributes.get(
                "isFraud",
                0
            ) == 1:

                fraud_nodes.append(
                    node
                )

            else:

                non_fraud_nodes.append(
                    node
                )

        # ---------------------------------------------------------------------
        # Plot
        # ---------------------------------------------------------------------

        plt.figure(
            figsize=figsize
        )

        nx.draw_networkx_edges(
            component_graph,
            positions,
            alpha=0.40
        )

        nx.draw_networkx_nodes(
            component_graph,
            positions,
            nodelist=non_fraud_nodes,
            node_size=node_size
        )

        nx.draw_networkx_nodes(
            component_graph,
            positions,
            nodelist=fraud_nodes,
            node_size=node_size,
            node_shape="s"
        )

        if with_labels:

            nx.draw_networkx_labels(
                component_graph,
                positions,
                font_size=9
            )

        plt.title(
            "Connected Transaction Component"
        )

        plt.axis(
            "off"
        )

        plt.tight_layout()

        if save_path is not None:

            self._save_figure(
                save_path
            )

        plt.show()

        plt.close()

    # =========================================================================
    # DRAW EDGE LABELS
    # =========================================================================

    def draw_relationship_graph(
        self,
        figsize: Tuple[int, int] = (14, 10),
        node_size: int = 500,
        with_labels: bool = True,
        show_edge_labels: bool = True,
        save_path: Optional[str] = None
    ) -> None:

        """
        Draw graph with relationship information on edges.

        Example edge label:

            2

        means the two transactions share two
        relationship attributes.
        """

        positions = self.create_layout(
            self.graph
        )

        fraud_nodes, non_fraud_nodes = (
            self.get_node_groups()
        )

        plt.figure(
            figsize=figsize
        )

        # ---------------------------------------------------------------------
        # Draw edges
        # ---------------------------------------------------------------------

        nx.draw_networkx_edges(
            self.graph,
            positions,
            alpha=0.40
        )

        # ---------------------------------------------------------------------
        # Draw nodes
        # ---------------------------------------------------------------------

        nx.draw_networkx_nodes(
            self.graph,
            positions,
            nodelist=non_fraud_nodes,
            node_size=node_size
        )

        nx.draw_networkx_nodes(
            self.graph,
            positions,
            nodelist=fraud_nodes,
            node_size=node_size,
            node_shape="s"
        )

        # ---------------------------------------------------------------------
        # Node labels
        # ---------------------------------------------------------------------

        if with_labels:

            nx.draw_networkx_labels(
                self.graph,
                positions,
                font_size=8
            )

        # ---------------------------------------------------------------------
        # Edge labels
        # ---------------------------------------------------------------------

        if show_edge_labels:

            edge_labels = {}

            for source, target, attributes in (
                self.graph.edges(
                    data=True
                )
            ):

                edge_labels[
                    (source, target)
                ] = attributes.get(
                    "relationship_count",
                    1
                )

            nx.draw_networkx_edge_labels(
                self.graph,
                positions,
                edge_labels=edge_labels,
                font_size=8
            )

        plt.title(
            "Transaction Relationship Graph"
        )

        plt.axis(
            "off"
        )

        plt.tight_layout()

        if save_path is not None:

            self._save_figure(
                save_path
            )

        plt.show()

        plt.close()

    # =========================================================================
    # CREATE DEGREE DATAFRAME
    # =========================================================================

    def create_degree_dataframe(
        self
    ) -> pd.DataFrame:

        """
        Create a DataFrame containing graph degree information.

        Returns
        -------
        pandas.DataFrame
            Transaction degree table.
        """

        records = []

        for node in self.graph.nodes():

            attributes = (
                self.graph.nodes[node]
            )

            records.append({

                "TransactionID":
                    node,

                "Degree":
                    self.graph.degree(node),

                "isFraud":
                    attributes.get(
                        "isFraud",
                        None
                    )
            })

        degree_df = pd.DataFrame(
            records
        )

        if not degree_df.empty:

            degree_df = degree_df.sort_values(
                by="Degree",
                ascending=False
            )

            degree_df = degree_df.reset_index(
                drop=True
            )

        return degree_df

    # =========================================================================
    # SAVE FIGURE
    # =========================================================================

    @staticmethod
    def _save_figure(
        save_path: str
    ) -> None:

        """
        Save current Matplotlib figure.

        Parent directories are automatically created.
        """

        path = Path(
            save_path
        )

        path.parent.mkdir(
            parents=True,
            exist_ok=True
        )

        plt.savefig(
            path,
            dpi=300,
            bbox_inches="tight"
        )

        logger.info(
            "Visualization saved: %s",
            path
        )

    # =========================================================================
    # SAVE GRAPH AS GRAPHML
    # =========================================================================

    def save_graphml(
        self,
        save_path: str = "outputs/graphs/fraud_graph.graphml"
    ) -> None:

        """
        Save graph in GraphML format.

        GraphML can be opened by graph analysis tools
        such as Gephi and Cytoscape.

        Note:
            Complex Python objects such as lists may need
            conversion before GraphML export.
        """

        path = Path(
            save_path
        )

        path.parent.mkdir(
            parents=True,
            exist_ok=True
        )

        # ---------------------------------------------------------------------
        # Create a copy so original graph is not modified.
        # ---------------------------------------------------------------------

        export_graph = (
            self.graph.copy()
        )

        # ---------------------------------------------------------------------
        # Convert complex edge attributes into strings.
        # ---------------------------------------------------------------------

        for source, target, attributes in (
            export_graph.edges(
                data=True
            )
        ):

            if "shared_entities" in attributes:

                attributes[
                    "shared_entities"
                ] = ", ".join(
                    map(
                        str,
                        attributes[
                            "shared_entities"
                        ]
                    )
                )

        nx.write_graphml(
            export_graph,
            path
        )

        logger.info(
            "GraphML file saved: %s",
            path
        )

    # =========================================================================
    # GRAPH SUMMARY
    # =========================================================================

    def get_visualization_summary(
        self
    ) -> dict:

        """
        Return basic information useful for visualization.
        """

        fraud_nodes, non_fraud_nodes = (
            self.get_node_groups()
        )

        return {

            "total_nodes":
                self.graph.number_of_nodes(),

            "total_edges":
                self.graph.number_of_edges(),

            "fraud_nodes":
                len(fraud_nodes),

            "non_fraud_nodes":
                len(non_fraud_nodes),

            "connected_components":
                nx.number_connected_components(
                    self.graph
                )
        }


# =============================================================================
# TEST / DEMONSTRATION
# =============================================================================

def main():

    """
    Test the visualizer with a small example graph.
    """

    # -------------------------------------------------------------------------
    # Create sample graph
    # -------------------------------------------------------------------------

    graph = nx.Graph()

    # -------------------------------------------------------------------------
    # Add sample nodes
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
    # Add sample edges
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
    # Initialize visualizer
    # -------------------------------------------------------------------------

    visualizer = FraudGraphVisualizer(
        graph
    )

    # -------------------------------------------------------------------------
    # Print summary
    # -------------------------------------------------------------------------

    print("\n")
    print("=" * 70)
    print("GRAPH VISUALIZATION SUMMARY")
    print("=" * 70)

    summary = (
        visualizer.get_visualization_summary()
    )

    for key, value in summary.items():

        print(
            f"{key}: {value}"
        )

    # -------------------------------------------------------------------------
    # Degree information
    # -------------------------------------------------------------------------

    print("\n")
    print("=" * 70)
    print("NODE DEGREE INFORMATION")
    print("=" * 70)

    print(
        visualizer.create_degree_dataframe()
    )

    # -------------------------------------------------------------------------
    # Draw complete graph
    # -------------------------------------------------------------------------

    visualizer.draw_graph(
        figsize=(12, 8),
        node_size=700,
        with_labels=True,
        save_path=(
            "outputs/graphs/"
            "sample_transaction_graph.png"
        )
    )

    # -------------------------------------------------------------------------
    # Draw local neighborhood
    # -------------------------------------------------------------------------

    visualizer.draw_local_subgraph(
        transaction_id=1001,
        radius=2,
        figsize=(12, 8),
        node_size=700,
        with_labels=True,
        save_path=(
            "outputs/graphs/"
            "transaction_1001_neighborhood.png"
        )
    )

    # -------------------------------------------------------------------------
    # Draw relationship graph
    # -------------------------------------------------------------------------

    visualizer.draw_relationship_graph(
        figsize=(12, 8),
        node_size=700,
        with_labels=True,
        show_edge_labels=True,
        save_path=(
            "outputs/graphs/"
            "relationship_graph.png"
        )
    )

    # -------------------------------------------------------------------------
    # Save GraphML
    # -------------------------------------------------------------------------

    visualizer.save_graphml(
        "outputs/graphs/sample_graph.graphml"
    )


# =============================================================================
# PROGRAM ENTRY POINT
# =============================================================================

if __name__ == "__main__":

    main()