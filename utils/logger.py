"""
Logging Module

This module provides a centralized logging system
for the FinGuard AI platform.

Main responsibilities:
1. Create application logs.
2. Save logs to a file.
3. Display important logs in the console.
4. Support INFO, WARNING and ERROR messages.
5. Keep logging configuration centralized.

Project:
FinGuard AI — AI-Powered Fraud Detection & Graph Intelligence Platform
"""

from pathlib import Path
import logging
from typing import Optional


# ============================================================
# 1. Project Paths
# ============================================================

PROJECT_ROOT = Path(
    __file__
).resolve().parent.parent

LOGS_DIR = PROJECT_ROOT / "logs"

LOG_FILE = LOGS_DIR / "gnn_xai.log"


# ============================================================
# 2. Create Log Directory
# ============================================================

def create_log_directory() -> Path:
    """
    Create the logs directory if it does not exist.
    """

    LOGS_DIR.mkdir(
        parents=True,
        exist_ok=True,
    )

    return LOGS_DIR


# ============================================================
# 3. Create Logger
# ============================================================

def get_logger(
    name: str = "FinGuard-AI",
    log_file: Optional[str | Path] = None,
    level: int = logging.INFO,
) -> logging.Logger:
    """
    Create and return a configured logger.

    Parameters
    ----------
    name : str
        Name of the logger.

    log_file : str or Path, optional
        Path of the log file.

    level : int
        Logging level.

    Returns
    -------
    logging.Logger
        Configured logger.
    """

    create_log_directory()

    if log_file is None:
        log_file = LOG_FILE

    log_file = Path(log_file)

    log_file.parent.mkdir(
        parents=True,
        exist_ok=True,
    )

    logger = logging.getLogger(name)

    logger.setLevel(level)

    # Prevent duplicate log messages
    logger.propagate = False

    # Avoid adding handlers multiple times
    if logger.handlers:
        return logger

    # ========================================================
    # Log Format
    # ========================================================

    formatter = logging.Formatter(
        fmt=(
            "%(asctime)s | "
            "%(levelname)s | "
            "%(name)s | "
            "%(message)s"
        ),
        datefmt="%Y-%m-%d %H:%M:%S",
    )

    # ========================================================
    # File Handler
    # ========================================================

    file_handler = logging.FileHandler(
        log_file,
        encoding="utf-8",
    )

    file_handler.setLevel(level)
    file_handler.setFormatter(formatter)

    # ========================================================
    # Console Handler
    # ========================================================

    console_handler = logging.StreamHandler()

    console_handler.setLevel(level)
    console_handler.setFormatter(formatter)

    # ========================================================
    # Add Handlers
    # ========================================================

    logger.addHandler(file_handler)
    logger.addHandler(console_handler)

    return logger


# ============================================================
# 4. Default Logger
# ============================================================

logger = get_logger()


# ============================================================
# 5. Logging Helper Functions
# ============================================================

def log_info(
    message: str,
) -> None:
    """
    Log an informational message.
    """

    logger.info(message)


def log_warning(
    message: str,
) -> None:
    """
    Log a warning message.
    """

    logger.warning(message)


def log_error(
    message: str,
) -> None:
    """
    Log an error message.
    """

    logger.error(message)


def log_debug(
    message: str,
) -> None:
    """
    Log a debug message.
    """

    logger.debug(message)


# ============================================================
# 6. Log Exception
# ============================================================

def log_exception(
    message: str,
) -> None:
    """
    Log an exception with traceback information.

    This function should normally be called
    inside an exception handler.
    """

    logger.exception(message)


# ============================================================
# 7. Model Training Logger
# ============================================================

def log_training_start(
    model_name: str,
    epochs: int,
    learning_rate: float,
) -> None:
    """
    Log the beginning of model training.
    """

    logger.info(
        "Training started | "
        f"Model={model_name} | "
        f"Epochs={epochs} | "
        f"LearningRate={learning_rate}"
    )


