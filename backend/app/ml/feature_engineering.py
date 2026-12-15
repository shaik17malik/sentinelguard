"""SentinelGuard – Feature Engineering Pipeline for Synthetic Banking Data."""
from __future__ import annotations

import json
import logging
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

import joblib
import numpy as np
import pandas as pd
from sklearn.base import BaseEstimator, TransformerMixin
from sklearn.preprocessing import OrdinalEncoder, StandardScaler

log = logging.getLogger(__name__)

SCHEMA_VERSION = "banking_synthetic_v1"

REQUIRED_COLUMNS = [
    "amount", "currency", "timestamp", "transaction_type",
    "merchant_category", "country", "device_risk_score",
    "ip_risk_score", "channel", "customer_history",
]

CATEGORICAL_FEATURES = ["transaction_type", "merchant_category", "channel", "currency", "country"]
NUMERIC_FEATURES = [
    "amount_log", "device_risk_score", "ip_risk_score",
    "combined_risk_score", "is_night_hour", "is_weekend",
    "is_foreign_country", "is_new_device", "is_high_amount",
    "is_very_high_amount", "customer_tenure_days",
    "hour_sin", "hour_cos",
]

ALL_CURRENCIES = ["USD", "EUR", "GBP", "INR", "AUD", "CAD", "OTHER"]
ALL_TXN_TYPES = ["purchase", "transfer", "withdrawal", "deposit", "refund", "OTHER"]
ALL_CHANNELS = ["mobile", "web", "atm", "branch", "pos", "OTHER"]
ALL_MERCHANT_CATS = [
    "grocery", "restaurant", "gas_station", "online_retail", "electronics",
    "travel", "hotel", "pharmacy", "clothing", "entertainment",
    "utilities", "subscription", "healthcare", "education", "insurance",
    "gambling", "crypto_exchange", "wire_transfer", "money_service", "atm",
    "auto_repair", "home_improvement", "sports", "beauty", "other", "OTHER",
]
ALL_COUNTRIES = [
    "US", "GB", "DE", "FR", "IN", "AU", "CA", "SG", "JP", "BR",
    "NG", "ZA", "PK", "MX", "IT", "ES", "RU", "CN", "AE", "KE", "OTHER",
]


@dataclass
class ValidationResult:
    valid: bool
    errors: List[str] = field(default_factory=list)
    warnings: List[str] = field(default_factory=list)
    row_count: int = 0
    schema_version: str = SCHEMA_VERSION


def validate_schema(df: pd.DataFrame, strict: bool = False) -> ValidationResult:
    """Validate a DataFrame against the synthetic banking schema."""
    errors: List[str] = []
    warnings: List[str] = []

    missing = [c for c in REQUIRED_COLUMNS if c not in df.columns]
    if missing:
        errors.append(f"Missing required columns: {missing}")

    if "amount" in df.columns:
        neg = (df["amount"] <= 0).sum()
        if neg:
            errors.append(f"{neg} rows have amount <= 0")
        over = (df["amount"] > 1_000_000).sum()
        if over:
            warnings.append(f"{over} rows have amount > $1,000,000")

    if "device_risk_score" in df.columns:
        bad = ((df["device_risk_score"] < 0) | (df["device_risk_score"] > 1)).sum()
        if bad:
            errors.append(f"{bad} rows have device_risk_score outside [0,1]")

    if "ip_risk_score" in df.columns:
        bad = ((df["ip_risk_score"] < 0) | (df["ip_risk_score"] > 1)).sum()
        if bad:
            errors.append(f"{bad} rows have ip_risk_score outside [0,1]")

    dups = df.get("transaction_id", pd.Series(dtype=str)).duplicated().sum() if "transaction_id" in df.columns else 0
    if dups:
        errors.append(f"{dups} duplicate transaction_ids detected")

    nulls = df[REQUIRED_COLUMNS].isnull().sum()
    null_cols = nulls[nulls > 0]
    if not null_cols.empty:
        warnings.append(f"Null values in: {null_cols.to_dict()}")

    return ValidationResult(
        valid=len(errors) == 0,
        errors=errors,
        warnings=warnings,
        row_count=len(df),
        schema_version=SCHEMA_VERSION,
    )


