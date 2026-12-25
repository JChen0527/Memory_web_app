export const HEAD = { 'Cache-Control': 'private, no-store', 'X-Content-Type-Options': 'nosniff', 'Referrer-Policy': 'no-referrer', 'Content-Security-Policy': "default-src 'none'; sandbox; frame-ancestors 'none'", 'Cross-Origin-Resource-Policy': 'same-origin', 'Strict-Transport-Security': 'max-age=31536000' };
export const json = (o, status = 200, extra) => { const h = new Headers({ ...HEAD, 'Content-Type': 'application/json; charset=utf-8' }); for (const c of extra || []) h.append('Set-Cookie', c); return new Response(JSON.stringify(o), { status, headers: h }); };
export class Fail extends Error { constructor(status, code, more) { super(code); this.status = status; this.code = code; this.more = more; } }
export const cookie = (req, name) => { for (const p of (req.headers.get('Cookie') || '').split(/;\s*/)) if (p.startsWith(name + '=')) return p.slice(name.length + 1); return ''; };
export const setCookie = (name, v, age) => `${name}=${v}; Path=/; Secure; HttpOnly; SameSite=Lax; Max-Age=${age}`;
export async function read(req, max) { // 邊讀邊數，謊報 Content-Length 也擋得住
  if (Number(req.headers.get('Content-Length')) > max) throw new Fail(413, 'too_large'); const parts = []; let n = 0; if (req.body) for await (const c of req.body) { n += c.length; if (n > max) throw new Fail(413, 'too_large'); parts.push(c); }
  const out = new Uint8Array(n); let at = 0; for (const c of parts) { out.set(c, at); at += c.length; } return out;
}
export async function body(req, max = 70000) { if (!/^application\/json\b/.test(req.headers.get('Content-Type') || '')) throw new Fail(415, 'json_only'); let o; try { o = JSON.parse(new TextDecoder().decode(await read(req, max))); } catch (e) { if (e instanceof Fail) throw e; throw new Fail(400, 'bad_json'); } if (!o || typeof o !== 'object' || Array.isArray(o)) throw new Fail(400, 'bad_json'); return o; }
// 會改資料的請求：必須從自己的網頁發出，而且帶自訂標頭（別的網站做不到）
export function sameSite(req, url) { const s = req.headers.get('Sec-Fetch-Site'); if (req.headers.get('Origin') !== url.origin || req.headers.get('X-Moliang') !== '1' || (s && s !== 'same-origin')) throw new Fail(403, 'cross_site'); }
