"""
Build graph tensors, train GAT, and score transactions
from the processed IEEE-CIS table.
"""

from __future__ import annotations

import sys
from pathlib import Path
from typing import List, Optional, Sequence, Tuple

import numpy as np
import pandas as pd
import torch
import torch.nn as nn
from sklearn.preprocessing import StandardScaler
from torch_geometric.data import Data

PROJECT_ROOT = Path(__file__).resolve().parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.append(str(PROJECT_ROOT))

from graph.graph_builder import FraudGraphBuilder
from models.gat_model import GATFraudDetector
from models.predict import predict_all_nodes, predict_transaction
from models.train import (
    DEVICE,
    DROPOUT,
    HEADS,
    HIDDEN_DIM,
    MODEL_DIR,
    OUTPUT_DIM,
    create_graph_data,
    create_model,
    save_model,
    train_model,
)
from utils.config import RELATIONSHIP_COLUMNS

FEATURE_EXCLUDE = {"TransactionID", "isFraud"}
DEFAULT_SAMPLE_SIZE = 1200
DEFAULT_TRAIN_EPOCHS = 25
MAX_FEATURES = 64
PREFERRED_FEATURES = [
    "TransactionAmt",
    "TransactionDT",
    "card1",
    "card2",
    "card3",
    "card5",
    "addr1",
    "addr2",
    "dist1",
    "dist2",
    "C1",
    "C2",
    "C4",
    "C5",
    "C6",
    "C7",
    "C8",
    "C9",
    "C10",
    "C11",
    "C12",
    "C13",
    "C14",
    "D1",
    "D2",
    "D3",
    "D4",
    "D10",
    "D15",
]


def numeric_feature_columns(df: pd.DataFrame) -> List[str]:
    numeric = []
    for column in df.columns:
        if column in FEATURE_EXCLUDE:
            continue
        if pd.api.types.is_numeric_dtype(df[column]):
            numeric.append(column)
    if not numeric:
        raise ValueError("No numeric feature columns found.")

    preferred = [column for column in PREFERRED_FEATURES if column in numeric]
    remaining = [column for column in numeric if column not in preferred]
    selected = (preferred + remaining)[:MAX_FEATURES]
    return selected


