// 玩家資料唯一的出入口。每個查詢都帶 user_id，別人的東西一律等於不存在
import { box, random, rewrap } from './crypto.js';
import { Fail } from './http.js';
import { sniff, strip } from './media.js';
import { draw } from './foil.js';
import * as share from './share.js';
import { deed, earn, first, FIRSTS, progress, RULES } from './unlock.js';
export const LIMIT = { balls: 200, file: 20 * 1048576, user: 100 * 1048576, site: 9 * 1073741824 };
const ID = /^[\w-]{3,40}$/, ENVS = ['forest', ...Object.keys(RULES)], fin = (v, a, b) => typeof v === 'number' && Number.isFinite(v) && v >= a && v <= b;
const bad = () => { throw new Fail(400, 'bad_ball'); }, str = (v, n) => typeof v === 'string' && v.length <= n ? v : bad();
const ballId = id => ID.test(id) ? id : (() => { throw new Fail(404, 'not_found'); })();
function check(o) { // 只留下認得的欄位
  const c = o.content, s = o.state; if (!c || !s || typeof c !== 'object' || typeof s !== 'object' || !Array.isArray(s.hist) || !s.hist.length || s.hist.length > 3) bad(); const now = Date.now();
  const content = { name: str(c.name, 8), text: str(c.text, 100), from: str(c.from, 20), date: c.date === '' || /^\d{4}-\d\d-\d\d$/.test(c.date) ? c.date : bad(), made: fin(c.made, 0, 9e15) ? Math.min(c.made, now) : bad(), gift: c.gift ? 1 : 0 }; if (!content.name.trim()) bad();
  if (s.mask != null && !(typeof s.mask === 'string' && s.mask.length === 43691 && /^[\w-]+$/.test(s.mask))) bad();
  const state = { hist: s.hist.map(h => h && ENVS.includes(h.env) && fin(h.days, 0, 30) ? { env: h.env, days: h.days } : bad()), mask: s.mask ?? null, last: fin(s.last, 0, 9e15) ? Math.min(s.last, now) : bad(), polish: fin(s.polish, 0, 1e6) ? Math.floor(s.polish) : bad(), sent: Array.isArray(s.sent) && s.sent.length <= 50 && s.sent.every(x => fin(x, 0, 9e15)) ? s.sent : bad(), q: s.q == null ? null : Array.isArray(s.q) && s.q.length === 4 && s.q.every(x => fin(x, -1.01, 1.01)) ? s.q : bad() };
  if (s.star != null) state.star = s.star ? 1 : 0;
  return { content, state };
}
// 管理員名單只放在 Cloudflare 的 ADMIN_IDS（玩家編號，用逗號分開），前端改不了
const isAdmin = (env, uid) => String(env.ADMIN_IDS || '').split(',').some(x => x.trim() === uid), sum = h => h.reduce((a, x) => a + x.days, 0);
function noSkip(d, old, now) { const max = Math.max(0, sum(old.hist)) + Math.max(0, now - old.last) / 864e5 + .05, n = sum(d.state.hist); if (n > max) d.state.hist = d.state.hist.map(h => ({ ...h, days: h.days * max / n })); } // 玩家的球只能照真實時間變舊
export async function open(env, user) {
  const D = env.DB, uid = user.id, up = await rewrap(env, user); if (up) { await D.prepare('UPDATE users SET dek = ?, kv = ? WHERE id = ? AND kv = ?').bind(up.dek, up.kv, uid, user.kv).run(); Object.assign(user, up); } // 換主金鑰後，玩家下次上線自動換包
  const b = await box(env, user), one = id => D.prepare('SELECT * FROM balls WHERE user_id = ? AND id = ?').bind(uid, id).first();
  const files = async id => (await D.prepare('SELECT id, ball_id, slot, type, size, foil FROM media WHERE user_id = ?' + (id ? ' AND ball_id = ?' : '') + ' ORDER BY slot').bind(...id ? [uid, id] : [uid]).all()).results;
  const show = async (r, m) => r.deleted ? { id: r.id, rev: r.rev, seq: r.seq, deleted: true } : { id: r.id, rev: r.rev, seq: r.seq, v: r.v, content: await b.open(r.content, 'c:' + r.id), state: await b.open(r.state, 's:' + r.id), media: m.filter(x => x.ball_id === r.id).map(({ id, slot, type, size, foil }) => ({ id, slot, type, size, foil })) };
  const bump = D.prepare('UPDATE users SET seq = seq + 1 WHERE id = ?').bind(uid);
  const drop = async rows => { if (!rows.length) return; const n = rows.reduce((a, r) => a + r.size, 0); // 先記進待刪清單再刪檔，中途失敗排程會補刪
    await D.batch([...rows.map(r => D.prepare('INSERT OR IGNORE INTO trash VALUES (?,?)').bind(r.r2, r.size)), ...rows.map(r => D.prepare('DELETE FROM media WHERE id = ? AND user_id = ?').bind(r.id, uid)), D.prepare('UPDATE users SET bytes = MAX(0, bytes - ?) WHERE id = ?').bind(n, uid)]); await sweep(env, rows.map(r => r.r2)); };
  return {
    async me() { const p = (await D.prepare('SELECT provider FROM identities WHERE user_id = ?').bind(uid).all()).results.map(x => x.provider), n = await D.prepare('SELECT COUNT(*) n FROM balls WHERE user_id = ? AND deleted = 0').bind(uid).first('n'); return { id: uid, admin: isAdmin(env, uid), name: user.name ? await b.open(user.name, 'name') : '', providers: p, balls: n, bytes: user.bytes, unlock: await progress(D, uid, isAdmin(env, uid)), limit: { balls: LIMIT.balls, bytes: LIMIT.user, file: LIMIT.file }, now: Date.now() }; },
    async first(o) { const ks = Array.isArray(o.k) ? [...new Set(o.k)] : []; if (ks.length > FIRSTS.length || ks.some(k => !FIRSTS.includes(k))) throw new Fail(400, 'bad_first'); return { unlock: await first(D, uid, ks, Date.now(), isAdmin(env, uid)) }; },
    async rename(o) { const n = str(o.name, 12).trim(); if (!n) throw new Fail(400, 'bad_name'); await D.prepare('UPDATE users SET name = ? WHERE id = ?').bind(await b.seal(n, 'name'), uid).run(); },
    async balls(since) { const r = (await D.prepare('SELECT * FROM balls WHERE user_id = ? AND seq > ? ORDER BY seq LIMIT 50').bind(uid, since).all()).results, m = await files(); return { balls: await Promise.all(r.map(x => show(x, m))), more: r.length === 50, now: Date.now() }; },
    async put(id, o) {
      ballId(id); if (!Number.isInteger(o.rev) || o.rev < 0) bad(); const d = check(o), now = Date.now(); let old = null; if (o.rev > 0) { const x = await one(id); if (x && !x.deleted) { old = await b.open(x.state, 's:' + id); if (!isAdmin(env, uid)) noSkip(d, old, now); if (d.state.star == null && old.star != null) d.state.star = old.star; } } /* 舊版網頁不認得星號，不能讓它蓋掉 */ const c = await b.seal(d.content, 'c:' + id), s = await b.seal(d.state, 's:' + id);
      const q = o.rev === 0 ? D.prepare('INSERT INTO balls SELECT ?1, ?2, 1, (SELECT seq FROM users WHERE id = ?1), 1, ?3, ?4, 0, ?5 WHERE (SELECT COUNT(*) FROM balls WHERE user_id = ?1 AND deleted = 0) < ?6 AND NOT EXISTS (SELECT 1 FROM balls WHERE user_id = ?1 AND id = ?2)').bind(uid, id, c, s, now, LIMIT.balls)
        : D.prepare('UPDATE balls SET rev = rev + 1, seq = (SELECT seq FROM users WHERE id = ?1), content = ?3, state = ?4, updated = ?5 WHERE user_id = ?1 AND id = ?2 AND rev = ?6 AND deleted = 0').bind(uid, id, c, s, now, o.rev);
      const r = await D.batch([bump, q]); if (r[1].meta.changes === 1) { const did = deed(id, d, old, now); return { rev: o.rev + 1, now, ...did && { unlock: await earn(D, uid, did, now, isAdmin(env, uid)) } }; }
      const x = await one(id); if (x) throw new Fail(409, 'conflict', { ball: await show(x, await files(id)) }); throw o.rev === 0 ? new Fail(409, 'too_many') : new Fail(404, 'not_found');
    },
    async remove(id) { ballId(id); const r = await D.batch([bump, D.prepare("UPDATE balls SET deleted = 1, content = '', state = '', rev = rev + 1, seq = (SELECT seq FROM users WHERE id = ?1), updated = ?3 WHERE user_id = ?1 AND id = ?2 AND deleted = 0").bind(uid, id, Date.now())]); if (!r[1].meta.changes) throw new Fail(404, 'not_found'); await D.prepare('DELETE FROM shares WHERE user_id = ? AND ball_id = ?').bind(uid, id).run(); await drop((await D.prepare('SELECT * FROM media WHERE user_id = ? AND ball_id = ?').bind(uid, id).all()).results); },
    async attach(id, slot, type, data) {
      ballId(id); if (!Number.isInteger(slot) || slot < 0 || slot > 4) throw new Fail(400, 'bad_slot'); if (!data.length || !sniff(data).includes(type)) throw new Fail(415, 'bad_type'); if (!strip(data, type)) throw new Fail(415, 'bad_file');
      const x = await one(id); if (!x || x.deleted) throw new Fail(404, 'not_found'); return this.stow(id, slot, type, data, (await b.open(x.content, 'c:' + id)).gift ? 0 : await draw(env, uid, type, data)); // 收到的回憶不抽閃卡，不然兩個帳號互傳就能一直抽
    },
    async share(id) { return share.make(D, uid, ballId(id), Date.now()); },
    async copy(id, slot, o) { // 收下別人的分享：後端直接複製一份，手機不用再上傳
      ballId(id); if (!Number.isInteger(slot) || slot < 0 || slot > 4) throw new Fail(400, 'bad_slot'); const x = await one(id); if (!x || x.deleted) throw new Fail(404, 'not_found'); const f = await share.file(env, o.t, o.id); return this.stow(id, slot, f.type, await f.bytes(), 0);
    },
    async stow(id, slot, type, data, foil) {
      const n = data.length, mid = random(16), r2 = `m/${random(24)}`;
      const site = await D.prepare("UPDATE totals SET v = v + ?1 WHERE k = 'bytes' AND v + ?1 <= ?2").bind(n, LIMIT.site).run(); if (!site.meta.changes) throw new Fail(507, 'site_full');
      const mine = await D.prepare('UPDATE users SET bytes = bytes + ?1 WHERE id = ?2 AND bytes + ?1 <= ?3').bind(n, uid, LIMIT.user).run(); if (!mine.meta.changes) { await D.prepare("UPDATE totals SET v = v - ? WHERE k = 'bytes'").bind(n).run(); throw new Fail(413, 'quota'); }
      try { await env.FILES.put(r2, data, { ssecKey: await b.file() }); const w = await D.batch([bump, D.prepare('INSERT INTO media (id, user_id, ball_id, slot, r2, type, size, made, foil) SELECT ?1,?2,?3,?4,?5,?6,?7,?8,?9 WHERE EXISTS (SELECT 1 FROM balls WHERE user_id = ?2 AND id = ?3 AND deleted = 0)').bind(mid, uid, id, slot, r2, type, n, Date.now(), foil), D.prepare('UPDATE balls SET seq = (SELECT seq FROM users WHERE id = ?1) WHERE user_id = ?1 AND id = ?2').bind(uid, id)]); if (!w[1].meta.changes) throw new Fail(404, 'not_found'); }
      catch (e) { await D.batch([D.prepare('INSERT OR IGNORE INTO trash VALUES (?,?)').bind(r2, n), D.prepare('UPDATE users SET bytes = MAX(0, bytes - ?) WHERE id = ?').bind(n, uid)]); await sweep(env, [r2]); if (e instanceof Fail) throw e; if (/UNIQUE/.test(e.message)) throw new Fail(409, 'slot_used'); throw e; }
      return { id: mid, slot, type, size: n, foil };
    },
    async file(mid) { const r = await D.prepare('SELECT r2, type, size FROM media WHERE id = ? AND user_id = ?').bind(mid, uid).first(); if (!r) throw new Fail(404, 'not_found'); const f = await env.FILES.get(r.r2, { ssecKey: await b.file() }); if (!f) throw new Fail(404, 'not_found'); return { body: f.body, type: r.type, size: r.size }; },
    async detach(mid) { const r = await D.prepare('SELECT * FROM media WHERE id = ? AND user_id = ?').bind(mid, uid).first(); if (!r) throw new Fail(404, 'not_found'); await drop([r]); await D.batch([bump, D.prepare('UPDATE balls SET seq = (SELECT seq FROM users WHERE id = ?1) WHERE user_id = ?1 AND id = ?2').bind(uid, r.ball_id)]); },
    async destroy() { const r = (await D.prepare('SELECT r2, size FROM media WHERE user_id = ?').bind(uid).all()).results; for (let i = 0; i < r.length; i += 50) await D.batch(r.slice(i, i + 50).map(x => D.prepare('INSERT OR IGNORE INTO trash VALUES (?,?)').bind(x.r2, x.size))); await D.batch(['shares', 'media', 'balls', 'deeds', 'unlocks', 'sessions', 'identities', 'logins', 'events'].map(t => D.prepare(`DELETE FROM ${t} WHERE user_id = ?`).bind(uid)).concat(D.prepare('DELETE FROM users WHERE id = ?').bind(uid))); await sweep(env, r.map(x => x.r2)); }
  };
}
export async function sweep(env, only) { // 真的刪掉檔案後才把容量還回去
  const rows = only ? only : (await env.DB.prepare('SELECT r2 FROM trash LIMIT 200').all()).results.map(x => x.r2);
  for (let i = 0; i < rows.length; i += 50) { const part = rows.slice(i, i + 50); try { await env.FILES.delete(part); } catch { continue; } await env.DB.batch(part.flatMap(k => [env.DB.prepare("UPDATE totals SET v = MAX(0, v - COALESCE((SELECT size FROM trash WHERE r2 = ?), 0)) WHERE k = 'bytes'").bind(k), env.DB.prepare('DELETE FROM trash WHERE r2 = ?').bind(k)])); }
}
