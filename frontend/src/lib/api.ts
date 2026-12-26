import type { AuthUser, OverviewData, SourceType } from './types';

export const API_URL =
  ((import.meta as unknown as { env?: Record<string, string | undefined> }).env?.VITE_API_URL ||
    'http://127.0.0.1:14207').replace(/\/+$/, '');

async function parseError(res: Response): Promise<string> {
  try {
    const body = await res.json();
    if (typeof body?.detail === 'string') return body.detail;
    if (Array.isArray(body?.detail)) {
      return body.detail
        .map((d: { loc?: unknown[]; msg?: string }) =>
          `${Array.isArray(d.loc) ? d.loc.slice(-1)[0] : 'field'}: ${d.msg || 'invalid'}`
        )
        .join('; ');
    }
  } catch {
    // ignore JSON parse errors
  }
  return `Request failed with status ${res.status}`;
}

export async function loginUser(
  username: string,
  password: string
): Promise<{ access_token: string; user: AuthUser }> {
  const res = await fetch(`${API_URL}/api/auth/login`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ username, password })
  });
  if (!res.ok) throw new Error(await parseError(res));
  return res.json();
}

export async function fetchOverview(region: string): Promise<OverviewData> {
  const qs = region !== 'ALL' ? `?region=${encodeURIComponent(region)}` : '';
  const res = await fetch(`${API_URL}/api/prices/overview${qs}`);
  if (!res.ok) throw new Error(await parseError(res));
  return res.json();
}

export async function ingestObservation(
  token: string,
  item: {
    raw_product_name: string;
    raw_price: number;
    raw_unit: string;
    region: string;
    source_name: string;
    source_type: SourceType;
  }
): Promise<{ ingested: number; ids: number[] }> {
  const res = await fetch(`${API_URL}/api/prices/ingest`, {
    method: 'POST',
    headers: {
      'Content-Type': 'application/json',
      Authorization: `Bearer ${token}`
    },
    body: JSON.stringify({ items: [item] })
  });
  if (!res.ok) throw new Error(await parseError(res));
  return res.json();
}

export async function triggerOutlierScan(
  token: string
): Promise<{ checked: number; outliers_flagged: number }> {
  const res = await fetch(`${API_URL}/api/prices/detect-outliers`, {
    method: 'POST',
    headers: { Authorization: `Bearer ${token}` }
  });
  if (!res.ok) throw new Error(await parseError(res));
  return res.json();
}
