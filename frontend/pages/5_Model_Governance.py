"""Model performance and drift monitoring."""
from __future__ import annotations

import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import pandas as pd
import plotly.express as px
import streamlit as st

from components.api_client import get_api_client
from components.theme import apply_theme
from components.ui import page_header, style_figure, render_sidebar

st.set_page_config(page_title="Model Governance | SentinelGuard", page_icon="🔬", layout="wide")
apply_theme()
api = get_api_client()

if not st.session_state.get("token"):
    st.warning("Sign in from the main page to access Model Governance.")
    st.stop()

render_sidebar()

page_header("Model Governance", "Review the active model, validation metrics and drift status.")

info = api.get_model_info()
if info:
    metrics = info.get("metrics") or {}
    a, b, c, d = st.columns(4)
    a.metric("Recall", f"{float(metrics.get('recall', 0) or 0) * 100:.1f}%")
    b.metric("Precision", f"{float(metrics.get('precision', 0) or 0) * 100:.1f}%")
    c.metric("F1 score", f"{float(metrics.get('f1', 0) or 0):.4f}")
    d.metric("ROC-AUC", f"{float(metrics.get('roc_auc', 0) or 0):.3f}")

    st.subheader("Active model")
    m1, m2, m3 = st.columns(3)
    m1.write(f"**Model:** {info.get('model_id', 'N/A')}")
    m2.write(f"**Type:** {info.get('model_type', 'N/A')}")
    m3.write(f"**Threshold:** {float(info.get('threshold', 0) or 0):.3f}")

    left, right = st.columns(2)
    with left:
        st.subheader("Confusion matrix")
        if {"tn", "fp", "fn", "tp"}.intersection(metrics):
            matrix = [
                [int(metrics.get("tn", 0) or 0), int(metrics.get("fp", 0) or 0)],
                [int(metrics.get("fn", 0) or 0), int(metrics.get("tp", 0) or 0)],
            ]
            fig = px.imshow(
                matrix,
                text_auto=True,
                x=["Predicted normal", "Predicted fraud"],
                y=["Actual normal", "Actual fraud"],
                color_continuous_scale=["#F4F6F8", "#F47B20"],
            )
            st.plotly_chart(style_figure(fig, 300), use_container_width=True, config={"displayModeBar": False})
        else:
            st.caption("Confusion-matrix counts are not included in the active model metadata.")
    with right:
        st.subheader("Feature importance")
        importance = info.get("feature_importance") or {}
        if importance:
            df = pd.DataFrame(
                [{"Feature": k, "Importance": float(v)} for k, v in importance.items()]
            ).sort_values("Importance", key=lambda x: x.abs(), ascending=True).tail(12)
            fig = px.bar(
                df,
                x="Importance",
                y="Feature",
                orientation="h",
                color_discrete_sequence=["#F47B20"],
                labels={"Importance": "Relative importance"},
            )
            st.plotly_chart(style_figure(fig, max(280, len(df) * 30)), use_container_width=True, config={"displayModeBar": False})
        else:
            st.caption("Feature-importance data is not available.")
else:
    st.warning("The model information endpoint is unavailable.")

st.divider()
st.subheader("Model registry")
registry_path = Path(__file__).resolve().parents[2] / "models" / "model_registry.json"
if registry_path.exists():
    try:
        with registry_path.open(encoding="utf-8") as f:
            registry = json.load(f)
        entries = registry if isinstance(registry, list) else registry.get("models", [])
        rows = []
        for entry in entries:
            m = entry.get("metrics") or {}
            rows.append({
                "Model": entry.get("model_id", "N/A"),
                "Type": entry.get("model_type", "N/A"),
                "Recall": round(float(m.get("recall", 0) or 0) * 100, 1),
                "Precision": round(float(m.get("precision", 0) or 0) * 100, 1),
                "F1": round(float(m.get("f1", 0) or 0), 4),
                "ROC-AUC": round(float(m.get("roc_auc", 0) or 0), 3),
            })
        if rows:
            st.dataframe(pd.DataFrame(rows), use_container_width=True, hide_index=True)
        else:
            st.caption("The model registry has no entries.")
    except Exception as exc:
        st.warning(f"Could not read model registry: {exc}")
else:
    st.caption("The model registry file is not included in this deployment.")

st.divider()
st.subheader("Data drift status")
drift = api.get_drift_status()
if drift and str(drift.get("status", "")).lower() == "available":
    d1, d2 = st.columns(2)
    d1.metric("Population Stability Index", f"{float(drift.get('psi_score') or 0):.4f}")
    d2.write(f"**Last checked:** {str(drift.get('checked_at') or 'Not recorded')[:19]}")
    if drift.get("details"):
        with st.expander("View drift details"):
            st.json(drift["details"])
elif drift:
    st.info(drift.get("message") or "No drift report has been generated yet.")
else:
    st.caption("Drift status is not available from the backend.")