def sample_from_dataframe(
    df: pd.DataFrame,
    sample_size: int = DEFAULT_SAMPLE_SIZE,
    random_state: int = 42,
    extra_ids: Optional[Sequence] = None,
) -> pd.DataFrame:
    if extra_ids is not None and "TransactionID" in df.columns:
        extra = df[df["TransactionID"].isin(list(extra_ids))]
    else:
        extra = pd.DataFrame(columns=df.columns)

    if len(df) <= sample_size:
        sample = df.copy()
    elif "isFraud" in df.columns and df["isFraud"].nunique() > 1:
        fraud = df[df["isFraud"] == 1]
        non_fraud = df[df["isFraud"] == 0]
        n_fraud = min(len(fraud), max(sample_size // 10, 50))
        n_non_fraud = min(len(non_fraud), sample_size - n_fraud)
        sample = pd.concat(
            [
                fraud.sample(n=n_fraud, random_state=random_state),
                non_fraud.sample(n=n_non_fraud, random_state=random_state),
            ],
            ignore_index=True,
        )
    else:
        sample = df.sample(n=sample_size, random_state=random_state)

    if extra.empty:
        combined = sample.copy()
    else:
        combined = pd.concat([sample, extra], ignore_index=True)
    if "TransactionID" in combined.columns:
        combined = combined.drop_duplicates(subset=["TransactionID"])
    else:
        combined = combined.drop_duplicates()
    return combined.reset_index(drop=True)


def load_processed_sample(
    csv_path: Path,
    sample_size: int = DEFAULT_SAMPLE_SIZE,
    random_state: int = 42,
    extra_ids: Optional[Sequence] = None,
    max_rows: int = 80000,
) -> pd.DataFrame:
    df = pd.read_csv(csv_path, nrows=max_rows)
    return sample_from_dataframe(
        df,
        sample_size=sample_size,
        random_state=random_state,
        extra_ids=extra_ids,
    )


def dataframe_to_pyg(
    df: pd.DataFrame,
    feature_columns: Optional[List[str]] = None,
    scaler: Optional[StandardScaler] = None,
    fit_scaler: bool = False,
) -> Tuple[Data, StandardScaler, List[str], List]:
    work = df.copy()

    if "TransactionID" not in work.columns:
        work["TransactionID"] = np.arange(len(work))

    if "isFraud" not in work.columns:
        work["isFraud"] = 0

    if feature_columns is None:
        feature_columns = numeric_feature_columns(work)

    missing = [c for c in feature_columns if c not in work.columns]
    if missing:
        raise ValueError(f"Missing feature columns: {missing}")

    features = (
        work[feature_columns]
        .apply(pd.to_numeric, errors="coerce")
        .fillna(0.0)
        .to_numpy(dtype=np.float32)
    )

    if scaler is None:
        scaler = StandardScaler()
        fit_scaler = True

    if fit_scaler:
        features = scaler.fit_transform(features)
    else:
        features = scaler.transform(features)

    relationship_columns = [
        column
        for column in RELATIONSHIP_COLUMNS
        if column in work.columns
    ]
    if not relationship_columns:
        relationship_columns = [
            column
            for column in ("card1", "addr1", "card2")
            if column in work.columns
        ]

    builder = FraudGraphBuilder(relationship_columns=relationship_columns)
    graph = builder.build_graph(work)

    node_ids = work["TransactionID"].tolist()
    id_to_index = {node_id: index for index, node_id in enumerate(node_ids)}

    sources = []
    targets = []
    for source, target in graph.edges():
        if source not in id_to_index or target not in id_to_index:
            continue
        sources.append(id_to_index[source])
        targets.append(id_to_index[target])
        sources.append(id_to_index[target])
        targets.append(id_to_index[source])

    if sources:
        edge_index = torch.tensor([sources, targets], dtype=torch.long)
    else:
        isolated = list(range(len(node_ids)))
        edge_index = torch.tensor([isolated, isolated], dtype=torch.long)

    node_features = torch.tensor(features, dtype=torch.float32)
    labels = torch.tensor(work["isFraud"].astype(int).to_numpy(), dtype=torch.long)

    data = Data(x=node_features, edge_index=edge_index, y=labels)
    return data, scaler, feature_columns, node_ids


def train_processed_dataset(
    csv_path: Optional[Path] = None,
    sample_size: int = DEFAULT_SAMPLE_SIZE,
    epochs: int = DEFAULT_TRAIN_EPOCHS,
) -> Path:
    csv_path = csv_path or (PROJECT_ROOT / "dataset" / "processed.csv")
    if not csv_path.exists():
        raise FileNotFoundError(f"Processed dataset not found: {csv_path}")

    sample = load_processed_sample(csv_path, sample_size=sample_size)
    pyg_data, scaler, feature_columns, _ = dataframe_to_pyg(
        sample,
        fit_scaler=True,
    )

    labeled = create_graph_data(
        node_features=pyg_data.x,
        edge_index=pyg_data.edge_index,
        labels=pyg_data.y,
    ).to(DEVICE)

    model = create_model("GAT", input_dim=labeled.x.shape[1]).to(DEVICE)

    class_count = torch.bincount(labeled.y.cpu(), minlength=2).float()
    class_count = class_count.clamp(min=1.0)
    class_weights = (class_count.sum() / (2.0 * class_count)).to(DEVICE)
    criterion = nn.CrossEntropyLoss(weight=class_weights)

    optimizer = torch.optim.Adam(
        model.parameters(),
        lr=0.001,
        weight_decay=0.0001,
    )

    model = train_model(
        model=model,
        data=labeled,
        optimizer=optimizer,
        criterion=criterion,
        epochs=epochs,
    )

    model_path = save_model(
        model=model,
        model_name="GAT",
        input_dim=labeled.x.shape[1],
    )

    checkpoint = torch.load(model_path, map_location="cpu", weights_only=False)
    checkpoint["feature_columns"] = feature_columns
    checkpoint["scaler_mean"] = scaler.mean_.tolist()
    checkpoint["scaler_scale"] = scaler.scale_.tolist()
    checkpoint["relationship_columns"] = [
        column for column in RELATIONSHIP_COLUMNS if column in sample.columns
    ]
    torch.save(checkpoint, model_path)
    return Path(model_path)


def load_gat_checkpoint(model_path: Path):
    checkpoint = torch.load(model_path, map_location=DEVICE, weights_only=False)
    model = GATFraudDetector(
        input_dim=checkpoint["input_dim"],
        hidden_dim=checkpoint.get("hidden_dim", HIDDEN_DIM),
        output_dim=checkpoint.get("output_dim", OUTPUT_DIM),
        heads=checkpoint.get("heads", HEADS),
        dropout=checkpoint.get("dropout", DROPOUT),
    )
    model.load_state_dict(checkpoint["model_state_dict"])
    model.to(DEVICE)
    model.eval()

    scaler = None
    if "scaler_mean" in checkpoint and "scaler_scale" in checkpoint:
        scaler = StandardScaler()
        scaler.mean_ = np.array(checkpoint["scaler_mean"])
        scaler.scale_ = np.array(checkpoint["scaler_scale"])
        scaler.var_ = scaler.scale_ ** 2
        scaler.n_features_in_ = len(checkpoint["scaler_mean"])
        scaler.n_samples_seen_ = 1

    return model, checkpoint, scaler


def score_dataframe(
    df: pd.DataFrame,
    model_path: Path,
    preloaded: Optional[Tuple] = None,
) -> pd.DataFrame:
    model, checkpoint, scaler = (
        preloaded if preloaded is not None else load_gat_checkpoint(model_path)
    )
    feature_columns = checkpoint.get("feature_columns")
    data, _, _, node_ids = dataframe_to_pyg(
        df,
        feature_columns=feature_columns,
        scaler=scaler,
        fit_scaler=scaler is None,
    )
    data = data.to(DEVICE)
    predictions, probabilities = predict_all_nodes(model, data)

    result = df.copy()
    result["predicted_class"] = predictions.cpu().numpy()
    result["fraud_probability"] = probabilities[:, 1].cpu().numpy()
    result["non_fraud_probability"] = probabilities[:, 0].cpu().numpy()
    result["prediction_label"] = np.where(
        result["predicted_class"] == 1,
        "Fraud",
        "Non-Fraud",
    )
    result["graph_node_index"] = range(len(node_ids))
    return result


def score_single_transaction(
    df: pd.DataFrame,
    transaction_id,
    model_path: Path,
    preloaded: Optional[Tuple] = None,
) -> dict:
    scored = score_dataframe(df, model_path, preloaded=preloaded)
    match = scored[scored["TransactionID"] == transaction_id]
    if match.empty:
        raise ValueError(f"TransactionID {transaction_id} not found in the graph sample.")
    row = match.iloc[0]
    return {
        "transaction_id": transaction_id,
        "predicted_class": int(row["predicted_class"]),
        "prediction_label": row["prediction_label"],
        "fraud_probability": float(row["fraud_probability"]),
        "non_fraud_probability": float(row["non_fraud_probability"]),
    }


def explain_transaction(
    df: pd.DataFrame,
    transaction_id,
    model_path: Path,
    top_k: int = 10,
    preloaded: Optional[Tuple] = None,
) -> dict:
    from explainability.gnn_explainer import FraudGNNExplainer

    model, checkpoint, scaler = (
        preloaded if preloaded is not None else load_gat_checkpoint(model_path)
    )
    feature_columns = checkpoint.get("feature_columns")
    data, _, feature_columns, node_ids = dataframe_to_pyg(
        df,
        feature_columns=feature_columns,
        scaler=scaler,
        fit_scaler=scaler is None,
    )

    try:
        node_index = node_ids.index(transaction_id)
    except ValueError:
        try:
            node_index = node_ids.index(type(node_ids[0])(transaction_id))
        except Exception as error:
            raise ValueError(
                f"TransactionID {transaction_id} is not in the explanation graph."
            ) from error

    explainer = FraudGNNExplainer(model=model, feature_names=feature_columns)
    explanation = explainer.explain_node(
        x=data.x,
        edge_index=data.edge_index,
        node_index=node_index,
    )
    prediction = explainer.get_prediction(
        x=data.x,
        edge_index=data.edge_index,
        node_index=node_index,
    )
    return {
        "prediction": prediction,
        "feature_importance": explainer.get_feature_importance(
            explanation,
            top_k=top_k,
        ),
        "edge_importance": explainer.get_edge_importance(
            explanation,
            data.edge_index,
            top_k=top_k,
        ),
        "important_neighbors": explainer.get_important_neighbors(
            explanation,
            data.edge_index,
            node_index,
            top_k=top_k,
        ),
    }
