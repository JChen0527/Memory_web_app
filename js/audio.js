// 摩擦、碰撞、風鈴聲即時合成；樹林和老家的環境聲是錄音（出處見 README）
let ac, rub, rubF, amb, ambF, master, ambBus, fxBus, on = true;
// 音量 0 到 100，用平方換算，聽起來比較平均
const vol = { amb: 40, fx: 50 }, level = k => (vol[k] / 100) ** 2 * (k === 'amb' ? 1.6 : 1.8);
function noise() { const b = ac.createBuffer(1, ac.sampleRate * 3, ac.sampleRate), d = b.getChannelData(0); let l = 0; for (let i = 0; i < d.length; i++) { const w = Math.random() * 2 - 1; l = l * .6 + w * .4; d[i] = l; } const s = ac.createBufferSource(); s.buffer = b; s.loop = true; s.start(0, Math.random() * 2); return s; }
// 環境錄音：頭尾交疊 3 秒，聽不出接縫
let bed = null, bedId = '', duckV = 1; const bufs = {};
const loadBed = async u => bufs[u] ||= fetch(u).then(r => r.ok ? r.arrayBuffer() : Promise.reject()).then(b => new Promise((ok, no) => ac.decodeAudioData(b, ok, no))).catch(() => { delete bufs[u]; return null; });
async function playBed(e) {
  const id = e.sound.file || ''; if (id === bedId) return; bedId = id; const t = ac.currentTime; if (bed) { const o = bed; bed = null; clearInterval(o.iv); o.g.gain.setTargetAtTime(0, t, .5); setTimeout(() => { o.src.forEach(s => { try { s.stop(); } catch { } }); o.g.disconnect(); }, 3000); }
  if (!id) return; const b = await loadBed(id); if (!b) { if (bedId === id) bedId = ''; return; } if (bedId !== id) return;
  const g = ac.createGain(), X = 3, me = bed = { g, src: [], vol: e.sound.vol, iv: 0 }; g.gain.value = 0; g.gain.setTargetAtTime(me.vol * duckV, ac.currentTime, .9); g.connect(ambBus); let at = ac.currentTime + .05;
  const next = () => { while (at < ac.currentTime + 8) { const s = ac.createBufferSource(), f = ac.createGain(), end = at + b.duration; s.buffer = b; s.connect(f); f.connect(g); f.gain.setValueAtTime(0, at); f.gain.linearRampToValueAtTime(1, at + X); f.gain.setValueAtTime(1, end - X); f.gain.linearRampToValueAtTime(0, end); s.start(at); me.src.push(s); if (me.src.length > 3) me.src.shift(); at = end - X; } }; next(); me.iv = setInterval(next, 3000);
}
export const audio = {
  duck(v) { duckV = v ? .22 : 1; if (bed) bed.g.gain.setTargetAtTime(bed.vol * duckV, ac.currentTime, .4); },
  start(env) { if (ac) { if (ac.state !== 'running') ac.resume().catch(() => { }); return; } try { ac = new (window.AudioContext || window.webkitAudioContext)(); } catch { return; } master = ac.createGain(); master.gain.value = on ? 1 : 0; master.connect(ac.destination); ambBus = ac.createGain(); ambBus.gain.value = level('amb'); ambBus.connect(master); fxBus = ac.createGain(); fxBus.gain.value = level('fx'); fxBus.connect(master); const mk = out => { const f = ac.createBiquadFilter(), g = ac.createGain(); g.gain.value = 0; noise().connect(f); f.connect(g); g.connect(out); return [f, g]; };[rubF, rub] = mk(fxBus); rubF.type = 'bandpass';[ambF, amb] = mk(ambBus); ambF.type = 'lowpass'; this.env(env); },
  env(e) { if (!ac) return; const t = ac.currentTime; ambF.frequency.setTargetAtTime(e.sound.amb[0], t, .5); amb.gain.setTargetAtTime(e.sound.amb[1] * (e.sound.file ? .4 : 2), t, .8); playBed(e); },
  rub(e, v) { if (!ac) return; const t = ac.currentTime; if (e) { rubF.frequency.setTargetAtTime(e.sound.rub[0] * (.85 + v * .4), t, .04); rubF.Q.value = e.sound.rub[1]; } rub.gain.setTargetAtTime(Math.min(1, v) * .22, t, .05); },
  thud(v, kind) { if (!ac) return; const t = ac.currentTime, a = Math.min(1, v / 8) * .5, o = ac.createOscillator(), g = ac.createGain(), k = { snow: [70, .16], forest: [84, .2], city: [190, .5], room: [160, .45] }[kind] || [140, .3]; o.frequency.setValueAtTime(k[0] * 1.5, t); o.frequency.exponentialRampToValueAtTime(k[0], t + .08); g.gain.setValueAtTime(a, t); g.gain.exponentialRampToValueAtTime(.0001, t + k[1]); o.connect(g); g.connect(fxBus); o.start(t); o.stop(t + k[1] + .05); if (kind === 'city' || kind === 'room') { const p = ac.createOscillator(), q = ac.createGain(); p.frequency.value = 2100 + Math.random() * 500; q.gain.setValueAtTime(a * .12, t); q.gain.exponentialRampToValueAtTime(.0001, t + .5); p.connect(q); q.connect(fxBus); p.start(t); p.stop(t + .55); } },
  chime() { if (!ac) return;[523.25, 784, 1046.5, 1318.5, 1568].forEach((f, i) => { for (const [k, a] of [[1, .07], [2.76, .018]]) { const o = ac.createOscillator(), g = ac.createGain(), t = ac.currentTime + i * .13; o.frequency.value = f * k; g.gain.setValueAtTime(0, t); g.gain.linearRampToValueAtTime(a, t + .008); g.gain.exponentialRampToValueAtTime(.0001, t + 3.4 / k); o.connect(g); g.connect(fxBus); o.start(t); o.stop(t + 3.6); } }); },
  get on() { return on; },
  volume(k, v) { vol[k] = Math.min(100, Math.max(0, v)); const b = k === 'amb' ? ambBus : fxBus; if (b) b.gain.setTargetAtTime(level(k), ac.currentTime, .05); },
  get levels() { return ac ? [ambBus.gain.value, fxBus.gain.value] : null; },
  toggle() { on = !on; if (master) master.gain.setTargetAtTime(on ? 1 : 0, ac.currentTime, .05); return on; },
  hush(h) { if (ac) h ? ac.suspend() : ac.resume(); }
};
