"""SentinelGuard – Prometheus instrumentation."""
from __future__ import annotations

from prometheus_client import Counter, Gauge, Histogram, Info

SCORING_REQUESTS = Counter(
    "sentinelguard_scoring_requests_total",
    "Total scoring requests",
    ["model_id", "risk_tier"],
)

SCORING_ERRORS = Counter(
    "sentinelguard_scoring_errors_total",
    "Total scoring errors",
    ["error_type"],
)

SCORING_LATENCY = Histogram(
    "sentinelguard_scoring_latency_seconds",
    "Scoring latency in seconds",
    buckets=[0.01, 0.025, 0.05, 0.1, 0.25, 0.5, 1.0, 2.5],
)

SHAP_LATENCY = Histogram(
    "sentinelguard_shap_latency_seconds",
    "SHAP explanation latency",
    buckets=[0.05, 0.1, 0.25, 0.5, 1.0, 2.5, 5.0],
)

FLAGGED_TRANSACTIONS = Counter(
    "sentinelguard_flagged_transactions_total",
    "Transactions flagged HIGH or CRITICAL",
    ["risk_tier"],
)

API_REQUESTS = Counter(
    "sentinelguard_api_requests_total",
    "Total API requests",
    ["method", "endpoint", "status_code"],
)

ACTIVE_MODEL = Info(
    "sentinelguard_active_model",
    "Currently loaded model info",
)

SERVICE_INFO = Info(
    "sentinelguard_service",
    "Service metadata",
)
SERVICE_INFO.info({"version": "1.0.0", "app": "SentinelGuard"})
