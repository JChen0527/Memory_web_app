module.exports = async ({ p, log, S, ev, wait }) => { // 收納裡選中的金色光圈，不能跟著球回到單顆場景，也不能帶到別的空間
  const rdy = async () => { await p.waitForTimeout(500); await wait("document.getElementById('load').classList.contains('off')"); }, tap = async () => { const c = await ev("(()=>{const r=document.getElementById('gl').getBoundingClientRect(),k=__ml.kit,q=k.at(k.balls[0].p);return[r.left+q[0]*r.width,r.top+q[1]*r.height]})()"); await p.mouse.click(...c); await p.waitForTimeout(500); };
  await ev("document.getElementById('bShelf').click()"); await wait("__ml.mode==='room'"); await rdy(); await ev('__ml.kit.step(200)'); await tap(); log('picked', await ev('__ml.kit.picked'), await ev("!document.getElementById('cardInfo').hidden"));
  await p.click('#cOpen'); await wait("__ml.mode!=='room'"); await rdy(); log('taken out, glow', await ev('__ml.kit.picked')); await ev('__ml.kit.step(200)'); await p.waitForTimeout(800); await S('glow');
  await ev("document.getElementById('bShelf').click()"); await wait("__ml.mode==='room'"); await rdy(); log('back in storage, glow', await ev('__ml.kit.picked'), 'card', await ev("!document.getElementById('cardInfo').hidden"));
};
