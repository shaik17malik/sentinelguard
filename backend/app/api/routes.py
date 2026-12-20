"""FastAPI routers – auth, health, model info, transactions, alerts, analytics, reports, monitoring, investigations, demo."""
from __future__ import annotations

import csv
import io
import json
import logging
import time
import uuid
from datetime import datetime, timezone
from typing import List, Optional

from fastapi import APIRouter, Depends, File, HTTPException, Query, UploadFile, status
from fastapi.responses import JSONResponse, Response, StreamingResponse
from sqlalchemy import func
from sqlalchemy.orm import Session

from backend.app.core.security import (
    create_access_token, get_current_user, require_role, verify_password,
)
from backend.app.core.config import get_settings
from backend.app.db.base import get_db
from backend.app.models.alert import Alert
from backend.app.models.audit_log import AuditLog
from backend.app.models.investigation import Investigation
from backend.app.models.scoring_result import ScoringResult
from backend.app.models.transaction import Transaction
from backend.app.models.user import User
from backend.app.schemas import (
    AlertResponse, AlertUpdate, BatchUploadResponse, BatchRowResult,
    DriftStatus, HealthResponse, InvestigationCreate, InvestigationNoteAdd,
    InvestigationUpdate, LoginRequest, ReadyResponse, ScoringResponse,
    SummaryStats, TokenResponse, TransactionCreate, TransactionResponse,
    TrendPoint, UserResponse,
)
from backend.app.services.alert_service import get_alert_service
from backend.app.services.scoring_service import get_scoring_service

log = logging.getLogger(__name__)

# ─── Auth ─────────────────────────────────────────────────────────────────────
auth_router = APIRouter(prefix="/auth", tags=["auth"])


@auth_router.post("/login", response_model=TokenResponse)
def login(payload: LoginRequest, db: Session = Depends(get_db), settings=Depends(get_settings)):
    user = db.query(User).filter(User.email == payload.email).first()
    if not user or not verify_password(payload.password, user.hashed_password):
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid credentials")
    if not user.is_active:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Account disabled")
    token = create_access_token(
        subject=user.email,
        extra_claims={"user_id": user.id, "email": user.email, "role": user.role},
    )
    db.add(AuditLog(
        id=str(uuid.uuid4()), actor_id=user.id, action="LOGIN",
        resource_type="user", resource_id=user.id,
        details={"email": user.email}, created_at=datetime.now(timezone.utc),
    ))
    db.commit()
    return TokenResponse(
        access_token=token, expires_in=settings.JWT_ACCESS_TOKEN_EXPIRE_MINUTES * 60,
        user_id=user.id, email=user.email, role=user.role,
    )


@auth_router.get("/me", response_model=UserResponse)
def me(current=Depends(get_current_user), db: Session = Depends(get_db)):
    user = db.query(User).filter(User.id == current["user_id"]).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    return user


# ─── Health ───────────────────────────────────────────────────────────────────
health_router = APIRouter(tags=["health"])


@health_router.get("/health", response_model=HealthResponse)
def health():
    return HealthResponse(status="ok", timestamp=datetime.now(timezone.utc), version="1.0.0")


@health_router.get("/ready", response_model=ReadyResponse)
def ready(db: Session = Depends(get_db)):
    db_ok = False
    model_ok = False
    try:
        db.execute(func.now() if hasattr(func, "now") else db.execute("SELECT 1"))
        db_ok = True
    except Exception:
        try:
            db.execute("SELECT 1")
            db_ok = True
        except Exception:
            pass
    try:
        from backend.app.ml.model_loader import get_active_model
        get_active_model()
        model_ok = True
    except Exception:
        pass
    return ReadyResponse(ready=db_ok and model_ok, checks={"db": db_ok, "model": model_ok})


# ─── Model Info ───────────────────────────────────────────────────────────────
model_router = APIRouter(prefix="/model", tags=["model"])


