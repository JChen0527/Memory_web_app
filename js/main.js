import * as THREE from 'three';
import { ENVS, envOf } from './envs/index.js';
import { Ball, ageCurve, MAXL } from './ball.js';
import { bgMaterial, dayLight, clamp, lerp, isPhone } from './util.js';
import { Debris, Air } from './fx.js';
import { store, seedOf, encodeGift, decodeGift } from './store.js';
import { audio } from './audio.js';
const $ = id => document.getElementById(id), DAY = 864e5, still = matchMedia('(prefers-reduced-motion:reduce)').matches;
const V = THREE.Vector3;

/* ---------- 場景 ---------- */
const renderer = new THREE.WebGLRenderer({ canvas: $('gl'), antialias: true, alpha: true, powerPreference: 'high-performance' });
renderer.toneMapping = THREE.ACESFilmicToneMapping; renderer.shadowMap.enabled = true; renderer.shadowMap.type = THREE.PCFSoftShadowMap;
const scene = new THREE.Scene(), cam = new THREE.PerspectiveCamera(30, 1, .1, 200), pmrem = new THREE.PMREMGenerator(renderer);
const sun = new THREE.DirectionalLight('#fff', 3); sun.castShadow = true; sun.shadow.mapSize.setScalar(isPhone ? 1024 : 2048); Object.assign(sun.shadow.camera, { left: -4.2, right: 4.2, top: 4.6, bottom: -3, near: .5, far: 22 }); sun.shadow.bias = -.0006; sun.shadow.normalBias = .02; sun.shadow.radius = 3;
const hemi = new THREE.HemisphereLight('#fff', '#543', .3), glow = new THREE.PointLight('#ffb54a', 0, 9, 1.7); glow.position.set(0, 1, .2);
scene.add(sun, sun.target, hemi, glow); sun.target.position.set(0, .8, 0);
const ball = new Ball(renderer); scene.add(ball.group);
const debris = new Debris(), air = new Air(); scene.add(debris.mesh, air.mesh);
const bgGeo = new THREE.SphereGeometry(80, 48, 32), bg = new THREE.Mesh(bgGeo, null), bgScene = new THREE.Scene(), bg2 = new THREE.Mesh(new THREE.SphereGeometry(20, 48, 32), null); bg.renderOrder = -1; bgScene.add(bg2); scene.add(bg);
const built = new Map(); let env = null, light = null, envRT = null, envKey = '', envAt = 0, neutral = null;
const built_ = e => { if (!built.has(e.id)) { const b = e.build({ renderer, THREE }); b.mat = bgMaterial(e.bg); built.set(e.id, b); scene.add(b.group); b.group.visible = false; } return built.get(e.id); };
function setEnv(e) { if (env) built_(env).group.visible = false; env = e; const b = built_(e); b.group.visible = true; bg.material = bg2.material = b.mat; envKey = ''; audio.env(e); }
let tod = null; const nowTod = () => { const d = new Date(); return d.getHours() + d.getMinutes() / 60; }, month = () => new Date().getMonth() + new Date().getDate() / 31;
function applyLight(t, force) {
  const h = tod ?? nowTod(); light = dayLight(h, month()); const u = built_(env).mat.uniforms, dir = env.sun(light);
  u.uTop.value.copy(light.top); u.uHor.value.copy(light.hor); u.uSun.value.copy(light.sun).multiplyScalar(light.int / 3.2); u.uDir.value.copy(dir); u.uNight.value = light.night; u.uT.value = still ? 0 : t;
  sun.position.copy(dir).multiplyScalar(11).add(sun.target.position); sun.color.copy(light.sun); sun.intensity = light.int * 1.15; hemi.color.copy(light.hor).lerp(light.top, .4); hemi.intensity = light.amb * .55 + light.night * (env.nightLift || 0); scene.environmentIntensity = 1.05; renderer.toneMappingExposure = lerp(.98, 1.35, light.night);
  debris.u.uLit.value.copy(light.sun).multiplyScalar(light.int * .22).addScalar(.12 + light.amb * .25); air.set(env.air, light.night);
  const key = env.id + Math.round(h * 6); if (force || (key !== envKey && t - envAt > .18)) { envKey = key; envAt = t; const old = envRT; envRT = pmrem.fromScene(bgScene, .012, .1, 60); scene.environment = envRT.texture; old?.dispose(); }
}

