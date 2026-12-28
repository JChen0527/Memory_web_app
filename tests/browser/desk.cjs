module.exports = async ({ p, log, ev, S }) => { // 桌機大視窗：畫布不超過上限、慢機器會自己降解析度、分層有開
  const px = () => ev("(()=>{const c=document.getElementById('gl');return c.width+'x'+c.height+' '+(c.width*c.height/1e6).toFixed(2)+'M'})()");
  log('canvas', await px()); for (let i = 0; i < 4; i++) { await new Promise(r => setTimeout(r, 4000)); log('after', (i + 1) * 4, 's', await px()); }
  log('errors', await ev("(()=>{const g=document.getElementById('gl').getContext('webgl2');return g.getError()})()")); await S('desk');
};
