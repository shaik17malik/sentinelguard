"""
SentinelGuard – DriftReport ORM model
"""
from __future__ import annotations

import uuid
from datetime import datetime, timezone

from sqlalchemy import Column, DateTime, Float, JSON, String

from backend.app.db.base import Base


def _uuid():
    return str(uuid.uuid4())


class DriftReport(Base):
    __tablename__ = "drift_reports"

    id = Column(String(36), primary_key=True, default=_uuid)
    model_id = Column(String(128), nullable=False, index=True)
    report_data = Column(JSON, nullable=True)
    psi_score = Column(Float, nullable=True)
    status = Column(String(32), nullable=False, default="pending")  # pending / done / error
    created_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), nullable=False)