/* ---------- 資料 ---------- */
const uid = () => Date.now().toString(36) + Math.random().toString(36).slice(2, 7);
const fresh = (o) => ({ id: uid(), text: '', from: '', date: '', made: Date.now(), last: Date.now(), polish: 0, hist: [{ env: 'window', days: 0 }], mask: null, media: null, sent: [], ...o });
const samples = () => { const n = Date.now(); return [
  fresh({ id: 'sample-a', sample: 1, made: n - 3, text: '外婆說，豆花要趁熱吃', date: '', hist: [{ env: 'window', days: 45 }] }),
  fresh({ id: 'sample-b', sample: 1, made: n - 2, text: '第一次一起看海的那天', hist: [{ env: 'window', days: 20 }, { env: 'forest', days: 150 }] }),
  fresh({ id: 'sample-c', sample: 1, made: n - 1, text: '下雪了，我們誰都沒說話', hist: [{ env: 'forest', days: 40 }, { env: 'snow', days: 60 }] })]; };
let balls = [], cur = null, guest = null, done = false, finishing = 0, doneAt = 0, media = null, dirty = false, saveT = 0;
const effDays = b => { const l = b.hist.at(-1); return Math.min(400, l.days + (b.sample ? 0 : Math.max(0, Date.now() - b.last) / DAY / (1 + b.polish * 1.5))); };
const live = b => b.hist.map((h, i) => i === b.hist.length - 1 ? { ...h, days: effDays(b) } : h);
function syncLayers() { ball.setLayers(cur.hist, seedOf(cur.id)); }
function stageText(b) { const h = b.hist.at(-1), e = envOf(h.env), a = ageCurve(h.days); const st = done ? '亮著' : a < .13 ? '還很亮' : e.stages[a < .36 ? 0 : a < .58 ? 1 : a < .86 ? 2 : 3]; return `${b.sample ? '示範，' : ''}${e.name}，${st}`; }
const dLabel = d => d < 1 ? '剛剛' : d < 60 ? Math.round(d) + '\u00a0天' : Math.round(d / 30) + '\u00a0個月';
const toDays = v => Math.exp(v / 1000 * Math.log(181)) - 1, toR = d => Math.log(1 + Math.min(180, d)) / Math.log(181) * 1000;

async function openBall(b) {
  await saveNow(); const src = b; cur = src; cur.hist = live(src); cur.last = Date.now(); dirty = false; done = false; finishing = 0; ball.u.uDone.value = 0; ball.u.uMediaOn.value = 0; ball.group.rotation.set(0, 0, 0); spin.x = spin.y = 0;
  ball.setMask(cur.mask); syncLayers(); setEnv(envOf(cur.hist.at(-1).env)); $('cap').hidden = true; ui(); await ball.setText(cur.text); loadMedia(cur);
}
function loadMedia(b) {
  if (media) { media.el.pause?.(); URL.revokeObjectURL(media.url); media = null; } ball.setMedia(null); if (!b.media) return;
  const url = URL.createObjectURL(b.media), vid = b.media.type.startsWith('video'), el = document.createElement(vid ? 'video' : 'img'), m = media = { el, url, vid, ok: false };
  const ready = () => { if (media === m && !m.ok) { m.ok = true; ball.setMedia(el); if (done) showMedia(); } };
  if (vid) { el.muted = true; el.loop = true; el.playsInline = true; el.preload = 'auto'; el.onloadeddata = ready; } else el.onload = ready; el.src = url;
}
function showMedia() { if (!media?.ok) return; mediaTo = 1; if (media.vid) media.el.play().catch(() => { }); }
let mediaTo = 0;
function save() { if (guest || !cur) return; dirty = true; clearTimeout(saveT); saveT = setTimeout(saveNow, 900); }
async function saveNow() { clearTimeout(saveT); if (!dirty || !cur || guest) return; dirty = false; cur.mask = Uint8Array.from(ball.bytes); cur.last = Date.now(); await store.put({ ...cur }); }

