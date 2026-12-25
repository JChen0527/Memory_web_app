import { ENVS, envOf, envId, ageCurve, FULL, lightAt, clamp } from './world.js';
import { store, seedOf, encodeGift, decodeGift } from './store.js';
import { audio } from './audio.js';
const $ = id => document.getElementById(id), DAY = 864e5, MASK = 256 * 128, IDS = ENVS.map(e => e.id);

/* ---------- 資料：一顆球 = 名牌 + 裡面的文字、照片、影片 + 待過的地方 ---------- */
const uid = () => Date.now().toString(36) + Math.random().toString(36).slice(2, 7);
const fresh = o => ({ id: uid(), name: '', text: '', from: '', date: '', made: Date.now(), last: Date.now(), polish: 0, hist: [{ env: 'forest', days: 0 }], mask: null, medias: [], sent: [], q: null, ...o });
const SAMPLE = { 'sample-a': '外婆的豆花', 'sample-b': '第一次看海', 'sample-c': '那場雪' }, PHOTO = { 'sample-a': 'assets/photo.webp' };
const samples = () => { const n = Date.now(); return [
  fresh({ id: 'sample-c', sample: 1, name: SAMPLE['sample-c'], made: n - 3, text: '下雪了，我們誰都沒說話', hist: [{ env: 'forest', days: 9 }, { env: 'snow', days: 14 }] }),
  fresh({ id: 'sample-b', sample: 1, name: SAMPLE['sample-b'], made: n - 2, text: '第一次一起看海的那天', hist: [{ env: 'city', days: 7 }, { env: 'forest', days: 24 }] }),
  fresh({ id: 'sample-a', sample: 1, name: SAMPLE['sample-a'], made: n - 1, text: '外婆說，豆花要趁熱吃', hist: [{ env: 'city', days: 9 }] })]; };
const migrate = b => { b.hist = b.hist.map(h => ({ env: envId(h.env), days: h.days })); if (!b.name) b.name = SAMPLE[b.id] || '未命名'; if (!b.medias) b.medias = b.media ? [b.media] : []; delete b.media; if (b.mask && b.mask.length !== MASK) b.mask = null; return b; };
let balls = [], cur = null, guest = null, kit = null, mode = '', busy = false, prog = 0, dirty = false, saveT = 0;
// 放著就會變舊：不管上次清到哪裡，FULL 天後就完全舊了
const away = b => Math.max(0, Date.now() - b.last) / DAY, effDays = b => Math.min(400, b.hist.at(-1).days + away(b));
const regrown = d => d < .5 ? d * .15 : Math.pow(d / FULL, .6) * 1.1; // 放了 d 天，清乾淨的地方會長回多少
const maskNow = b => { if (!b.mask) return null; const a = regrown(away(b)) * 255; if (a < .5) return b.mask; let any = 0; const m = b.mask.map(v => { v = v > a ? v - a : 0; any |= v; return v; }); return any ? m : null; };
const live = b => b.hist.map((h, i) => i === b.hist.length - 1 ? { ...h, days: effDays(b) } : h);
const skinOf = hist => { const t = hist.at(-1), u = hist.at(-2); return { k: envOf(t.env).kind, age: ageCurve(t.days), k2: u && u.env !== t.env ? [envOf(u.env).kind, ageCurve(u.days)] : null }; };
const maskProg = m => { if (!m) return 0; let a = 0; for (let i = 0; i < m.length; i += 16) a += clamp((m[i] / 255 - .25) / .45); return a / (m.length / 16); };
// 還有多少沒清乾淨：走進球裡時的雜訊就用這個量
const dirtOf = (hist, p) => hist.reduce((d, h) => Math.max(d, clamp((ageCurve(h.days) - .16) / .4)), 0) * (1 - p);
const dLabel = d => d < 1 ? '剛剛' : d < 30 ? Math.round(d) + '\u00a0天' : Math.round(d / 30) + '\u00a0個月';
const stage = (hist, p) => { const h = hist.at(-1), a = ageCurve(h.days); return dirtOf(hist, 0) < .05 ? '還很亮' : envOf(h.env).stages[a < .36 ? 0 : a < .56 ? 1 : a < .84 ? 2 : 3] + (p > .02 ? `，清了\u00a0${Math.min(99, Math.round(p * 100))}%` : ''); };
const describe = (b, p) => `${b.sample ? '示範，' : b.from ? b.from + '送的，' : ''}${envOf(b.hist.at(-1).env).name}，${stage(live(b), p)}`;
const LF = Math.log(1 + FULL), toDays = v => Math.exp(v / 1000 * LF) - 1, toR = d => Math.log(1 + Math.min(FULL, d)) / LF * 1000;
function save() { if (guest || !cur) return; dirty = true; clearTimeout(saveT); saveT = setTimeout(saveNow, 900); }
const pull = () => { if (!cur || !kit || !IDS.includes(mode)) return; const b = kit.balls[0]; cur.q = [...b.q]; cur.p = [...b.p]; if (prog < 1) prog = kit.progress(); cur.mask = prog > .002 && prog < 1 ? kit.mask : null; };
async function saveNow() { clearTimeout(saveT); if (!dirty || !cur || guest) return; dirty = false; pull(); tick(); const { p, ...o } = cur; await store.put(o); }

