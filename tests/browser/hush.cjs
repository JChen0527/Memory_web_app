module.exports = async ({ p, log, S, ev, wait }) => { // 還有雜訊時，文字卡正面讀不到、背面也透不出字；擦乾淨後正面要清楚
  for (const [n, days, pol] of [['dirty', 700, 0], ['clean', 0, 1]]) {
    await ev(`(async()=>{const q=await new Promise(r=>{const q=indexedDB.open('moliang',1);q.onsuccess=()=>r(q.result)});await new Promise(r=>{const t=q.transaction('balls','readwrite'),s=t.objectStore('balls');s.clear();s.put({id:'t1',name:'測試',text:'Test 鑼鼓聲從巷口傳進來',from:'',date:'2026-12-25',made:1,last:Date.now(),polish:${pol},hist:[{env:'city',days:${days}}],medias:[],mask:null});t.oncomplete=r})})()`);
    await p.reload(); await wait('window.__ok'); await p.click('#bEnter'); await wait("__ml.mode=='inside'"); await ev('__ml.kit.step(200);__ml.kit.open(0);__ml.kit.I.flip=0;__ml.kit.step(90)'); await S('hush_' + n + '_front'); await ev('__ml.kit.I.flip=1;__ml.kit.step(90)'); await S('hush_' + n + '_back'); log(n, await ev("document.getElementById('inState').textContent"));
  }
};