/* ---------- 摸亮 ---------- */
const ray = new THREE.Raycaster(), sph = new THREE.Sphere(new V(0, .97, 0), 1.03), ptr = new THREE.Vector2(), spin = { x: 0, y: 0, vx: 0, vy: 0 }, H = { on: false, mode: '', hold: 0, dir: new V(), last: null, w: new V(), lw: new V(), speed: 0, env: null };
const hit = e => { ptr.set(e.clientX / innerWidth * 2 - 1, 1 - e.clientY / innerHeight * 2); ray.setFromCamera(ptr, cam); const w = ray.ray.intersectSphere(sph, new V()); if (!w) return null; const n = w.clone().sub(sph.center).normalize(); return { w, n, d: n.clone().applyQuaternion(ball.group.quaternion.clone().invert()) }; };
function rubAt(d, w, n, vel, dist, dt) {
  const l = ball.topLayer(d.x, d.y, d.z); if (l < 0) { H.env = null; return; } const e = envOf(cur.hist[l].env), g = e.gesture; H.env = e; let amt, r = g.radius;
  if (g.kind === 'hold') { r = g.radius * (.75 + Math.min(.6, H.hold * .55)); amt = dt * 1.5 + dist * .22; } else amt = g.power * dist / g.radius * .5; if (amt < .0005) return;
  ball.brush(d.x, d.y, d.z, l, r, amt); H.up = true; H.emit = (H.emit || 0) + (g.kind === 'hold' ? dt * 26 : dist * 34 * e.particle.rate / 6); const k = Math.min(26, H.emit | 0); if (k) { H.emit -= k; debris.spawn(e, w, n, vel, k); } save();
}
const gl = $('gl');
gl.addEventListener('pointerdown', e => {
  if (H.on || !cur) return; audio.start(env); try { gl.setPointerCapture(e.pointerId); } catch { } H.id = e.pointerId; H.on = true; H.hold = 0; H.x = e.clientX; H.y = e.clientY; const h = hit(e); H.mode = h && !finishing ? 'rub' : 'turn'; { const c = sph.center.clone().project(cam); H.far = Math.abs((e.clientY / innerHeight * -2 + 1) - c.y) * innerHeight / 2 > innerHeight * .24 || finishing || done; } if (h) { H.dir.copy(h.d); H.w.copy(h.w); H.n = h.n; H.last = h.d.clone(); H.t = performance.now(); }
});
gl.addEventListener('pointermove', e => {
  if (!H.on || e.pointerId !== H.id) return; const dx = e.clientX - H.x, dy = e.clientY - H.y; H.x = e.clientX; H.y = e.clientY;
  if (H.mode === 'turn' && !H.far && !finishing) { const q = hit(e); if (q) { H.mode = 'rub'; H.last = q.d.clone(); H.dir.copy(q.d); H.w.copy(q.w); H.n = q.n; H.t = performance.now(); return; } }
  if (H.mode === 'turn') { spin.vy = dx * .006; spin.vx = dy * .004; spin.y += spin.vy; spin.x = clamp(spin.x + spin.vx, -.9, .9); return; }
  const h = hit(e); if (!h || finishing) { H.last = null; H.n = null; return; } const t = performance.now(), dt = Math.max(.004, (t - H.t) / 1000), dist = H.last ? H.last.angleTo(h.d) : 0, vel = h.w.clone().sub(H.w).divideScalar(dt).clampLength(0, 5); const st = Math.min(8, Math.max(1, Math.ceil(dist / .1)));
  if (!done) for (let i = 1; i <= st; i++) rubAt(H.last ? H.last.clone().lerp(h.d, i / st).normalize() : h.d, h.w, h.n, vel, dist / st, 0);
  H.speed = Math.max(H.speed, Math.min(1, dist / dt / 5)); if (dist > .06) H.hold *= .6; H.last = h.d.clone(); H.dir.copy(h.d); H.w.copy(h.w); H.n = h.n; H.t = t; if (!done) hint('');
});
const up = e => { if (e.pointerId !== H.id) return; H.on = false; H.last = null; }; gl.addEventListener('pointerup', up); gl.addEventListener('pointercancel', up);
let progT = 0;
function complete() {
  finishing = .001; audio.chime(); hint(''); debris.spawn({ particle: { colors: ['#ffd98a', '#ffc04a', '#fff0c8'], size: [.01, .03], gravity: .25, spread: 1.1, soft: .8 } }, new V(0, 1.2, .9), new V(0, .5, 1), new V(), 70);
}
function finished() {
  finishing = 0; done = true; doneAt = performance.now(); cur.polish++; ball.upload();
  for (const h of cur.hist) h.done = 1; cur.hist.push({ env: cur.hist.at(-1).env, days: 0 }); while (cur.hist.length > MAXL) { cur.hist.shift(); ball.shiftMask(); }
  const l = cur.hist.length - 1; for (let i = l; i < ball.mask.length; i += 4) ball.mask[i] = 0; ball.upload(); syncLayers(); save(); if (rec) rec.left = Math.min(rec.left, 3); else showMedia();
  const c = $('cap'); c.hidden = !!rec; $('capText').textContent = cur.text; $('capText').hidden = !cur.media; const by = [cur.date && cur.date.replace(/-/g, '.'), cur.from].filter(Boolean).join('　'); $('capFrom').textContent = by; $('capFrom').style.opacity = 0; setTimeout(() => $('capFrom').style.opacity = 1, guest ? 2200 : 700);
  if (guest) setTimeout(() => { if (!guest) return; $('guestBar').hidden = false; $('gKeep').hidden = $('gBack').hidden = !!guest.preview; $('gEnd').hidden = !guest.preview; layout(); }, 3400); ui();
}

