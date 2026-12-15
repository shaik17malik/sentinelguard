"""SentinelGuard – Full reproducible training pipeline.

Usage (from sentinelguard/ directory):
    python scripts/train_model.py

Outputs models to models/<model_id>/ with:
    model.joblib, transformer.joblib, metadata.json
"""
from __future__ import annotations

import json
import logging
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

import joblib
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
)
log = logging.getLogger("train")

from sklearn.calibration import CalibratedClassifierCV
from sklearn.ensemble import RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (
    average_precision_score, classification_report, confusion_matrix,
    f1_score, precision_score, recall_score, roc_auc_score,
)

from backend.app.ml.feature_engineering import (
    BankingFeatureTransformer, validate_schema,
)

try:
    from xgboost import XGBClassifier
    HAS_XGB = True
except ImportError:
    HAS_XGB = False
    log.warning("XGBoost not available – skipping XGB model.")

DATA_CSV = ROOT / "data" / "synthetic" / "banking_transactions.csv"
MODELS_DIR = ROOT / "models"
REGISTRY_PATH = MODELS_DIR / "model_registry.json"

TARGET_COL = "fraud_label"
FEATURE_COLS = [
    "amount", "currency", "timestamp", "transaction_type",
    "merchant_category", "country", "home_country", "device_risk_score",
    "ip_risk_score", "channel", "customer_history", "is_new_device",
    "avg_historical_amount", "hour_of_day",
]


# ── Helpers ───────────────────────────────────────────────────────────────────

def chronological_split(df: pd.DataFrame, train_frac=0.70, val_frac=0.15):
    """Strict chronological split to avoid temporal leakage."""
    df = df.sort_values("timestamp").reset_index(drop=True)
    n = len(df)
    t1 = int(n * train_frac)
    t2 = int(n * (train_frac + val_frac))
    return df.iloc[:t1], df.iloc[t1:t2], df.iloc[t2:]


def best_threshold(y_true, y_prob, min_recall=0.80):
    """Find threshold maximising F1 subject to recall >= min_recall. Uses VAL set only."""
    thresholds = np.linspace(0.01, 0.99, 200)
    best_f1, best_thr = 0.0, 0.5
    for thr in thresholds:
        preds = (y_prob >= thr).astype(int)
        rec = recall_score(y_true, preds, zero_division=0)
        if rec < min_recall:
            continue
        f1 = f1_score(y_true, preds, zero_division=0)
        if f1 > best_f1:
            best_f1, best_thr = f1, thr
    return best_thr


def evaluate(y_true, y_prob, threshold, split_name="test"):
    preds = (y_prob >= threshold).astype(int)
    cm = confusion_matrix(y_true, preds)
    tn, fp, fn, tp = cm.ravel() if cm.shape == (2, 2) else (0, 0, 0, 0)
    precision = precision_score(y_true, preds, zero_division=0)
    recall = recall_score(y_true, preds, zero_division=0)
    f1 = f1_score(y_true, preds, zero_division=0)
    roc_auc = roc_auc_score(y_true, y_prob) if len(np.unique(y_true)) > 1 else 0.0
    pr_auc = average_precision_score(y_true, y_prob) if len(np.unique(y_true)) > 1 else 0.0
    fpr = fp / (fp + tn) if (fp + tn) > 0 else 0.0
    fnr = fn / (fn + tp) if (fn + tp) > 0 else 0.0
    fn_cost = int(fn) * 500
    fp_cost = int(fp) * 10
    total_cost = int(fn_cost + fp_cost)

    metrics = {
        "split": split_name,
        "threshold": float(threshold),
        "precision": float(precision),
        "recall": float(recall),
        "f1": float(f1),
        "roc_auc": float(roc_auc),
        "pr_auc": float(pr_auc),
        "fpr": float(fpr),
        "fnr": float(fnr),
        "tp": int(tp), "fp": int(fp), "fn": int(fn), "tn": int(tn),
        "fn_cost_usd": int(fn_cost),
        "fp_cost_usd": int(fp_cost),
        "total_business_cost_usd": int(total_cost),
    }

    log.info("[%s] threshold=%.3f | precision=%.4f recall=%.4f F1=%.4f "
             "ROC-AUC=%.4f PR-AUC=%.4f FPR=%.4f FNR=%.4f | "
             "TP=%d FP=%d FN=%d TN=%d | Business cost=$%d",
             split_name, threshold, precision, recall, f1,
             roc_auc, pr_auc, fpr, fnr, tp, fp, fn, tn, total_cost)
    return metrics


