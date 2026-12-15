"""SentinelGuard – Synthetic Banking Transaction Generator.

Usage:
    python scripts/generate_synthetic_data.py

Outputs:
    data/synthetic/banking_transactions.csv
    data/synthetic/dataset_metadata.json
"""
from __future__ import annotations

import hashlib
import json
import os
import sys
import uuid
from datetime import datetime, timedelta, timezone
from pathlib import Path

import numpy as np
import pandas as pd

# ── Ensure project root is on path ────────────────────────────────────────────
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

SEED = 42
N = 50_000
FRAUD_RATE = 0.008
OUT_DIR = ROOT / "data" / "synthetic"
OUT_CSV = OUT_DIR / "banking_transactions.csv"
META_PATH = OUT_DIR / "dataset_metadata.json"

SCHEMA_VERSION = "banking_synthetic_v1"

CURRENCIES = ["USD", "EUR", "GBP", "INR", "AUD", "CAD"]
CUR_WEIGHTS = [0.60, 0.15, 0.08, 0.07, 0.05, 0.05]

COUNTRIES = [
    "US", "GB", "DE", "FR", "IN", "AU", "CA", "SG", "JP", "BR",
    "NG", "ZA", "PK", "MX", "IT", "ES", "RU", "CN", "AE", "KE",
]
HOME_PROB = 0.80  # 80 % transactions from home country

TXN_TYPES = ["purchase", "transfer", "withdrawal", "deposit", "refund"]
TXN_WEIGHTS = [0.55, 0.20, 0.12, 0.10, 0.03]

MERCHANT_CATS = [
    "grocery", "restaurant", "gas_station", "online_retail", "electronics",
    "travel", "hotel", "pharmacy", "clothing", "entertainment",
    "utilities", "subscription", "healthcare", "education", "insurance",
    "gambling", "crypto_exchange", "wire_transfer", "money_service", "atm",
    "auto_repair", "home_improvement", "sports", "beauty", "other",
]

CHANNELS = ["mobile", "web", "atm", "branch", "pos"]
CHAN_WEIGHTS = [0.40, 0.25, 0.15, 0.10, 0.10]

N_ACCOUNTS = 5_000
N_DEVICES = 2_500   # many accounts share devices in fraud scenarios


def _make_device_pool(rng: np.random.Generator, n_accounts: int) -> dict:
    """Assign 1-3 primary devices per account; some devices shared (fraud scenario)."""
    pool = {}
    all_device_ids = [f"DEV-{rng.integers(0, 0xFFFFFFFF):08X}"
                      for _ in range(N_DEVICES)]
    for acc_idx in range(n_accounts):
        acc_id = f"ACC-{acc_idx:06d}"
        n_devs = rng.choice([1, 2, 3], p=[0.70, 0.20, 0.10])
        # 5% of accounts share a "suspicious" device (fraud cluster)
        if rng.random() < 0.05:
            primary = all_device_ids[rng.integers(0, 50)]  # small pool = shared device
        else:
            primary = all_device_ids[rng.integers(50, N_DEVICES)]
        devices = [primary] + [all_device_ids[rng.integers(0, N_DEVICES)] for _ in range(n_devs - 1)]
        pool[acc_id] = devices
    return pool


