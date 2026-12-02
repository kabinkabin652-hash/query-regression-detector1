import {
  Organisation, QueryItem, RegressionAlert, ComparisonData,
  ReleaseItem, EvaluationMetrics, TestCaseResult
} from '../types';

const API_BASE = '/api/v1';

export async function fetchWithAuth(url: string, userEmail: string, options: RequestInit = {}) {
  const headers = {
    'Content-Type': 'application/json',
    'x-user-email': userEmail,
    ...(options.headers || {}),
  };

  const res = await fetch(`${API_BASE}${url}`, { ...options, headers });
  if (!res.ok) {
    const errorData = await res.json().catch(() => ({ detail: 'Network request failed' }));
    throw new Error(errorData.detail || `Request failed with status ${res.status}`);
  }
  return res.json();
}

export const api = {
  getOrganisations: (email: string): Promise<Organisation[]> =>
    fetchWithAuth('/organisations', email),

  getQueries: (email: string, orgId?: string): Promise<QueryItem[]> =>
    fetchWithAuth(`/queries${orgId ? `?organisation_id=${orgId}` : ''}`, email),

  getQuery: (email: string, queryId: string): Promise<QueryItem> =>
    fetchWithAuth(`/queries/${queryId}`, email),

  getQueryComparison: (email: string, queryId: string): Promise<ComparisonData> =>
    fetchWithAuth(`/queries/${queryId}/comparison`, email),

  getRegressions: (email: string, orgId?: string, severity?: string): Promise<RegressionAlert[]> => {
    const params = new URLSearchParams();
    if (orgId) params.append('organisation_id', orgId);
    if (severity) params.append('severity', severity);
    const queryStr = params.toString() ? `?${params.toString()}` : '';
    return fetchWithAuth(`/regressions${queryStr}`, email);
  },

  getRegressionById: (email: string, regId: string): Promise<RegressionAlert> =>
    fetchWithAuth(`/regressions/${regId}`, email),

  getReleases: (email: string, orgId?: string): Promise<ReleaseItem[]> =>
    fetchWithAuth(`/releases${orgId ? `?organisation_id=${orgId}` : ''}`, email),

  runAnalysis: (email: string, orgId?: string): Promise<{ status: string; new_regressions_detected: number }> =>
    fetchWithAuth('/analysis/run', email, { method: 'POST' }),

  getEvaluationMetrics: (email: string): Promise<EvaluationMetrics> =>
    fetchWithAuth('/evaluation', email),

  getTestCases: (email: string): Promise<TestCaseResult[]> =>
    fetchWithAuth('/test-cases', email),
};
