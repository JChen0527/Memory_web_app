// 備份檔：'MOLBAK1\n' + 清單長度(4 bytes) + 清單(JSON) + 媒體原檔接在後面。檔案可能被改過，讀進來時每一欄都重新檢查
import { FULL } from './world.js';
const MAGIC = 'MOLBAK1\n', MASK = 256 * 128, MAX = 80 * 1048576;
const TYPES = /^(image\/(jpeg|png|webp|gif)|video\/(mp4|quicktime|webm)|audio\/(mpeg|mp4|aac|x-m4a|wav|x-wav|ogg|webm|flac|amr))$/;
const EXT = { jpg: 'image/jpeg', jpeg: 'image/jpeg', png: 'image/png', webp: 'image/webp', gif: 'image/gif', mp4: 'video/mp4', m4v: 'video/mp4', mov: 'video/quicktime', webm: 'video/webm', mp3: 'audio/mpeg', m4a: 'audio/mp4', aac: 'audio/aac', wav: 'audio/wav', ogg: 'audio/ogg', opus: 'audio/ogg', flac: 'audio/flac', amr: 'audio/amr' };
export const typeOf = f => { const t = (f.type || '').split(';')[0].toLowerCase(); return TYPES.test(t) ? t : EXT[(f.name || '').split('.').pop().toLowerCase()] || ''; };
const str = (v, n) => typeof v === 'string' ? v.slice(0, n) : '', num = (v, a, b, d) => typeof v === 'number' && Number.isFinite(v) ? Math.min(b, Math.max(a, v)) : d;

export function pack(balls, name) {
  const parts = []; let at = 0; const add = b => { const n = b.size ?? b.length, r = [at, n]; parts.push(b); at += n; return r; };
  const list = balls.filter(b => !b.empty).map(b => ({ id: b.id, name: b.name, text: b.text, from: b.from, date: b.date, made: b.made, last: b.last, polish: b.polish, hist: b.hist, gift: b.gift, fit: b.fit, sent: b.sent, q: b.q, mask: b.mask ? add(b.mask) : null, medias: b.medias.map(f => ({ t: typeOf(f), at: add(f) })) }));
  const head = new TextEncoder().encode(JSON.stringify({ v: 1, name, saved: Date.now(), balls: list }));
  const len = new Uint8Array(4); new DataView(len.buffer).setUint32(0, head.length); return { n: list.length, file: new Blob([MAGIC, len, head, ...parts], { type: 'application/octet-stream' }) };
}

export async function unpack(file, envs) {
  const h = new Uint8Array(await file.slice(0, 12).arrayBuffer()); if (h.length < 12 || new TextDecoder().decode(h.slice(0, 8)) !== MAGIC) return null;
  const n = new DataView(h.buffer).getUint32(8), base = 12 + n; if (n > 20e6 || base > file.size) return null;
  let d; try { d = JSON.parse(await file.slice(12, base).text()); } catch { return null; } if (!d || !Array.isArray(d.balls)) return null;
  const cut = async (r, max) => { if (!Array.isArray(r)) return null; const [a, l] = r; if (!Number.isInteger(a) || !Number.isInteger(l) || a < 0 || l < 1 || l > max || base + a + l > file.size) return null; return file.slice(base + a, base + a + l).arrayBuffer(); };
  const now = Date.now(), out = []; let lost = 0;
  for (const o of d.balls.slice(0, 2000)) {
    if (!o || typeof o !== 'object') { lost++; continue; }
    const hist = (Array.isArray(o.hist) ? o.hist : []).slice(-3).filter(x => x && envs.includes(x.env)).map(x => ({ env: x.env, days: num(x.days, 0, FULL, 0) })), name = str(o.name, 8).trim();
    if (!hist.length || !name || !/^[\w-]{3,40}$/.test(o.id)) { lost++; continue; }
    const m = await cut(o.mask, MASK), medias = []; for (const x of (Array.isArray(o.medias) ? o.medias : []).slice(0, 5)) { const b = x && TYPES.test(x.t) && await cut(x.at, MAX); if (b) medias.push(new Blob([b], { type: x.t })); else lost++; }
    out.push({ id: o.id, name, text: str(o.text, 100), from: str(o.from, 20), date: /^\d{4}-\d\d-\d\d$/.test(o.date) ? o.date : '', made: num(o.made, 0, now, now), last: num(o.last, 0, now, now), polish: num(o.polish, 0, 1e6, 0), hist: [{ env: hist.at(-1).env, days: Math.min(FULL, hist.reduce((a, h) => a + h.days, 0)) }], ...(o.gift ? { gift: 1 } : {}), ...(Array.isArray(o.fit) && !lost ? { fit: o.fit.slice(0, 5).map(x => /^(16:9|9:16|3:2|2:3)$/.test(x) ? x : '') } : {}), sent: (Array.isArray(o.sent) ? o.sent : []).filter(Number.isFinite).slice(-50), q: Array.isArray(o.q) && o.q.length === 4 && o.q.every(Number.isFinite) ? o.q : null, mask: m && m.byteLength === MASK ? new Uint8Array(m) : null, medias });
  }
  return { name: str(d.name, 12).trim(), balls: out, lost };
}
