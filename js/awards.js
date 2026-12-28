// 成就頁：架子上的一排玻璃珠，達成就擦亮。要加新的成就，在 list() 多放一筆：{ id 玻璃珠的圖 assets/medal/<id>.webp, t 說明, have, need, act 點了之後 }
import { ENVS } from './world.js';
const $ = id => document.getElementById(id), el = (t, c, x) => { const e = document.createElement(t); if (c) e.className = c; if (x != null) e.textContent = x; return e; };
export const list = o => [...ENVS.filter(e => e.lock).map(e => { const [a, need] = o.need(e.id), ready = o.ready(e.id); return { id: e.id, t: e.unit === '天' ? `${need} 個日子放進回憶` : `擦亮 ${need} 次舊的球`, have: o.open(e.id) || ready ? need : Math.min(a, need), need, tip: ready ? '有新場景' : '', act: () => o.look(e.id) }; }),
  { id: 'foil1', t: '遇到第一張閃卡', have: Math.min(1, o.foils), need: 1, act: o.cards }, { id: 'foils', t: `集滿 ${o.kinds} 種閃卡`, have: o.foils, need: o.kinds, act: o.cards }];
export const awards = { open(o) {
  const L = list(o), done = r => r.have >= r.need; $('awN').textContent = `${L.filter(done).length}/${L.length}`;
  $('awList').replaceChildren(...L.map(r => { const ok = done(r), b = el('button', ok ? 'done' : ''), m = el('img'), p = document.createElement('progress'); b.type = 'button'; m.src = `assets/medal/${r.id}${ok ? '' : '_off'}.webp`; m.alt = ''; m.width = m.height = 104; b.append(m, el('b', '', r.t)); if (r.tip) b.append(el('span', 'tip', r.tip)); else if (!ok) { p.max = r.need; p.value = r.have; p.setAttribute('aria-hidden', true); b.append(p, el('span', '', `${r.have}/${r.need}`)); } else b.append(el('span', '', '達成')); b.onclick = () => { $('dAward').close(); r.act(); }; return b; }));
  $('dAward').showModal(); $('dAward').scrollTop = 0; } };
