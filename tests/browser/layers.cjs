module.exports = async ({ p, log, ev, wait }) => { // 分層畫法（Windows 用）和一次畫完的畫法要一樣。M=場景 W=1 倉庫
  const fs = require('fs'), out = {}, sz = (process.env.Z || '360x780').split('x').map(Number); await p.setViewportSize({ width: sz[0], height: sz[1] });
  let on = false; await p.route('**/moliang-kit.js', async r => { const s = fs.readFileSync(__dirname + '/../../js/moliang-kit.js', 'utf8'); if (!s.includes('if(opt.layers!=null)return!!opt.layers;')) throw Error('no switch'); r.fulfill({ body: s.replace('if(opt.layers!=null)return!!opt.layers;', `return ${on};`), contentType: 'text/javascript' }); });
  for (on of [false, true]) {
    await p.reload(); await wait('window.__ok', 90000); await ev('window.__raf=window.requestAnimationFrame;window.requestAnimationFrame=()=>0;Math.random=(s=>()=>(s=(s*16807)%2147483647)/2147483647)(7);1');
    for (const m of (process.env.M || 'forest').split(',')) for (const [k, k2, age] of JSON.parse(process.env.K || '[[0,1,0.9],[1,0,0.8],[2,0,0.9],[0,0,0]]')) {
      const url = await ev(`(async()=>{const k=__ml.kit;if(k.__m!=='${m}'){k.__m='${m}';k.opt.pile=${!!process.env.W};k.opt.shelf=Array.from({length:7},(_,i)=>({name:'第'+i,seed:i*.07,k:i%6,age:(i%3)/3}));await k.go('${m}');k.step(60);}
        ${process.env.W ? '' : `Object.assign(k.balls[0],{k:${k},age:${age},k2:[${k2},${age ? .5 : 0}],q:[.1,.2,.05,.97],p:[0,0,.62],v:[0,0,0],w:[0,0,0],sp:null});`}k.step(3,1e-5);await new Promise(r=>setTimeout(r,2500));k.step(3,1e-5);const c=document.getElementById('gl');k.step(1,1e-5);const f=document.createElement('canvas');f.width=c.width;f.height=c.height;const x=f.getContext('2d');x.drawImage(c,0,0);return f.toDataURL('image/png')})()`);
      const n = `${m}_${k}${k2}`, f = `${__dirname}/out/lay_${n}_${on ? 'b' : 'a'}.png`; fs.writeFileSync(f, Buffer.from(url.split(',')[1], 'base64'));
      if (on) log(n, require('child_process').execFileSync('python3', ['-c', `import sys,numpy as np;from PIL import Image
a,b=[np.asarray(Image.open(x).convert('RGB')).astype(int) for x in sys.argv[1:]]
d=abs(a-b).max(2);print(a.shape,'mean',a.mean().round(1),'mean diff',d.mean().round(3),'over 8:',(d>8).mean().round(5),'max',d.max())`, f.replace('_b.png', '_a.png'), f]).toString().trim());
      if (process.env.W) break;
    }
  }
};
