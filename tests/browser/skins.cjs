module.exports = async ({ p, log, ev }) => { // 每種老化外觀在 30%、60%、100% 的樣子，K=3,4,5
  for (const k of (process.env.K || '3,4,5').split(',')) for (const a of [.35, .65, 1]) {
    await ev(`(async()=>{const k=__ml.kit,b=k.balls[0];b.k=${k};b.age=${a};b.k2=null;if(!window.s1){window.s1=1;const w=await import('/js/world.js');k.light(w.lightAt(9));k.step(80)}k.step(2);return 1})()`);
    const u = await ev("(()=>{const c=document.getElementById('gl'),f=document.createElement('canvas');f.width=c.width;f.height=c.height;__ml.kit.step(1);f.getContext('2d').drawImage(c,0,0);return f.toDataURL('image/jpeg',.9)})()"); require('fs').writeFileSync(__dirname + `/out/skin_${k}_${a}.jpg`, Buffer.from(u.split(',')[1], 'base64')); log(k, a); }
};
