module.exports = async ({ p, log, S, ev, wait }) => { // 手機轉橫、收起介面、轉回直的：球要自己讓出距離，大小合適，也要整顆在畫面裡
  const size = async n => { await ev('__ml.kit.step(130)'); const r = await ev("(()=>{const b=__ml.kit.balls[0],c=document.getElementById('gl'),q=__ml.kit.at(b.p);return{y:+b.p[1].toFixed(2),at:q.map(x=>+x.toFixed(2)),view:[c.clientWidth,c.clientHeight]}})()"); log(n, JSON.stringify(r), r.at[1] > .15 && r.at[1] < .8 ? 'in view' : 'OUT OF VIEW'); await S('turn_' + n); };
  const T = (w, h) => p.setViewportSize({ width: w, height: h }); await T(360, 740); await size('tall'); await T(740, 340); await size('wide'); await p.click('#panel .tuck'); await size('widefull'); await p.click('#bShow'); await size('wideagain'); await T(360, 740); await size('tallagain');
};
