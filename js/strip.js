// 橫向滑動的一排：手指直接滑；滑鼠可以拖、滾輪，或按兩邊的箭頭。兩端還有東西時會淡出
const still = matchMedia('(prefers-reduced-motion:reduce)'), mode = () => still.matches ? 'auto' : 'smooth';
export function strip(el) {
  const box = el.parentElement, [L, R] = ['.sPrev', '.sNext'].map(q => box.querySelector(q)); let d = null, moved = false;
  const edge = () => { const a = el.scrollLeft > 2, b = el.scrollLeft < el.scrollWidth - el.clientWidth - 2; el.classList.toggle('more-l', a); el.classList.toggle('more-r', b); if (L) { L.disabled = !a; R.disabled = !b; box.classList.toggle('fits', !a && !b); } };
  const by = n => el.scrollBy({ left: n * el.clientWidth * .75, behavior: mode() }); if (L) { L.onclick = () => by(-1); R.onclick = () => by(1); }
  el.addEventListener('scroll', edge, { passive: true }); new ResizeObserver(edge).observe(el); new MutationObserver(edge).observe(el, { childList: true, subtree: true, attributeFilter: ['hidden'] });
  el.addEventListener('wheel', e => { if (Math.abs(e.deltaY) <= Math.abs(e.deltaX) || el.scrollWidth <= el.clientWidth) return; e.preventDefault(); el.scrollLeft += e.deltaY; }, { passive: false });
  el.addEventListener('pointerdown', e => { moved = false; if (e.pointerType === 'mouse' && !e.button) d = { x: e.clientX, s: el.scrollLeft }; });
  addEventListener('pointermove', e => { if (!d) return; const x = e.clientX - d.x; if (!moved && Math.abs(x) < 6) return; moved = true; el.classList.add('drag'); el.scrollLeft = d.s - x; }); addEventListener('pointerup', () => { d = null; el.classList.remove('drag'); }); addEventListener('pointercancel', () => { d = null; el.classList.remove('drag'); });
  el.addEventListener('click', e => { if (moved) { e.preventDefault(); e.stopPropagation(); moved = false; } }, true); el.addEventListener('dragstart', e => e.preventDefault()); edge();
  return { show(c, now) { if (!c) return; const a = el.getBoundingClientRect(), b = c.getBoundingClientRect(); el.scrollTo({ left: el.scrollLeft + b.left - a.left - (a.width - b.width) / 2, behavior: now ? 'auto' : mode() }); } };
}