// 開著的時候也會繼續變舊
function tick() { if (!cur || !kit || mode === 'inside') return; const d = away(cur); if (d < .0007) return; cur.last = Date.now(); const h = cur.hist.at(-1); h.days = Math.min(400, h.days + d); if (mode !== h.env) return; if (prog >= 1) { if (dirtOf(cur.hist, 0) > .02) { prog = 0; kit.age(ageCurve(h.days)); } } else if (cur.mask || prog > 0) { kit.regrow(regrown(d)); prog = kit.progress(); } kit.set({ ball: skinOf(cur.hist) }); }

/* ---------- 場景切換 ---------- */
const img = {}; for (const e of [...IDS, 'room']) for (const k of ['amb', 'sun', 'pano', 'z', 'map']) img[e + '_' + k] = `assets/${e}_${k}.${k === 'z' || k === 'map' ? 'png' : 'webp'}`;
async function go(m, msg) { busy = true; const t = setTimeout(() => { $('loadmsg').textContent = msg || '正在走過去'; $('load').classList.remove('off'); }, 220); try { await kit.go(m); mode = m; cleaning = false; } catch (e) { console.error(e); toast('場景沒有載入成功，請確認網路後再試一次'); } finally { clearTimeout(t); $('load').classList.add('off'); busy = false; } view(); }
const ballOpt = b => ({ name: b.name, seed: seedOf(b.id), ...skinOf(b.hist), ...(b.q ? { q: b.q } : {}), ...(b.p ? { p: b.p } : {}) });
function stageBall(b) { cur = b; b.mask = maskNow(b); b.hist = live(b); b.last = Date.now(); prog = maskProg(b.mask); dirty = false; return { ball: ballOpt(b), mask: b.mask, home: b.hist.at(-1).env }; }
async function openBall(b) { await saveNow(); const o = stageBall(b); kit.set({ ...o, ball: null }); kit.opt.ball = o.ball; await go(o.home); audio.env(envOf(o.home)); }
function view() {
  const inn = mode === 'inside', room = mode === 'room'; $('inside').hidden = !inn; $('shelf').hidden = !room; $('top').hidden = $('panel').hidden = inn || room || !!guest || !!rec; $('guestBar').hidden = inn || room || cleaning || !guest; $('clean').hidden = !cleaning; if (cleaning) $('top').hidden = $('panel').hidden = true; if (inn || room) hint(''); ui(); syncNav();
}
/* 清潔：球停在畫面中央，球上摸是清潔，球外拖曳是旋轉 */
let cleaning = false;
function setClean(v) { if (busy || cleaning === v || !IDS.includes(mode) || (v && rec)) return; cleaning = v; kit.clean(v); hint(''); if (!v) save(); view(); }
$('bClean').onclick = $('gClean').onclick = () => setClean(true); $('cleanEnd').onclick = () => setClean(false);
/* 走進球裡 */
let urls = [];
const mediaOf = f => new Promise(ok => { const url = typeof f === 'string' ? f : URL.createObjectURL(f), vid = typeof f !== 'string' && f.type.startsWith('video'); if (typeof f !== 'string') urls.push(url); const el = document.createElement(vid ? 'video' : 'img'), end = o => ok(o), T = setTimeout(() => end(null), 8000); if (vid) { el.loop = true; el.playsInline = true; el.muted = true; el.preload = 'auto'; el.onloadeddata = () => { clearTimeout(T); end({ src: el, w: el.videoWidth, h: el.videoHeight, video: 1 }); }; } else el.onload = () => { clearTimeout(T); end({ src: el, w: el.naturalWidth, h: el.naturalHeight }); }; el.onerror = () => { clearTimeout(T); end(null); }; el.src = url; });
let vids = [];
async function enter() {
  if (busy || !cur || cleaning || mode === 'inside' || mode === 'room') return; if (rec) { stopRec(); return; } busy = true; pull(); await saveNow(); const src = PHOTO[cur.id] ? [PHOTO[cur.id]] : cur.medias.slice(0, 2), md = Promise.all(src.map(mediaOf)), d = dirtOf(cur.hist, prog); audio.chime(); hint('');
  await new Promise(r => kit.enter(r)); const media = (await md).filter(Boolean); vids = media.filter(m => m.video).map(m => m.src);
  kit.set({ memory: { text: cur.text, date: (cur.date || '').replace(/-/g, '.'), from: cur.from, media }, dirt: d, home: cur.hist.at(-1).env });
  vids.forEach(v => { v.muted = false; v.play().catch(() => { v.muted = true; v.play().catch(() => { }); }); });
  $('inText').textContent = [cur.text, cur.date, cur.from].filter(Boolean).join('，'); $('inState').textContent = d > .04 ? `還沒清乾淨，雜訊\u00a0${Math.max(1, Math.round(d * 100))}%` : ''; await go('inside', '正在走進去');
}
async function leave() { if (busy) return; vids.forEach(v => v.pause()); vids = []; const o = { ball: ballOpt(cur), mask: prog >= 1 ? null : cur.mask, home: cur.hist.at(-1).env }; kit.opt.ball = o.ball; kit.opt.mask = o.mask; await go(o.home); urls.forEach(u => URL.revokeObjectURL(u)); urls = []; }
$('bOut').onclick = leave; $('bEnter').onclick = $('gIn').onclick = enter;
/* 摸到完全乾淨 */
function polished() { prog = 1; cur.polish++; cur.hist = [{ env: cur.hist.at(-1).env, days: 0 }]; cur.mask = null; cur.last = Date.now(); audio.chime(); setTimeout(() => { setClean(false); hint('亮了，輕點球走進去'); }, 1700); save(); if (rec) rec.left = Math.min(rec.left, 3); ui(); }
function onKit(ev, v) {
  if (ev === 'done') polished(); else if (ev === 'clean') { if (v < 1) { prog = v; save(); ui(); } } else if (ev === 'rub') { rubV = Math.max(rubV, v); hint(''); } else if (ev === 'enter') enter(); else if (ev === 'pick') pickShelf(v); else if (ev === 'rest') save(); else if (ev === 'land' || ev === 'hit') { audio.thud(v, mode); if (v > 4) navigator.vibrate?.(12); } else if (ev === 'throw' || ev === 'grab') { hint(''); save(); } else if (ev === 'fail') fail();
}

