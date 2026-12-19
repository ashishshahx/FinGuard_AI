"""Thread-safe in-memory cache for the GAT checkpoint and bounded dataset slices."""

from __future__ import annotations

import threading
from collections import OrderedDict
from pathlib import Path
from typing import Dict, Optional, Tuple

import pandas as pd

from backend.core.config import ALLOWED_DATASETS, DATASET_DIR, MODEL_PATH
from backend.core.exceptions import AppError
from backend.core.logging import logger
from utils.gnn_pipeline import load_gat_checkpoint


class AppState:
    """Holds cached model bundle and bounded DataFrame slices."""

    def __init__(self, max_cached_frames: int = 6) -> None:
        self._lock = threading.RLock()
        self.explain_lock = threading.Lock()
        self._model_bundle: Optional[Tuple] = None
        self._model_error: Optional[str] = None
        self._model_mtime: Optional[float] = None
        self._df_cache: OrderedDict[Tuple[str, Optional[int], float], pd.DataFrame] = OrderedDict()
        self._max_cached_frames = max_cached_frames

    def resolve_dataset_path(self, dataset_name: str) -> Path:
        if dataset_name not in ALLOWED_DATASETS:
            raise AppError(
                status_code=400,
                code="INVALID_DATASET",
                message=f"Unsupported dataset '{dataset_name}'. Choose from {ALLOWED_DATASETS}.",
            )
        path = DATASET_DIR / dataset_name
        if not path.exists() or path.stat().st_size == 0:
            raise AppError(
                status_code=404,
                code="DATASET_NOT_FOUND",
                message=f"Dataset '{dataset_name}' was not found in dataset/.",
            )
        return path

    def get_dataset(self, dataset_name: str, nrows: Optional[int] = None) -> pd.DataFrame:
        path = self.resolve_dataset_path(dataset_name)
        mtime = path.stat().st_mtime
        cache_key = (dataset_name, nrows, mtime)

        with self._lock:
            if cache_key in self._df_cache:
                self._df_cache.move_to_end(cache_key)
                return self._df_cache[cache_key]

        logger.info("Reading dataset '%s' (nrows=%s) from disk...", dataset_name, nrows)
        try:
            df = pd.read_csv(path, nrows=nrows)
        except Exception as exc:
            logger.exception("Unable to read dataset '%s'", dataset_name)
            raise AppError(
                status_code=500,
                code="DATASET_READ_ERROR",
                message=f"Unable to read dataset '{dataset_name}'.",
            ) from exc

        with self._lock:
            self._df_cache[cache_key] = df
            self._df_cache.move_to_end(cache_key)
            while len(self._df_cache) > self._max_cached_frames:
                self._df_cache.popitem(last=False)
        return df

    def invalidate_dataset_cache(self, dataset_name: Optional[str] = None) -> None:
        with self._lock:
            if dataset_name is None:
                self._df_cache.clear()
            else:
                keys_to_remove = [k for k in self._df_cache if k[0] == dataset_name]
                for key in keys_to_remove:
                    del self._df_cache[key]

    def load_model(self, force_reload: bool = False) -> Optional[Tuple]:
        if not MODEL_PATH.exists() or MODEL_PATH.stat().st_size == 0:
            with self._lock:
                self._model_bundle = None
                self._model_error = f"Trained model not found at {MODEL_PATH}"
                self._model_mtime = None
            return None

        mtime = MODEL_PATH.stat().st_mtime
        with self._lock:
            if (
                not force_reload
                and self._model_bundle is not None
                and self._model_mtime == mtime
            ):
                return self._model_bundle

        logger.info("Loading GAT checkpoint from %s...", MODEL_PATH)
        try:
            bundle = load_gat_checkpoint(MODEL_PATH)
        except Exception as exc:
            with self._lock:
                self._model_bundle = None
                self._model_error = str(exc)
                self._model_mtime = None
            logger.error("Failed to load GAT model: %s", exc)
            return None

        with self._lock:
            self._model_bundle = bundle
            self._model_error = None
            self._model_mtime = mtime
        return bundle

    def require_model_bundle(self) -> Tuple:
        bundle = self.load_model()
        if bundle is None:
            raise AppError(
                status_code=503,
                code="MODEL_UNAVAILABLE",
                message=self._model_error or "Trained GAT model is unavailable.",
            )
        return bundle

    def model_status(self) -> Dict:
        available = MODEL_PATH.exists() and MODEL_PATH.stat().st_size > 0
        bundle = self._model_bundle
        metadata = None
        if bundle is not None:
            _, checkpoint, _ = bundle
            metadata = {
                "model_name": checkpoint.get("model_name", "gat"),
                "input_dim": int(checkpoint["input_dim"]),
                "hidden_dim": int(checkpoint.get("hidden_dim", 64)),
                "output_dim": int(checkpoint.get("output_dim", 2)),
                "heads": int(checkpoint.get("heads", 4)),
                "dropout": float(checkpoint.get("dropout", 0.3)),
                "feature_columns": list(checkpoint.get("feature_columns", [])),
                "relationship_columns": list(checkpoint.get("relationship_columns", [])),
            }
        return {
            "model_available": available,
            "model_loaded": bundle is not None,
            "model_path": str(MODEL_PATH.relative_to(MODEL_PATH.parent.parent)),
            "model_error": self._model_error,
            "model_metadata": metadata,
        }


app_state = AppState()