@model_router.get("/info")
def model_info(current=Depends(get_current_user)):
    from backend.app.ml.model_loader import get_active_model, get_all_model_ids
    try:
        artifacts = get_active_model()
        meta = artifacts["metadata"]
        return {
            "model_id": meta["model_id"],
            "model_type": meta.get("model_type"),
            "schema_version": meta.get("schema_version"),
            "threshold": meta.get("threshold"),
            "trained_at": meta.get("trained_at"),
            "feature_count": len(meta.get("feature_names", [])),
            "feature_names": meta.get("feature_names", []),
            "feature_importance": meta.get("feature_importance", {}),
            "metrics": meta.get("metrics", {}),
            "available_models": get_all_model_ids(),
        }
    except Exception as exc:
        raise HTTPException(status_code=503, detail=f"Model not loaded: {exc}")


# ─── Transactions ─────────────────────────────────────────────────────────────
txn_router = APIRouter(prefix="/transactions", tags=["transactions"])


def _persist_transaction(db: Session, payload: TransactionCreate, scoring: ScoringResponse) -> tuple:
    txn = Transaction(
        id=str(uuid.uuid4()),
        transaction_id=payload.transaction_id,
        account_id=payload.account_id,
        amount=payload.amount,
        currency=payload.currency,
        timestamp=payload.timestamp or datetime.now(timezone.utc),
        transaction_type=payload.transaction_type,
        merchant_category=payload.merchant_category,
        country=payload.country,
        device_id=payload.device_id,
        ip_identifier=payload.ip_identifier,
        device_risk_score=payload.device_risk_score,
        ip_risk_score=payload.ip_risk_score,
        channel=payload.channel,
        customer_history={"days": payload.customer_history},
        schema_version="banking_synthetic_v1",
        created_at=datetime.now(timezone.utc),
    )
    db.add(txn)
    db.flush()

    sr = ScoringResult(
        id=str(uuid.uuid4()),
        transaction_id=txn.id,
        model_id=scoring.model_id,
        model_version=scoring.model_version,
        fraud_probability=scoring.fraud_probability,
        risk_score=scoring.risk_score,
        risk_tier=scoring.risk_tier,
        threshold_used=scoring.threshold_used,
        rule_findings=[r.model_dump() for r in scoring.rule_findings],
        shap_values=[f.model_dump() for f in scoring.top_shap_features],
        explanation_text=scoring.explanation_text,
        recommended_action=scoring.recommended_action,
        processing_ms=scoring.processing_ms,
        created_at=datetime.now(timezone.utc),
    )
    db.add(sr)
    db.flush()
    return txn, sr


@txn_router.post("/score", response_model=ScoringResponse)
def score_transaction(
    payload: TransactionCreate,
    current=Depends(get_current_user),
    db: Session = Depends(get_db),
):
    if current["role"] not in ("admin", "analyst"):
        raise HTTPException(status_code=403, detail="Viewer accounts cannot score transactions")
    svc = get_scoring_service()
    scoring = svc.score_transaction(payload.model_dump())
    txn, sr = _persist_transaction(db, payload, scoring)
    # Auto-alert
    alert_svc = get_alert_service()
    alert_svc.auto_create_alert(db, txn.id, sr.id, scoring)
    db.commit()
    return scoring


