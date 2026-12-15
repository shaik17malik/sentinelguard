"""
SentinelGuard – ScoringResult ORM model
"""
from __future__ import annotations

import uuid
from datetime import datetime, timezone

from sqlalchemy import Column, DateTime, Float, ForeignKey, Integer, JSON, String, Text
from sqlalchemy.orm import relationship

from backend.app.db.base import Base


def _uuid():
    return str(uuid.uuid4())


class ScoringResult(Base):
    __tablename__ = "scoring_results"

    id = Column(String(36), primary_key=True, default=_uuid)
    transaction_id = Column(String(36), ForeignKey("transactions.id"), nullable=False, index=True)
    model_id = Column(String(128), nullable=False)
    model_version = Column(String(64), nullable=True)
    fraud_probability = Column(Float, nullable=False)
    risk_score = Column(Integer, nullable=False)   # 0-100
    risk_tier = Column(String(16), nullable=False)  # LOW / MEDIUM / HIGH / CRITICAL
    threshold_used = Column(Float, nullable=False)
    rule_findings = Column(JSON, nullable=True)
    shap_values = Column(JSON, nullable=True)
    explanation_text = Column(Text, nullable=True)
    recommended_action = Column(String(255), nullable=True)
    processing_ms = Column(Float, nullable=True)
    created_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), nullable=False)

    transaction = relationship("Transaction", backref="scoring_results", lazy="select")
