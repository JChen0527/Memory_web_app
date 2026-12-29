// 分享的檔案。整個後端只有這裡會讀到別人的東西，而且一定要拿著對方給的鑰匙。原主刪掉那顆球，鑰匙就失效；已經收下的是自己的一份，不受影響
import { box, random, sha256 } from './crypto.js';
import { Fail } from './http.js';
export const DAYS = 30, MOST = 300; // 鑰匙有效天數；每位玩家同時有效的鑰匙上限
const gone = () => new Fail(404, 'share_gone');
export async function make(D, uid, ball, now) {
  const ids = (await D.prepare('SELECT m.id FROM media m JOIN balls b ON b.user_id = m.user_id AND b.id = m.ball_id AND b.deleted = 0 WHERE m.user_id = ? AND m.ball_id = ? ORDER BY m.slot').bind(uid, ball).all()).results.map(x => x.id); if (!ids.length) throw new Fail(404, 'nothing_to_share');
  const t = random(24), expires = now + DAYS * 864e5, r = await D.prepare('INSERT INTO shares SELECT ?1, ?2, ?3, ?4, ?5, ?6 WHERE (SELECT COUNT(*) FROM shares WHERE user_id = ?2 AND expires > ?5) < ?7').bind(await sha256(t), uid, ball, JSON.stringify(ids), now, expires, MOST).run();
  if (!r.meta.changes) throw new Fail(429, 'too_many_shares'); return { t, expires, n: ids.length };
}
async function look(D, t) { // 鑰匙 → 還在的檔案
  if (!/^[\w-]{32}$/.test(t || '')) throw gone(); const s = await D.prepare('SELECT s.* FROM shares s JOIN balls b ON b.user_id = s.user_id AND b.id = s.ball_id AND b.deleted = 0 WHERE s.hash = ? AND s.expires > ?').bind(await sha256(t), Date.now()).first(); if (!s) throw gone();
  const ok = new Set(JSON.parse(s.media)), m = (await D.prepare('SELECT id, r2, type, size FROM media WHERE user_id = ? AND ball_id = ? ORDER BY slot').bind(s.user_id, s.ball_id).all()).results.filter(x => ok.has(x.id)); return { s, m };
}
export async function list(D, t) { const { s, m } = await look(D, t); return { media: m.map(({ id, type, size }) => ({ id, type, size })), expires: s.expires }; }
export async function file(env, t, id) {
  const { s, m } = await look(env.DB, t), r = m.find(x => x.id === id); if (!r) throw gone(); const owner = await env.DB.prepare('SELECT * FROM users WHERE id = ?').bind(s.user_id).first(), f = owner && await env.FILES.get(r.r2, { ssecKey: await (await box(env, owner)).file() });
  if (!f) throw gone(); return { body: f.body, type: r.type, size: r.size, bytes: async () => new Uint8Array(await f.arrayBuffer()) };
}
