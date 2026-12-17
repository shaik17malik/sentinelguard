"""
SentinelGuard – Application Configuration
Reads from .env via pydantic-settings.
"""
from __future__ import annotations

import os
from functools import lru_cache
from typing import List, Union

from pydantic import field_validator, AnyUrl
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore",
    )

    # ── App ───────────────────────────────────────────────────────────────────
    APP_ENV: str = "development"
    APP_HOST: str = "0.0.0.0"
    APP_PORT: int = 8000
    LOG_LEVEL: str = "INFO"

    # ── Database ──────────────────────────────────────────────────────────────
    DATABASE_URL: str = "sqlite:///./sentinelguard.db"

    # ── JWT ───────────────────────────────────────────────────────────────────
    JWT_SECRET_KEY: str = "CHANGE_ME_in_production_32bytes!!"
    JWT_ALGORITHM: str = "HS256"
    JWT_ACCESS_TOKEN_EXPIRE_MINUTES: int = 60

    # ── Model ─────────────────────────────────────────────────────────────────
    MODEL_DIR: str = "models"
    ACTIVE_MODEL_ID: str = "xgboost_synthetic_v1"

    # ── Risk thresholds ───────────────────────────────────────────────────────
    FRAUD_THRESHOLD: float = 0.5
    LOW_RISK_MAX: float = 0.3
    MEDIUM_RISK_MAX: float = 0.6
    HIGH_RISK_MAX: float = 0.85

    # ── Performance ───────────────────────────────────────────────────────────
    SHAP_CACHE_SIZE: int = 1000
    BATCH_MAX_SIZE: int = 1000

    # ── CORS ──────────────────────────────────────────────────────────────────
    CORS_ORIGINS: Union[List[str], str] = ["http://localhost:8501", "http://localhost:3000"]

    @field_validator("CORS_ORIGINS", mode="after")
    @classmethod
    def parse_cors(cls, v):
        if isinstance(v, str):
            import json
            try:
                parsed = json.loads(v)
                if isinstance(parsed, list):
                    return parsed
            except Exception:
                pass
            return [origin.strip() for origin in v.split(",") if origin.strip()]
        return v

    @property
    def is_production(self) -> bool:
        return self.APP_ENV.lower() == "production"

    @property
    def is_development(self) -> bool:
        return self.APP_ENV.lower() != "production"

    @property
    def is_sqlite(self) -> bool:
        return self.DATABASE_URL.startswith("sqlite")


@lru_cache()
def get_settings() -> Settings:
    """Return cached Settings instance."""
    return Settings()
