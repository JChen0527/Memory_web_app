import { Fail, HEAD, json, body, read, sameSite } from './http.js';
import * as auth from './auth.js';
import * as session from './session.js';
import { open, sweep, LIMIT } from './db.js';
import { ready } from './schema.js';
import * as share from './share.js';
const FRESH = 5 * 6e4;
const send = f => new Response(f.body, { headers: { ...HEAD, 'Content-Type': f.type, 'Content-Length': f.size, 'Content-Disposition': 'attachment' } });
async function limit(rl, key) { if (rl && !(await rl.limit({ key })).success) throw new Fail(429, 'slow_down'); }
export function makeApp(P = auth.PROVIDERS) {
  async function route(req, env) {
    const url = new URL(req.url), m = req.method, [, , a, b, c, d] = url.pathname.split('/'), is = (x, n) => m === x && url.pathname.split('/').length === n + 2;
    if (a === 'health' && is('GET', 1)) return json({ ok: true });
    // 密鑰和至少一種登入都設定好之前，後端整個不開，不然玩家會卡在沒有按鈕的登入畫面。只回報缺哪個名稱，不碰內容
    const missing = ['DB', 'FILES', 'MASTER_KEYS', 'SUB_PEPPER'].filter(k => !env[k]); if (!auth.available(env, P).length) missing.push(...Object.values(P).flatMap(p => [p.id, p.secret]).filter(k => !env[k]));
    if (missing.length) return json({ error: 'backend_off', missing }, 503);
    if (m !== 'GET') sameSite(req, url); await ready(env.DB); const ip = req.headers.get('CF-Connecting-IP') || 'local';
    if (a === 'auth') {
      await limit(env.RL_AUTH, ip); if (is('POST', 3) && c === 'start') { const o = await body(req, 200), r = await auth.start(env, url, P, b, o.mode, await session.find(env, req)); return json({ url: r.url }, 200, [r.cookie]); }
      if (is('GET', 3) && c === 'callback') return auth.callback(env, req, url, P, b); throw new Fail(404, 'not_found');
    }
    await limit(env.RL_API, ip);
    if (a === 'me' && is('GET', 1)) { const s = await session.find(env, req), providers = auth.available(env, P); return json(s ? { user: await (await open(env, s.user)).me(), providers, confirmed: Date.now() - s.authAt < FRESH } : { user: null, providers }); }
    if (a === 'logout' && is('POST', 1)) { const s = await session.find(env, req); if (s) await session.end(env, s.user.id, s.sid); return json({ ok: true }, 200, [session.clear()]); }
    const s = await session.need(env, req), uid = s.user.id;
    if (a === 'sessions') { if (is('GET', 1)) return json({ sessions: await session.list(env, uid, s.sid) }); if (is('DELETE', 1)) { await session.endOthers(env, uid, s.sid); return json({ ok: true }); } if (is('DELETE', 2)) { await session.end(env, uid, b); return json({ ok: true }); } }
    const as = req.headers.get('X-Moliang-User'); if (as && as !== uid) throw new Fail(409, 'other_user'); // 別的分頁換人登入了：這一頁還是上一位的球，不能存進現在這個帳號
    const db = await open(env, s.user);
    if (a === 'me' && is('PATCH', 1)) { await db.rename(await body(req, 500)); return json({ ok: true }); }
    if (a === 'me' && b === 'first' && is('POST', 2)) return json(await db.first(await body(req, 500)));
    if (a === 'me' && is('DELETE', 1)) { if (Date.now() - s.authAt > FRESH) throw new Fail(403, 'confirm_first'); await db.destroy(); await auth.log(env, 'delete_account'); return json({ ok: true }, 200, [session.clear()]); }
    if (a === 'balls') {
      if (is('GET', 1)) { const n = Number(url.searchParams.get('since') || 0); if (!Number.isSafeInteger(n) || n < 0) throw new Fail(400, 'bad_since'); return json(await db.balls(n)); }
      if (is('PUT', 2)) return json(await db.put(b, await body(req))); if (is('DELETE', 2)) { await db.remove(b); return json({ ok: true }); }
      if (is('POST', 4) && c === 'media') return json(await db.attach(b, Number(d), (req.headers.get('Content-Type') || '').split(';')[0], await read(req, LIMIT.file)), 201);
    }
    if (a === 'balls' && is('POST', 3) && c === 'share') return json(await db.share(b), 201);
    if (a === 'balls' && is('POST', 4) && c === 'copy') return json(await db.copy(b, Number(d), await body(req, 500)), 201);
    if (a === 'shares') { const t = req.headers.get('X-Moliang-Share'); if (is('GET', 1)) return json(await share.list(env.DB, t)); if (is('GET', 3) && b === 'media') return send(await share.file(env, t, c)); }
    if (a === 'media') { if (is('GET', 2)) { return send(await db.file(b)); } if (is('DELETE', 2)) { await db.detach(b); return json({ ok: true }); } }
    throw new Fail(404, 'not_found');
  }
  return {
    async fetch(req, env) { try { return await route(req, env); } catch (e) { if (e instanceof Fail) return json({ error: e.code, ...e.more }, e.status); console.error(e.name, String(e.message).slice(0, 200)); return json({ error: 'server' }, 500); } },
    async scheduled(_, env) { if (!env.DB || !env.FILES) return; await ready(env.DB); const now = Date.now(); await env.DB.batch([session.purge(env, now), env.DB.prepare('DELETE FROM logins WHERE expires < ?').bind(now), env.DB.prepare('DELETE FROM shares WHERE expires < ?').bind(now), env.DB.prepare('DELETE FROM events WHERE at < ?').bind(now - 90 * 864e5)]); await sweep(env); }
  };
}
