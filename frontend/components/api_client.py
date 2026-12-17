"""SentinelGuard API client for the Streamlit frontend."""
from __future__ import annotations

import os
from typing import Any, Dict, List, Optional

import requests
import streamlit as st

API_BASE = os.getenv("API_BASE_URL", "http://localhost:8000")
TIMEOUT = 45


class APIClient:
    def __init__(self):
        self.base = API_BASE.rstrip("/")
        self.session = requests.Session()

    def _headers(self) -> Dict:
        token = st.session_state.get("token")
        return {"Authorization": f"Bearer {token}"} if token else {}

    def _handle(self, r: requests.Response) -> Optional[Any]:
        if r.status_code == 401:
            st.session_state.pop("token", None)
            st.session_state.pop("user", None)
            st.warning("Your session has expired. Please sign in again.")
            st.rerun()
        if r.status_code == 403:
            st.error("You do not have permission to perform this action.")
            return None
        if not r.ok:
            try:
                detail = r.json().get("detail", r.text[:200])
            except Exception:
                detail = r.text[:200]
            st.error(f"API error {r.status_code}: {detail}")
            return None
        try:
            return r.json()
        except Exception:
            return r.content

    def connection_ok(self) -> bool:
        try:
            return self.session.get(f"{self.base}/health", timeout=8).ok
        except requests.exceptions.RequestException:
            return False

    def login(self, email: str, password: str) -> Optional[Dict]:
        """Authenticate without treating invalid credentials as an expired session."""
        try:
            r = self.session.post(
                f"{self.base}/auth/login",
                json={"email": email, "password": password},
                timeout=TIMEOUT,
            )
            if r.status_code == 401:
                st.error("The email address or password is incorrect.")
                return None
            if r.status_code == 422:
                st.error("Please check the email and password fields.")
                return None
            return self._handle(r)
        except requests.exceptions.Timeout:
            st.error("The fraud API took too long to respond. Try again in a moment.")
            return None
        except requests.exceptions.ConnectionError:
            st.error("Cannot reach the fraud API. Check that the backend service is running.")
            return None
        except requests.exceptions.RequestException as exc:
            st.error(f"Sign-in could not be completed: {exc}")
            return None

    def me(self) -> Optional[Dict]:
        r = self.session.get(f"{self.base}/auth/me", headers=self._headers(), timeout=TIMEOUT)
        return self._handle(r)

    def score_transaction(self, data: Dict) -> Optional[Dict]:
        r = self.session.post(f"{self.base}/transactions/score", json=data, headers=self._headers(), timeout=TIMEOUT)
        return self._handle(r)

    def batch_score(self, file_bytes: bytes, filename: str) -> Optional[Dict]:
        r = self.session.post(
            f"{self.base}/transactions/batch",
            files={"file": (filename, file_bytes, "text/csv")},
            headers=self._headers(), timeout=120,
        )
        return self._handle(r)

    def get_transactions(self, page=1, page_size=20, risk_tier=None, account_id=None) -> Optional[List]:
        params = {"page": page, "page_size": page_size}
        if risk_tier:
            params["risk_tier"] = risk_tier
        if account_id:
            params["account_id"] = account_id
        r = self.session.get(f"{self.base}/transactions", params=params, headers=self._headers(), timeout=TIMEOUT)
        return self._handle(r)

    def get_transaction(self, txn_id: str) -> Optional[Dict]:
        r = self.session.get(f"{self.base}/transactions/{txn_id}", headers=self._headers(), timeout=TIMEOUT)
        return self._handle(r)

    def get_alerts(self, page=1, page_size=20, severity=None, status=None) -> Optional[List]:
        params = {"page": page, "page_size": page_size}
        if severity:
            params["severity"] = severity
        if status:
            params["status"] = status
        r = self.session.get(f"{self.base}/alerts", params=params, headers=self._headers(), timeout=TIMEOUT)
        return self._handle(r)

    def patch_alert(self, alert_id: str, data: Dict) -> Optional[Dict]:
        r = self.session.patch(f"{self.base}/alerts/{alert_id}", json=data, headers=self._headers(), timeout=TIMEOUT)
        return self._handle(r)

    def get_analytics_summary(self) -> Optional[Dict]:
        r = self.session.get(f"{self.base}/analytics/summary", headers=self._headers(), timeout=TIMEOUT)
        return self._handle(r)

    def get_analytics_trends(self, days=30) -> Optional[List]:
        r = self.session.get(f"{self.base}/analytics/trends", params={"days": days}, headers=self._headers(), timeout=TIMEOUT)
        return self._handle(r)

    def get_fraud_patterns(self) -> Optional[Dict]:
        r = self.session.get(f"{self.base}/analytics/fraud-patterns", headers=self._headers(), timeout=TIMEOUT)
        return self._handle(r)

    def get_model_info(self) -> Optional[Dict]:
        r = self.session.get(f"{self.base}/model/info", headers=self._headers(), timeout=TIMEOUT)
        return self._handle(r)

    def get_drift_status(self) -> Optional[Dict]:
        r = self.session.get(f"{self.base}/monitoring/drift", headers=self._headers(), timeout=TIMEOUT)
        return self._handle(r)

    def export_report(self, fmt="csv", risk_tier=None) -> Optional[bytes]:
        params = {"format": fmt}
        if risk_tier:
            params["risk_tier"] = risk_tier
        r = self.session.get(f"{self.base}/reports/export", params=params, headers=self._headers(), timeout=30)
        if r.ok:
            return r.content
        self._handle(r)
        return None

    def get_investigations(self) -> Optional[List]:
        r = self.session.get(f"{self.base}/investigations", headers=self._headers(), timeout=TIMEOUT)
        return self._handle(r)

    def get_investigation(self, inv_id: str) -> Optional[Dict]:
        r = self.session.get(f"{self.base}/investigations/{inv_id}", headers=self._headers(), timeout=TIMEOUT)
        return self._handle(r)

    def create_investigation(self, alert_id: str, notes: str = "") -> Optional[Dict]:
        r = self.session.post(f"{self.base}/investigations", json={"alert_id": alert_id, "notes": notes}, headers=self._headers(), timeout=TIMEOUT)
        return self._handle(r)

    def add_investigation_note(self, inv_id: str, text: str) -> Optional[Dict]:
        r = self.session.post(f"{self.base}/investigations/{inv_id}/notes", json={"text": text}, headers=self._headers(), timeout=TIMEOUT)
        return self._handle(r)

    def update_investigation(self, inv_id: str, data: Dict) -> Optional[Dict]:
        r = self.session.patch(f"{self.base}/investigations/{inv_id}", json=data, headers=self._headers(), timeout=TIMEOUT)
        return self._handle(r)

    def generate_demo(self, count=5) -> Optional[Dict]:
        r = self.session.post(
            f"{self.base}/demo/generate", params={"count": count},
            headers=self._headers(), timeout=30,
        )
        return self._handle(r)


@st.cache_resource
def get_api_client() -> APIClient:
    return APIClient()
