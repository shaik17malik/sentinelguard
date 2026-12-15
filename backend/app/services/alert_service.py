"""SentinelGuard – Alert lifecycle service."""
from __future__ import annotations

import logging
import uuid
from datetime import datetime, timezone
from typing import Optional

from sqlalchemy.orm import Session

from backend.app.models.alert import Alert
from backend.app.models.audit_log import AuditLog
from backend.app.schemas import ScoringResponse

log = logging.getLogger(__name__)

AUTO_ALERT_TIERS = {"HIGH", "CRITICAL"}


class AlertService:
    def auto_create_alert(
        self,
        db: Session,
        transaction_db_id: str,
        scoring_result_db_id: str,
        scoring: ScoringResponse,
    ) -> Optional[Alert]:
        """Create an alert if the risk tier warrants it."""
        if scoring.risk_tier not in AUTO_ALERT_TIERS:
            return None

        alert = Alert(
            id=str(uuid.uuid4()),
            transaction_id=transaction_db_id,
            scoring_result_id=scoring_result_db_id,
            severity=scoring.risk_tier,
            status="OPEN",
            title=f"[{scoring.risk_tier}] Fraud risk on transaction {scoring.transaction_id[:8]}…",
            description=(
                f"Model probability: {scoring.fraud_probability:.1%}. "
                f"Risk score: {scoring.risk_score}/100. "
                f"{scoring.recommended_action}"
            ),
            created_at=datetime.now(timezone.utc),
            updated_at=datetime.now(timezone.utc),
        )
        db.add(alert)

        audit = AuditLog(
            id=str(uuid.uuid4()),
            action="AUTO_ALERT_CREATED",
            resource_type="alert",
            resource_id=alert.id,
            details={
                "risk_tier": scoring.risk_tier,
                "fraud_probability": scoring.fraud_probability,
                "transaction_id": scoring.transaction_id,
            },
            created_at=datetime.now(timezone.utc),
        )
        db.add(audit)
        log.info("Auto-alert created: %s (%s)", alert.id, scoring.risk_tier)
        return alert

    def update_alert(
        self,
        db: Session,
        alert_id: str,
        status: Optional[str],
        assigned_to: Optional[str],
        actor_id: Optional[str],
        note: Optional[str] = None,
    ) -> Optional[Alert]:
        alert = db.query(Alert).filter(Alert.id == alert_id).first()
        if not alert:
            return None

        old_status = alert.status
        if status:
            alert.status = status
        if assigned_to is not None:
            alert.assigned_to = assigned_to
        alert.updated_at = datetime.now(timezone.utc)

        audit = AuditLog(
            id=str(uuid.uuid4()),
            actor_id=actor_id,
            action="ALERT_UPDATED",
            resource_type="alert",
            resource_id=alert_id,
            details={
                "old_status": old_status,
                "new_status": status,
                "assigned_to": assigned_to,
                "note": note,
            },
            created_at=datetime.now(timezone.utc),
        )
        db.add(audit)
        db.commit()
        db.refresh(alert)
        return alert


_alert_service = AlertService()


def get_alert_service() -> AlertService:
    return _alert_service