/* ---------- 介面 ---------- */
function hint(t) { const h = $('hint'); if (t) { h.textContent = t; h.hidden = false; h.style.opacity = 1; } else h.style.opacity = 0; }
let toastT; function toast(t) { $('toast').textContent = t; $('toast').classList.add('on'); clearTimeout(toastT); toastT = setTimeout(() => $('toast').classList.remove('on'), 2600); }
$('envs').innerHTML = ENVS.map(e => `<button data-e="${e.id}">${e.name}</button>`).join(''); $('nEnv').innerHTML = ENVS.map((e, i) => `<label><input type="radio" name="env" value="${e.id}" ${i ? '' : 'checked'}><span>${e.name}</span></label>`).join('');
function ui() {
  if (!cur) return; const h = cur.hist.at(-1); $('state').textContent = guest ? '' : stageText(cur); for (const b of $('envs').children) b.setAttribute('aria-pressed', b.dataset.e === h.env);
  $('rDays').value = toR(h.days); $('oDays').textContent = dLabel(h.days); $('rDays').setAttribute('aria-valuetext', dLabel(h.days)); const t = tod ?? nowTod(), m = Math.round(t * 60) % 1440; $('rTod').value = t; $('oTod').textContent = tod == null ? '現在' : `${String(m / 60 | 0).padStart(2, 0)}:${String(m % 60).padStart(2, 0)}`;
}
$('envs').onclick = e => { const id = e.target.dataset.e; if (!id || finishing || id === cur.hist.at(-1).env) return; const h = cur.hist.at(-1); if (h.days < .8 && !h.done) { h.env = id; if (cur.hist.length > 1 && cur.hist.at(-2).env === id && !cur.hist.at(-2).done) { cur.hist.pop(); } } else { cur.hist.push({ env: id, days: 0 }); while (cur.hist.length > MAXL) { cur.hist.shift(); ball.shiftMask(); } ball.upload(); } wake(); hint(''); syncLayers(); setEnv(envOf(id)); save(); ui(); if (cur.hist.length > 1) toast('搬到' + envOf(id).name + '。拉動「放著」，看新的長在舊的上面'); };
function wake() { if (!done) return; done = false; mediaTo = 0; media?.el.pause?.(); $('cap').hidden = true; }
$('rDays').oninput = e => { if (finishing) return; const h = cur.hist.at(-1), d = toDays(+e.target.value); if (d > .8) wake(); const da = ageCurve(d) - ageCurve(h.days); if (da > 0) { ball.regrow(da * 1.6); ball.upload(); } h.days = d; syncLayers(); save(); ui(); };
$('rTod').oninput = e => { tod = Math.min(23.95, +e.target.value); ui(); }; $('oTod').onclick = e => { e.preventDefault(); tod = null; ui(); toast('回到現在的時間'); };
$('bFold').onclick = () => { const f = $('panel').classList.toggle('fold'); $('bFold').textContent = f ? '展開' : '收起'; $('bFold').setAttribute('aria-expanded', !f); layout(); };
$('bSound').onclick = () => { audio.start(env); const on = audio.toggle(); $('bSound').textContent = on ? '聲音開' : '聲音關'; $('bSound').setAttribute('aria-pressed', on); };
document.querySelectorAll('[data-close]').forEach(b => b.onclick = () => b.closest('dialog').close());

let picked = null; $('bNew').onclick = () => { $('dNew').showModal(); };
const checkVid = f => new Promise(r => { const v = document.createElement('video'), u = URL.createObjectURL(f), end = x => { URL.revokeObjectURL(u); r(x); }; v.preload = 'metadata'; v.onloadedmetadata = () => end(v.duration); v.onerror = () => end(-1); v.src = u; setTimeout(() => end(0), 6000); });
$('nMedia').onchange = async e => { const f = e.target.files[0], N = $('nNote'); picked = null; if (!f) return; N.textContent = '讀取中'; if (f.type.startsWith('video')) { const d = await checkVid(f); if (d < 0) { N.textContent = '這支影片無法播放，換一支試試。'; e.target.value = ''; return; } if (d > 15.9 && isFinite(d)) { N.textContent = `這支影片有 ${Math.round(d)} 秒，請選 15 秒以內的。`; e.target.value = ''; return; } picked = f; } else { try { const b = await createImageBitmap(f), s = Math.min(1, 1280 / Math.max(b.width, b.height)), c = document.createElement('canvas'); c.width = b.width * s; c.height = b.height * s; c.getContext('2d').drawImage(b, 0, 0, c.width, c.height); picked = await new Promise(r => c.toBlob(r, 'image/jpeg', .86)); } catch { N.textContent = '這張照片無法讀取，換一張試試。'; e.target.value = ''; return; } } N.textContent = '會在摸亮之後，從球裡浮現。只存在這台裝置。'; };
$('fNew').onsubmit = async e => { e.preventDefault(); const text = $('nText').value.trim(); if (!text) return; const b = fresh({ text, date: $('nDate').value, media: picked, hist: [{ env: new FormData(e.target).get('env'), days: 0 }] }); balls.push(b); const ok = await store.put({ ...b }); $('dNew').close(); e.target.reset(); picked = null; $('nNote').textContent = '影片最長 15 秒。所有內容只存在這台裝置。'; closeShelf(); await openBall(b); audio.start(env); audio.chime(); finishGlow = 1; done = true; showMedia(); hint(''); if (b.media) { $('cap').hidden = false; $('capText').hidden = false; $('capText').textContent = b.text; $('capFrom').textContent = b.date.replace(/-/g, '.'); $('capFrom').style.opacity = 1; } toast(ok ? '放進去了。它會從今天開始慢慢變舊' : '放進去了，但這個瀏覽器無法長期保存'); ui(); };
let finishGlow = 0;

