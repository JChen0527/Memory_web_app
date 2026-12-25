// 只存在這台裝置：IndexedDB；不可用時退回記憶體
let db = null; const mem = new Map();
const open = () => new Promise(r => { try { const q = indexedDB.open('moliang', 1); q.onupgradeneeded = () => q.result.createObjectStore('balls', { keyPath: 'id' }); q.onsuccess = () => r(q.result); q.onerror = q.onblocked = () => r(null); setTimeout(() => r(null), 2500); } catch { r(null); } });
const tx = (mode, f) => new Promise((ok, no) => { const t = db.transaction('balls', mode), q = f(t.objectStore('balls')); t.oncomplete = () => ok(q.result); t.onerror = t.onabort = () => no(t.error); });
export const store = {
  async init() { db = await open(); return !!db; },
  async all() { try { if (db) return (await tx('readonly', s => s.getAll())).sort((a, b) => a.made - b.made); } catch { } return [...mem.values()]; },
  async put(b) { mem.set(b.id, b); if (db) try { await tx('readwrite', s => s.put(b)); return true; } catch { return false; } return false; },
  async del(id) { mem.delete(id); if (db) try { await tx('readwrite', s => s.delete(id)); } catch { } }
};
export const seedOf = id => [...id].reduce((a, c) => (a * 31 + c.charCodeAt(0)) % 6283, 7) / 1000;
// 送球代碼：內容全部包在字串裡，不經過伺服器
export function encodeGift(g) { const b = new TextEncoder().encode(JSON.stringify(g)); let s = ''; b.forEach(x => s += String.fromCharCode(x)); return 'MOLIANG1.' + btoa(s).replace(/\+/g, '-').replace(/\//g, '_').replace(/=+$/, ''); }
export function decodeGift(t, envIds) {
  const m = /MOLIANG1\.([\w-]+)/.exec(t || ''); if (!m) return null;
  try {
    const s = atob(m[1].replace(/-/g, '+').replace(/_/g, '/')), g = JSON.parse(new TextDecoder().decode(Uint8Array.from(s, c => c.charCodeAt(0))));
    if (typeof g.t !== 'string' || !Array.isArray(g.h) || !g.h.length) return null;
    return { t: g.t.slice(0, 100), n: String(g.n || '').slice(0, 8), f: String(g.f || '').slice(0, 20), m: typeof g.m === 'string' ? g.m.slice(0, 400) : '', s: Number(g.s) || 0, h: g.h.slice(-3).map(([e, d]) => ({ env: envIds.includes(e) ? e : envIds[0], days: Math.min(180, Math.max(0, Number(d) || 0)) })) };
  } catch { return null; }
}
