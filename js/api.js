// 所有後端呼叫都在這裡。登入憑證放在網頁程式讀不到的 Cookie，前端只拿得到結果
export class ApiError extends Error { constructor(status, o) { super(o?.error || 'offline'); this.status = status; this.info = o || {}; } }
let who = ''; // 這一頁的球是誰的。後端發現和登入的人不同就不收
async function call(method, path, { json, file, key } = {}) {
  let r; try { r = await fetch('/api' + path, { method, credentials: 'same-origin', cache: 'no-store', signal: AbortSignal.timeout(file || /\/(media|copy)\//.test(path) ? 120000 : 12000), headers: { 'X-Moliang': '1', ...(key ? { 'X-Moliang-Share': key } : {}), ...(who && path !== '/me' && path !== '/logout' && !path.startsWith('/auth') ? { 'X-Moliang-User': who } : {}), ...(json ? { 'Content-Type': 'application/json' } : file ? { 'Content-Type': file.type } : {}) }, body: json ? JSON.stringify(json) : file }); } catch { throw new ApiError(0); }
  const isJson = /json/.test(r.headers.get('Content-Type') || ''); if (!r.ok) throw new ApiError(r.status, isJson ? await r.json().catch(() => null) : null); if (method === 'GET' && /\/media\//.test(path)) return r.blob(); if (!isJson) throw new ApiError(404); return r.json();
}
export const api = {
  as: id => { who = id; },
  me: () => call('GET', '/me'), rename: name => call('PATCH', '/me', { json: { name } }), first: k => call('POST', '/me/first', { json: { k } }), destroy: () => call('DELETE', '/me'), logout: () => call('POST', '/logout'), others: () => call('DELETE', '/sessions'),
  async login(provider, mode = 'login') { const { url } = await call('POST', `/auth/${provider}/start`, { json: { mode } }); if (!url.startsWith('https://') && !/^http:\/\/localhost[:/]/.test(url)) throw new ApiError(0); try { history.pushState(history.state, ''); sessionStorage.setItem('ml_base', history.length - 2); } catch { } location.href = url; // 記住登入前的位置，回來時 boot.js 會退回那裡
  },
  balls: since => call('GET', '/balls?since=' + since), put: (id, o) => call('PUT', '/balls/' + id, { json: o }), del: id => call('DELETE', '/balls/' + id), attach: (id, slot, file) => call('POST', `/balls/${id}/media/${slot}`, { file }), media: id => call('GET', '/media/' + id),
  share: id => call('POST', `/balls/${id}/share`, { json: {} }), shared: key => call('GET', '/shares', { key }), sharedFile: (key, id) => call('GET', '/shares/media/' + id, { key }), copy: (ball, slot, key, id) => call('POST', `/balls/${ball}/copy/${slot}`, { json: { t: key, id } }) // 分享的照片、影片、聲音
};