def log_training_epoch(
    epoch: int,
    train_loss: float,
    val_loss: Optional[float] = None,
) -> None:
    """
    Log training information for one epoch.
    """

    if val_loss is not None:

        logger.info(
            f"Epoch={epoch} | "
            f"TrainLoss={train_loss:.6f} | "
            f"ValLoss={val_loss:.6f}"
        )

    else:

        logger.info(
            f"Epoch={epoch} | "
            f"TrainLoss={train_loss:.6f}"
        )


def log_training_complete(
    model_name: str,
    best_loss: Optional[float] = None,
) -> None:
    """
    Log completion of model training.
    """

    if best_loss is not None:

        logger.info(
            "Training completed | "
            f"Model={model_name} | "
            f"BestValLoss={best_loss:.6f}"
        )

    else:

        logger.info(
            "Training completed | "
            f"Model={model_name}"
        )


# ============================================================
# 8. Prediction Logger
# ============================================================

def log_prediction(
    node_index: int,
    predicted_label: int,
    fraud_probability: float,
) -> None:
    """
    Log a fraud prediction.
    """

    logger.info(
        "Prediction | "
        f"Node={node_index} | "
        f"Label={predicted_label} | "
        f"FraudProbability="
        f"{fraud_probability:.4f}"
    )


# ============================================================
# 9. Model Saving Logger
# ============================================================

def log_model_saved(
    model_path: str | Path,
) -> None:
    """
    Log successful model saving.
    """

    logger.info(
        f"Model saved successfully | "
        f"Path={model_path}"
    )


# ============================================================
# 10. Dataset Logger
# ============================================================

def log_dataset_loaded(
    dataset_name: str,
    rows: int,
    columns: int,
) -> None:
    """
    Log dataset loading information.
    """

    logger.info(
        "Dataset loaded | "
        f"Name={dataset_name} | "
        f"Rows={rows} | "
        f"Columns={columns}"
    )


# ============================================================
# 11. Graph Logger
# ============================================================

def log_graph_created(
    nodes: int,
    edges: int,
) -> None:
    """
    Log graph creation information.
    """

    logger.info(
        "Graph created | "
        f"Nodes={nodes} | "
        f"Edges={edges}"
    )


# ============================================================
# 12. Explanation Logger
# ============================================================

def log_explanation(
    node_index: int,
    num_features: int,
    num_edges: int,
) -> None:
    """
    Log GNN explanation generation.
    """

    logger.info(
        "Explanation generated | "
        f"Node={node_index} | "
        f"ImportantFeatures={num_features} | "
        f"ImportantEdges={num_edges}"
    )


# ============================================================
# 13. Test
# ============================================================

def main():

    print("=" * 60)
    print("Testing FinGuard AI Logger")
    print("=" * 60)

    # Basic logs
    log_info(
        "FinGuard AI application started."
    )

    log_warning(
        "This is a test warning."
    )

    log_error(
        "This is a test error message."
    )

    log_debug(
        "This is a debug message."
    )

    # Dataset log
    log_dataset_loaded(
        dataset_name="IEEE-CIS",
        rows=500,
        columns=434,
    )

    # Graph log
    log_graph_created(
        nodes=500,
        edges=1200,
    )

    # Training log
    log_training_start(
        model_name="GAT",
        epochs=100,
        learning_rate=0.001,
    )

    log_training_epoch(
        epoch=1,
        train_loss=0.654321,
        val_loss=0.621234,
    )

    log_training_epoch(
        epoch=2,
        train_loss=0.542123,
        val_loss=0.511234,
    )

    log_training_complete(
        model_name="GAT",
        best_loss=0.511234,
    )

    # Prediction log
    log_prediction(
        node_index=105,
        predicted_label=1,
        fraud_probability=0.91,
    )

    # Model saving
    log_model_saved(
        "saved_models/fraud_gat_model.pt"
    )

    # Explanation
    log_explanation(
        node_index=105,
        num_features=10,
        num_edges=5,
    )

    print("\nLogger test completed.")
    print(f"Log file: {LOG_FILE}")


if __name__ == "__main__":
    main()