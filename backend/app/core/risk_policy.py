"""SentinelGuard – Risk Policy Engine (versioned v1.0.0)."""
from __future__ import annotations

from dataclasses import dataclass, field
from enum import Enum
from typing import Any, Dict, List, Optional


POLICY_VERSION = "1.0.0"


class RiskTier(str, Enum):
    LOW = "LOW"
    MEDIUM = "MEDIUM"
    HIGH = "HIGH"
    CRITICAL = "CRITICAL"


@dataclass
class RuleFinding:
    rule_id: str
    rule_name: str
    severity: str          # LOW / MEDIUM / HIGH / CRITICAL
    description: str
    heuristic: bool = True
    score_contribution: int = 0  # additive risk points (not probability)


def threshold_to_tier(prob: float, settings=None) -> RiskTier:
    """Map calibrated ML probability → RiskTier using configurable thresholds."""
    if settings is None:
        low_max, med_max, high_max = 0.30, 0.60, 0.85
    else:
        low_max = settings.LOW_RISK_MAX
        med_max = settings.MEDIUM_RISK_MAX
        high_max = settings.HIGH_RISK_MAX

    if prob < low_max:
        return RiskTier.LOW
    elif prob < med_max:
        return RiskTier.MEDIUM
    elif prob < high_max:
        return RiskTier.HIGH
    else:
        return RiskTier.CRITICAL


def score_to_100(prob: float) -> int:
    """Convert probability 0-1 → risk score 0-100 (monotonic calibration)."""
    return min(100, max(0, int(round(prob * 100))))


def rule_engine(features: Dict[str, Any]) -> List[RuleFinding]:
    """
    Apply all 14 documented fraud heuristic rules.
    Returns list of triggered RuleFinding objects.
    All findings are labeled heuristic=True.
    """
    findings: List[RuleFinding] = []
    amount = float(features.get("amount", 0) or 0)
    device_risk = float(features.get("device_risk_score", 0) or 0)
    ip_risk = float(features.get("ip_risk_score", 0) or 0)
    hour = features.get("hour_of_day")
    country = str(features.get("country", "") or "")
    home_country = str(features.get("home_country", "US") or "US")
    channel = str(features.get("channel", "") or "")
    txn_type = str(features.get("transaction_type", "") or "")
    merchant_cat = str(features.get("merchant_category", "") or "")
    customer_days = float(features.get("customer_history", 0) or 0)
    is_new_device = bool(features.get("is_new_device", False))
    velocity_1h = int(features.get("velocity_1h", 0) or 0)
    prior_failures = int(features.get("prior_failures", 0) or 0)
    shared_device_accounts = int(features.get("shared_device_accounts", 0) or 0)
    sector = str(features.get("sector", "banking") or "banking")

    # Rule 1 – Unfamiliar device
    if is_new_device and device_risk > 0.5:
        findings.append(RuleFinding(
            rule_id="R01", rule_name="Unfamiliar Device",
            severity="MEDIUM",
            description="Transaction from a device not seen in customer history with elevated device risk score.",
            score_contribution=15,
        ))

    # Rule 2 – New device + unusual country
    is_foreign = country and country != home_country
    if is_new_device and is_foreign:
        findings.append(RuleFinding(
            rule_id="R02", rule_name="New Device + Foreign Country",
            severity="HIGH",
            description=f"First-seen device combined with foreign country ({country}). High-risk combination.",
            score_contribution=25,
        ))

    # Rule 3 – Sudden high-value transaction
    avg_amount = float(features.get("avg_historical_amount", amount) or amount)
    if avg_amount > 0 and amount > avg_amount * 5 and amount > 500:
        findings.append(RuleFinding(
            rule_id="R03", rule_name="Sudden High-Value Transaction",
            severity="HIGH",
            description=f"Transaction amount ${amount:.2f} is {amount/avg_amount:.1f}x the account average.",
            score_contribution=20,
        ))

    # Rule 4 – Rapid velocity
    if velocity_1h >= 5:
        findings.append(RuleFinding(
            rule_id="R04", rule_name="High Transaction Velocity",
            severity="HIGH" if velocity_1h >= 10 else "MEDIUM",
            description=f"{velocity_1h} transactions detected in the past hour (threshold: 5).",
            score_contribution=20 if velocity_1h >= 10 else 12,
        ))

    # Rule 5 – Prior failures followed by large payment
    if prior_failures >= 3 and amount > 200:
        findings.append(RuleFinding(
            rule_id="R05", rule_name="Failure-Then-Large-Payment Pattern",
            severity="HIGH",
            description=f"{prior_failures} recent failures followed by ${amount:.2f} transaction.",
            score_contribution=18,
        ))

    # Rule 6 – Suspicious IP risk
    if ip_risk > 0.75:
        findings.append(RuleFinding(
            rule_id="R06", rule_name="High IP Risk Score",
            severity="MEDIUM" if ip_risk < 0.9 else "HIGH",
            description=f"IP risk indicator {ip_risk:.2f} exceeds high-risk threshold (0.75). Synthetic risk score.",
            score_contribution=15,
        ))

    # Rule 7 – Device shared across many accounts
    if shared_device_accounts > 3:
        findings.append(RuleFinding(
            rule_id="R07", rule_name="Device Shared Across Multiple Accounts",
            severity="CRITICAL" if shared_device_accounts > 10 else "HIGH",
            description=f"Device linked to {shared_device_accounts} distinct accounts. Possible account takeover or mule network.",
            score_contribution=30,
        ))

    # Rule 8 – Unusual hour (2–5 AM)
    if hour is not None and 2 <= int(hour) <= 5:
        findings.append(RuleFinding(
            rule_id="R08", rule_name="Unusual Transaction Hour",
            severity="LOW",
            description=f"Transaction at hour {hour}:00 (2–5 AM window). Statistically unusual.",
            score_contribution=8,
        ))

    # Rule 9 – High combined device+IP risk
    combined_risk = 0.5 * device_risk + 0.5 * ip_risk
    if combined_risk > 0.8:
        findings.append(RuleFinding(
            rule_id="R09", rule_name="Combined Device+IP Risk Spike",
            severity="HIGH",
            description=f"Combined synthetic risk score {combined_risk:.2f} (device={device_risk:.2f}, ip={ip_risk:.2f}).",
            score_contribution=20,
        ))

    # Rule 10 – Merchant velocity (high-risk category)
    high_risk_cats = {"crypto_exchange", "gambling", "wire_transfer", "money_service"}
    if merchant_cat.lower() in high_risk_cats and amount > 1000:
        findings.append(RuleFinding(
            rule_id="R10", rule_name="High-Risk Merchant Category",
            severity="HIGH",
            description=f"Large amount ${amount:.2f} at high-risk merchant category: {merchant_cat}.",
            score_contribution=18,
        ))

    # Rule 11 – E-commerce risk pattern (sector adapter)
    if sector == "ecommerce":
        if channel == "web" and is_foreign and amount > 500:
            findings.append(RuleFinding(
                rule_id="R11", rule_name="E-commerce Payment Risk",
                severity="HIGH",
                description="SIMULATION: Web payment from foreign country with high amount – e-commerce fraud pattern.",
                heuristic=True, score_contribution=20,
            ))

    # Rule 12 – Telecom SIM-change simulation (sector adapter)
    if sector == "telecom":
        sim_change = bool(features.get("sim_change_flag", False))
        if sim_change:
            findings.append(RuleFinding(
                rule_id="R12", rule_name="Telecom SIM-Change Risk",
                severity="HIGH",
                description="SIMULATION: SIM change event detected on account. Possible SIM-swap fraud vector.",
                heuristic=True, score_contribution=25,
            ))

    # Rule 13 – Insurance claim anomaly simulation (sector adapter)
    if sector == "insurance":
        claim_amount = float(features.get("claim_amount", 0) or 0)
        days_since_policy = float(features.get("days_since_policy_start", 999) or 999)
        if claim_amount > 50000 and days_since_policy < 90:
            findings.append(RuleFinding(
                rule_id="R13", rule_name="Insurance Claim Anomaly",
                severity="HIGH",
                description=f"SIMULATION: Large claim ${claim_amount:.2f} within {days_since_policy:.0f} days of policy start.",
                heuristic=True, score_contribution=22,
            ))

    # Rule 14 – Crypto wallet anomaly simulation (sector adapter)
    if sector == "crypto":
        wallet_age_days = float(features.get("wallet_age_days", 999) or 999)
        if wallet_age_days < 7 and amount > 10000:
            findings.append(RuleFinding(
                rule_id="R14", rule_name="Crypto New Wallet Large Transfer",
                severity="CRITICAL",
                description=f"SIMULATION: ${amount:.2f} transfer from wallet aged {wallet_age_days:.0f} days (<7 day threshold).",
                heuristic=True, score_contribution=30,
            ))

    return findings


