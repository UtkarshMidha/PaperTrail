const json = async (r) => {
  const body = await r.json().catch(() => ({}))
  if (r.status === 401 && !r.url.includes('/api/auth/')) window.dispatchEvent(new Event('pt-signed-out'))
  if (!r.ok) throw new Error(body.error || `${r.status} ${r.statusText}`)
  return body
}
// the custom header is the server's CSRF guard: a form on another site cannot send it
const post = (url, body) =>
  fetch(url, { method: 'POST', headers: { 'Content-Type': 'application/json', 'X-PaperTrail-UI': '1' }, body: JSON.stringify(body) }).then(json)

export const api = {
  state: (ds) => fetch(`/api/state?ds=${ds}`).then(json),
  doc: (ds, id) => fetch(`/api/doc?ds=${ds}&id=${id}`).then(json),
  entry: (ds, id) => fetch(`/api/entry?ds=${ds}&id=${id}`).then(json),
  withdraw: (ds, id) => post('/api/withdraw', { ds, id, confirm: true }),
  usage: (ds) => fetch(`/api/usage?ds=${ds}`).then(json),
  job: (id) => fetch(`/api/job?id=${id}`).then(json),
  jobs: (ds) => fetch(`/api/jobs?ds=${ds}`).then(json),
  run: (ds, step, extra = {}) => post('/api/run', { ds, step, ...extra }),
  validate: (ds, accusation) => post('/api/validate', { ds, accusation }),
  start2fa: () => post('/api/2fa/start', {}),
  accuse: (ds, body) => post('/api/accuse', { ds, ...body }),
  authStatus: () => fetch('/api/auth/status').then(json),
  authStart: (name, password) => post('/api/auth/start', { name, password }),
  authCheck: (request_id, code) => post('/api/auth/check', { request_id, code }),
  logout: () => post('/api/auth/logout', {}),
}
