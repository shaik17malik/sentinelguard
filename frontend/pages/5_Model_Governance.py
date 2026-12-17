"""SentinelGuard – Model Governance, Performance & Drift Monitoring."""
from __future__ import annotations

import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import json
from pathlib import Path
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st
from components.theme import apply_theme
from components.api_client import get_api_client

st.set_page_config(page_title="Model Governance | SentinelGuard", page_icon="🔬", layout="wide")
apply_theme()
api = get_api_client()

if not st.session_state.get("token"):
    st.warning("Please sign in from the main page to access Model Governance.")
    st.stop()

st.title("Model Governance")
st.markdown("Review model performance, feature importance, registry comparisons, and data drift indicators.")

# ── Active Model Info ──────────────────────────────────────────────────────────
model_info = api.get_model_info()

if model_info:
    m_id = model_info.get("model_id", "N/A")
    m_type = model_info.get("model_type", "N/A")
    thr = model_info.get("threshold", 0.5)
    metrics = model_info.get("metrics", {})

    st.subheader(f"🏷️ Active Production Model: `{m_id}` ({m_type})")

    k1, k2, k3, k4, k5, k6 = st.columns(6)
    k1.metric("Optimal Threshold", f"{thr:.3f}")
    k2.metric("Recall (Fraud Coverage)", f"{metrics.get('recall', 0.0) * 100:.1f}%")
    k3.metric("Precision", f"{metrics.get('precision', 0.0) * 100:.2f}%")
    k4.metric("F1 Score", f"{metrics.get('f1', 0.0):.4f}")
    k5.metric("ROC-AUC", f"{metrics.get('roc_auc', 0.0):.3f}")
    k6.metric("Business Cost", f"${metrics.get('total_business_cost_usd', 0):,}")

    st.divider()

    # Confusion Matrix Visualization
    col_cm, col_fi = st.columns([1, 1.4])

    with col_cm:
        st.markdown("##### 🎯 Test Set Confusion Matrix")
        tp = metrics.get("tp", 0)
        fp = metrics.get("fp", 0)
        fn = metrics.get("fn", 0)
        tn = metrics.get("tn", 0)

        z = [[tn, fp], [fn, tp]]
        x = ["Pred: Normal", "Pred: Fraud"]
        y = ["True: Normal", "True: Fraud"]

        fig_cm = px.imshow(
            z,
            text_auto=True,
            x=x,
            y=y,
            color_continuous_scale="Blues",
            labels=dict(x="Predicted", y="Actual", color="Transactions"),
        )
        fig_cm.update_layout(height=350, margin=dict(l=20, r=20, t=20, b=20))
        st.plotly_chart(fig_cm, use_container_width=True)

    with col_fi:
        st.markdown("##### 📊 Global Feature Importance Ranking")
        fi = model_info.get("feature_importance", {})
        if fi:
            fi_df = pd.DataFrame(list(fi.items()), columns=["feature", "importance"])
            fi_df["abs_importance"] = fi_df["importance"].abs()
            fi_df = fi_df.sort_values("abs_importance", ascending=True).tail(12)

            fig_fi = px.bar(
                fi_df,
                x="importance",
                y="feature",
                orientation="h",
                color="importance",
                color_continuous_scale="Tealgrn",
                labels={"importance": "Importance / Weight", "feature": "Feature"},
            )
            fig_fi.update_layout(height=350, margin=dict(l=20, r=20, t=20, b=20))
            st.plotly_chart(fig_fi, use_container_width=True)
        else:
            st.info("Feature importance not available.")

# ── Model Registry Benchmark Comparison ─────────────────────────────────────────
st.divider()
st.subheader("Model registry comparison")

project_root = Path(__file__).resolve().parents[2]
registry_file = project_root / "models" / "model_registry.json"

if registry_file.exists():
    try:
        with open(registry_file) as f:
            reg_data = json.load(f)

        rows = []
        for entry in reg_data:
            m = entry.get("metrics", {})
            rows.append({
                "Model ID": entry.get("model_id"),
                "Type": entry.get("model_type"),
                "Optimal Thr": round(entry.get("threshold", 0.0), 3),
                "Recall (%)": round(m.get("recall", 0.0) * 100, 1),
                "Precision (%)": round(m.get("precision", 0.0) * 100, 2),
                "F1 Score": round(m.get("f1", 0.0), 4),
                "ROC-AUC": round(m.get("roc_auc", 0.0), 3),
                "PR-AUC": round(m.get("pr_auc", 0.0), 4),
                "Total Cost ($)": f"${m.get('total_business_cost_usd', 0):,}",
            })
        st.dataframe(pd.DataFrame(rows), use_container_width=True)
    except Exception as exc:
        st.warning(f"Unable to read registry: {exc}")
else:
    st.info("Registry file not found on disk.")

# ── Data Drift Status ─────────────────────────────────────────────────────────
st.divider()
st.subheader("Feature distribution and drift status")

drift = api.get_drift_status()
if drift:
    drift_status = str(drift.get("status", "unavailable")).upper()
    if drift_status == "AVAILABLE":
        d1, d2, d3 = st.columns(3)
        d1.metric("Monitoring status", "Available")
        psi = drift.get("psi_score")
        d2.metric("Latest PSI score", f"{float(psi):.4f}" if psi is not None else "N/A")
        checked_at = str(drift.get("checked_at") or "Not recorded")
        d3.metric("Last checked", checked_at[:10] if checked_at != "Not recorded" else checked_at)
        details = drift.get("details")
        if details:
            with st.expander("View drift report details"):
                if isinstance(details, dict):
                    st.json(details)
                else:
                    st.write(details)
    else:
        st.info(drift.get("message", "No drift reports are available yet. Run the drift-check workflow to generate a report."))
else:
    st.info("Drift monitoring is currently unavailable. Confirm that the backend is connected.")