@txn_router.post("/batch", response_model=BatchUploadResponse)
async def batch_score(
    file: UploadFile = File(...),
    current=Depends(get_current_user),
    db: Session = Depends(get_db),
):
    if current["role"] not in ("admin", "analyst"):
        raise HTTPException(status_code=403, detail="Viewer accounts cannot run batch scoring")
    if not file.filename.endswith(".csv"):
        raise HTTPException(status_code=400, detail="Only CSV files are supported")
    content = await file.read()
    if len(content) > 50 * 1024 * 1024:
        raise HTTPException(status_code=413, detail="File exceeds 50 MB limit")

    t0 = time.perf_counter()
    batch_id = str(uuid.uuid4())
    rows_results, errors = [], []
    svc = get_scoring_service()

    try:
        text = content.decode("utf-8", errors="replace")
        reader = csv.DictReader(io.StringIO(text))
        rows = list(reader)
    except Exception as exc:
        raise HTTPException(status_code=400, detail=f"CSV parse error: {exc}")

    if len(rows) > 1000:
        raise HTTPException(status_code=400, detail="Batch limit is 1000 rows")

    for i, row in enumerate(rows):
        try:
            # Sanitize: strip whitespace, cast types
            features = {k.strip(): v.strip() if isinstance(v, str) else v for k, v in row.items()}
            # Cast numeric fields
            for field in ["amount", "device_risk_score", "ip_risk_score"]:
                if field in features and features[field]:
                    features[field] = float(features[field])
            if "amount" not in features or not features["amount"]:
                raise ValueError("Missing required field: amount")
            features.setdefault("account_id", f"batch-{batch_id[:8]}")
            features.setdefault("transaction_id", str(uuid.uuid4()))
            scoring = svc.score_transaction(features, compute_shap=False)
            # Persist
            payload = TransactionCreate(**{k: v for k, v in features.items() if k in TransactionCreate.model_fields})
            txn, sr = _persist_transaction(db, payload, scoring)
            alert_svc = get_alert_service()
            alert_svc.auto_create_alert(db, txn.id, sr.id, scoring)
            rows_results.append(BatchRowResult(
                row_index=i, transaction_id=scoring.transaction_id, status="success",
                risk_tier=scoring.risk_tier, fraud_probability=scoring.fraud_probability,
                risk_score=scoring.risk_score,
            ))
        except Exception as exc:
            errors.append(BatchRowResult(row_index=i, status="error", error=str(exc)))

    db.commit()
    return BatchUploadResponse(
        batch_id=batch_id, row_count=len(rows),
        success_count=len(rows_results), error_count=len(errors),
        errors=errors, results=rows_results,
        processing_ms=round((time.perf_counter() - t0) * 1000, 2),
    )


@txn_router.get("", response_model=List[TransactionResponse])
def list_transactions(
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    risk_tier: Optional[str] = None,
    account_id: Optional[str] = None,
    start_date: Optional[datetime] = None,
    end_date: Optional[datetime] = None,
    current=Depends(get_current_user),
    db: Session = Depends(get_db),
):
    q = db.query(Transaction)
    if account_id:
        q = q.filter(Transaction.account_id == account_id)
    if start_date:
        q = q.filter(Transaction.timestamp >= start_date)
    if end_date:
        q = q.filter(Transaction.timestamp <= end_date)
    if risk_tier:
        q = q.join(ScoringResult, Transaction.id == ScoringResult.transaction_id).filter(
            ScoringResult.risk_tier == risk_tier.upper()
        )
    txns = q.order_by(Transaction.created_at.desc()).offset((page - 1) * page_size).limit(page_size).all()
    return [TransactionResponse.model_validate(t) for t in txns]


@txn_router.get("/{txn_id}", response_model=TransactionResponse)
def get_transaction(txn_id: str, current=Depends(get_current_user), db: Session = Depends(get_db)):
    txn = db.query(Transaction).filter(
        (Transaction.id == txn_id) | (Transaction.transaction_id == txn_id)
    ).first()
    if not txn:
        raise HTTPException(status_code=404, detail="Transaction not found")
    return TransactionResponse.model_validate(txn)


# ─── Alerts ───────────────────────────────────────────────────────────────────
alerts_router = APIRouter(prefix="/alerts", tags=["alerts"])


@alerts_router.get("", response_model=List[AlertResponse])
def list_alerts(
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    severity: Optional[str] = None,
    status: Optional[str] = None,
    current=Depends(get_current_user),
    db: Session = Depends(get_db),
):
    q = db.query(Alert)
    if severity:
        q = q.filter(Alert.severity == severity.upper())
    if status:
        q = q.filter(Alert.status == status.upper())
    alerts = q.order_by(Alert.created_at.desc()).offset((page - 1) * page_size).limit(page_size).all()
    return [AlertResponse.model_validate(a) for a in alerts]


