export type ApiMode = 'demo' | 'connected';

const API_BASE = (import.meta.env.VITE_API_BASE_URL || 'https://sentinelguard-z8uj.onrender.com').replace(/\/$/, '');

export interface ApiAlert {
  id: string;
  transaction_id: string;
  severity: string;
  status: string;
  assigned_to?: string | null;
  title: string;
  description?: string | null;
  created_at: string;
  updated_at?: string | null;
}

export interface ApiSummary {
  total_transactions: number;
  total_today: number;
  flagged_total: number;
  flagged_today: number;
  critical_alerts: number;
  high_alerts: number;
  fraud_rate_pct: number;
  avg_risk_score: number;
  risk_distribution: Record<string, number>;
  alert_counts_by_status: Record<string, number>;
}

export interface ApiTransaction {
  id: string;
  transaction_id: string;
  account_id: string;
  amount: number;
  currency: string;
  country?: string | null;
  merchant_category?: string | null;
  created_at?: string;
  timestamp?: string;
  scoring?: { risk_score: number; risk_tier: string; fraud_probability: number };
}

async function request<T>(path: string, token?: string, init: RequestInit = {}): Promise<T> {
  const headers = new Headers(init.headers || {});
  headers.set('Accept', 'application/json');
  if (init.body && !(init.body instanceof FormData)) headers.set('Content-Type', 'application/json');
  if (token) headers.set('Authorization', 'Bearer ' + token);
  const response = await fetch(API_BASE + path, { ...init, headers });
  if (!response.ok) {
    let reason = 'Request failed (' + response.status + ')';
    try {
      const body = await response.json();
      reason = body.detail || reason;
    } catch { /* response body is not JSON */ }
    throw new Error(reason);
  }
  if (response.status === 204) return undefined as T;
  return response.json() as Promise<T>;
}

export const fraudApi = {
  baseUrl: API_BASE,
  async health(): Promise<boolean> {
    try {
      const response = await fetch(API_BASE + '/health', { signal: AbortSignal.timeout(5000) });
      return response.ok;
    } catch {
      return false;
    }
  },
  async login(email: string, password: string) {
    return request<{ access_token: string; user_id: string; email: string; role: string; expires_in: number }>(
      '/auth/login', undefined, { method: 'POST', body: JSON.stringify({ email, password }) }
    );
  },
  summary(token: string) {
    return request<ApiSummary>('/analytics/summary', token);
  },
  trends(token: string, days = 7) {
    return request<Array<{ date: string; total: number; flagged: number }>>('/analytics/trends?days=' + days, token);
  },
  alerts(token: string, pageSize = 100) {
    return request<ApiAlert[]>('/alerts?page=1&page_size=' + pageSize, token);
  },
  transactions(token: string, pageSize = 100) {
    return request<ApiTransaction[]>('/transactions?page=1&page_size=' + pageSize, token);
  },
  transaction(token: string, id: string) {
    return request<ApiTransaction>('/transactions/' + encodeURIComponent(id), token);
  },
  modelInfo(token: string) {
    return request<Record<string, unknown>>('/model/info', token);
  },
  updateAlert(token: string, id: string, payload: { status?: string; assigned_to?: string; note?: string }) {
    // Existing FastAPI contract: PATCH /alerts/{id}. Status is persisted and audited by AlertService.
    return request<ApiAlert>('/alerts/' + encodeURIComponent(id), token, {
      method: 'PATCH', body: JSON.stringify(payload),
    });
  },
  async createAlert(token: string, payload: { title: string; segment: string; severity: string; owner: string }) {
    // The current API does not expose manual POST /alerts yet. Keep this call ready for the planned route.
    return request<ApiAlert>('/alerts', token, { method: 'POST', body: JSON.stringify(payload) });
  },
};

export function apiErrorMessage(error: unknown): string {
  return error instanceof Error ? error.message : 'The API request could not be completed.';
}