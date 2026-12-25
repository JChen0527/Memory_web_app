// 全部即時合成，不載入音檔
let ac, rub, rubF, amb, ambF, master, on = true;
function noise() { const b = ac.createBuffer(1, ac.sampleRate * 3, ac.sampleRate), d = b.getChannelData(0); let l = 0; for (let i = 0; i < d.length; i++) { const w = Math.random() * 2 - 1; l = l * .6 + w * .4; d[i] = l; } const s = ac.createBufferSource(); s.buffer = b; s.loop = true; s.start(0, Math.random() * 2); return s; }
export const audio = {
  start(env) { if (ac) { if (ac.state !== 'running') ac.resume().catch(() => { }); return; } try { ac = new (window.AudioContext || window.webkitAudioContext)(); } catch { return; } master = ac.createGain(); master.gain.value = on ? 1 : 0; master.connect(ac.destination); const mk = () => { const f = ac.createBiquadFilter(), g = ac.createGain(); g.gain.value = 0; noise().connect(f); f.connect(g); g.connect(master); return [f, g]; };[rubF, rub] = mk(); rubF.type = 'bandpass';[ambF, amb] = mk(); ambF.type = 'lowpass'; this.env(env); },
  env(e) { if (!ac) return; const t = ac.currentTime; ambF.frequency.setTargetAtTime(e.sound.amb[0], t, .5); amb.gain.setTargetAtTime(e.sound.amb[1] * 2, t, .8); },
  rub(e, v) { if (!ac) return; const t = ac.currentTime; if (e) { rubF.frequency.setTargetAtTime(e.sound.rub[0] * (.85 + v * .4), t, .04); rubF.Q.value = e.sound.rub[1]; } rub.gain.setTargetAtTime(Math.min(1, v) * .22, t, .05); },
  chime() { if (!ac) return;[523.25, 784, 1046.5, 1318.5, 1568].forEach((f, i) => { for (const [k, a] of [[1, .07], [2.76, .018]]) { const o = ac.createOscillator(), g = ac.createGain(), t = ac.currentTime + i * .13; o.frequency.value = f * k; g.gain.setValueAtTime(0, t); g.gain.linearRampToValueAtTime(a, t + .008); g.gain.exponentialRampToValueAtTime(.0001, t + 3.4 / k); o.connect(g); g.connect(master); o.start(t); o.stop(t + 3.6); } }); },
  stream() { if (!ac) return null; const d = ac.createMediaStreamDestination(); master.connect(d); return d.stream; },
  toggle() { on = !on; if (master) master.gain.setTargetAtTime(on ? 1 : 0, ac.currentTime, .05); return on; },
  hush(h) { if (ac) h ? ac.suspend() : ac.resume(); }
};