const collapse = (hist, last) => { const o = []; for (const h of hist) { if (o.length && o.at(-1).env === h.env) o.at(-1).days = Math.max(o.at(-1).days, h.days); else o.push({ env: h.env, days: h.days }); } o.at(-1).days = last; return o.filter((h, i) => i === o.length - 1 || h.days > 1); };
const giftOf = () => ({ t: cur.text.slice(0, 100), f: $('sFrom').value.trim(), s: Math.round(seedOf(cur.id) * 1000), h: collapse(cur.hist, +new FormData($('fSend')).get('old')).map(h => [h.env, Math.round(h.days)]) });
$('bSend').onclick = () => { $('sText').textContent = cur.text; $('sOut').hidden = true; $('sLog').textContent = cur.sent.length ? '送出紀錄：' + cur.sent.map(s => new Date(s).toLocaleDateString('zh-TW')).join('、') : ''; $('dSend').showModal(); };
const hosted = !/claude/i.test(location.hostname);
$('fSend').onsubmit = async e => { e.preventDefault(); const code = encodeGift(giftOf()), msg = hosted ? `有人留了一顆球給你\n${location.href.split('#')[0]}#${code}` : `有人留了一顆球給你。打開《摸亮》，到「架子」按「收到一顆球」，貼上這整段：\n${code}`; const o = $('sOut'); o.value = msg; o.hidden = false; let ok = true; try { await navigator.clipboard.writeText(msg); } catch { ok = false; o.focus(); o.select(); } if (!cur.sample) { cur.sent.push(Date.now()); save(); } toast(ok ? '複製好了，貼給對方就可以' : '請長按下方文字複製'); };
$('sPrev').onclick = () => { const g = decodeGift(encodeGift(giftOf()), ENVS.map(e => e.id)); $('dSend').close(); receive(g, cur); };
async function receive(g, preview) { await saveNow(); closeShelf(); const b = fresh({ text: g.t, from: g.f, hist: g.h, gift: 1 }); b.id = 'g' + uid(); await openBall(b); guest = { ball: b, preview }; dirty = false; $('top').hidden = $('panel').hidden = true; $('guestBar').hidden = true; hint('有人留了一顆球給你'); layout(); }
async function leaveGuest(to) { guest = null; $('guestBar').hidden = true; $('top').hidden = $('panel').hidden = false; await openBall(to); layout(); }
$('gEnd').onclick = () => leaveGuest(guest.preview); $('gKeep').onclick = async () => { const b = guest.ball; b.mask = Uint8Array.from(ball.bytes); balls.push(b); await store.put({ ...b }); await leaveGuest(b); toast('收進架子了'); };
$('gBack').onclick = async () => { const b = guest.ball; b.mask = Uint8Array.from(ball.bytes); balls.push(b); await store.put({ ...b }); await leaveGuest(b); $('dNew').showModal(); };
$('bGet').onclick = () => { $('gErr').textContent = ''; $('gCode').value = ''; $('dGet').showModal(); };
$('fGet').onsubmit = e => { e.preventDefault(); const g = decodeGift($('gCode').value, ENVS.map(e => e.id)); if (!g) { $('gErr').textContent = '找不到球。請確認貼上的是完整的一段文字。'; return; } $('dGet').close(); receive(g, null); };