@alerts_router.get("/{alert_id}", response_model=AlertResponse)
def get_alert(alert_id: str, current=Depends(get_current_user), db: Session = Depends(get_db)):
    alert = db.query(Alert).filter(Alert.id == alert_id).first()
    if not alert:
        raise HTTPException(status_code=404, detail="Alert not found")
    return AlertResponse.model_validate(alert)


@alerts_router.patch("/{alert_id}", response_model=AlertResponse)
def update_alert(
    alert_id: str,
    update: AlertUpdate,
    current=Depends(get_current_user),
    db: Session = Depends(get_db),
):
    if current["role"] == "viewer":
        raise HTTPException(status_code=403, detail="Viewers cannot update alerts")
    if current["role"] == "analyst" and update.status and update.status.upper() in ("CARD_FROZEN", "FROZEN"):
        raise HTTPException(status_code=403, detail="Only administrators can freeze cards")
    svc = get_alert_service()
    alert = svc.update_alert(db, alert_id, update.status, update.assigned_to, current["user_id"], update.note)
    if not alert:
        raise HTTPException(status_code=404, detail="Alert not found")
    return AlertResponse.model_validate(alert)


# ─── Analytics ────────────────────────────────────────────────────────────────
analytics_router = APIRouter(prefix="/analytics", tags=["analytics"])


@analytics_router.get("/summary")
def analytics_summary(current=Depends(get_current_user), db: Session = Depends(get_db)):
    total = db.query(func.count(Transaction.id)).scalar() or 0
    today = datetime.now(timezone.utc).date()
    today_start = datetime(today.year, today.month, today.day, tzinfo=timezone.utc)
    total_today = db.query(func.count(Transaction.id)).filter(Transaction.created_at >= today_start).scalar() or 0

    # Risk distribution from scoring results
    dist_rows = db.query(ScoringResult.risk_tier, func.count(ScoringResult.id)).group_by(ScoringResult.risk_tier).all()
    risk_dist = {r: c for r, c in dist_rows}

    flagged = sum(risk_dist.get(t, 0) for t in ("HIGH", "CRITICAL"))
    flagged_today_q = db.query(func.count(ScoringResult.id)).join(
        Transaction, ScoringResult.transaction_id == Transaction.id
    ).filter(
        Transaction.created_at >= today_start,
        ScoringResult.risk_tier.in_(["HIGH", "CRITICAL"])
    ).scalar() or 0

    avg_score = db.query(func.avg(ScoringResult.risk_score)).scalar() or 0.0
    alert_status = db.query(Alert.status, func.count(Alert.id)).group_by(Alert.status).all()
    alert_sev = db.query(Alert.severity, func.count(Alert.id)).group_by(Alert.severity).all()
    sev_counts = {s: c for s, c in alert_sev}

    return {
        "total_transactions": total,
        "total_today": total_today,
        "flagged_total": flagged,
        "flagged_today": flagged_today_q,
        "critical_alerts": sev_counts.get("CRITICAL", risk_dist.get("CRITICAL", 0)),
        "high_alerts": sev_counts.get("HIGH", risk_dist.get("HIGH", 0)),
        "fraud_rate_pct": round(flagged / max(total, 1) * 100, 3),
        "avg_risk_score": round(float(avg_score), 2),
        "risk_distribution": {k: v for k, v in risk_dist.items()},
        "alert_counts_by_status": {s: c for s, c in alert_status},
    }


@analytics_router.get("/trends")
def analytics_trends(days: int = Query(30, ge=1, le=90), current=Depends(get_current_user), db: Session = Depends(get_db)):
    from datetime import timedelta
    end = datetime.now(timezone.utc)
    start = end - timedelta(days=days)
    rows = db.query(
        func.date(Transaction.created_at).label("day"),
        func.count(Transaction.id).label("total"),
    ).filter(Transaction.created_at >= start).group_by(func.date(Transaction.created_at)).all()
    flagged_rows = db.query(
        func.date(Transaction.created_at).label("day"),
        func.count(Transaction.id).label("flagged"),
    ).join(ScoringResult, Transaction.id == ScoringResult.transaction_id).filter(
        Transaction.created_at >= start,
        ScoringResult.risk_tier.in_(["HIGH", "CRITICAL"])
    ).group_by(func.date(Transaction.created_at)).all()
    flagged_map = {str(r.day): r.flagged for r in flagged_rows}
    return [{"date": str(r.day), "total": r.total, "flagged": flagged_map.get(str(r.day), 0)} for r in rows]


