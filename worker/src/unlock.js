// 解鎖條件只在後端判斷，時間以伺服器為準。新增場景時在 RULES 加一筆
export const RULES = { city: { kind: 'place', n: 3 }, snow: { kind: 'polish', n: 5 }, reef: { kind: 'place', n: 7 }, dune: { kind: 'polish', n: 12 }, alp: { kind: 'place', n: 15 } };
export const FIRSTS = ['memory', 'enter', 'media', 'fav', 'share', 'shine']; // 新手成就：第一次做到就記下來，不影響場景解鎖，所以由前端回報
const day = now => Math.floor((now + 8 * 36e5) / 864e5), OLD = 9; // 以台灣時間換日；OLD：放了 9 天（舊了三成）以上才算一次清潔
export function deed(id, d, old, now) { // 這次存檔算不算一件事：[種類, 不重複的記號]
  if (!old) return d.content.gift ? null : ['place', String(day(now))]; // 自己放進回憶，一天算一次
  const age = old.hist.reduce((a, h) => a + h.days, 0) + Math.max(0, now - old.last) / 864e5; return d.state.polish > old.polish && age >= OLD ? ['polish', `${id}:${day(now)}`] : null; // 同一顆球一天算一次
}
export async function progress(D, uid, all) { // all：管理員不用解鎖，全部場景都看得到
  const [u, n, f] = await D.batch([D.prepare('SELECT env FROM unlocks WHERE user_id = ?').bind(uid), D.prepare('SELECT kind, COUNT(*) AS n FROM deeds WHERE user_id = ? GROUP BY kind').bind(uid), D.prepare("SELECT k FROM deeds WHERE user_id = ? AND kind = 'first'").bind(uid)]), have = Object.fromEntries(n.results.map(x => [x.kind, x.n]));
  return { first: f.results.map(x => x.k), open: all ? Object.keys(RULES) : u.results.map(x => x.env), need: Object.fromEntries(Object.entries(RULES).map(([e, r]) => [e, [Math.min(r.n, have[r.kind] || 0), r.n]])) };
}
export async function earn(D, uid, [kind, k], now, all) {
  await D.batch([D.prepare('INSERT OR IGNORE INTO deeds VALUES (?,?,?,?)').bind(uid, kind, k, now), ...Object.entries(RULES).filter(([, r]) => r.kind === kind).map(([e, r]) => D.prepare('INSERT OR IGNORE INTO unlocks SELECT ?1, ?2, ?3 WHERE (SELECT COUNT(*) FROM deeds WHERE user_id = ?1 AND kind = ?4) >= ?5').bind(uid, e, now, kind, r.n))]); return progress(D, uid, all);
}
export async function first(D, uid, ks, now, all) {
  if (ks.length) await D.batch(ks.map(k => D.prepare('INSERT OR IGNORE INTO deeds VALUES (?,?,?,?)').bind(uid, 'first', k, now))); return progress(D, uid, all);
}
