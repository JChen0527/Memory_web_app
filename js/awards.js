// 成就頁：架子上的一排玻璃珠，達成就擦亮。要加新的成就，在 groups() 多放一筆：{ id 玻璃珠的圖 assets/medal/<id>.webp, t 說明, have, need, act 點了之後 }
import { asset } from './asset.js';
import { ENVS } from './world.js';
const $ = id => document.getElementById(id), el = (t, c, x) => { const e = document.createElement(t); if (c) e.className = c; if (x != null) e.textContent = x; return e; };
const HOW = { memory: '到「所有回憶」按「添加回憶」', enter: '把球擦亮，再按「回憶」或點球走進去', media: '添加回憶時，選一張照片、一段影片或聲音', fav: '到「所有回憶」點一顆球，按「加入最愛」', share: '看著一顆球時，按「分享回憶」', shine: '按「清潔」，把一顆球完全擦亮' };
export const groups = o => [
  ['剛開始', Object.entries(o.first).map(([k, t]) => { const ok = o.did.includes(k); return { id: 'first_' + k, t, have: ok ? 1 : 0, need: 1, plain: 1, stay: 1, act: () => o.tell(ok ? `${t}，已經達成` : HOW[k]) }; })],
  ['打開場景', ENVS.filter(e => e.lock).map(e => { const [a, need] = o.need(e.id), ready = o.ready(e.id); return { id: e.id, t: e.unit === '天' ? `${need} 個日子放進回憶` : `擦亮 ${need} 顆舊的球`, have: o.open(e.id) || ready ? need : Math.min(a, need), need, tip: ready ? '有新場景' : '', act: () => o.look(e.id) }; })],
  ['閃卡', [{ id: 'foil1', t: '遇到第一張閃卡', have: Math.min(1, o.foils), need: 1, act: o.cards }, { id: 'foils', t: `集滿 ${o.kinds} 種閃卡`, have: o.foils, need: o.kinds, act: o.cards }]]];
const done = r => r.have >= r.need;
function item(r) {
  const ok = done(r), b = el('button', ok ? 'done' : ''), m = el('img'); b.type = 'button'; m.src = asset(`assets/medal/${r.id}${ok ? '' : '_off'}.webp`); m.alt = ''; m.width = m.height = 104; b.append(m, el('b', '', r.t));
  if (r.tip) b.append(el('span', 'tip', r.tip)); else if (ok) b.append(el('span', '', '達成')); else if (r.plain) b.append(el('span', '', '怎麼做')); else { const p = document.createElement('progress'); p.max = r.need; p.value = r.have; p.setAttribute('aria-hidden', true); b.append(p, el('span', '', `${r.have}/${r.need}`)); }
  b.onclick = () => { if (!r.stay) $('dAward').close(); r.act(); }; return b;
}
export const awards = { open(o) {
  const G = groups(o), L = G.flatMap(g => g[1]); $('awN').textContent = `${L.filter(done).length}/${L.length}`;
  $('awList').replaceChildren(...G.flatMap(([t, rows]) => { const d = el('div', 'shelfRow'); d.append(...rows.map(item)); return [el('h3', '', t), d]; }));
  $('dAward').showModal(); $('dAward').scrollTop = 0; } };