class BankingFeatureTransformer(BaseEstimator, TransformerMixin):
    """
    Stateful feature transformer for the synthetic banking schema.
    fit() must only be called on training data.
    transform() applies the fitted transformers.
    """

    def __init__(self, home_country: str = "US"):
        self.home_country = home_country
        self._scaler: Optional[StandardScaler] = None
        self._cat_encoder: Optional[OrdinalEncoder] = None
        self._feature_names: List[str] = []
        self._fitted = False

    # ── Fit ───────────────────────────────────────────────────────────────────
    def fit(self, X: pd.DataFrame, y=None):
        df = self._base_features(X)
        num_df = df[NUMERIC_FEATURES].fillna(0.0)
        self._scaler = StandardScaler()
        self._scaler.fit(num_df)

        cat_df = self._safe_cat_df(X)
        self._cat_encoder = OrdinalEncoder(
            categories=[ALL_TXN_TYPES, ALL_MERCHANT_CATS, ALL_CHANNELS, ALL_CURRENCIES, ALL_COUNTRIES],
            handle_unknown="use_encoded_value",
            unknown_value=-1,
        )
        self._cat_encoder.fit(cat_df)
        self._feature_names = NUMERIC_FEATURES + CATEGORICAL_FEATURES
        self._fitted = True
        return self

    # ── Transform ─────────────────────────────────────────────────────────────
    def transform(self, X: pd.DataFrame) -> np.ndarray:
        if not self._fitted:
            raise RuntimeError("Transformer is not fitted. Call fit() first.")
        df = self._base_features(X)
        num_arr = self._scaler.transform(df[NUMERIC_FEATURES].fillna(0.0))
        cat_arr = self._cat_encoder.transform(self._safe_cat_df(X))
        return np.hstack([num_arr, cat_arr])

    def get_feature_names_out(self) -> List[str]:
        return self._feature_names

    # ── Helpers ───────────────────────────────────────────────────────────────
    def _base_features(self, X: pd.DataFrame) -> pd.DataFrame:
        df = X.copy()
        df["amount_log"] = np.log1p(df["amount"].clip(lower=0))

        # Timestamps
        if "timestamp" in df.columns:
            ts = pd.to_datetime(df["timestamp"], utc=True, errors="coerce")
            df["hour_of_day"] = ts.dt.hour.fillna(0).astype(int)
            df["day_of_week"] = ts.dt.dayofweek.fillna(0).astype(int)
        else:
            df["hour_of_day"] = 0
            df["day_of_week"] = 0

        df["hour_of_day"] = pd.Series(df["hour_of_day"], index=df.index).fillna(0).astype(int)
        df["day_of_week"] = pd.Series(df["day_of_week"], index=df.index).fillna(0).astype(int)
        df["hour_sin"] = np.sin(2 * np.pi * df["hour_of_day"] / 24)
        df["hour_cos"] = np.cos(2 * np.pi * df["hour_of_day"] / 24)
        df["is_night_hour"] = df["hour_of_day"].between(2, 5).astype(float)
        df["is_weekend"] = df["day_of_week"].isin([5, 6]).astype(float)

        # Amount flags
        df["is_high_amount"] = (df["amount"] > 1_000).astype(float)
        df["is_very_high_amount"] = (df["amount"] > 10_000).astype(float)

        # Country
        country = pd.Series(df.get("country", pd.Series("", index=df.index)), index=df.index).fillna("").astype(str)
        home = pd.Series(df.get("home_country", pd.Series(self.home_country, index=df.index)), index=df.index).fillna(self.home_country).astype(str)
        df["is_foreign_country"] = (country != home).astype(float)

        # Device
        dev = pd.Series(df.get("is_new_device", pd.Series(False, index=df.index)), index=df.index).fillna(False)
        df["is_new_device"] = dev.astype(float)

        # Risk
        dr = pd.Series(df.get("device_risk_score", pd.Series(0.0, index=df.index)), index=df.index).fillna(0.0).astype(float).clip(0, 1)
        ir = pd.Series(df.get("ip_risk_score", pd.Series(0.0, index=df.index)), index=df.index).fillna(0.0).astype(float).clip(0, 1)
        df["device_risk_score"] = dr
        df["ip_risk_score"] = ir
        df["combined_risk_score"] = 0.5 * dr + 0.5 * ir

        # Tenure
        cust_hist = pd.Series(df.get("customer_history", pd.Series(0.0, index=df.index)), index=df.index).fillna(0.0).astype(float).clip(lower=0)
        df["customer_tenure_days"] = cust_hist

        return df

    def _safe_cat_df(self, X: pd.DataFrame) -> pd.DataFrame:
        def _safe(col, known):
            s = X.get(col, pd.Series("OTHER", index=X.index)).astype(str)
            s[~s.isin(known)] = "OTHER"
            return s

        return pd.DataFrame({
            "transaction_type": _safe("transaction_type", ALL_TXN_TYPES),
            "merchant_category": _safe("merchant_category", ALL_MERCHANT_CATS),
            "channel": _safe("channel", ALL_CHANNELS),
            "currency": _safe("currency", ALL_CURRENCIES),
            "country": _safe("country", ALL_COUNTRIES),
        })

    # ── Persistence ───────────────────────────────────────────────────────────
    def save_artifacts(self, path: str) -> None:
        p = Path(path)
        p.mkdir(parents=True, exist_ok=True)
        joblib.dump(self, p / "transformer.joblib")
        log.info("Transformer saved to %s", p)

    @classmethod
    def load_artifacts(cls, path: str) -> "BankingFeatureTransformer":
        p = Path(path) / "transformer.joblib"
        obj = joblib.load(p)
        log.info("Transformer loaded from %s", p)
        return obj
