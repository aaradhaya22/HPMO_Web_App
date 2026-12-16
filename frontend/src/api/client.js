/**
 * Clean API client for the HPMO FastAPI backend.
 * All paths use `/api/...` so Vite dev proxy and Nginx production proxy both work transparently.
 */

const API_BASE = import.meta.env.VITE_API_BASE_URL || '';
const DEFAULT_TIMEOUT_MS = 20000;
const RECOMMEND_TIMEOUT_MS = 60000;

export class ApiError extends Error {
  constructor(message, { status = 0, code = 'unknown_error', detail = null } = {}) {
    super(message);
    this.name = 'ApiError';
    this.status = status;
    this.code = code;
    this.detail = detail;
  }
}

async function requestJson(path, { method = 'GET', body = null, timeoutMs = DEFAULT_TIMEOUT_MS } = {}) {
  const controller = new AbortController();
  const timer = setTimeout(() => controller.abort(), timeoutMs);

  try {
    const response = await fetch(`${API_BASE}${path}`, {
      method,
      headers: {
        'Content-Type': 'application/json',
        Accept: 'application/json',
      },
      body: body !== null ? JSON.stringify(body) : undefined,
      signal: controller.signal,
    });

    const contentType = response.headers.get('content-type') || '';
    const isJson = contentType.includes('application/json');
    const data = isJson ? await response.json() : await response.text();

    if (!response.ok) {
      const errorCode = (isJson && data?.error) || `http_${response.status}`;
      const detail = isJson ? data?.detail : data;
      const message =
        typeof detail === 'string'
          ? detail
          : Array.isArray(detail)
          ? detail.map((d) => `${(d.loc || []).join('.')}: ${d.msg}`).join('; ')
          : `Request failed with status ${response.status}`;
      throw new ApiError(message, {
        status: response.status,
        code: errorCode,
        detail,
      });
    }

    return data;
  } catch (err) {
    if (err instanceof ApiError) {
      throw err;
    }
    if (err.name === 'AbortError') {
      throw new ApiError('Request timed out while waiting for the HPMO backend.', {
        status: 504,
        code: 'client_timeout',
      });
    }
    throw new ApiError(
      'Unable to reach the HPMO backend server. Verify the FastAPI service is running.',
      {
        status: 0,
        code: 'network_error',
      }
    );
  } finally {
    clearTimeout(timer);
  }
}

export const hpmoApi = {
  getHealth: () => requestJson('/api/health'),
  getDashboard: () => requestJson('/api/dashboard'),
  getPartitions: () => requestJson('/api/partitions'),
  getAnalytics: () => requestJson('/api/analytics'),
  getJobs: (params = {}) => {
    const searchParams = new URLSearchParams();
    Object.entries(params).forEach(([key, val]) => {
      if (val !== undefined && val !== null && val !== '') {
        searchParams.set(key, String(val));
      }
    });
    const qs = searchParams.toString();
    return requestJson(`/api/jobs${qs ? `?${qs}` : ''}`);
  },
  getJobDetail: (recordId) => requestJson(`/api/jobs/${encodeURIComponent(recordId)}`),
  createRecommendation: (jobConfig) =>
    requestJson('/api/recommend', {
      method: 'POST',
      body: jobConfig,
      timeoutMs: RECOMMEND_TIMEOUT_MS,
    }),
  getRecommendations: (limit = 20) => requestJson(`/api/recommendations?limit=${limit}`),
  getRecommendationDetail: (recommendationId) =>
    requestJson(`/api/recommendations/${encodeURIComponent(recommendationId)}`),
};
