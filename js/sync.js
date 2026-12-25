// 手機與後端同步：先寫本機，再背景上傳，斷線照玩。這裡只碰 store 裡的資料，畫面由 main.js 更新
import { api } from './api.js';
import { store } from './store.js';
import { envId } from './world.js';
const KEY = 'ml_sync', b64 = u => { let s = ''; for (let i = 0; i < u.length; i += 8192) s += String.fromCharCode(...u.subarray(i, i + 8192)); return btoa(s).replace(/\+/g, '-').replace(/\//g, '_').replace(/=+$/, ''); }, un64 = t => Uint8Array.from(atob(t.replace(/-/g, '+').replace(/_/g, '/')), c => c.charCodeAt(0));
const content = b => ({ name: b.name, text: b.text || '', from: b.from || '', date: b.date || '', made: Math.floor(b.made), gift: b.gift ? 1 : 0 }), state = b => ({ hist: b.hist.slice(-3), mask: b.mask ? b64(b.mask) : null, last: Math.floor(b.last), polish: b.polish || 0, sent: (b.sent || []).slice(-50), q: b.q || null });
const csig = b => JSON.stringify(content(b)), sig = b => csig(b) + Math.floor(b.last) + '/' + (b.polish || 0);
let meta = read(), user = null, busy = false, again = false, timer = 0, hooks = { changed() { }, status() { } };
function read() { try { const m = JSON.parse(localStorage.getItem(KEY)); if (m && m.b) return m; } catch { } return { uid: '', seq: 0, asked: false, b: {}, del: [], skip: [] }; }
const keep = () => { try { localStorage.setItem(KEY, JSON.stringify(meta)); } catch { } }, wipe = () => { meta = { uid: '', seq: 0, asked: false, b: {}, del: [], skip: [] }; try { localStorage.removeItem(KEY); } catch { } };
const mine = async () => (await store.all()).filter(b => !b.empty && !b.sample && b.name && b.hist?.length), waiting = b => !meta.skip.includes(b.id) && meta.b[b.id]?.sig !== sig(b);
async function apply(s, seen) { // 把後端的一顆球放進手機；兩邊都改過時，名牌文字以手機上改的為準，舊度以較新的為準
  const m = meta.b[s.id], old = (await mine()).find(b => b.id === s.id); if (s.deleted) { if (old) { await store.del(s.id); seen.add(s.id); } delete meta.b[s.id]; return; }
  const mid = Object.fromEntries(s.media.map(x => [x.slot, x.id])), foil = Object.fromEntries(s.media.filter(x => x.foil).map(x => [x.slot, x.foil])), same = m && m.rev === s.rev; if (same && s.media.every(x => m.mid[x.slot] === x.id)) return;
  const edited = old && (!m || sig(old) !== m.sig), b = old ? { ...old } : { id: s.id, medias: [], mask: null }; if (!same) { if (!edited || (m && csig(old) === m.csig)) Object.assign(b, s.content); if (!edited || s.state.last > old.last) Object.assign(b, s.state, { mask: s.state.mask ? un64(s.state.mask) : null }); }
  b.hist = b.hist.map(h => ({ env: envId(h.env), days: h.days })); const have = b.medias?.length || 0; if (s.media.length > have) b.medias = [...b.medias || [], ...await Promise.all(s.media.slice(have).map(async x => new File([await api.media(x.id)], 'm', { type: x.type })))];
  if (!await store.put(b)) throw new Error('local_full'); seen.add(s.id); meta.b[s.id] = { rev: s.rev, sig: edited ? '' : sig(b), csig: JSON.stringify(s.content), mid: { ...m?.mid, ...mid }, foil: { ...m?.foil, ...foil } }; keep();
}
async function push(b, seen, retry = 1) {
  const m = meta.b[b.id] || { rev: 0, mid: {} }; if (m.sig !== sig(b)) { let r; try { r = await api.put(b.id, { rev: m.rev, content: content(b), state: state(b) }); } catch (e) { if (e.status !== 409 || !e.info.ball || !retry) throw e; await apply(e.info.ball, seen); const n = (await mine()).find(x => x.id === b.id); return n && push(n, seen, 0); } meta.b[b.id] = { rev: r.rev, sig: sig(b), csig: csig(b), mid: m.mid, foil: m.foil }; keep(); if (r.unlock) unlocked(r.unlock); }
  const now = meta.b[b.id]; for (let i = 0; i < Math.min(5, b.medias?.length || 0); i++) if (!now.mid[i]) { try { const r = await api.attach(b.id, i, b.medias[i]); now.mid[i] = r.id; if (r.foil) { (now.foil ||= {})[i] = r.foil; hooks.foil?.(b.id, r.foil, i); } } catch (e) { if (![413, 415, 507].includes(e.status)) { if (e.message === 'slot_used') continue; throw e; } now.mid[i] = 'local'; meta.left = e.message; } keep(); }
}
// 解鎖紀錄以後端為準。剛達成的場景先蓋著霧（fog），擦開後才算打開；換手機登入時已經打開的不用再擦
function unlocked(u, first) { const had = meta.unlock, fog = (meta.fog || []).filter(e => u.open.includes(e)); if (had && !first) for (const e of u.open) if (!had.open.includes(e) && !fog.includes(e)) fog.push(e); meta.unlock = u; meta.fog = fog; keep(); hooks.unlock?.(had, u); }
const missing = b => (b.medias || []).slice(0, 5).some((_, i) => !meta.b[b.id]?.mid[i]);
async function run() {
  if (!user || !meta.asked) return; if (busy) { again = true; return; } busy = true; hooks.status('saving'); const seen = new Set(); let err = null;
  try {
    for (const id of [...meta.del]) { try { await api.del(id); } catch (e) { if (e.status !== 404) throw e; } meta.del = meta.del.filter(x => x !== id); keep(); }
    for (let more = true; more;) { const r = await api.balls(meta.seq); for (const s of r.balls) { if (!meta.del.includes(s.id)) await apply(s, seen); meta.seq = s.seq; keep(); } more = r.more; }
    for (const b of await mine()) if (waiting(b) || (!meta.skip.includes(b.id) && missing(b))) await push(b, seen);
  } catch (e) { err = e; if (e.status === 401) user = null; }
  busy = false; if (seen.size) await hooks.changed(seen); hooks.status(err ? err.message : 'saved'); if (again) { again = false; sync.soon(1500); } return !err;
}
export const sync = {
  get user() { return user; }, get left() { return meta.left; }, get known() { return !!meta.uid; }, get expired() { return !user && !!meta.uid; },
  async begin(h) { hooks = h; const r = await api.me(); user = r.user; if (user) { if (meta.uid && meta.uid !== user.id) { for (const b of await mine()) if (meta.b[b.id] && !waiting(b)) await store.del(b.id); const skip = (await mine()).filter(b => meta.b[b.id]).map(b => b.id); wipe(); meta.skip = skip; } meta.uid = user.id; keep(); if (user.unlock) unlocked(user.unlock); } return r; },
  async toAsk() { return meta.asked ? 0 : (await mine()).filter(b => !meta.skip.includes(b.id)).length; },
  async answer(yes) { if (!yes) meta.skip.push(...(await mine()).map(b => b.id)); meta.asked = true; keep(); return run(); },
  get unlock() { return meta.unlock; }, get fog() { return meta.fog || []; }, cleared(e) { meta.fog = (meta.fog || []).filter(x => x !== e); keep(); },
  foils(id) { return meta.b[id]?.foil || {}; }, // 哪幾張是閃卡：{ 第幾個檔案: 種類 }
  run, soon(ms = 4000) { if (!user) return; clearTimeout(timer); timer = setTimeout(run, ms); }, removed(id) { if (meta.b[id]) { delete meta.b[id]; meta.del.push(id); keep(); this.soon(500); } },
  async unsaved() { return (await mine()).filter(b => !meta.skip.includes(b.id) && (waiting(b) || missing(b))).length + meta.del.length; },
  async leave() { for (const b of await mine()) if (meta.b[b.id]) await store.del(b.id); wipe(); user = null; }
};