/* ---------- 介面 ---------- */
let hintT; function hint(t) { const h = $('hint'); clearTimeout(hintT); if (t) { h.textContent = t; h.hidden = false; h.style.opacity = 1; hintT = setTimeout(() => h.style.opacity = 0, 7000); } else h.style.opacity = 0; }
let toastT; function toast(t) { hint(''); $('toast').textContent = t; $('toast').classList.add('on'); clearTimeout(toastT); toastT = setTimeout(() => $('toast').classList.remove('on'), 2800); }
$('envs').innerHTML = ENVS.map(e => `<button data-e="${e.id}">${e.name}</button>`).join(''); $('nEnv').innerHTML = ENVS.map((e, i) => `<label><input type="radio" name="env" value="${e.id}" ${i ? '' : 'checked'}><span>${e.name}</span></label>`).join('');
let tod = null; const nowTod = () => { const d = new Date(); return d.getHours() + d.getMinutes() / 60; };
function ui() {
  if (!cur) return; const nothing = prog >= 1 || dirtOf(cur.hist, 0) < .05, pc = nothing ? 100 : Math.min(99, Math.floor(prog * 100)); $('cleanP').value = pc; $('cleanN').textContent = pc + '%'; $('cleanTip').textContent = nothing ? '已經很亮了，在球外拖曳可以旋轉' : '在球上摸是清潔，在球外拖曳是旋轉'; const h = cur.hist.at(-1); $('state').textContent = guest ? '' : prog >= 1 ? envOf(h.env).name + '，亮著' : describe(cur, prog); for (const b of $('envs').children) b.setAttribute('aria-pressed', b.dataset.e === h.env);
  $('rDays').value = toR(h.days); $('oDays').textContent = dLabel(h.days); $('rDays').setAttribute('aria-valuetext', dLabel(h.days)); const t = tod ?? nowTod(), m = Math.round(t * 60) % 1440; $('rTod').value = t; $('oTod').textContent = tod == null ? '現在' : `${String(m / 60 | 0).padStart(2, 0)}:${String(m % 60).padStart(2, 0)}`; kit?.light(lightAt(t));
}
$('envs').onclick = async e => { const id = e.target.dataset.e, h = cur.hist.at(-1); if (!id || busy || id === h.env) return; pull(); cur.p = null; if (h.days < 1.5) h.env = id; else { cur.hist = cur.hist.filter(x => x.env !== id); cur.hist.push({ env: id, days: 0 }); cur.hist = cur.hist.slice(-2); } prog = maskProg(cur.mask); kit.opt.ball = ballOpt(cur); kit.opt.mask = cur.mask; dirty = true; await go(id, '正在搬去' + envOf(id).name); audio.env(envOf(id)); save(); if (cur.hist.length > 1) toast('新的會長在舊的上面，拉動「放著」看看'); };
$('rDays').oninput = e => { if (busy) return; const h = cur.hist.at(-1), d = toDays(+e.target.value), da = ageCurve(d) - ageCurve(h.days); h.days = d; if (prog >= 1) { prog = 0; kit.age(ageCurve(d)); } else if (da > 0) { kit.regrow(da * 1.1); prog = kit.progress(); } kit.set({ ball: skinOf(cur.hist) }); save(); ui(); };
$('rTod').oninput = e => { tod = Math.min(23.95, +e.target.value); ui(); }; $('oTod').onclick = e => { e.preventDefault(); tod = null; ui(); toast('回到現在的時間'); };
$('bFold').onclick = () => { const f = $('panel').classList.toggle('fold'); $('bFold').textContent = f ? '展開' : '收起'; $('bFold').setAttribute('aria-expanded', !f); };
$('bSound').onclick = () => { audio.start(envOf(cur.hist.at(-1).env)); const on = audio.toggle(); $('bSound').textContent = on ? '聲音開' : '聲音關'; $('bSound').setAttribute('aria-pressed', on); };
/* 設定：定位重設、動作感應。網頁只用得到動作感應器，不需要 GPS、相機或麥克風 */
const pref = { get sense() { try { return localStorage.getItem('ml_sense') !== '0'; } catch { return true; } }, set sense(v) { try { localStorage.setItem('ml_sense', v ? '1' : '0'); } catch { } } };
let senseT, senseBlock = false;
const iOS = /iPhone|iPad/.test(navigator.userAgent) || (/Mac/.test(navigator.userAgent) && navigator.maxTouchPoints > 1);
function senseUI(wait) {
  const s = kit.sensor, b = $('setSense'), has = typeof DeviceMotionEvent !== 'undefined' && isSecureContext, live = s.on && s.seen;
  const [t, n] = !has ? ['不支援', '這個瀏覽器讀不到動作感應器。'] : live ? ['關掉', '已開啟。搖一搖或傾斜手機，球會跟著滾。'] : !s.on ? ['開啟', '已關閉。手機怎麼動，球都不會滾。'] : wait ? ['等一下', '正在等感應器回應。']
    : senseBlock === 'none' ? ['再試一次', '已經允許，但沒收到訊號。這台裝置可能沒有動作感應器。'] : senseBlock ? ['再試一次', iOS ? '被拒絕了。請完全關掉這個網頁再打開，重新按允許。' : '被瀏覽器擋住了。點網址列左邊的圖示，進入權限，把「動作感應器」打開，再重新整理。'] : ['授權', '還沒收到訊號。按授權，讓網頁讀取手機的搖晃和傾斜。'];
  if (b.textContent !== t) b.textContent = t; if ($('setSenseN').textContent !== n) $('setSenseN').textContent = n; b.className = live ? '' : 'gold'; b.disabled = !has || !!wait; $('level').hidden = !live;
  if (live) { const d = $('level').firstElementChild.style; d.setProperty('--x', s.tilt[0]); d.setProperty('--y', -s.tilt[1]); }
}
let senseWait = false;
$('bSet').onclick = () => { senseUI(); $('dSet').showModal(); clearInterval(senseT); senseT = setInterval(() => $('dSet').open ? senseUI(senseWait) : clearInterval(senseT), 80); };
$('setPos').onclick = () => { kit.recenter(); $('dSet').close(); save(); toast('定位重設好了'); };
$('setSense').onclick = async () => {
  if (kit.sensor.on && kit.sensor.seen) { pref.sense = false; kit.sense(false); senseUI(); return; }
  pref.sense = true; kit.sense(true); senseBlock = false; const r = await kit.motion(); let q = ''; try { q = (await navigator.permissions.query({ name: 'accelerometer' })).state; } catch { }
  if (r !== 'granted' || q === 'denied') senseBlock = true; else if (!kit.sensor.seen) { senseWait = true; senseUI(true); await new Promise(f => setTimeout(f, 1500)); senseWait = false; if (!kit.sensor.seen) senseBlock = 'none'; } senseUI();
};
document.querySelectorAll('[data-close]').forEach(b => b.onclick = () => b.closest('dialog').close());
$('bName').onclick = () => { $('mName').value = cur.name; $('dName').showModal(); }; $('fName').onsubmit = e => { e.preventDefault(); const n = $('mName').value.trim(); if (!n) return; cur.name = n; kit.set({ ball: { name: n } }); $('dName').close(); save(); audio.thud(5, 'city'); };