def recommended_action(tier: RiskTier, rules: List[RuleFinding]) -> str:
    """Return analyst-facing recommended action string. NOT an automated decision."""
    if tier == RiskTier.CRITICAL:
        return "IMMEDIATE REVIEW: Flag for senior analyst. Hold transaction pending manual investigation."
    elif tier == RiskTier.HIGH:
        rule_names = ", ".join(r.rule_name for r in rules[:3])
        return f"ESCALATE: Assign to fraud analyst. Triggered rules: {rule_names or 'ML model flag'}."
    elif tier == RiskTier.MEDIUM:
        return "MONITOR: Queue for analyst review. Apply enhanced authentication if re-attempted."
    else:
        return "PASS: Risk within acceptable parameters. Continue standard monitoring."


def format_explanation(
    prob: float,
    tier: RiskTier,
    top_shap: Optional[List[Dict]] = None,
    rules: Optional[List[RuleFinding]] = None,
) -> str:
    """Generate natural-language explanation combining ML score and rule findings."""
    lines = [
        f"Model fraud probability: {prob:.1%} → Risk tier: {tier.value}",
    ]
    if top_shap:
        drivers = [f"{f['feature']} ({'+' if f['direction']=='increase' else '-'}{abs(f['shap_value']):.3f})"
                   for f in top_shap[:3]]
        lines.append(f"Top model drivers: {', '.join(drivers)}.")
    if rules:
        rule_descs = [f"[{r.rule_id}] {r.rule_name}" for r in rules[:3]]
        lines.append(f"Business rules triggered: {'; '.join(rule_descs)}.")
    lines.append("Note: ML probability and rule findings are separate signals. Analyst judgment required.")
    return " ".join(lines)