/* ---------- 錄下摸亮的過程（不露出回憶） ---------- */
let rec = null, recBlob = null; const blankT = new THREE.DataTexture(new Uint8Array([0, 0, 0, 255]), 1, 1); blankT.needsUpdate = true;
let dl = null; if (window.claude?.use) window.claude.use('downloads').then(d => dl = d).catch(() => { });
if (window.claude?.use) window.claude.use('ui').then(u => { $('shareRow').hidden = !u; }).catch(() => { });
$('bRec').onclick = () => {
  if (rec || finishing) return; if (!gl.captureStream || !window.MediaRecorder) { toast('這個瀏覽器不支援錄影'); return; } audio.start(env);
  const st = gl.captureStream(30), au = audio.stream(); au?.getAudioTracks().forEach(t => st.addTrack(t)); const type = ['video/mp4;codecs=avc1.42E01E,mp4a.40.2', 'video/mp4', 'video/webm;codecs=vp9,opus', 'video/webm'].find(t => MediaRecorder.isTypeSupported(t)); let r; try { r = new MediaRecorder(st, { mimeType: type, videoBitsPerSecond: 7e6 }); } catch { toast('這個瀏覽器不支援錄影'); return; }
  const parts = [], keep = ball.u.uText.value; ball.u.uText.value = blankT; rec = { r, left: 15, keep }; r.ondataavailable = e => e.data.size && parts.push(e.data);
  r.onstop = () => { ball.u.uText.value = keep; rec = null; document.body.classList.remove('rec'); $('top').hidden = $('panel').hidden = false; $('recStop').hidden = true; if (done) { $('cap').hidden = false; showMedia(); } layout(); recBlob = new Blob(parts, { type: r.mimeType || type }); if (!recBlob.size) { toast('沒有錄到畫面，請再試一次'); return; } const v = $('recV'); if (v.src) URL.revokeObjectURL(v.src); v.src = URL.createObjectURL(recBlob); $('recSave').hidden = !dl && !hosted; $('recN').textContent = dl || hosted ? '' : '這個畫面無法直接存檔，可以試試長按影片。'; $('dRec').showModal(); v.play().catch(() => { }); };
  $('top').hidden = $('panel').hidden = $('cap').hidden = true; mediaTo = 0; hint(''); $('recStop').hidden = false; layout(); r.start(500);
};
const stopRec = () => { if (rec && rec.r.state !== 'inactive') rec.r.stop(); }; $('recStop').onclick = stopRec;
$('recSave').onclick = async () => { const name = '摸亮.' + (recBlob.type.includes('mp4') ? 'mp4' : 'webm'); try { if (dl) await dl.save({ filename: name, data: recBlob }); else { const a = document.createElement('a'); a.href = $('recV').src; a.download = name; a.click(); } } catch { $('recN').textContent = '沒有存成功，可以再按一次。'; } };
$('dRec').addEventListener('close', () => $('recV').pause());

