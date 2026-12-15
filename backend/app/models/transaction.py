"""
SentinelGuard – Transaction ORM model
"""
from __future__ import annotations

import uuid
from datetime import datetime, timezone

from sqlalchemy import JSON, Column, DateTime, Float, Integer, String, Text
from sqlalchemy.dialects.postgresql import UUID as PG_UUID

from backend.app.db.base import Base


def _uuid():
    return str(uuid.uuid4())


class Transaction(Base):
    __tablename__ = "transactions"

    id = Column(String(36), primary_key=True, default=_uuid)
    transaction_id = Column(String(128), unique=True, nullable=False, index=True)
    account_id = Column(String(128), nullable=False, index=True)
    amount = Column(Float, nullable=False)
    currency = Column(String(8), nullable=False, default="USD")
    timestamp = Column(DateTime(timezone=True), nullable=False, default=lambda: datetime.now(timezone.utc))
    transaction_type = Column(String(64), nullable=True)
    merchant_category = Column(String(128), nullable=True)
    country = Column(String(64), nullable=True)
    device_id = Column(String(128), nullable=True)
    ip_identifier = Column(String(64), nullable=True)
    device_risk_score = Column(Float, nullable=True)
    ip_risk_score = Column(Float, nullable=True)
    channel = Column(String(64), nullable=True)
    customer_history = Column(JSON, nullable=True)
    raw_features = Column(JSON, nullable=True)
    schema_version = Column(String(16), nullable=False, default="1.0")
    created_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), nullable=False)
