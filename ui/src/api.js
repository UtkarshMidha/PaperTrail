const json = async (r) => {
  const body = await r.json().catch(() => ({}))
  if (!r.ok) throw new Error(body.error || `${r.status} ${r.statusText}`)
  return body
}
const post = (url, body) =>
  fetch(url, { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(body) }).then(json)

export const api = {
  state: (ds) => fetch(`/api/state?ds=${ds}`).then(json),
  doc: (ds, id) => fetch(`/api/doc?ds=${ds}&id=${id}`).then(json),
  usage: (ds) => fetch(`/api/usage?ds=${ds}`).then(json),
  job: (id) => fetch(`/api/job?id=${id}`).then(json),
  run: (ds, step, extra = {}) => post('/api/run', { ds, step, ...extra }),
  validate: (ds, accusation) => post('/api/validate', { ds, accusation }),
  start2fa: () => post('/api/2fa/start', {}),
  accuse: (ds, body) => post('/api/accuse', { ds, ...body }),
}
