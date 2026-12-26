module.exports = async ({ p, log, ev }) => { // 每個空間在早、中、晚、夜的樣子：光斑和影子要換位置
  const H = (process.env.H || '7,9,12,17,21.5').split(',').map(Number);
  for (const m of (process.env.M || 'forest,room').split(',')) {
    const pile = !['forest', 'city', 'snow', 'reef', 'dune', 'alp'].includes(m) || process.env.PILE;
    await ev(`(async()=>{const k=__ml.kit;k.opt.pile=${pile ? 'true' : 'false'};if(${pile ? 1 : 0})k.opt.shelf=Array.from({length:6},(_,i)=>({name:'第'+i,seed:i*.07,k:i%3,age:(i%3)/3}));await k.go('${m}');k.step(${pile ? 200 : 60});return 1})()`);
    let prev = null; for (const h of H) {
      const r = await ev(`(async()=>{const k=__ml.kit,w=await import('/js/world.js');k.light(w.lightAt(${h}));k.step(4);const c=document.getElementById('gl'),o=document.createElement('canvas');o.width=48;o.height=104;const x=o.getContext('2d');x.drawImage(c,0,0,48,104);const f=document.createElement('canvas');f.width=c.width;f.height=c.height;f.getContext('2d').drawImage(c,0,0);return{d:[...x.getImageData(0,0,48,104).data],sun:k.sun.map(v=>+v.toFixed(2)),u:f.toDataURL('image/jpeg',.9)}})()`);
      require('fs').writeFileSync(__dirname + `/out/sun_${m}_${h}.jpg`, Buffer.from(r.u.split(',')[1], 'base64')); const lum = r.d.reduce((a, v, i) => a + (i % 4 < 3 ? v : 0), 0) / r.d.length * 4 / 3; let ch = 0; if (prev) for (let i = 0; i < r.d.length; i++) ch += Math.abs(r.d[i] - prev[i]) / r.d.length;
      log(m, h, 'sun', r.sun, 'bright', lum.toFixed(0), 'changed', ch.toFixed(1)); prev = r.d;
    }
  }
};