/* 放一顆新的 */
const NOTE = $('nNote').textContent; let picked = []; $('bNew').onclick = () => $('dNew').showModal();
const checkVid = f => new Promise(r => { const v = document.createElement('video'), u = URL.createObjectURL(f), end = x => { URL.revokeObjectURL(u); r(x); }; v.preload = 'metadata'; v.onloadedmetadata = () => end(v.duration); v.onerror = () => end(-1); v.src = u; setTimeout(() => end(0), 6000); });
$('nMedia').onchange = async e => {
  const N = $('nNote'), fs = [...e.target.files]; picked = []; if (!fs.length) { N.textContent = NOTE; return; } N.textContent = '讀取中'; const bad = t => { N.textContent = t; e.target.value = ''; picked = []; };
  for (const f of fs.slice(0, 2)) { if (f.type.startsWith('video')) { const d = await checkVid(f); if (d < 0) return bad('這支影片無法播放，換一支試試。'); if (d > 15.9 && isFinite(d)) return bad(`這支影片有 ${Math.round(d)} 秒，請選 15 秒以內的。`); picked.push(f); } else try { const b = await createImageBitmap(f), s = Math.min(1, 1280 / Math.max(b.width, b.height)), c = document.createElement('canvas'); c.width = b.width * s; c.height = b.height * s; c.getContext('2d').drawImage(b, 0, 0, c.width, c.height); picked.push(await new Promise(r => c.toBlob(r, 'image/jpeg', .86))); } catch { return bad('這張照片無法讀取，換一張試試。'); } }
  N.textContent = fs.length > 2 ? '一顆球最多放兩個，已選前兩個。' : '走進球裡才看得到。只存在這台裝置。';
};
$('fNew').onsubmit = async e => { e.preventDefault(); const text = $('nText').value.trim(), name = $('nName').value.trim(); if (!text || !name) return; const b = fresh({ name, text, date: $('nDate').value, medias: picked, hist: [{ env: new FormData(e.target).get('env'), days: 0 }] }); balls.push(b); const ok = await store.put({ ...b }); $('dNew').close(); e.target.reset(); picked = []; $('nNote').textContent = NOTE; guest = null; await openBall(b); audio.start(envOf(b.hist[0].env)); audio.chime(); toast(ok ? '放進去了。它會從今天開始慢慢變舊' : '放進去了，但這個瀏覽器無法長期保存'); };

