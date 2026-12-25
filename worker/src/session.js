import { random, sha256 } from './crypto.js';
import { Fail, cookie, setCookie } from './http.js';
const DAY = 864e5, IDLE = 30 * DAY, MAX = 180 * DAY, NAME = '__Host-sid';
const device = req => { const u = req.headers.get('User-Agent') || '', os = /iPhone|iPad/.test(u) ? 'iPhone 或 iPad' : /Android/.test(u) ? 'Android' : /Windows/.test(u) ? 'Windows' : /Mac/.test(u) ? 'Mac' : '其他裝置', br = /\bLine\//.test(u) ? 'LINE' : /Edg\//.test(u) ? 'Edge' : /Firefox|FxiOS/.test(u) ? 'Firefox' : /Chrome|CriOS/.test(u) ? 'Chrome' : /Safari/.test(u) ? 'Safari' : '瀏覽器'; return `${os}，${br}`; };
export async function create(env, req, uid) { const t = random(32), now = Date.now(); await env.DB.prepare('INSERT INTO sessions VALUES (?,?,?,?,?,?,?)').bind(await sha256(t), random(16), uid, device(req), now, now, now).run(); return setCookie(NAME, t, MAX / 1000); }
export const clear = () => setCookie(NAME, '', 0);
export async function find(env, req) {
  const t = cookie(req, NAME); if (!/^[\w-]{43}$/.test(t)) return null; const now = Date.now(), hash = await sha256(t);
  const r = await env.DB.prepare('SELECT s.id sid, s.seen, s.auth_at, u.* FROM sessions s JOIN users u ON u.id = s.user_id WHERE s.hash = ? AND s.seen > ? AND s.made > ?').bind(hash, now - IDLE, now - MAX).first();
  if (!r) return null; if (now - r.seen > 36e5) await env.DB.prepare('UPDATE sessions SET seen = ? WHERE hash = ?').bind(now, hash).run();
  return { sid: r.sid, authAt: r.auth_at, user: r };
}
export async function need(env, req) { const s = await find(env, req); if (!s) throw new Fail(401, 'login_required'); return s; }
export const end = (env, uid, sid) => env.DB.prepare('DELETE FROM sessions WHERE user_id = ? AND id = ?').bind(uid, sid).run();
export const endOthers = (env, uid, sid) => env.DB.prepare('DELETE FROM sessions WHERE user_id = ? AND id != ?').bind(uid, sid).run();
export const list = async (env, uid, sid) => (await env.DB.prepare('SELECT id, device, made, seen FROM sessions WHERE user_id = ? AND seen > ? ORDER BY seen DESC').bind(uid, Date.now() - IDLE).all()).results.map(r => ({ ...r, here: r.id === sid }));
export const purge = (env, now) => env.DB.prepare('DELETE FROM sessions WHERE seen < ? OR made < ?').bind(now - IDLE, now - MAX);
