# 🛡️ SentinelGuard – Real-Time Banking Fraud Intelligence & Explainable Risk Scoring

## 🚀 Live Demo

**Open the SentinelGuard Executive Risk Dashboard:** [Launch SentinelGuard](https://sentinelguard-command-center.onrender.com/)

**Backend API:** [SentinelGuard API](https://sentinelguard-z8uj.onrender.com/)

**API documentation:** [OpenAPI / Swagger](https://sentinelguard-z8uj.onrender.com/docs)

> The React command center is the primary UI. The FastAPI service provides authentication and fraud APIs. Free-tier services may take a short time to wake up. Use only synthetic demo data; do not enter real banking or customer information.

---

SentinelGuard is an enterprise fraud detection and risk intelligence platform designed for banking transactions. It combines production-grade Machine Learning (Logistic Regression, Random Forest, XGBoost), TreeSHAP feature attribution, rule-based heuristic policy engines, and a multi-page analyst workbench.

---

## 🚀 Quick Start

### 1. Requirements & Setup
Ensure dependencies are installed and the database is seeded:
```bash
# Seed database & demo users
python -m backend.app.db.init_db

# Train ML models & generate registry (if not already done)
python scripts/train_model.py
```

### 2. Launch Services
Open two terminal windows (or double-click the `.bat` files):

* **Backend API (FastAPI)**:
  ```bash
  python -m uvicorn backend.main:app --host 0.0.0.0 --port 8000 --reload
  # or run: run_backend.bat
  ```
  API Docs: `http://localhost:8000/docs`

* **Frontend Dashboard (Streamlit)**:
  ```bash
  python -m streamlit run frontend/app.py --server.port 8501
  # or run: run_frontend.bat
  ```
  Web UI: `http://localhost:8501`

---

## 🔑 Pre-Seeded Demo User Accounts

| Role | Email | Password | Access Capabilities |
| :--- | :--- | :--- | :--- |
| **Admin** | `admin@sentinelguard.demo` | `Admin@123!` | Full system admin, model management, settings |
| **Fraud Analyst** | `analyst@sentinelguard.demo` | `Analyst@123!` | Alert triage, case investigation, manual scoring |
| **Viewer** | `viewer@sentinelguard.demo` | `Viewer@123!` | Read-only analytics, executive KPIs |

---

## 📁 System Architecture & Features

* **Real-Time Scoring (`1_Live_Scoring.py`)**: Sub-100ms inference combining XGBoost probabilities with TreeSHAP waterfall explanations and heuristic risk rules.
* **Alert Triage (`2_Alerts_Triage.py`)**: Centralized alert queue with status workflow (`OPEN`, `IN_REVIEW`, `RESOLVED`, `FALSE_POSITIVE`, `ESCALATED`) and one-click case escalation.
* **Batch Scoring (`3_Batch_Scoring.py`)**: Bulk CSV ingestion to evaluate historical or offline transaction logs with instant downloadable reports.
* **Analytics & Trends (`4_Analytics_Trends.py`)**: 30-day macro volume trends, channel risk distributions, and merchant category fraud shares.
* **Model Governance & PSI Drift (`5_Model_Governance.py`)**: Confusion matrix inspection, feature importance rankings, model registry benchmarks, and feature drift tracking.
* **Investigation Workbench (`6_Investigations.py`)**: Formal SAR filing case files, chronological analyst notes, and disposition finalization.
