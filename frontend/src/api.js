const BASE = '/api/v1'
async function call(method, path, body) {
  const opt = { method, credentials: 'same-origin', headers: {} }
  if (body !== undefined) {
    opt.headers['Content-Type'] = 'application/json'
    opt.body = JSON.stringify(body)
  }
  let res
  try {
    res = await fetch(BASE + path, opt)
  } catch (e) {
    throw new Error('Server not reachable')
  }
  let json = null
  try {
    json = await res.json()
  } catch (e) {}
  if (!res.ok || (json && json.success === false)) {
    const err = new Error((json && json.error) || `Request failed (${res.status})`)
    err.status = res.status
    throw err
  }
  return json ? json.data : null
}
export const api = {
  get: (p) => call('GET', p),
  post: (p, b) => call('POST', p, b ?? {}),
  patch: (p, b) => call('PATCH', p, b ?? {}),
  del: (p) => call('DELETE', p),
}