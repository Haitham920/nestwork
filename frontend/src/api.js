// Thin fetch wrapper: Bearer token, automatic refresh on 401, consistent errors.
export const API = (import.meta.env.VITE_API_URL || 'http://localhost:5001').replace(/\/$/, '')
const BASE = `${API}/api/v1`

const store = {
  get access() { return localStorage.getItem('nw_access') },
  get refresh() { return localStorage.getItem('nw_refresh') },
  set(t) { localStorage.setItem('nw_access', t.access_token); localStorage.setItem('nw_refresh', t.refresh_token) },
  clear() { localStorage.removeItem('nw_access'); localStorage.removeItem('nw_refresh') },
}
export const tokens = store

export class ApiError extends Error {
  constructor(status, body) {
    super(body?.message || (body?.errors && JSON.stringify(body.errors)) || `Request failed (${status})`)
    this.status = status
    this.body = body
  }
}

let refreshing = null
async function refresh() {
  if (!store.refresh) return false
  refreshing ??= fetch(`${BASE}/auth/refresh`, {
    method: 'POST', headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ refresh_token: store.refresh }),
  }).then(async (r) => { if (!r.ok) return false; store.set(await r.json()); return true })
    .finally(() => { refreshing = null })
  return refreshing
}

export async function api(path, { method = 'GET', body, auth = true, raw = false } = {}, retry = true) {
  const headers = { Accept: 'application/json' }
  if (body !== undefined) headers['Content-Type'] = 'application/json'
  if (auth && store.access) headers.Authorization = `Bearer ${store.access}`
  const res = await fetch(`${BASE}${path}`, { method, headers, body: body !== undefined ? JSON.stringify(body) : undefined })
  if (res.status === 401 && auth && retry && (await refresh())) return api(path, { method, body, auth, raw }, false)
  if (res.status === 204) return null
  if (raw) return res
  const data = await res.json().catch(() => null)
  if (!res.ok) {
    if (res.status === 401 && auth) { store.clear() }
    throw new ApiError(res.status, data)
  }
  return data
}

export const qs = (o) => {
  const p = new URLSearchParams()
  Object.entries(o).forEach(([k, v]) => v !== '' && v != null && p.set(k, v))
  const s = p.toString()
  return s ? `?${s}` : ''
}