def generate(seed: int = SEED, n: int = N, fraud_rate: float = FRAUD_RATE) -> pd.DataFrame:
    rng = np.random.default_rng(seed)
    OUT_DIR.mkdir(parents=True, exist_ok=True)

    base_time = datetime(2024, 1, 1, 0, 0, 0, tzinfo=timezone.utc)
    span_seconds = 90 * 24 * 3600  # 90-day window

    # ── Account pool ──────────────────────────────────────────────────────────
    account_ids = [f"ACC-{i:06d}" for i in range(N_ACCOUNTS)]
    home_countries = {acc: rng.choice(COUNTRIES) for acc in account_ids}
    customer_history_days = {
        acc: int(rng.integers(1, 3650)) for acc in account_ids
    }
    avg_amounts = {acc: float(np.exp(rng.uniform(3.5, 7.5))) for acc in account_ids}

    device_pool = _make_device_pool(rng, N_ACCOUNTS)

    rows = []
    for i in range(n):
        acc_id = rng.choice(account_ids)
        home = home_countries[acc_id]
        devices = device_pool[acc_id]

        # Realistic timestamp (skewed toward daytime hours, UTC)
        ts_offset = rng.integers(0, span_seconds)
        ts = base_time + timedelta(seconds=int(ts_offset))
        hour = ts.hour
        # Downsample night hours
        if hour < 6 and rng.random() < 0.6:
            ts += timedelta(hours=int(rng.integers(6, 20)))
            hour = ts.hour

        # Amount: log-normal, clipped
        base_avg = avg_amounts[acc_id]
        amount = float(np.clip(rng.lognormal(np.log(base_avg), 1.0), 0.5, 50_000))

        currency = rng.choice(CURRENCIES, p=CUR_WEIGHTS)
        txn_type = rng.choice(TXN_TYPES, p=TXN_WEIGHTS)
        merchant_cat = rng.choice(MERCHANT_CATS)
        channel = rng.choice(CHANNELS, p=CHAN_WEIGHTS)

        # Country
        if rng.random() < HOME_PROB:
            country = home
        else:
            country = rng.choice([c for c in COUNTRIES if c != home])

        # Device
        device_id = rng.choice(devices)
        is_new_device = rng.random() < 0.05  # 5 % chance new device

        # Synthetic risk scores (heuristic, not real IP/device data)
        device_risk = float(np.clip(rng.beta(1.5, 10), 0, 1))
        ip_risk = float(np.clip(rng.beta(1.5, 10), 0, 1))

        # IP identifier (hashed synthetic)
        ip_raw = f"192.168.{rng.integers(0,256)}.{rng.integers(0,256)}"
        ip_identifier = hashlib.sha256(ip_raw.encode()).hexdigest()[:16]

        cust_days = customer_history_days[acc_id]

        # ── Fraud label injection ──────────────────────────────────────────────
        fraud_prob = fraud_rate  # base rate
        if is_new_device and country != home:
            fraud_prob += 0.12
        if amount > base_avg * 8 and amount > 1_000:
            fraud_prob += 0.08
        if 2 <= hour <= 5:
            fraud_prob += 0.04
        if device_risk > 0.75 and ip_risk > 0.75:
            fraud_prob += 0.10
        if merchant_cat in {"gambling", "crypto_exchange", "wire_transfer"}:
            fraud_prob += 0.03
        if cust_days < 30:
            fraud_prob += 0.03

        fraud_label = int(rng.random() < min(fraud_prob, 0.60))
        chargeback = int(fraud_label == 1 and rng.random() < 0.35)

        rows.append({
            "transaction_id": f"{rng.integers(0,0xFFFFFFFF):08x}-{rng.integers(0,0xFFFF):04x}-{rng.integers(0,0xFFFF):04x}-{rng.integers(0,0xFFFF):04x}-{rng.integers(0,0xFFFFFFFFFFFF):012x}",
            "account_id": acc_id,
            "amount": round(amount, 2),
            "currency": currency,
            "timestamp": ts.isoformat(),
            "transaction_type": txn_type,
            "merchant_category": merchant_cat,
            "country": country,
            "home_country": home,
            "device_id": device_id,
            "is_new_device": is_new_device,
            "ip_identifier": ip_identifier,
            "device_risk_score": round(device_risk, 4),
            "ip_risk_score": round(ip_risk, 4),
            "channel": channel,
            "customer_history": cust_days,
            "avg_historical_amount": round(base_avg, 2),
            "hour_of_day": hour,
            "chargeback_label": chargeback,
            "fraud_label": fraud_label,
        })

    df = pd.DataFrame(rows)
    df.to_csv(OUT_CSV, index=False)

    n_fraud = int(df["fraud_label"].sum())
    metadata = {
        "schema_version": SCHEMA_VERSION,
        "seed": seed,
        "total_rows": len(df),
        "fraud_count": n_fraud,
        "fraud_rate": round(n_fraud / len(df), 6),
        "legitimate_count": len(df) - n_fraud,
        "columns": list(df.columns),
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "source": "locally_generated_synthetic",
        "note": "All identifiers, accounts, devices, IPs and amounts are synthetic. Not real customer data.",
    }
    with open(META_PATH, "w") as f:
        json.dump(metadata, f, indent=2)

    return df


if __name__ == "__main__":
    print("Generating synthetic banking transactions …")
    df = generate()
    n_fraud = df["fraud_label"].sum()
    print(f"  Rows: {len(df):,}")
    print(f"  Fraud: {n_fraud:,}  ({n_fraud/len(df):.3%})")
    print(f"  Amount range: ${df['amount'].min():.2f} – ${df['amount'].max():.2f}")
    print(f"  Saved → {OUT_CSV}")
    print(f"  Metadata → {OUT_DIR / 'dataset_metadata.json'}")
