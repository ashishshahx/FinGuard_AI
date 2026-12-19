"""Backend configuration bridging existing project paths and API settings."""

from __future__ import annotations

import os
import sys
from pathlib import Path
from typing import List

PROJECT_ROOT = Path(__file__).resolve().parent.parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

DATASET_DIR = PROJECT_ROOT / "dataset"
SAVED_MODELS_DIR = PROJECT_ROOT / "saved_models"
MODEL_PATH = SAVED_MODELS_DIR / "fraud_gat_model.pt"

ALLOWED_DATASETS = ("processed.csv", "uploaded_data.csv")
DEFAULT_DATASET = "processed.csv"

DEFAULT_PREDICT_ROWS = 20000
DEFAULT_GRAPH_ROWS = 30000
DEFAULT_EDA_ROWS = 20000
MAX_EDA_ROWS = 100000
MAX_BATCH_PREDICT_ROWS = 1500
MAX_UPLOAD_BYTES = 200 * 1024 * 1024  # 200 MB

CANDIDATE_ENTITY_COLUMNS: List[str] = [
    "card1",
    "card2",
    "card3",
    "card4",
    "card5",
    "card6",
    "DeviceInfo",
    "ProductCD",
    "addr1",
    "addr2",
    "P_emaildomain",
    "R_emaildomain",
    "id_01",
    "id_02",
    "id_03",
    "id_05",
    "id_06",
    "DeviceType",
]

EXPLAIN_ENTITY_COLUMNS: List[str] = [
    "card1",
    "card2",
    "card3",
    "card4",
    "card5",
    "card6",
    "DeviceInfo",
    "addr1",
    "addr2",
    "P_emaildomain",
    "R_emaildomain",
    "DeviceType",
]


def get_cors_origins() -> List[str]:
    raw = os.getenv(
        "GNN_XAI_CORS_ORIGINS",
        "http://localhost:3000,http://127.0.0.1:3000",
    )
    return [origin.strip() for origin in raw.split(",") if origin.strip()]