@analytics_router.get("/fraud-patterns")
def fraud_patterns(current=Depends(get_current_user), db: Session = Depends(get_db)):
    merchant_rows = db.query(
        Transaction.merchant_category, func.count(Transaction.id)
    ).join(ScoringResult, Transaction.id == ScoringResult.transaction_id).filter(
        ScoringResult.risk_tier.in_(["HIGH", "CRITICAL"])
    ).group_by(Transaction.merchant_category).order_by(func.count(Transaction.id).desc()).limit(10).all()
    country_rows = db.query(
        Transaction.country, func.count(Transaction.id)
    ).join(ScoringResult, Transaction.id == ScoringResult.transaction_id).filter(
        ScoringResult.risk_tier.in_(["HIGH", "CRITICAL"])
    ).group_by(Transaction.country).order_by(func.count(Transaction.id).desc()).limit(10).all()
    return {
        "top_merchant_categories": [{"category": r[0], "count": r[1]} for r in merchant_rows],
        "top_countries": [{"country": r[0], "count": r[1]} for r in country_rows],
    }


@analytics_router.get("/model-performance")
def model_performance(current=Depends(get_current_user)):
    from backend.app.ml.model_loader import get_active_model
    try:
        m = get_active_model()
        return m["metadata"].get("metrics", {})
    except Exception:
        return {}


# ─── Reports ──────────────────────────────────────────────────────────────────
reports_router = APIRouter(prefix="/reports", tags=["reports"])


@reports_router.get("/export")
def export_report(
    format: str = Query("csv", pattern="^(csv|pdf)$"),
    start_date: Optional[datetime] = None,
    end_date: Optional[datetime] = None,
    risk_tier: Optional[str] = None,
    current=Depends(get_current_user),
    db: Session = Depends(get_db),
):
    q = db.query(Transaction).join(ScoringResult, Transaction.id == ScoringResult.transaction_id, isouter=True)
    if start_date:
        q = q.filter(Transaction.created_at >= start_date)
    if end_date:
        q = q.filter(Transaction.created_at <= end_date)
    if risk_tier:
        q = q.filter(ScoringResult.risk_tier == risk_tier.upper())
    txns = q.order_by(Transaction.created_at.desc()).limit(10000).all()

    if format == "csv":
        output = io.StringIO()
        writer = csv.writer(output)
        writer.writerow(["transaction_id", "account_id", "amount", "currency", "timestamp",
                         "country", "risk_tier", "risk_score", "fraud_probability"])
        for t in txns:
            sr = t.scoring_results[0] if t.scoring_results else None
            # Sanitize: prevent formula injection
            def safe(v):
                s = str(v or "")
                if s.startswith(("=", "+", "-", "@")):
                    s = "'" + s
                return s
            writer.writerow([
                safe(t.transaction_id), safe(t.account_id), safe(t.amount),
                safe(t.currency), safe(t.timestamp), safe(t.country),
                safe(sr.risk_tier if sr else ""), safe(sr.risk_score if sr else ""),
                safe(sr.fraud_probability if sr else ""),
            ])
        return Response(
            content=output.getvalue(),
            media_type="text/csv",
            headers={"Content-Disposition": "attachment; filename=sentinelguard_report.csv"},
        )
    else:
        try:
            from reportlab.lib.pagesizes import letter
            from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph
            from reportlab.lib import colors
            from reportlab.lib.styles import getSampleStyleSheet

            buf = io.BytesIO()
            doc = SimpleDocTemplate(buf, pagesize=letter)
            styles = getSampleStyleSheet()
            elements = [Paragraph("SentinelGuard – Fraud Report", styles["Title"]),
                        Paragraph(f"Generated: {datetime.now(timezone.utc).isoformat()}", styles["Normal"])]
            data = [["Transaction ID", "Account", "Amount", "Risk Tier", "Prob"]]
            for t in txns[:200]:
                sr = t.scoring_results[0] if t.scoring_results else None
                data.append([
                    (t.transaction_id or "")[:20], t.account_id or "", f"${t.amount:.2f}",
                    sr.risk_tier if sr else "", f"{sr.fraud_probability:.3f}" if sr else "",
                ])
            tbl = Table(data)
            tbl.setStyle(TableStyle([
                ("BACKGROUND", (0, 0), (-1, 0), colors.darkblue),
                ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
                ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
                ("FONTSIZE", (0, 0), (-1, -1), 8),
            ]))
            elements.append(tbl)
            doc.build(elements)
            return Response(
                content=buf.getvalue(),
                media_type="application/pdf",
                headers={"Content-Disposition": "attachment; filename=sentinelguard_report.pdf"},
            )
        except ImportError:
            raise HTTPException(status_code=501, detail="PDF generation requires reportlab")


