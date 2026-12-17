# SentinelGuard — Banking Fraud Intelligence

SentinelGuard is a local-first banking transaction fraud monitoring demo. It combines a FastAPI backend, a Streamlit analyst dashboard, trained machine-learning models, rule-based risk checks and SHAP-based explanations.

## Local setup (Windows)

**Recommended:** Python 3.12 and Git.

1. Clone the repository and open its folder:
   ```bash
   git clone https://github.com/shaik17malik/sentinelguard.git
   cd sentinelguard
   ```

2. Create and activate a virtual environment:
   ```bash
   python -m venv venv
   venv\Scripts\activate
   ```

3. Install the project dependencies:
   ```bash
   python -m pip install --upgrade pip
   pip install -r requirements.txt
   ```

4. Create your local environment file (PowerShell):
   ```powershell
   Copy-Item .env.example .env
   ```
   The default configuration uses a local SQLite database and the XGBoost model. Do not commit your personal `.env` file.

5. Start the backend in Terminal 1:
   ```bash
   run_backend.bat
   ```
   The API initializes the local database and demo users on startup. API documentation: http://localhost:8000/docs

6. Start the dashboard in Terminal 2:
   ```bash
   run_frontend.bat
   ```
   Open the dashboard at http://localhost:8501

Keep both terminal windows running while using the dashboard. If Windows does not recognize `python`, install Python 3.12 and enable **Add Python to PATH**, then reopen the terminal.

## Hosted demo

**Executive Risk Dashboard (React):** https://sentinelguard-command-center.onrender.com

**Streamlit Analyst Dashboard:** https://sentinelguard-demo-ui.onrender.com

The React command center is the primary executive / operations interface. It is deployed separately from the existing Streamlit analyst dashboard and FastAPI fraud engine. The React UI can authenticate and read live API data when the API is available; the new manual-alert creation flow and simulated streaming events remain browser-session demo state until a manual-alert backend endpoint is implemented. Free-tier services may sleep after inactivity, so the first request can take longer while the API wakes.

The Register tab currently explains administrator-provisioned access. Self-service registration is not enabled by the connected API. Use the seeded demo accounts below for coursework demonstrations. This is a synthetic demonstration system; do not enter real banking or customer information.

## Demo accounts

| Role | Email | Password |
|---|---|---|
| Admin | admin@sentinelguard.demo | Admin@123! |
| Fraud Analyst | analyst@sentinelguard.demo | Analyst@123! |
| Viewer | viewer@sentinelguard.demo | Viewer@123! |

These are development/demo credentials only. Change or disable them before any public production deployment.

## If the ML model is missing

The repository includes model artifacts. If startup reports that no trained model is available, first check that the `models/` directory was downloaded completely. Only if the artifacts are missing, run:

```bash
python scripts/train_model.py
```

Then restart the backend.

## Main features

- Live transaction risk scoring and explainability.
- Alert review, status updates and investigation escalation.
- CSV batch scoring and downloadable results.
- Fraud trends and merchant-category / country analysis.
- Model performance, feature importance and drift monitoring.
- Investigation case notes and disposition tracking.

## Local services

| Component | Address |
|---|---|
| Streamlit dashboard | http://localhost:8501 |
| FastAPI health check | http://localhost:8000/health |
| FastAPI interactive docs | http://localhost:8000/docs |

The dashboard and API run on the same computer. A trainer on another computer cannot access your `localhost` address; use a hosted demo or demonstrate from your own computer.

## Development branch

UI, hosted-demo and frontend/API compatibility improvements are being prepared on `sentinelguard-ui-backend-fix`. Review and merge that branch into `main` only after end-to-end testing.
