"""Model governance, performance metrics and drift visibility."""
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
from components.ui import empty_state, metric_grid, page_header, section_header, style_figure

st.set_page_config(page_title="Model Governance | SentinelGuard", page_icon="🔬", layout="wide")
apply_theme()
api = get_api_client()

if not st.session_state.get("token"):
    st.warning("Please sign in from the main page to access Model Governance.")
    st.stop()

page_header(
    "Model Governance",
    "Review the active fraud model, validation metrics, feature importance and drift-monitoring status.",
    eyebrow="MODEL RISK MANAGEMENT",
)

model_info = api.get_model_info()
if model_info:
    metrics = model_info.get("metrics") or {}
    threshold = float(model_info.get("threshold") or 0)
    metric_grid(
        [
            {"label": "Recall", "value": f"{float(metrics.get('recall', 0) or 0) * 100:.1f}%"},
            {"label": "Precision", "value": f"{float(metrics.get('precision', 0) or 0) * 100:.1f}%"},
            {"label": "F1 score", "value": f"{float(metrics.get('f1', 0) or 0):.4f}"},
            {"label": "ROC-AUC", "value": f"{float(metrics.get('roc_auc', 0) or 0):.3f}"},
            {"label": "Decision threshold", "value": f"{threshold:.3f}"},
        ],
        columns=5,
    )
    st.write("")
    model_col, feature_col = st.columns([0.95, 1.45], gap="large")
    with model_col:
        with st.container(border=True):
            section_header("Active production model", "Model artifact currently used by the scoring pipeline.")
            st.markdown(f"### {model_info.get('model_id', 'N/A')}")
            st.caption(model_info.get("model_type") or "Model type not specified")
            st.markdown(f"**Schema version:** {model_info.get('schema_version', 'N/A')}")
            st.markdown(f"**Trained at:** {str(model_info.get('trained_at') or 'Not recorded')[:19]}")
            st.markdown(f"**Feature count:** {model_info.get('feature_count', len(model_info.get('feature_names') or []))}")
            available = model_info.get("available_models") or []
            st.markdown("##### Available model artifacts")
            if available:
                for name in available:
                    marker = "🟠" if name == model_info.get("model_id") else "•"
                    st.markdown(f"{marker} {name}")
            else:
                st.caption("No additional model artifacts were listed.")
    with feature_col:
        with st.container(border=True):
            section_header("Global feature importance", "Features with the strongest influence in the active model.")
            importance = model_info.get("feature_importance") or {}
            if importance:
                fi = pd.DataFrame(
                    [{"Feature": key, "Importance": float(value)} for key, value in importance.items()]
                )
                fi["Absolute importance"] = fi["Importance"].abs()
                fi = fi.sort_values("Absolute importance", ascending=True).tail(12)
                fig = px.bar(
                    fi,
                    x="Importance",
                    y="Feature",
                    orientation="h",
                    color="Importance",
                    color_continuous_scale=["#159B82", "#E5A13A", "#F47B20"],
                    labels={"Importance": "Relative importance"},
                )
                fig = style_figure(fig, max(300, len(fi) * 31))
                st.plotly_chart(fig, use_container_width=True)
            else:
                empty_state("Feature importance unavailable", "The active model artifact did not return global feature weights.", "◈")

    st.write("")
    with st.container(border=True):
        section_header("Validation confusion matrix", "Test-set performance counts from the stored model metadata.")
        confusion_keys = {"tn", "fp", "fn", "tp"}
        if confusion_keys.intersection(metrics):
            z = [
                [int(metrics.get("tn", 0) or 0), int(metrics.get("fp", 0) or 0)],
                [int(metrics.get("fn", 0) or 0), int(metrics.get("tp", 0) or 0)],
            ]
            fig = px.imshow(
                z,
                text_auto=True,
                x=["Predicted normal", "Predicted fraud"],
                y=["Actual normal", "Actual fraud"],
                color_continuous_scale=["#F6F8FB", "#F47B20"],
                labels={"x": "Prediction", "y": "Actual class", "color": "Records"},
            )
            fig = style_figure(fig, 300)
            st.plotly_chart(fig, use_container_width=True)
        else:
            empty_state("Confusion matrix not recorded", "The active model metrics do not include TP, FP, TN and FN counts.", "▦")
else:
    st.warning("The model information endpoint is not available. Check backend health and model artifact availability.")

st.write("")
registry_col, drift_col = st.columns([1.15, 0.85], gap="large")
with registry_col:
    with st.container(border=True):
        section_header("Model registry comparison", "Offline benchmark metadata shipped with this project.")
        project_root = Path(__file__).resolve().parents[2]
        registry_file = project_root / "models" / "model_registry.json"
        if registry_file.exists():
            try:
                with registry_file.open(encoding="utf-8") as stream:
                    registry = json.load(stream)
                entries = registry if isinstance(registry, list) else registry.get("models", [])
                rows = []
                for entry in entries:
                    m = entry.get("metrics") or {}
                    rows.append(
                        {
                            "Model": entry.get("model_id", "N/A"),
                            "Type": entry.get("model_type", "N/A"),
                            "Recall": round(float(m.get("recall", 0) or 0) * 100, 1),
                            "Precision": round(float(m.get("precision", 0) or 0) * 100, 1),
                            "F1": round(float(m.get("f1", 0) or 0), 4),
                            "ROC-AUC": round(float(m.get("roc_auc", 0) or 0), 3),
                        }
                    )
                if rows:
                    st.dataframe(pd.DataFrame(rows), use_container_width=True, hide_index=True)
                else:
                    empty_state("No registry entries", "No benchmark models were found in the registry file.", "▤")
            except Exception as exc:
                st.warning(f"Unable to read model registry: {exc}")
        else:
            empty_state("Registry file not deployed", "The model registry file is not present in this deployment.", "▤")
with drift_col:
    with st.container(border=True):
        section_header("Data drift monitoring", "Latest Population Stability Index report.")
        drift = api.get_drift_status()
        if drift:
            drift_status = str(drift.get("status", "unavailable")).upper()
            if drift_status == "AVAILABLE":
                st.success("Drift report available")
                psi = drift.get("psi_score")
                st.metric("Latest PSI score", f"{float(psi):.4f}" if psi is not None else "N/A")
                st.caption(f"Checked at: {str(drift.get('checked_at') or 'Not recorded')[:19]}")
                details = drift.get("details")
                if details:
                    with st.expander("Inspect drift report"):
                        st.json(details) if isinstance(details, dict) else st.write(details)
            else:
                st.info(drift.get("message") or "No drift report has been generated yet.")
        else:
            empty_state("Drift data unavailable", "The monitoring endpoint did not return a report.", "⌁")