# ─── Monitoring ───────────────────────────────────────────────────────────────
monitoring_router = APIRouter(prefix="/monitoring", tags=["monitoring"])


@monitoring_router.get("/drift")
def drift_status(current=Depends(get_current_user), db: Session = Depends(get_db)):
    from backend.app.models.drift_report import DriftReport
    latest = db.query(DriftReport).order_by(DriftReport.created_at.desc()).first()
    if not latest:
        return {"status": "unavailable", "message": "No drift reports found. Run drift check script to generate."}
    return {
        "status": "available",
        "psi_score": latest.psi_score,
        "checked_at": latest.created_at.isoformat() if latest.created_at else None,
        "details": latest.report_data,
    }


@monitoring_router.get("/metrics")
def prometheus_metrics():
    from prometheus_client import CONTENT_TYPE_LATEST, generate_latest
    return Response(content=generate_latest(), media_type=CONTENT_TYPE_LATEST)


# ─── Investigations ───────────────────────────────────────────────────────────
inv_router = APIRouter(prefix="/investigations", tags=["investigations"])


@inv_router.post("")
def create_investigation(
    payload: InvestigationCreate,
    current=Depends(get_current_user),
    db: Session = Depends(get_db),
):
    if current["role"] not in ("admin", "analyst"):
        raise HTTPException(status_code=403, detail="Only administrators and analysts can create investigations")
    alert = db.query(Alert).filter(Alert.id == payload.alert_id).first()
    if not alert:
        raise HTTPException(status_code=404, detail="Alert not found")
    inv = Investigation(
        id=str(uuid.uuid4()),
        alert_id=payload.alert_id,
        investigator_id=current["user_id"],
        status="OPEN",
        notes=[{"text": payload.notes, "actor": current["email"], "timestamp": datetime.now(timezone.utc).isoformat()}] if payload.notes else [],
        created_at=datetime.now(timezone.utc),
    )
    db.add(inv)
    db.commit()
    db.refresh(inv)
    return {"id": inv.id, "alert_id": inv.alert_id, "status": inv.status}


@inv_router.get("")
def list_investigations(current=Depends(get_current_user), db: Session = Depends(get_db)):
    invs = db.query(Investigation).order_by(Investigation.created_at.desc()).limit(50).all()
    return [{"id": i.id, "alert_id": i.alert_id, "status": i.status, "created_at": i.created_at.isoformat()} for i in invs]


@inv_router.get("/{inv_id}")
def get_investigation(inv_id: str, current=Depends(get_current_user), db: Session = Depends(get_db)):
    inv = db.query(Investigation).filter(Investigation.id == inv_id).first()
    if not inv:
        raise HTTPException(status_code=404, detail="Investigation not found")
    return {"id": inv.id, "alert_id": inv.alert_id, "status": inv.status,
            "decision": inv.decision, "notes": inv.notes or [],
            "created_at": inv.created_at.isoformat()}


