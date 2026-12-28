module.exports = async ({ p, ev, wait, log }) => { // 選擇圖／解鎖圖：每個場景放上自己的球，拍一張高解析度，再拍一張沒有球的（給 tools/scenes/thumb2.py 用）。M=場景
  const fs = require('fs'); let s = fs.readFileSync(__dirname + '/../../js/moliang-kit.js', 'utf8'), n = 0; const cut = (a, b) => { if (!s.includes(a)) throw Error('kit changed: ' + a); s = s.replace(a, b); n++; };
  cut('const MAXPX=2.0e6', 'const MAXPX=9e6'); cut('Math.min(devicePixelRatio||1,2)*(many?.72:.9)*scale*', '2*'); await p.route('**/moliang-kit.js', r => r.fulfill({ body: s, contentType: 'text/javascript' })); await p.reload(); await wait('window.__ok', 60000);
  await ev("(()=>{window.requestAnimationFrame=()=>0;return 1})()"); const K = { forest: [1, .8], city: [0, .92], snow: [2, .9], reef: [3, .92], dune: [4, .92], alp: [5, .92] };
  for (const m of process.env.M.split(',')) {
    const r = await ev(`(async()=>{const k=__ml.kit,w=await import('/js/world.js');k.opt.pile=false;await k.go('${m}');k.step(60);const b=k.balls[0],E=window.MoliangEnvs['${m}'].sun;k.set({ball:{name:' '}});Object.assign(b,{k:${K[m][0]},age:${K[m][1]},k2:[0,0],v:[0,0,0],w:[0,0,0],sp:null});let best=[-9,10];
      for(let h=7;h<17;h+=.25){k.light(w.lightAt(h));k.step(1,1e-5);const d=k.sun.reduce((a,v,i)=>a+v*E[i],0);if(d>best[0])best=[d,h];if(${!['forest', 'city', 'snow'].includes(m)})break}
      const H=${['forest', 'city', 'snow'].includes(m) ? 'best[1]' : '10'};k.light(w.lightAt(H));const grab=()=>{k.step(2,1e-5);const c=document.getElementById('gl'),f=document.createElement('canvas');f.width=c.width;f.height=c.height;f.getContext('2d').drawImage(c,0,0);return f.toDataURL('image/png')};
      k.step(2,1e-5);await new Promise(r=>setTimeout(r,2500));const a=grab(),q=k.at(b.p),e=k.at([b.p[0]+b.r,b.p[1],b.p[2]]);b.ghost=1;b.r=.001;b.p=[0,3,-9];b.v=[0,0,0];const n=grab();return{a,n,H,d:best[0],q:[q[0],q[1],e[0]-q[0]],w:document.getElementById('gl').width}})()`);
    fs.writeFileSync(`${__dirname}/out/shot_${m}.png`, Buffer.from(r.a.split(',')[1], 'base64')); fs.writeFileSync(`${__dirname}/out/shot_${m}_n.png`, Buffer.from(r.n.split(',')[1], 'base64')); fs.writeFileSync(`${__dirname}/out/shot_${m}.json`, JSON.stringify(r.q)); log(m, 'hour', r.H, 'sun match', r.d.toFixed(4), 'ball', r.q.map(x => x.toFixed(3)).join(' '), r.w);
  }
};
