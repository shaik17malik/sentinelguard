"""
SentinelGuard – ModelRegistry ORM model
"""
from __future__ import annotations

import uuid
from datetime import datetime, timezone

from sqlalchemy import Boolean, Column, DateTime, Float, JSON, String

from backend.app.db.base import Base


def _uuid():
    return str(uuid.uuid4())


class ModelRegistry(Base):
    __tablename__ = "model_registry"

    id = Column(String(36), primary_key=True, default=_uuid)
    model_id = Column(String(128), unique=True, nullable=False, index=True)
    model_type = Column(String(64), nullable=True)   # e.g. "xgboost", "lightgbm"
    schema_version = Column(String(16), nullable=True)
    file_path = Column(String(512), nullable=True)
    metadata_ = Column("metadata", JSON, nullable=True)
    threshold = Column(Float, nullable=False, default=0.5)
    is_active = Column(Boolean, nullable=False, default=False)
    trained_at = Column(DateTime(timezone=True), nullable=True)
    created_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), nullable=False)