/* 送出：就是它現在的樣子，天數、材質、清到哪裡都一樣 */
const packMask = m => { if (!m) return ''; const o = new Uint8Array(256); let any = 0; for (let j = 0; j < 16; j++) for (let i = 0; i < 32; i++) { let s = 0; for (let y = 0; y < 8; y += 2) for (let x = 0; x < 8; x += 2) s += m[(j * 8 + y) * 256 + i * 8 + x]; const v = Math.round(s / 16 / 17), k = j * 32 + i; any |= v; o[k >> 1] |= k & 1 ? v : v << 4; } return any ? btoa(String.fromCharCode(...o)) : ''; };
const openMask = t => { if (!t) return null; try { const s = atob(t); if (s.length !== 256) return null; const g = (i, j) => { i = (i + 32) % 32; j = clamp(j, 0, 15); const k = j * 32 + i, b = s.charCodeAt(k >> 1); return (k & 1 ? b & 15 : b >> 4) * 17; }, m = new Uint8Array(MASK); for (let y = 0; y < 128; y++) for (let x = 0; x < 256; x++) { const u = (x + .5) / 8 - .5, v = (y + .5) / 8 - .5, i = Math.floor(u), j = Math.floor(v), a = u - i, b = v - j; m[y * 256 + x] = (g(i, j) * (1 - a) + g(i + 1, j) * a) * (1 - b) + (g(i, j + 1) * (1 - a) + g(i + 1, j + 1) * a) * b; } return m; } catch { return null; } };
const giftOf = () => ({ n: cur.name, t: cur.text.slice(0, 100), f: $('sFrom').value.trim(), h: cur.hist.map(h => [h.env, Math.round(h.days * 10) / 10]), m: packMask(cur.mask) });
const readGift = t => { const g = decodeGift(String(t).replace(/^#/, ''), [...IDS, 'window']); if (g) g.h = g.h.map(h => ({ ...h, env: envId(h.env) })); return g; };
$('bSend').onclick = () => { pull(); const h = cur.hist.at(-1); $('sText').textContent = cur.name; $('sAge').textContent = `對方會收到它現在的樣子：${prog >= 1 ? '亮著的' : `在${envOf(h.env).name}放了\u00a0${dLabel(h.days)}，${stage(cur.hist, prog)}`}。`; $('sOut').hidden = true; $('sLog').textContent = cur.sent.length ? '送出紀錄：' + cur.sent.map(s => new Date(s).toLocaleDateString('zh-TW')).join('、') : ''; $('dSend').showModal(); };
$('fSend').onsubmit = async e => { e.preventDefault(); const msg = `有人留了一顆球給你\n${location.href.split('#')[0]}#${encodeGift(giftOf())}`, o = $('sOut'); o.value = msg; o.hidden = false; let ok = true; try { await navigator.clipboard.writeText(msg); } catch { ok = false; o.focus(); o.select(); } if (!cur.sample) { cur.sent.push(Date.now()); save(); } toast(ok ? '複製好了，貼給對方就可以' : '請長按下方文字複製'); };
$('sPrev').onclick = () => { const g = readGift(encodeGift(giftOf())); $('dSend').close(); receive(g, cur); };
const giftBall = g => fresh({ id: 'g' + uid(), name: g.n || '未命名', text: g.t, from: g.f, hist: g.h, mask: openMask(g.m), gift: 1 });
function asGuest(b, preview) { guest = { ball: b, preview }; $('gKeep').hidden = $('gBack').hidden = !!preview; $('gEnd').hidden = !preview; }
async function receive(g, preview) { await saveNow(); const b = giftBall(g); asGuest(b, preview); await openBall(b); hint('有人留了一顆球給你'); }
async function endGuest(to) { guest = null; await openBall(to); }
const keep = async () => { const b = guest.ball; pull(); balls.push(b); guest = null; dirty = true; await saveNow(); view(); return b; };
$('gEnd').onclick = () => endGuest(guest.preview); $('gKeep').onclick = async () => { await keep(); toast('收下了'); }; $('gBack').onclick = async () => { await keep(); $('dNew').showModal(); };
$('bGet').onclick = () => { $('gErr').textContent = ''; $('gCode').value = ''; $('dGet').showModal(); };
$('fGet').onsubmit = e => { e.preventDefault(); const g = readGift($('gCode').value); if (!g) { $('gErr').textContent = '找不到球。請確認貼上的是完整的一段文字。'; return; } $('dGet').close(); receive(g, null); };

/* 錄下過程（只錄球的外面） */
let rec = null, recBlob = null; const gl = $('gl');
$('bRec').onclick = () => {
  if (rec || busy) return; if (!gl.captureStream || !window.MediaRecorder) { toast('這個瀏覽器不支援錄影'); return; } audio.start(envOf(cur.hist.at(-1).env));
  const st = gl.captureStream(30), au = audio.stream(); au?.getAudioTracks().forEach(t => st.addTrack(t)); const type = ['video/mp4;codecs=avc1.42E01E,mp4a.40.2', 'video/mp4', 'video/webm;codecs=vp9,opus', 'video/webm'].find(t => MediaRecorder.isTypeSupported(t)); let r; try { r = new MediaRecorder(st, { mimeType: type, videoBitsPerSecond: 7e6 }); } catch { toast('這個瀏覽器不支援錄影'); return; }
  const parts = []; rec = { r, left: 15 }; r.ondataavailable = e => e.data.size && parts.push(e.data);
  r.onstop = () => { rec = null; $('recStop').hidden = true; view(); recBlob = new Blob(parts, { type: r.mimeType || type }); if (!recBlob.size) { toast('沒有錄到畫面，請再試一次'); return; } const v = $('recV'); if (v.src) URL.revokeObjectURL(v.src); v.src = URL.createObjectURL(recBlob); $('dRec').showModal(); v.play().catch(() => { }); };
  hint(''); $('recStop').hidden = false; view(); r.start(500);
};
const stopRec = () => { if (rec && rec.r.state !== 'inactive') rec.r.stop(); }; $('recStop').onclick = stopRec;
$('recSave').onclick = () => { const a = document.createElement('a'); a.href = $('recV').src; a.download = '摸亮.' + (recBlob.type.includes('mp4') ? 'mp4' : 'webm'); a.click(); }; $('dRec').addEventListener('close', () => $('recV').pause());

/* ---------- 收納：所有的球堆在老公寓裡 ---------- */
let page = 0, list = [], sel = -1;
async function openShelf() {
  if (busy) return; if (mode !== 'room') { pull(); await saveNow(); } const all = [...balls].sort((a, b) => b.made - a.made), P = Math.max(1, Math.ceil(all.length / 14)); page %= P; list = all.slice(page * 14, page * 14 + 14); $('bPage').hidden = P < 2;
  kit.opt.shelf = list.map(b => { const s = skinOf(live(b)); return { name: b.name, seed: seedOf(b.id), ...s, age: Math.max(0, s.age - .3 * maskProg(maskNow(b))) }; }); pickShelf(-1); $('today').textContent = `${all.length} 顆。搖一搖手機，或抓起來丟`; await go('room', '正在打開房門');
}
function pickShelf(i) { sel = i; const b = list[i]; $('cardInfo').hidden = !b; $('cardHome').hidden = !!b; delete $('cDel').dataset.sure; $('cDel').textContent = '刪除'; if (b) { $('cName').textContent = b.name; $('cState').textContent = describe(b, maskProg(maskNow(b))) + '，' + dLabel(effDays(b)); } }
$('bShelf').onclick = openShelf; $('bPage').onclick = () => { page++; openShelf(); }; $('bClose').onclick = () => openBall(balls.includes(cur) ? cur : balls.at(-1)); $('cOpen').onclick = () => { if (list[sel]) { list[sel].p = null; openBall(list[sel]); } };
$('cDel').onclick = async () => { const b = list[sel]; if (!b || busy) return; if (!$('cDel').dataset.sure) { $('cDel').dataset.sure = 1; $('cDel').textContent = '確定刪除，無法復原'; return; } balls = balls.filter(q => q !== b); await store.del(b.id); if (!balls.length) { balls = [fresh({ name: '空的球', text: '空的球，也會慢慢變舊' })]; await store.put({ ...balls[0] }); } if (cur === b) { dirty = false; cur = balls.at(-1); } openShelf(); };

/* ---------- 手機的返回鍵：一次退一層，退到底才問要不要離開 ----------
   歷史紀錄的深度 = 底層(0) + 主畫面(1) + 收納或球裡或清潔(+1) + 對話框(+1) */
let have = history.state?.ml ?? -1, armed = have > 0, skip = 0; if (have < 0) { history.replaceState({ ml: 0 }, ''); have = 0; }
const dlg = () => document.querySelector('dialog[open]'), want = () => !armed ? 0 : 1 + (mode === 'inside' || mode === 'room' || cleaning ? 1 : 0) + (dlg() ? 1 : 0);
function syncNav() { if (busy || skip || !$('leave').hidden) return; const w = want(); while (have < w) history.pushState({ ml: ++have }, ''); if (have > w) { skip = 1; const n = w - have; have = w; history.go(n); } }
addEventListener('popstate', async e => {
  if (e.state?.ml == null) return; if (skip) { skip = 0; have = e.state.ml; syncNav(); return; } have = e.state.ml; while (busy) await new Promise(r => setTimeout(r, 80));
  if (have >= want()) return; if (dlg()) dlg().close(); else if (cleaning) setClean(false); else if (mode === 'inside') await leave(); else if (mode === 'room') await $('bClose').onclick(); else if (rec) stopRec();
  if (have < 1) { armed = false; $('leave').hidden = false; $('leaveNo').focus(); } else syncNav();
});
new MutationObserver(syncNav).observe(document.body, { subtree: true, attributeFilter: ['open'] });
const arm = () => { if (!armed && $('leave').hidden) { armed = true; syncNav(); } }; addEventListener('click', arm); addEventListener('pointerup', arm);
$('leaveNo').onclick = () => { $('leave').hidden = true; arm(); };
$('leaveYes').onclick = () => { saveNow(); window.close(); setTimeout(() => history.back(), 120); setTimeout(() => { if (!document.hidden) { $('leave').hidden = true; toast('瀏覽器不讓網頁自己關閉，請直接關掉這個分頁'); } }, 900); };
addEventListener('hashchange', () => location.reload());

/* ---------- 開始 ---------- */
let rubV = 0; setInterval(() => { audio.rub(cur && envOf(cur.hist.at(-1).env), rubV); rubV *= .45; if (rubV < .02) rubV = 0; if (rec) { rec.left -= .1; $('recStop').textContent = '停止錄影，剩 ' + Math.max(0, Math.ceil(rec.left)) + ' 秒'; if (rec.left <= 0) stopRec(); } }, 100);
document.addEventListener('visibilitychange', () => { audio.hush(document.hidden); if (document.hidden) saveNow(); else if (cur) { tick(); ui(); } }); addEventListener('pagehide', saveNow); setInterval(() => { tick(); ui(); }, 60000);
addEventListener('pointerdown', () => cur && audio.start(envOf(cur.hist.at(-1).env)), { passive: true }); addEventListener('click', e => { if (pref.sense && !e.target.closest('#setSense')) kit?.motion(); }, { once: true });
const fail = () => { $('load').classList.remove('off'); $('loadmsg').textContent = '這個瀏覽器無法顯示 3D 畫面，請換 Safari 或 Chrome 試試。'; };
(async () => {
  await store.init(); balls = (await store.all()).map(migrate); if (!balls.length) { balls = samples(); for (const b of balls) store.put({ ...b }); }
  const own = balls.filter(b => !b.sample), due = own.filter(b => ageCurve(effDays(b)) > .25).sort((a, b) => effDays(b) - effDays(a))[0], g = readGift(location.hash); let b = due || own.at(-1) || balls.at(-1); if (g) { b = giftBall(g); asGuest(b, null); }
  const o = stageBall(b); await new Promise((ok, no) => { kit = window.MoliangKit.mount(gl, { mode: o.home, img, envs: window.MoliangEnvs, overlay: $('fx'), sense: pref.sense, ...o, on: (ev, v) => ev === 'ready' ? ok() : ev === 'fail' ? no(new Error('kit')) : onKit(ev, v) }); if (!kit) no(new Error('no webgl2')); });
  mode = o.home; view(); hint(g ? '有人留了一顆球給你' : dirtOf(cur.hist, prog) > .1 ? '拖曳可以丟，按清潔摸亮它' : '輕點球走進去，拖曳可以抓起來丟'); window.__ok = true; window.__ml = { get kit() { return kit; }, get cur() { return cur; }, get mode() { return mode; }, get prog() { return prog; }, set tod(v) { tod = v; ui(); } }; $('load').classList.add('off');
})().catch(e => { console.error(e); fail(); });
