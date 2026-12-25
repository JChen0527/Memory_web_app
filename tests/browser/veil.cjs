module.exports = async ({ p, log, ev, wait }) => { // 雜訊要整張均勻：上中下三段變化量要接近，越乾淨越少；背面完全沒有
  const shot = async n => { const u = await ev(`(()=>{__ml.kit.step(1,.0001);return document.getElementById('gl').toDataURL('image/jpeg',.92)})()`); require('fs').writeFileSync(__dirname + '/out/' + n + '.jpg', Buffer.from(u.split(',')[1], 'base64')); };
  const grab = `(()=>{__ml.kit.step(1,.0001);const c=document.getElementById('gl'),x=Object.assign(document.createElement('canvas'),{width:90,height:195}).getContext('2d',{willReadFrequently:true});x.drawImage(c,0,0,90,195);return[...x.getImageData(20,45,50,105).data]})()`;
  await ev("__ml.kit.enter?.(()=>{});__ml.kit.go('inside')"); await wait("__ml.kit.st.mode==='inside'"); await ev("__ml.kit.open(0);__ml.kit.step(70)");
  const at = async d => { await ev(`__ml.kit.set({dirt:${d}})`); return ev(grab); }, diff = (a, b) => [0, 1, 2, 3, 4].map(r => { let s = 0; for (let i = r * 21 * 200; i < (r + 1) * 21 * 200; i++) s += Math.abs(a[i] - b[i]); return +(s / 4200).toFixed(1); });
  const c0 = await at(0); for (const d of [.25, .6, 1]) { log('front', d, 'five strips', diff(await at(d), c0)); await shot('veil_' + d); }
  await ev("__ml.kit.open(0);__ml.kit.I.flip=1;__ml.kit.step(60)"); const b0 = await at(0), b1 = await at(1); log('back', diff(b1, b0)); await shot('veil_back');
};
