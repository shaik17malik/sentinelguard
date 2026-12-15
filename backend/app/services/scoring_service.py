"""SentinelGuard – Core scoring service."""
from __future__ import annotations

import logging
import time
import uuid
from datetime import datetime, timezone
from typing import Any, Dict, List, Optional

import numpy as np
import pandas as pd

from backend.app.core.risk_policy import (
    POLICY_VERSION, RiskTier, format_explanation, recommended_action,
    rule_engine, score_to_100, threshold_to_tier,
)
from backend.app.ml.model_loader import get_active_model
from backend.app.ml.shap_explainer import explain_transaction
from backend.app.monitoring.prometheus_metrics import (
    FLAGGED_TRANSACTIONS, SCORING_ERRORS, SCORING_LATENCY, SCORING_REQUESTS,
)
from backend.app.schemas import ScoringResponse, RuleFindingSchema, ShapFeature

log = logging.getLogger(__name__)


class ScoringService:
    """Stateless scoring service – load model from cache on each call."""

    def score_transaction(
        self,
        features: Dict[str, Any],
        model_id: Optional[str] = None,
        compute_shap: bool = True,
    ) -> ScoringResponse:
        t0 = time.perf_counter()
        transaction_id = features.get("transaction_id") or str(uuid.uuid4())

        try:
            # Load model artifacts
            artifacts = get_active_model(model_id)
            model = artifacts["model"]
            transformer = artifacts["transformer"]
            metadata = artifacts["metadata"]
            threshold = float(metadata.get("threshold", 0.5))
            active_model_id = metadata["model_id"]
            model_type = metadata.get("model_type", "xgboost")
            feature_names: List[str] = metadata.get("feature_names", [])

            # Feature engineering
            df = pd.DataFrame([features])
            X = transformer.transform(df)
            fraud_prob = float(model.predict_proba(X)[0, 1])

            # Risk tier
            from backend.app.core.config import get_settings
            settings = get_settings()
            tier = threshold_to_tier(fraud_prob, settings)
            risk_score = score_to_100(fraud_prob)
            is_fraud = fraud_prob >= threshold

            # Rule engine
            rule_findings = rule_engine(features)

            # SHAP (best-effort)
            top_shap: List[Dict] = []
            explanation_text = ""
            if compute_shap:
                try:
                    shap_result = explain_transaction(X, model, model_type, feature_names)
                    top_shap = shap_result.get("top_features", [])
                    explanation_text = shap_result.get("explanation_text", "")
                except Exception as exc:
                    log.warning("SHAP explanation failed: %s", exc)

            # Natural language explanation
            if not explanation_text:
                explanation_text = format_explanation(fraud_prob, tier, top_shap, rule_findings)

            action = recommended_action(tier, rule_findings)
            processing_ms = (time.perf_counter() - t0) * 1000

            # Metrics
            SCORING_REQUESTS.labels(model_id=active_model_id, risk_tier=tier.value).inc()
            SCORING_LATENCY.observe(processing_ms / 1000)
            if tier in (RiskTier.HIGH, RiskTier.CRITICAL):
                FLAGGED_TRANSACTIONS.labels(risk_tier=tier.value).inc()

            return ScoringResponse(
                transaction_id=transaction_id,
                model_id=active_model_id,
                model_version=metadata.get("trained_at", ""),
                fraud_probability=round(fraud_prob, 6),
                risk_score=risk_score,
                risk_tier=tier.value,
                threshold_used=threshold,
                is_fraud_predicted=is_fraud,
                rule_findings=[RuleFindingSchema(**vars(r)) for r in rule_findings],
                top_shap_features=[ShapFeature(**f) for f in top_shap],
                explanation_text=explanation_text,
                recommended_action=action,
                processing_ms=round(processing_ms, 2),
                policy_version=POLICY_VERSION,
            )

        except Exception as exc:
            SCORING_ERRORS.labels(error_type=type(exc).__name__).inc()
            log.exception("Scoring error for transaction %s: %s", transaction_id, exc)
            raise

    def score_batch(
        self,
        features_list: List[Dict[str, Any]],
        model_id: Optional[str] = None,
    ) -> List[ScoringResponse]:
        results = []
        for features in features_list:
            try:
                result = self.score_transaction(features, model_id=model_id, compute_shap=False)
                results.append(result)
            except Exception as exc:
                log.warning("Batch row error: %s", exc)
                # Return error placeholder
                results.append(None)
        return results


# Module-level singleton
_scoring_service = ScoringService()


def get_scoring_service() -> ScoringService:
    return _scoring_service
