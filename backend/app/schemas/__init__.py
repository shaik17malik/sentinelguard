"""SentinelGuard – Pydantic v2 schemas."""
from __future__ import annotations
from datetime import datetime
from typing import Any, Dict, List, Optional
from pydantic import BaseModel, Field, field_validator
import uuid


ALLOWED_CURRENCIES = ["USD", "EUR", "GBP", "INR", "AUD", "CAD"]
ALLOWED_TXN_TYPES = ["purchase", "transfer", "withdrawal", "deposit", "refund"]
ALLOWED_CHANNELS = ["mobile", "web", "atm", "branch", "pos"]


class TransactionCreate(BaseModel):
    transaction_id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    account_id: str = Field(..., min_length=1, max_length=128)
    amount: float = Field(..., gt=0, le=1_000_000)
    currency: str = Field(default="USD")
    timestamp: Optional[datetime] = None
    transaction_type: Optional[str] = None
    merchant_category: Optional[str] = None
    country: Optional[str] = None
    home_country: Optional[str] = "US"
    device_id: Optional[str] = None
    is_new_device: bool = False
    ip_identifier: Optional[str] = None
    device_risk_score: float = Field(default=0.0, ge=0.0, le=1.0)
    ip_risk_score: float = Field(default=0.0, ge=0.0, le=1.0)
    channel: Optional[str] = None
    customer_history: Optional[int] = Field(default=365, ge=0)
    avg_historical_amount: Optional[float] = Field(default=None, ge=0)
    velocity_1h: int = Field(default=0, ge=0)
    prior_failures: int = Field(default=0, ge=0)
    shared_device_accounts: int = Field(default=1, ge=0)
    sector: str = Field(default="banking")
    # Sector-specific fields
    sim_change_flag: bool = False
    claim_amount: Optional[float] = None
    days_since_policy_start: Optional[float] = None
    wallet_age_days: Optional[float] = None

    @field_validator("currency")
    @classmethod
    def validate_currency(cls, v):
        if v not in ALLOWED_CURRENCIES:
            raise ValueError(f"currency must be one of {ALLOWED_CURRENCIES}")
        return v

    @field_validator("timestamp", mode="before")
    @classmethod
    def set_timestamp(cls, v):
        if v is None:
            from datetime import timezone
            return datetime.now(timezone.utc)
        return v


class ShapFeature(BaseModel):
    feature: str
    shap_value: float
    direction: str
    abs_value: float


class RuleFindingSchema(BaseModel):
    rule_id: str
    rule_name: str
    severity: str
    description: str
    heuristic: bool = True
    score_contribution: int = 0


class ScoringResponse(BaseModel):
    transaction_id: str
    model_id: str
    model_version: Optional[str] = None
    fraud_probability: float
    risk_score: int
    risk_tier: str
    threshold_used: float
    is_fraud_predicted: bool
    rule_findings: List[RuleFindingSchema] = []
    top_shap_features: List[ShapFeature] = []
    explanation_text: str
    recommended_action: str
    processing_ms: float
    policy_version: str = "1.0.0"


class BatchRowResult(BaseModel):
    row_index: int
    transaction_id: Optional[str] = None
    status: str  # success / error
    error: Optional[str] = None
    risk_tier: Optional[str] = None
    fraud_probability: Optional[float] = None
    risk_score: Optional[int] = None


class BatchUploadResponse(BaseModel):
    batch_id: str
    row_count: int
    success_count: int
    error_count: int
    errors: List[BatchRowResult] = []
    results: List[BatchRowResult] = []
    processing_ms: float


class TransactionResponse(BaseModel):
    id: str
    transaction_id: str
    account_id: str
    amount: float
    currency: str
    timestamp: Optional[datetime]
    transaction_type: Optional[str]
    merchant_category: Optional[str]
    country: Optional[str]
    device_id: Optional[str]
    device_risk_score: Optional[float]
    ip_risk_score: Optional[float]
    channel: Optional[str]
    schema_version: str
    created_at: datetime
    scoring: Optional[ScoringResponse] = None

    model_config = {"from_attributes": True}


class AlertResponse(BaseModel):
    id: str
    transaction_id: str
    severity: str
    status: str
    assigned_to: Optional[str]
    title: str
    description: Optional[str]
    created_at: datetime
    updated_at: Optional[datetime]

    model_config = {"from_attributes": True}


class AlertUpdate(BaseModel):
    status: Optional[str] = None
    assigned_to: Optional[str] = None
    note: Optional[str] = None


class LoginRequest(BaseModel):
    email: str
    password: str


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    expires_in: int
    user_id: str
    email: str
    role: str


class UserResponse(BaseModel):
    id: str
    email: str
    full_name: str
    role: str
    is_active: bool
    created_at: datetime

    model_config = {"from_attributes": True}


class InvestigationCreate(BaseModel):
    alert_id: str
    notes: Optional[str] = None


class InvestigationNoteAdd(BaseModel):
    text: str = Field(..., min_length=1, max_length=5000)


class InvestigationUpdate(BaseModel):
    status: Optional[str] = None
    decision: Optional[str] = None


class SummaryStats(BaseModel):
    total_transactions: int
    total_today: int
    flagged_total: int
    flagged_today: int
    fraud_rate_pct: float
    avg_risk_score: float
    risk_distribution: Dict[str, int]
    alert_counts_by_status: Dict[str, int]


class TrendPoint(BaseModel):
    date: str
    total: int
    flagged: int


class DriftStatus(BaseModel):
    status: str  # available / unavailable
    psi_score: Optional[float] = None
    checked_at: Optional[datetime] = None
    details: Optional[Dict[str, Any]] = None


class HealthResponse(BaseModel):
    status: str
    timestamp: datetime
    version: str


class ReadyResponse(BaseModel):
    ready: bool
    checks: Dict[str, bool]
