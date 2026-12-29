// 手機與後端同步：先寫本機，再背景上傳，斷線照玩。這裡只碰 store 裡的資料，畫面由 main.js 更新
import { api } from './api.js';
import { store, held } from './store.js';
import { envId } from './world.js';
const KEY = 'ml_sync', b64 = u => { let s = ''; for (let i = 0; i < u.length; i += 8192) s += String.fromCharCode(...u.subarray(i, i + 8192)); return btoa(s).replace(/\+/g, '-').replace(/\//g, '_').replace(/=+$/, ''); }, un64 = t => Uint8Array.from(atob(t.replace(/-/g, '+').replace(/_/g, '/')), c => c.charCodeAt(0));
const content = b => ({ name: b.name, text: b.text || '', from: b.from || '', date: b.date || '', made: Math.floor(b.made), gift: b.gift ? 1 : 0 }), state = b => ({ hist: b.hist.slice(-3), mask: b.mask ? b64(b.mask) : null, last: Math.floor(b.last), polish: b.polish || 0, sent: (b.sent || []).slice(-50), q: b.q || null, ...b.star == null ? {} : { star: b.star ? 1 : 0 } });
const csig = b => JSON.stringify(content(b)), sig = b => csig(b) + Math.floor(b.last) + '/' + (b.polish || 0) + (b.star ? '*' : '');
let meta = read(), user = null, busy = false, again = false, timer = 0, hooks = { changed() { }, status() { } };
function read() { try { const m = JSON.parse(localStorage.getItem(KEY)); if (m && m.b) return m; } catch { } return { uid: '', seq: 0, asked: false, b: {}, del: [], skip: [] }; }
const keep = () => { try { localStorage.setItem(KEY, JSON.stringify(meta)); } catch { } }, wipe = () => { meta = { uid: '', seq: 0, asked: false, b: {}, del: [], skip: [] }; try { localStorage.removeItem(KEY); } catch { } };
const mine = async () => (await store.all()).filter(b => !b.empty && !b.sample && b.name && b.hist?.length), waiting = b => !meta.skip.includes(b.id) && meta.b[b.id]?.sig !== sig(b);
async function apply(s, seen) { // 把後端的一顆球放進手機；兩邊都改過時，名牌文字以手機上改的為準，舊度以較新的為準
  const m = meta.b[s.id], old = (await mine()).find(b => b.id === s.id); if (s.deleted) { if (old) { await store.del(s.id); seen.add(s.id); } delete meta.b[s.id]; return; }
  const mid = Object.fromEntries(s.media.map(x => [x.slot, x.id])), foil = Object.fromEntries(s.media.filter(x => x.foil).map(x => [x.slot, x.foil])), same = m && m.rev === s.rev; if (same && s.media.every(x => m.mid[x.slot] === x.id)) return;
  const edited = old && (!m || sig(old) !== m.sig), b = old ? { ...old } : { id: s.id, medias: [], mask: null }; if (!same) { if (!edited || (m && csig(old) === m.csig)) Object.assign(b, s.content); if (!edited || s.state.last > old.last) Object.assign(b, s.state, { mask: s.state.mask ? un64(s.state.mask) : null }); }
  b.hist = b.hist.map(h => ({ env: envId(h.env), days: h.days })); const have = b.medias?.length || 0; if (s.media.length > have) b.medias = [...b.medias || [], ...await Promise.all(s.media.slice(have).map(async x => new File([await api.media(x.id)], 'm', { type: x.type })))];
  if (!await store.put(b)) throw new Error('local_full'); seen.add(s.id); meta.b[s.id] = { ...m, rev: s.rev, sig: edited ? '' : sig(b), csig: JSON.stringify(s.content), mid: { ...m?.mid, ...mid }, foil: { ...m?.foil, ...foil } }; keep();
}
// 收到的分享由後端直接複製，不用再上傳一次；對方的那份已經不在了，才用手機裡的上傳
async function give(b, i) { const id = b.src?.ids[i]; if (id) try { return await api.copy(b.id, i, b.src.t, id); } catch (e) { if (e.message !== 'share_gone') throw e; } return api.attach(b.id, i, b.medias[i]); }
async function push(b, seen, retry = 1) {
  const m = meta.b[b.id] || { rev: 0, mid: {} }; if (m.sig !== sig(b)) { let r; try { r = await api.put(b.id, { rev: m.rev, content: content(b), state: state(b) }); } catch (e) { if (e.status !== 409 || !e.info.ball || !retry) throw e; await apply(e.info.ball, seen); const n = (await mine()).find(x => x.id === b.id); return n && push(n, seen, 0); } meta.b[b.id] = { ...m, rev: r.rev, sig: sig(b), csig: csig(b) }; keep(); if (r.unlock) unlocked(r.unlock); }
  const now = meta.b[b.id]; for (let i = 0; i < Math.min(5, b.medias?.length || 0); i++) if (!now.mid[i]) { try { const r = await give(b, i); now.mid[i] = r.id; if (r.foil) { (now.foil ||= {})[i] = r.foil; hooks.foil?.(b.id, r.foil, i); } } catch (e) { if (![413, 415, 507].includes(e.status)) { if (e.message === 'slot_used') continue; throw e; } now.mid[i] = 'local'; meta.left = e.message; } keep(); }
}
// 解鎖紀錄以後端為準。剛達成的場景先蓋著霧（fog），擦開後才算打開；換手機登入時已經打開的不用再擦
function unlocked(u, first) { const had = meta.unlock, fog = (meta.fog || []).filter(e => u.open.includes(e)); if (had && !first) for (const e of u.open) if (!had.open.includes(e) && !fog.includes(e)) fog.push(e); meta.unlock = u; meta.fog = fog; keep(); hooks.unlock?.(had, u); }
// 換人登入：上一位的球全部離開這支手機的畫面。存好的雲端有，直接拿掉；還沒存好的收起來等本人
async function aside(uid) {
  for (const id of meta.del) await held.put(uid, id, { del: 1 });
  for (const b of await mine()) { const theirs = !meta.skip.includes(b.id); if (!theirs) await held.put('?', b.id, { ball: b }); else if (waiting(b) || missing(b)) await held.put(uid, b.id, { ball: b, meta: meta.b[b.id] }); await store.del(b.id); }
}
async function bring(uid) { // 本人回來：放回手機，接著照常存上去。同一顆只會有一份
  let list = []; try { list = await held.of(uid); } catch { return; } const have = new Set((await mine()).map(b => b.id));
  for (const x of list) { if (x.del) { if (!meta.del.includes(x.id)) meta.del.push(x.id); } else if (!have.has(x.id)) { if (!await store.put(x.ball)) continue; if (x.meta) meta.b[x.id] = x.meta; } keep(); await held.del(uid, x.id); }
}
const missing = b => (b.medias || []).slice(0, 5).some((_, i) => !meta.b[b.id]?.mid[i]);
async function run() {
  if (!user || !meta.asked) return; if (foreign()) return hooks.other?.(); if (busy) { again = true; return; } busy = true; hooks.status('saving'); const seen = new Set(); let err = null;
  try {
    for (const id of [...meta.del]) { try { await api.del(id); } catch (e) { if (e.status !== 404) throw e; } meta.del = meta.del.filter(x => x !== id); keep(); }
    const left = (meta.first || []).filter(k => !meta.unlock?.first?.includes(k)); if (left.length && meta.unlock?.first) try { meta.unlock = { ...meta.unlock, first: (await api.first(left)).unlock.first }; keep(); } catch (e) { if (e.status !== 400 && e.status !== 404) throw e; }
    for (let more = true; more;) { const r = await api.balls(meta.seq); for (const s of r.balls) { if (!user) break; if (!meta.del.includes(s.id)) await apply(s, seen); meta.seq = s.seq; keep(); } more = r.more; }
    for (const b of await mine()) if (user && (waiting(b) || (!meta.skip.includes(b.id) && missing(b)))) await push(b, seen);
  } catch (e) { err = e; if (e.status === 401) user = null; if (e.message === 'other_user') { busy = false; hooks.other?.(); return; } }
  busy = false; if (seen.size) await hooks.changed(seen); hooks.status(err ? err.message : 'saved'); if (again) { again = false; sync.soon(1500); } return !err;
}
// 同一支手機開了兩頁，另一頁已經換人或登出：這一頁不能再寫任何東西，重新整理
const foreign = () => !!user && read().uid !== meta.uid;
addEventListener('storage', e => { if ((e.key === KEY || e.key === null) && foreign()) hooks.other?.(); });
export const sync = {
  get foreign() { return foreign(); }, keepFor: b => held.put(meta.uid, b.id, { ball: b, meta: meta.b[b.id] }).catch(() => { }),
  get user() { return user; }, get left() { return meta.left; }, get known() { return !!meta.uid; }, get expired() { return !user && !!meta.uid; },
  async begin(h) {
    hooks = h; const r = await api.me(); user = r.user; if (!user) return r; const was = meta.uid; api.as(user.id);
    if (was && was !== user.id) { try { await aside(was); } catch { const all = (await mine()).map(b => b.id); wipe(); meta.skip = all; meta.uid = user.id; keep(); return r; } wipe(); r.switched = true; } // 收不起來時退一步：留在手機，但不上傳
    meta.uid = user.id; keep(); await bring(user.id); keep(); if (!r.switched && user.unlock) unlocked(user.unlock); return r;
  },
  async toAsk() { return meta.asked ? 0 : (await mine()).filter(b => !meta.skip.includes(b.id)).length; },
  async answer(yes) { if (!yes) meta.skip.push(...(await mine()).map(b => b.id)); meta.asked = true; keep(); return run(); },
  get unlock() { return meta.unlock; }, get fog() { return meta.fog || []; }, get firsts() { return [...new Set([...meta.first || [], ...meta.unlock?.first || []])]; }, first(k) { if (this.firsts.includes(k)) return false; (meta.first ||= []).push(k); keep(); this.soon(1500); return true; }, cleared(e) { meta.fog = (meta.fog || []).filter(x => x !== e); keep(); },
  async share(b) { // 分享照片、影片、聲音用的鑰匙：先確定檔案都存上雲端。left 是沒能存上去、這次送不了的數量
    if (!user) throw new Error('login'); const n = Math.min(5, b.medias.length), mid = () => meta.b[b.id]?.mid || {}, at = Date.now(); for (let i = 0; i < 4 && missing(b); i++) { while (busy && Date.now() - at < 18e4) await new Promise(r => setTimeout(r, 150)); if (missing(b) && !await run() && !busy) break; } if (missing(b)) throw new Error('not_saved');
    const m = meta.b[b.id], left = Object.values(mid()).filter(x => x === 'local').length, up = n - left; if (!up) return { t: '', left }; if (!(m.share?.n === up && m.share.expires - Date.now() > 20 * 864e5)) { m.share = await api.share(b.id); if (meta.b[b.id]) { meta.b[b.id].share = m.share; keep(); } } return { t: m.share.t, left };
  },
  foils(id) { return meta.b[id]?.foil || {}; }, // 哪幾張是閃卡：{ 第幾個檔案: 種類 }
  run, soon(ms = 4000) { if (!user) return; clearTimeout(timer); timer = setTimeout(run, ms); }, removed(id) { if (meta.b[id]) { delete meta.b[id]; meta.del.push(id); keep(); this.soon(500); } },
  async unsaved() { return (await mine()).filter(b => !meta.skip.includes(b.id) && (waiting(b) || missing(b))).length + meta.del.length; },
  async leave() { // 登出：這位玩家的球全部離開手機，不留給下一個登入的人。等正在跑的同步停下來再清，不然會又放回來
    user = null; clearTimeout(timer); for (let i = 0; busy && i < 200; i++) await new Promise(r => setTimeout(r, 50));
    for (const b of await mine()) { if (meta.skip.includes(b.id)) await held.put('?', b.id, { ball: b }).catch(() => { }); await store.del(b.id); } wipe();
  }
};
