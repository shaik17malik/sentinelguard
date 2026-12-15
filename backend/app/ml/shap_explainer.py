"""SentinelGuard – SHAP explainer with caching."""
from __future__ import annotations

import hashlib
import json
import logging
from functools import lru_cache
from typing import Any, Dict, List, Optional

import numpy as np

log = logging.getLogger(__name__)

try:
    import shap
    HAS_SHAP = True
except ImportError:
    HAS_SHAP = False
    log.warning("SHAP not installed – explanations will be unavailable.")


class SHAPExplainer:
    """Wraps SHAP TreeExplainer / LinearExplainer with per-instance caching."""

    _explainer_cache: Dict[str, Any] = {}
    _result_cache: Dict[str, List] = {}

    def __init__(self, max_cache: int = 1000):
        self.max_cache = max_cache

    def _get_explainer(self, model, model_type: str, X_background=None):
        key = id(model)
        if key in self._explainer_cache:
            return self._explainer_cache[key]

        if not HAS_SHAP:
            return None

        try:
            mt = model_type.lower()
            if any(x in mt for x in ["xgb", "xgboost", "randomforest", "gradientboosting"]):
                explainer = shap.TreeExplainer(model)
            elif "logistic" in mt or "linear" in mt:
                bg = X_background if X_background is not None else np.zeros((1, 1))
                explainer = shap.LinearExplainer(model, bg, feature_dependence="independent")
            else:
                # Generic: use KernelExplainer with small background
                bg = X_background[:100] if X_background is not None and len(X_background) >= 100 else X_background
                explainer = shap.KernelExplainer(model.predict_proba, bg)
        except Exception as exc:
            log.warning("Could not create SHAP explainer: %s", exc)
            return None

        self._explainer_cache[key] = explainer
        return explainer

    def _cache_key(self, X_row: np.ndarray) -> str:
        return hashlib.md5(X_row.tobytes()).hexdigest()

    def compute_shap(
        self,
        X: np.ndarray,
        model,
        model_type: str = "xgboost",
        X_background=None,
    ) -> Optional[np.ndarray]:
        """Compute SHAP values for a 2-D feature array."""
        if not HAS_SHAP:
            return None
        explainer = self._get_explainer(model, model_type, X_background)
        if explainer is None:
            return None
        try:
            vals = explainer.shap_values(X)
            # Binary classifiers may return list of 2 arrays; take positive class
            if isinstance(vals, list) and len(vals) == 2:
                vals = vals[1]
            return vals
        except Exception as exc:
            log.warning("SHAP compute failed: %s", exc)
            return None

    def get_top_features(
        self,
        shap_values: np.ndarray,
        feature_names: List[str],
        n: int = 10,
    ) -> List[Dict]:
        """Return top-N features by absolute SHAP magnitude."""
        if shap_values is None or len(shap_values) == 0:
            return []
        row = shap_values[0] if shap_values.ndim == 2 else shap_values
        idx = np.argsort(np.abs(row))[::-1][:n]
        return [
            {
                "feature": feature_names[i] if i < len(feature_names) else f"feature_{i}",
                "shap_value": float(row[i]),
                "direction": "increase" if row[i] > 0 else "decrease",
                "abs_value": float(abs(row[i])),
            }
            for i in idx
        ]

    def format_explanation(self, top_features: List[Dict], model_type: str = "xgboost") -> str:
        """Generate natural-language description. Does NOT invent meanings for PCA features (V1-V28)."""
        if not top_features:
            return "Explanation unavailable – SHAP values could not be computed."

        lines = [f"Model type: {model_type}. Top contributing features:"]
        for f in top_features[:5]:
            name = f["feature"]
            direction = "increases" if f["direction"] == "increase" else "decreases"
            lines.append(f"  • {name}: {direction} fraud risk (SHAP={f['shap_value']:+.4f})")

        if any(f["feature"].startswith("V") and f["feature"][1:].isdigit() for f in top_features):
            lines.append(
                "Note: Features named V1–V28 are PCA-transformed components from the ULB dataset "
                "whose original meanings are confidential. No semantic interpretation is implied."
            )
        lines.append("SHAP values represent the marginal contribution of each feature to the model's output.")
        return "\n".join(lines)

    def explain_global(self, model, model_type: str, X_sample: np.ndarray, feature_names: List[str]) -> Dict:
        """Compute global mean |SHAP| feature importance from a sample."""
        vals = self.compute_shap(X_sample[:min(200, len(X_sample))], model, model_type, X_sample)
        if vals is None:
            return {}
        mean_abs = np.mean(np.abs(vals), axis=0)
        return dict(sorted(
            {feature_names[i]: float(mean_abs[i]) for i in range(len(feature_names))}.items(),
            key=lambda kv: kv[1], reverse=True,
        ))


# Module-level singleton
_explainer = SHAPExplainer()


def explain_transaction(
    X: np.ndarray,
    model,
    model_type: str,
    feature_names: List[str],
    n_top: int = 10,
) -> Dict:
    """High-level function: compute SHAP and return top-N features + text."""
    shap_vals = _explainer.compute_shap(X, model, model_type)
    top = _explainer.get_top_features(shap_vals, feature_names, n=n_top) if shap_vals is not None else []
    text = _explainer.format_explanation(top, model_type)
    raw = shap_vals[0].tolist() if shap_vals is not None else []
    return {"top_features": top, "explanation_text": text, "raw_shap": raw}
