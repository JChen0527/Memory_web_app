module.exports = async ({ p, log, ev }) => { // 地面要硬：手指劃過，地磚和泥土不能被拉動；球落地只能小小彈一下
  for (const [m, pts] of [['city', [[.45, .88], [.55, .93]]], ['forest', [[.36, .78], [.45, .76]]], ['shop', [[.45, .9]]]]) { if (process.env.M && process.env.M !== m) continue;
    await ev(`(async()=>{const k=__ml.kit;k.opt.pile=false;await k.go('${m}');k.step(90)})()`);
    const grab = `(()=>{__ml.kit.step(1,.0001);const c=document.getElementById('gl'),x=Object.assign(document.createElement('canvas'),{width:c.width,height:c.height}).getContext('2d');x.drawImage(c,0,0);return ${JSON.stringify(pts)}.map(q=>[...x.getImageData(q[0]*c.width|0,q[1]*c.height|0,14,8).data])})()`;
    const a = await ev(grab), b = await ev(`(()=>{const c=document.getElementById('gl'),r=c.getBoundingClientRect(),f=(t,x,y)=>c.dispatchEvent(new PointerEvent(t,{pointerId:5,pointerType:'touch',bubbles:true,clientX:r.left+x*r.width,clientY:r.top+y*r.height}));f('pointerdown',.2,.86);for(let i=0;i<14;i++)f('pointermove',.2+i*.045,.80+(i%3)*.05);f('pointerup',.8,.86);return ${grab}})()`);
    const d = a.map((v, i) => +(v.reduce((s, x, j) => s + Math.abs(x - b[i][j]), 0) / v.length).toFixed(2));
    log(m, 'ground moved', d, 'rebound', await ev(`(()=>{const k=__ml.kit,b=k.balls[0],rest=b.p[2];b.p=[b.p[0],b.p[1],rest+2];k.throwB(0,[0,0,0]);let hit=0,top=0;for(let i=0;i<60;i++){k.step(1,.033);if(b.p[2]<rest+.06)hit=1;if(hit)top=Math.max(top,b.p[2]-rest)}return +(top/2).toFixed(3)})()`));
  }
};
