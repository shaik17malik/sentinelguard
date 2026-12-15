"""
SentinelGuard – Alert ORM model
"""
from __future__ import annotations

import uuid
from datetime import datetime, timezone

from sqlalchemy import Column, DateTime, ForeignKey, String, Text
from sqlalchemy.orm import relationship

from backend.app.db.base import Base


def _uuid():
    return str(uuid.uuid4())


class Alert(Base):
    __tablename__ = "alerts"

    id = Column(String(36), primary_key=True, default=_uuid)
    transaction_id = Column(String(36), ForeignKey("transactions.id"), nullable=False, index=True)
    scoring_result_id = Column(String(36), ForeignKey("scoring_results.id"), nullable=True, index=True)
    # Severity: LOW / MEDIUM / HIGH / CRITICAL
    severity = Column(String(16), nullable=False, default="MEDIUM")
    # Status: OPEN / ASSIGNED / INVESTIGATING / RESOLVED / CLOSED
    status = Column(String(32), nullable=False, default="OPEN")
    assigned_to = Column(String(36), ForeignKey("users.id"), nullable=True)
    title = Column(String(512), nullable=False)
    description = Column(Text, nullable=True)
    created_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), nullable=False)
    updated_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc),
                        onupdate=lambda: datetime.now(timezone.utc), nullable=False)

    transaction = relationship("Transaction", backref="alerts", lazy="select")
    scoring_result = relationship("ScoringResult", backref="alerts", lazy="select")
    assignee = relationship("User", backref="assigned_alerts", lazy="select")