/* ---------- 架子 ---------- */
const tCam = new THREE.PerspectiveCamera(28.5, 1, .1, 20); tCam.position.set(0, 1.35, 5.4); tCam.lookAt(0, .97, 0);
const blank = new THREE.DataTexture(new Uint8Array([0, 0, 0, 255]), 1, 1); blank.needsUpdate = true; let editing = false;
function snap(b, cv) {
  const S = 240, u = ball.u; ball.setMask(b.mask); ball.setLayers(live(b), seedOf(b.id)); const pr = renderer.getPixelRatio(), H0 = renderer.domElement.height; renderer.setViewport(0, 0, S / pr, S / pr); renderer.setScissor(0, 0, S / pr, S / pr); renderer.setScissorTest(true); renderer.setClearColor(0, 0); renderer.clear(); renderer.render(scene, tCam);
  const c = cv.getContext('2d'); c.clearRect(0, 0, S, S); c.drawImage(renderer.domElement, 0, H0 - S, S, S, 0, 0, S, S);
}
function neutralOn(f) {
  const g = built_(env).group, keep = [scene.environment, sun.intensity, sun.color.clone(), sun.position.clone(), hemi.intensity, glow.intensity, renderer.toneMappingExposure, ball.u.uText.value, ball.u.uGlow.value, ball.u.uDone.value, ball.u.uMediaOn.value, ball.group.rotation.clone()], vis = [g, bg, air.mesh, debris.mesh];
  if (!neutral) { const s = new THREE.Scene(), m = bgMaterial('c=mix(vec3(.34,.25,.17),vec3(.95,.86,.7),smoothstep(-.4,.9,el));c+=vec3(2.6,2.3,1.8)*smoothstep(.8,.95,dot(d,normalize(vec3(-.6,.6,.6))))+vec3(1.1)*smoothstep(.93,.97,dot(d,normalize(vec3(.8,.2,.4))));c*=.75+.25*step(0.,sin(az*3.));'); s.add(new THREE.Mesh(new THREE.SphereGeometry(20, 32, 20), m)); neutral = pmrem.fromScene(s, .02, .1, 60).texture; }
  vis.forEach(o => o.visible = false); scene.environment = neutral; sun.intensity = 2.6; sun.color.set('#fff0d8'); sun.position.set(-5, 8, 7); hemi.intensity = .4; glow.intensity = 0; renderer.toneMappingExposure = 1; ball.u.uText.value = blank; ball.u.uGlow.value = .1; ball.u.uDone.value = 0; ball.u.uMediaOn.value = 0; ball.group.rotation.set(0, 0, 0);
  f(); vis.forEach(o => o.visible = true);[scene.environment, sun.intensity] = keep; sun.color.copy(keep[2]); sun.position.copy(keep[3]); hemi.intensity = keep[4]; glow.intensity = keep[5]; renderer.toneMappingExposure = keep[6]; ball.u.uText.value = keep[7]; ball.u.uGlow.value = keep[8]; ball.u.uDone.value = keep[9]; ball.u.uMediaOn.value = keep[10]; ball.group.rotation.copy(keep[11]); renderer.setScissorTest(false); resize();
}
const dueBall = (l = balls) => l.filter(b => ageCurve(effDays(b)) > .25).sort((a, b) => effDays(b) - effDays(a))[0];
async function openShelf() {
  await saveNow(); const bytes = Float32Array.from(ball.mask), due = dueBall(); $('shelf').hidden = false; $('today').textContent = due ? '光照著的那顆，很久沒有人摸了。今天只要摸這一顆就好。' : '每一顆都還亮著。今天可以什麼都不用做。';
  const G = $('grid'); G.textContent = ''; const list = [...balls].sort((a, b) => b.made - a.made), cvs = list.map(b => { const it = document.createElement('button'); it.className = 'it' + (b === due ? ' due' : ''); const c = document.createElement('canvas'); c.width = c.height = 240; const s = document.createElement('span'); const e = effDays(b); s.textContent = (b.sample ? '示範，' : b.from ? b.from + '送的，' : '') + envOf(b.hist.at(-1).env).name + '，' + dLabel(e); it.append(c, s); it.setAttribute('aria-label', '打開這顆球，' + s.textContent); if (editing) { const x = document.createElement('b'); x.textContent = '刪除'; it.append(x); } it.onclick = async () => { if (editing) { if (it.dataset.sure) { balls = balls.filter(q => q !== b); await store.del(b.id); if (!balls.length) { balls.push(fresh({ text: '空的球，也會慢慢變舊' })); store.put({ ...balls[0] }); } if (cur === b) { dirty = false; await openBall(balls[0]); } openShelf(); } else { it.dataset.sure = 1; it.querySelector('b').textContent = '確定刪除，無法復原'; } return; } closeShelf(); openBall(b); }; G.append(it); return c; });
  await new Promise(r => requestAnimationFrame(r)); for (let i = 0; i < list.length; i += 6) { neutralOn(() => { for (let k = i; k < Math.min(list.length, i + 6); k++) snap(list[k], cvs[k]); }); await new Promise(r => setTimeout(r)); if ($('shelf').hidden) break; }
  if (!$('shelf').hidden) { ball.setMask(bytes); syncLayers(); }
}
function closeShelf() { $('shelf').hidden = true; editing = false; $('bEdit').textContent = '整理'; }
$('bShelf').onclick = openShelf; $('bClose').onclick = () => { closeShelf(); }; $('bEdit').onclick = () => { editing = !editing; $('bEdit').textContent = editing ? '完成' : '整理'; openShelf(); };

