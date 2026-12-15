"""
SentinelGuard – Investigation ORM model
"""
from __future__ import annotations

import uuid
from datetime import datetime, timezone

from sqlalchemy import Column, DateTime, ForeignKey, JSON, String, Text
from sqlalchemy.orm import relationship

from backend.app.db.base import Base


def _uuid():
    return str(uuid.uuid4())


class Investigation(Base):
    __tablename__ = "investigations"

    id = Column(String(36), primary_key=True, default=_uuid)
    alert_id = Column(String(36), ForeignKey("alerts.id"), nullable=False, index=True)
    investigator_id = Column(String(36), ForeignKey("users.id"), nullable=False, index=True)
    status = Column(String(32), nullable=False, default="open")
    notes = Column(JSON, nullable=True, default=list)   # list of {ts, author, text}
    decision = Column(String(64), nullable=True)         # e.g. "confirmed_fraud", "false_positive"
    created_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), nullable=False)
    closed_at = Column(DateTime(timezone=True), nullable=True)

    alert = relationship("Alert", backref="investigations", lazy="select")
    investigator = relationship("User", backref="investigations", lazy="select")
