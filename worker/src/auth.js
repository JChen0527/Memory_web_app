// OIDC 授權碼流程 + PKCE + state + nonce。只要 openid，不拿 email 和姓名；驗完 ID token 就丟掉
import { createRemoteJWKSet, jwtVerify } from 'jose';
import { random, sha256, hideSub, newDek } from './crypto.js';
import { Fail, HEAD, cookie, setCookie } from './http.js';
import * as session from './session.js';
const BIND = '__Host-oa';
export const PROVIDERS = {
  google: { auth: 'https://accounts.google.com/o/oauth2/v2/auth', token: 'https://oauth2.googleapis.com/token', iss: ['https://accounts.google.com', 'accounts.google.com'], jwks: 'https://www.googleapis.com/oauth2/v3/certs', algs: ['RS256'], id: 'GOOGLE_ID', secret: 'GOOGLE_SECRET', extra: { prompt: 'select_account' } },
  line: { auth: 'https://access.line.me/oauth2/v2.1/authorize', token: 'https://api.line.me/oauth2/v2.1/token', iss: ['https://access.line.me'], algs: ['HS256'], id: 'LINE_ID', secret: 'LINE_SECRET' } // LINE 網頁登入用頻道密鑰簽章
};
const keys = new Map(), jwks = u => { if (!keys.has(u)) keys.set(u, createRemoteJWKSet(new URL(u))); return keys.get(u); };
export const available = (env, P) => Object.keys(P).filter(k => env[P[k].id] && env[P[k].secret]);
const back = url => `${url.origin}/api/auth/${url.pathname.split('/')[3]}/callback`;

export async function start(env, url, P, name, mode, s) {
  const p = P[name]; if (!Object.hasOwn(P, name) || !env[p.id] || !env[p.secret]) throw new Fail(404, 'not_found'); if (!['login', 'link', 'confirm'].includes(mode)) throw new Fail(400, 'bad_mode'); if (mode !== 'login' && !s) throw new Fail(401, 'login_required');
  const state = random(32), bind = random(32), nonce = random(32), verifier = random(48);
  await env.DB.prepare('INSERT INTO logins VALUES (?,?,?,?,?,?,?,?)').bind(await sha256(state), await sha256(bind), name, nonce, verifier, mode, mode === 'login' ? null : s.user.id, Date.now() + 6e5).run();
  const u = new URL(typeof p.auth === 'function' ? p.auth(env) : p.auth); for (const [k, v] of Object.entries({ response_type: 'code', client_id: env[p.id], redirect_uri: back(url), scope: 'openid', state, nonce, code_challenge: await sha256(verifier), code_challenge_method: 'S256', ...p.extra })) u.searchParams.set(k, v);
  return { url: u.href, cookie: setCookie(BIND, bind, 600) };
}
const go = (url, result, cookies = []) => { const h = new Headers({ ...HEAD, Location: `${url.origin}/?login=${result}` }); for (const c of [setCookie(BIND, '', 0), ...cookies]) h.append('Set-Cookie', c); return new Response(null, { status: 302, headers: h }); };

export async function callback(env, req, url, P, name) {
  const q = url.searchParams, state = q.get('state') || '', bind = cookie(req, BIND); if (!Object.hasOwn(P, name) || !state || !bind) return go(url, 'failed');
  // 只能用一次：查到就刪掉
  const t = await env.DB.prepare('DELETE FROM logins WHERE state = ? AND bind = ? AND provider = ? AND expires > ? RETURNING *').bind(await sha256(state), await sha256(bind), name, Date.now()).first(); if (!t) return go(url, 'failed');
  if (q.get('error') || !q.get('code')) return go(url, 'cancelled');
  const p = P[name], ep = f => typeof f === 'function' ? f(env) : f; let sub;
  try {
    const r = await fetch(ep(p.token), { method: 'POST', redirect: 'manual', headers: { 'Content-Type': 'application/x-www-form-urlencoded', Accept: 'application/json' }, body: new URLSearchParams({ grant_type: 'authorization_code', code: q.get('code'), redirect_uri: back(url), client_id: env[p.id], client_secret: env[p.secret], code_verifier: t.verifier }), signal: AbortSignal.timeout(10000) }); if (!r.ok) throw new Error('token ' + r.status);
    const key = p.jwks ? jwks(ep(p.jwks)) : new TextEncoder().encode(env[p.secret]), { payload } = await jwtVerify((await r.json()).id_token, key, { issuer: p.iss, audience: env[p.id], algorithms: p.algs, maxTokenAge: '10m', clockTolerance: 60, requiredClaims: ['sub', 'exp', 'iat', 'nonce'] });
    if (payload.nonce !== t.nonce || (payload.azp && payload.azp !== env[p.id])) throw new Error('nonce'); if (typeof payload.sub !== 'string' || !payload.sub) throw new Error('sub'); sub = payload.sub;
  } catch { await log(env, 'login_failed'); return go(url, 'failed'); }
  const hid = await hideSub(env, name, sub), own = await env.DB.prepare('SELECT user_id FROM identities WHERE provider = ? AND sub = ?').bind(name, hid).first(), s = await session.find(env, req);
  if (t.mode !== 'login') { // 連結第二種登入、或刪除帳號前再確認一次：必須還是同一個人登入著
    if (!s || s.user.id !== t.user_id) return go(url, 'failed');
    if (t.mode === 'confirm') { if (own?.user_id !== s.user.id) return go(url, 'failed'); await env.DB.prepare('UPDATE sessions SET auth_at = ? WHERE id = ? AND user_id = ?').bind(Date.now(), s.sid, s.user.id).run(); return go(url, 'confirmed'); }
    if (own) return go(url, own.user_id === s.user.id ? 'linked' : 'taken'); try { await env.DB.prepare('INSERT INTO identities VALUES (?,?,?,?)').bind(name, hid, s.user.id, Date.now()).run(); } catch { return go(url, 'taken'); } await log(env, 'link', s.user.id); return go(url, 'linked');
  }
  let uid = own?.user_id, fresh = false;
  if (!uid) { uid = random(16); const k = await newDek(env, uid), now = Date.now(); try { await env.DB.batch([env.DB.prepare('INSERT INTO users (id, dek, kv, made) VALUES (?,?,?,?)').bind(uid, k.dek, k.kv, now), env.DB.prepare('INSERT INTO identities VALUES (?,?,?,?)').bind(name, hid, uid, now)]); fresh = true; } catch { uid = (await env.DB.prepare('SELECT user_id FROM identities WHERE provider = ? AND sub = ?').bind(name, hid).first())?.user_id; if (!uid) throw new Error('signup'); } }
  if (s) await session.end(env, s.user.id, s.sid); await log(env, fresh ? 'signup' : 'login', uid); return go(url, fresh ? 'new' : 'ok', [await session.create(env, req, uid)]);
}
export const log = (env, kind, uid = null) => env.DB.prepare('INSERT INTO events VALUES (?,?,?)').bind(Date.now(), kind, uid).run();