/* ---------- 迴圈 ---------- */
let dpr = Math.min(devicePixelRatio || 1, isPhone ? 2 : 1.75), W = 0, HH = 0;
function resize() { W = innerWidth; HH = innerHeight; renderer.setPixelRatio(dpr); renderer.setSize(W, HH, false); layout(); }
function layout() {
  const pan = guest || rec ? ($('guestBar').hidden ? 60 : 90) : ($('panel').offsetHeight || 0) + 10, top = guest ? 60 : 70; document.documentElement.style.setProperty('--pan', pan + 'px'); const free = Math.max(200, HH - pan - top), a = W / HH, need = Math.max(2.55 / a, 2.75 * HH / free), dist = need / (2 * Math.tan(15 * Math.PI / 180));
  cam.aspect = a; cam.position.set(0, .97 + dist * .125, dist); cam.lookAt(0, 1.0, 0); cam.setViewOffset(W, HH, 0, (pan - top) / 2, W, HH); cam.updateProjectionMatrix(); cam.updateMatrixWorld(); debris.u.uH.value = air.u.uH.value = HH * dpr * .5;
}
addEventListener('resize', resize);
let last = 0, slow = 0, fast = 0, warm = 0, bright = 0, T = 0;
function step(dt) {
  T += dt; if (cur) {
    if (H.on && H.mode === 'rub' && !finishing && !done && H.n) { H.hold += dt; const l = ball.topLayer(H.dir.x, H.dir.y, H.dir.z); if (l >= 0 && envOf(cur.hist[l].env).gesture.kind === 'hold') { rubAt(H.dir, H.w, H.n, new V(), 0, dt); H.speed = Math.max(H.speed, .22); hint(''); } }
    audio.rub(H.env, H.on && H.mode === 'rub' && !done && H.env ? H.speed : 0); H.speed *= Math.exp(-dt * 7);
    if (!(H.on && H.mode === 'turn')) { spin.vx *= Math.exp(-dt * 3); spin.vy *= Math.exp(-dt * 3); spin.y += spin.vy; if (done) { spin.y = lerp(spin.y, Math.round(spin.y / 6.28318) * 6.28318, 1 - Math.exp(-dt * 1.6)); spin.x = lerp(spin.x, 0, 1 - Math.exp(-dt * 1.6)); } }
    ball.group.rotation.set(spin.x, spin.y, 0);
    if (finishing) { finishing += dt; ball.fill(dt * 1.25); H.up = true; if (finishing > 1.5) finished(); }
    if (H.up) { ball.upload(); H.up = false; }
    if ((progT -= dt) < 0) { progT = .2; const h = cur.hist.at(-1), act = !done && ageCurve(h.days) > .04; const p = done ? 1 : ball.progress(); bright = act ? p : 1; if (act && !finishing && p > .74) complete(); }
    ball.u.uDone.value = lerp(ball.u.uDone.value, done || finishing ? 1 : 0, 1 - Math.exp(-dt * 2)); ball.u.uMediaOn.value = lerp(ball.u.uMediaOn.value, done ? mediaTo : 0, 1 - Math.exp(-dt * 1.6)); if (done && media?.vid && media.ok) ball.mediaDraw?.();
    finishGlow = Math.max(0, finishGlow - dt * .5); const flare = done ? Math.max(0, 1 - (performance.now() - doneAt) / 3500) : finishing ? finishing / 1.5 : 0, n = light?.night || 0; ball.u.uGlow.value = (.12 + n * .8) * bright + flare * 1.1 + finishGlow; glow.intensity = bright * bright * (.4 + n * 3) + (flare + finishGlow) * 4; ball.u.uTime.value = still ? 0 : T; air.u.uT.value = still ? 5 : T;
  }
  if (rec) { rec.left -= dt; $('recStop').textContent = '停止錄影，剩 ' + Math.max(0, Math.ceil(rec.left)) + ' 秒'; if (rec.left <= 0) stopRec(); }
  applyLight(T); debris.update(dt); renderer.render(scene, cam);
}
function loop(t) {
  requestAnimationFrame(loop); const raw = (t - last) / 1000; last = t; if (document.hidden || !$('shelf').hidden || window.__pause) return; const dt = Math.min(.05, raw); step(dt);
  if (++warm > 40 && raw < .3) { raw > .026 ? slow++ : slow = Math.max(0, slow - 1); if (slow > 30 && dpr > .85) { dpr = Math.max(.85, dpr * .84); slow = 0; resize(); } }
}
document.addEventListener('visibilitychange', () => { audio.hush(document.hidden); if (document.hidden) saveNow(); }); addEventListener('pagehide', saveNow); setInterval(() => { if (tod == null) ui(); }, 60000);

/* ---------- 開始 ---------- */
(async () => {
  await store.init(); balls = await store.all(); if (!balls.length) { balls = samples(); for (const b of balls) store.put({ ...b }); }
  $('top').hidden = $('panel').hidden = false; resize(); const own = balls.filter(b => !b.sample); await openBall(own.length ? (dueBall(own) || own.at(-1)) : balls[0]);
  const g = decodeGift(location.hash, ENVS.map(e => e.id)); if (g) await receive(g, null); else if (ageCurve(cur.hist.at(-1).days) > .1) hint(envOf(cur.hist.at(-1).env).gesture.kind === 'hold' ? '按住它，用手指暖一暖' : '用手指，慢慢摸摸它');
  applyLight(1, true); step(.016); window.__ok = true; window.__ml = { step, ball, get cur() { return cur; }, set tod(v) { tod = v; }, renderer, applyLight }; $('load').classList.add('off'); requestAnimationFrame(t => { last = t; loop(t); });
})().catch(e => { console.error(e); $('loadmsg').textContent = '這個瀏覽器無法顯示 3D 畫面，請換 Safari 或 Chrome 試試。'; });
