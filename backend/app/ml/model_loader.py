"""SentinelGuard – Model loader with singleton caching."""
from __future__ import annotations

import json
import logging
import time
from functools import lru_cache
from pathlib import Path
from typing import Any, Dict, Optional

import joblib
import numpy as np
import pandas as pd

log = logging.getLogger(__name__)

MODELS_DIR = Path(__file__).resolve().parents[3] / "models"
if not MODELS_DIR.exists():
    MODELS_DIR = Path(__file__).resolve().parents[4] / "models"


class _ModelCache:
    _instances: Dict[str, Dict] = {}

    @classmethod
    def get(cls, model_id: str) -> Optional[Dict]:
        return cls._instances.get(model_id)

    @classmethod
    def set(cls, model_id: str, data: Dict) -> None:
        cls._instances[model_id] = data

    @classmethod
    def all_ids(cls):
        return list(cls._instances.keys())


def _load_one(model_id: str) -> Dict:
    model_dir = MODELS_DIR / model_id
    if not model_dir.exists():
        raise FileNotFoundError(f"Model directory not found: {model_dir}")

    model_path = model_dir / "model.joblib"
    transformer_path = model_dir / "transformer.joblib"
    metadata_path = model_dir / "metadata.json"

    for p in [model_path, transformer_path, metadata_path]:
        if not p.exists():
            raise FileNotFoundError(f"Required artifact missing: {p}")

    model = joblib.load(model_path)
    transformer = joblib.load(transformer_path)
    with open(metadata_path) as f:
        metadata = json.load(f)

    log.info("Loaded model '%s' (threshold=%.3f)", model_id, metadata.get("threshold", 0.5))
    return {"model": model, "transformer": transformer, "metadata": metadata, "model_id": model_id}


def load_model(model_id: str) -> Dict:
    """Load model artifacts from disk, using in-process cache."""
    cached = _ModelCache.get(model_id)
    if cached is not None:
        return cached
    data = _load_one(model_id)
    _ModelCache.set(model_id, data)
    return data


def get_active_model(model_id: Optional[str] = None) -> Dict:
    """Return the active model. Falls back through available models if requested one is missing."""
    from backend.app.core.config import get_settings
    target_id = model_id or get_settings().ACTIVE_MODEL_ID

    # Try requested model
    try:
        return load_model(target_id)
    except FileNotFoundError:
        pass

    # Fallback: try other saved models in order of preference
    fallback_order = [
        "xgboost_synthetic_v1",
        "random_forest_synthetic_v1",
        "logistic_synthetic_v1",
    ]
    registry_path = MODELS_DIR / "model_registry.json"
    if registry_path.exists():
        with open(registry_path) as f:
            registry = json.load(f)
        fallback_order = [e["model_id"] for e in registry] + fallback_order

    for mid in fallback_order:
        if mid == target_id:
            continue
        try:
            m = load_model(mid)
            log.warning("Active model '%s' not found – using '%s' as fallback.", target_id, mid)
            return m
        except FileNotFoundError:
            continue

    raise RuntimeError(
        f"No trained model found. Run: python scripts/train_model.py\n"
        f"Looked in: {MODELS_DIR}"
    )


def predict_proba(features_df: pd.DataFrame, model_id: Optional[str] = None) -> np.ndarray:
    """Return fraud probability array for a feature DataFrame."""
    artifacts = get_active_model(model_id)
    transformer = artifacts["transformer"]
    model = artifacts["model"]
    X = transformer.transform(features_df)
    proba = model.predict_proba(X)[:, 1]
    return proba


def warm_cache(model_id: Optional[str] = None) -> bool:
    """Pre-warm the model cache on startup."""
    try:
        get_active_model(model_id)
        log.info("Model cache warmed successfully.")
        return True
    except Exception as exc:
        log.warning("Could not warm model cache: %s", exc)
        return False


def get_all_model_ids() -> list:
    """Return all model IDs found in the models directory."""
    if not MODELS_DIR.exists():
        return []
    return [d.name for d in MODELS_DIR.iterdir() if d.is_dir() and (d / "metadata.json").exists()]