@inv_router.post("/{inv_id}/notes")
def add_note(
    inv_id: str, note: InvestigationNoteAdd,
    current=Depends(get_current_user), db: Session = Depends(get_db),
):
    if current["role"] not in ("admin", "analyst"):
        raise HTTPException(status_code=403, detail="Only administrators and analysts can add investigation notes")
    inv = db.query(Investigation).filter(Investigation.id == inv_id).first()
    if not inv:
        raise HTTPException(status_code=404, detail="Investigation not found")
    notes = list(inv.notes or [])
    notes.append({"text": note.text, "actor": current["email"], "timestamp": datetime.now(timezone.utc).isoformat()})
    inv.notes = notes
    db.commit()
    return {"notes_count": len(notes)}


@inv_router.patch("/{inv_id}")
def update_investigation(
    inv_id: str, update: InvestigationUpdate,
    current=Depends(get_current_user), db: Session = Depends(get_db),
):
    if current["role"] not in ("admin", "analyst"):
        raise HTTPException(status_code=403, detail="Only administrators and analysts can update investigations")
    inv = db.query(Investigation).filter(Investigation.id == inv_id).first()
    if not inv:
        raise HTTPException(status_code=404, detail="Investigation not found")
    if update.status:
        inv.status = update.status
    if update.decision:
        inv.decision = update.decision
        inv.closed_at = datetime.now(timezone.utc)
    db.commit()
    return {"id": inv.id, "status": inv.status, "decision": inv.decision}


# ─── Demo (dev only) ──────────────────────────────────────────────────────────
demo_router = APIRouter(prefix="/demo", tags=["demo"])


@demo_router.post("/generate")
def generate_demo(count: int = Query(5, ge=1, le=20), current=Depends(get_current_user), db: Session = Depends(get_db)):
    if current["role"] not in ("admin", "analyst"):
        raise HTTPException(status_code=403, detail="Viewer accounts cannot generate demo transactions")
    from backend.app.core.config import get_settings
    if not get_settings().is_development:
        raise HTTPException(status_code=403, detail="Demo endpoint only available in development mode")
    import numpy as np
    rng = np.random.default_rng()
    svc = get_scoring_service()
    results = []
    for _ in range(count):
        features = {
            "transaction_id": str(uuid.uuid4()),
            "account_id": f"ACC-{rng.integers(0, 5000):06d}",
            "amount": float(np.clip(rng.lognormal(5, 1.5), 1, 50000)),
            "currency": rng.choice(["USD", "EUR", "GBP"]),
            "transaction_type": rng.choice(["purchase", "transfer", "withdrawal"]),
            "merchant_category": rng.choice(["online_retail", "grocery", "gambling", "electronics"]),
            "country": rng.choice(["US", "GB", "NG", "CN", "DE"]),
            "home_country": "US",
            "device_risk_score": float(rng.beta(1.5, 10)),
            "ip_risk_score": float(rng.beta(1.5, 10)),
            "channel": rng.choice(["mobile", "web", "atm"]),
            "customer_history": int(rng.integers(1, 2000)),
            "is_new_device": bool(rng.random() < 0.1),
            "avg_historical_amount": float(rng.uniform(50, 500)),
            "hour_of_day": int(rng.integers(0, 24)),
            "velocity_1h": int(rng.integers(0, 8)),
        }
        try:
            scoring = svc.score_transaction(features, compute_shap=False)
            from backend.app.schemas import TransactionCreate
            payload = TransactionCreate(**{k: v for k, v in features.items() if k in TransactionCreate.model_fields})
            txn, sr = _persist_transaction(db, payload, scoring)
            alert_svc = get_alert_service()
            alert_svc.auto_create_alert(db, txn.id, sr.id, scoring)
            results.append({"transaction_id": scoring.transaction_id, "risk_tier": scoring.risk_tier,
                            "fraud_probability": scoring.fraud_probability})
        except Exception as exc:
            results.append({"error": str(exc)})
    db.commit()
    return {"generated": count, "results": results, "note": "Simulated demo transactions. Not real banking data."}