def save_model(model_id, model, transformer, threshold, metrics, feature_names):
    out_dir = MODELS_DIR / model_id
    out_dir.mkdir(parents=True, exist_ok=True)
    joblib.dump(model, out_dir / "model.joblib")
    joblib.dump(transformer, out_dir / "transformer.joblib")

    # Feature importance (best-effort)
    fi = {}
    if hasattr(model, "feature_importances_"):
        fi = dict(zip(feature_names, [float(v) for v in model.feature_importances_]))
    elif hasattr(model, "coef_"):
        fi = dict(zip(feature_names, [float(v) for v in model.coef_[0]]))

    metadata = {
        "model_id": model_id,
        "model_type": type(model).__name__,
        "schema_version": "banking_synthetic_v1",
        "threshold": threshold,
        "trained_at": datetime.now(timezone.utc).isoformat(),
        "feature_names": feature_names,
        "feature_importance": fi,
        "metrics": metrics,
    }
    with open(out_dir / "metadata.json", "w") as f:
        json.dump(metadata, f, indent=2)
    log.info("Saved model '%s' → %s", model_id, out_dir)
    return metadata


# ── Main ──────────────────────────────────────────────────────────────────────

def main():
    if not DATA_CSV.exists():
        log.error("Training data not found: %s\nRun: python scripts/generate_synthetic_data.py", DATA_CSV)
        sys.exit(1)

    log.info("Loading data: %s", DATA_CSV)
    df = pd.read_csv(DATA_CSV)

    result = validate_schema(df)
    if not result.valid:
        log.error("Schema validation failed: %s", result.errors)
        sys.exit(1)
    for w in result.warnings:
        log.warning("Schema warning: %s", w)

    log.info("Rows: %d | Fraud: %d (%.3f%%)",
             len(df), df[TARGET_COL].sum(), df[TARGET_COL].mean() * 100)

    # ── Split ─────────────────────────────────────────────────────────────────
    train_df, val_df, test_df = chronological_split(df)
    log.info("Split: train=%d val=%d test=%d", len(train_df), len(val_df), len(test_df))
    log.info("Fraud in train=%.4f val=%.4f test=%.4f",
             train_df[TARGET_COL].mean(), val_df[TARGET_COL].mean(), test_df[TARGET_COL].mean())

    # ── Fit transformer on TRAIN only ─────────────────────────────────────────
    transformer = BankingFeatureTransformer()
    X_train = transformer.fit_transform(train_df)
    X_val = transformer.transform(val_df)
    X_test = transformer.transform(test_df)
    y_train = train_df[TARGET_COL].values
    y_val = val_df[TARGET_COL].values
    y_test = test_df[TARGET_COL].values
    feature_names = transformer.get_feature_names_out()
    log.info("Feature matrix shape: train=%s val=%s test=%s", X_train.shape, X_val.shape, X_test.shape)

    # Class weight for imbalance
    neg, pos = int((y_train == 0).sum()), int((y_train == 1).sum())
    scale_pos = neg / max(pos, 1)
    log.info("Class distribution: neg=%d pos=%d scale_pos_weight=%.1f", neg, pos, scale_pos)

    registry = []

    # ── 1. Logistic Regression ────────────────────────────────────────────────
    log.info("Training LogisticRegression …")
    t0 = time.time()
    lr = LogisticRegression(class_weight="balanced", max_iter=1000, random_state=42, n_jobs=-1)
    lr.fit(X_train, y_train)
    lr_val_prob = lr.predict_proba(X_val)[:, 1]
    lr_thr = best_threshold(y_val, lr_val_prob)
    lr_test_prob = lr.predict_proba(X_test)[:, 1]
    lr_metrics = evaluate(y_test, lr_test_prob, lr_thr, "test-LR")
    lr_meta = save_model("logistic_synthetic_v1", lr, transformer, lr_thr, lr_metrics, feature_names)
    log.info("LogisticRegression done in %.1fs", time.time() - t0)
    registry.append({"model_id": "logistic_synthetic_v1", **lr_meta})

    # ── 2. Random Forest ──────────────────────────────────────────────────────
    log.info("Training RandomForest …")
    t0 = time.time()
    rf = RandomForestClassifier(
        n_estimators=200, max_depth=12, class_weight="balanced",
        random_state=42, n_jobs=-1,
    )
    rf.fit(X_train, y_train)
    rf_val_prob = rf.predict_proba(X_val)[:, 1]
    rf_thr = best_threshold(y_val, rf_val_prob)
    rf_test_prob = rf.predict_proba(X_test)[:, 1]
    rf_metrics = evaluate(y_test, rf_test_prob, rf_thr, "test-RF")
    rf_meta = save_model("random_forest_synthetic_v1", rf, transformer, rf_thr, rf_metrics, feature_names)
    log.info("RandomForest done in %.1fs", time.time() - t0)
    registry.append({"model_id": "random_forest_synthetic_v1", **rf_meta})

    # ── 3. XGBoost ────────────────────────────────────────────────────────────
    if HAS_XGB:
        log.info("Training XGBoost …")
        t0 = time.time()
        xgb = XGBClassifier(
            n_estimators=300, max_depth=6, learning_rate=0.05,
            scale_pos_weight=scale_pos, subsample=0.8, colsample_bytree=0.8,
            eval_metric="aucpr",
            early_stopping_rounds=20, random_state=42, n_jobs=-1,
        )
        xgb.fit(X_train, y_train, eval_set=[(X_val, y_val)], verbose=False)
        xgb_val_prob = xgb.predict_proba(X_val)[:, 1]
        xgb_thr = best_threshold(y_val, xgb_val_prob)
        xgb_test_prob = xgb.predict_proba(X_test)[:, 1]
        xgb_metrics = evaluate(y_test, xgb_test_prob, xgb_thr, "test-XGB")
        xgb_meta = save_model("xgboost_synthetic_v1", xgb, transformer, xgb_thr, xgb_metrics, feature_names)
        log.info("XGBoost done in %.1fs", time.time() - t0)
        registry.append({"model_id": "xgboost_synthetic_v1", **xgb_meta})
    else:
        log.warning("XGBoost not installed – using RandomForest as primary model.")

    # ── Save model registry ───────────────────────────────────────────────────
    with open(REGISTRY_PATH, "w") as f:
        json.dump(registry, f, indent=2)
    log.info("Registry saved → %s", REGISTRY_PATH)
    log.info("Training complete. Models saved in %s", MODELS_DIR)

    # ── Print comparison ──────────────────────────────────────────────────────
    print("\n" + "=" * 70)
    print("MODEL COMPARISON (held-out test set)")
    print("=" * 70)
    for entry in registry:
        m = entry["metrics"]
        print(f"\n{entry['model_id']}")
        print(f"  Threshold : {m['threshold']:.3f}")
        print(f"  Precision : {m['precision']:.4f}")
        print(f"  Recall    : {m['recall']:.4f}")
        print(f"  F1        : {m['f1']:.4f}")
        print(f"  ROC-AUC   : {m['roc_auc']:.4f}")
        print(f"  PR-AUC    : {m['pr_auc']:.4f}")
        print(f"  FPR       : {m['fpr']:.4f}")
        print(f"  Biz Cost  : ${m['total_business_cost_usd']:,}")
    print("=" * 70)
    if any(e["metrics"]["recall"] >= 0.80 for e in registry):
        print("✓ At least one model meets recall ≥ 80% target.")
    else:
        print("⚠ No model met the recall ≥ 80% target on this data.")
    print("=" * 70)


if __name__ == "__main__":
    main()
