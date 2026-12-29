import { ENVS, POLISH, isOpen, envOf, envId, ageCurve, FULL, lightAt, clamp } from './world.js';
import { asset } from './asset.js';
import { api } from './api.js';
import { sync } from './sync.js';
import { store, seedOf, encodeGift, decodeGift } from './store.js';
import { audio } from './audio.js';
import { fog } from './fog.js';
import { cabinet } from './cabinet.js';
import { awards } from './awards.js';
import { strip } from './strip.js';
import { pack, unpack } from './backup.js';
import { NEW_HOME } from './config.js';
const $ = id => document.getElementById(id), DAY = 864e5, MASK = 256 * 128, IDS = ENVS.map(e => e.id), HOME = [...IDS, 'gray'];

/* ---------- 資料：一顆球 = 名牌 + 裡面的文字、照片、影片 + 待過的地方 ---------- */
const uid = () => Date.now().toString(36) + Math.random().toString(36).slice(2, 7);
const fresh = o => ({ id: uid(), name: '', text: '', from: '', date: '', made: Date.now(), last: Date.now(), polish: 0, hist: [{ env: 'forest', days: 0 }], mask: null, medias: [], sent: [], q: null, ...o });
const SAMPLE = { 'sample-a': '外婆的豆花', 'sample-b': '第一次看海', 'sample-c': '那場雪' }, PHOTO = { 'sample-a': asset('assets/photo.webp') };
// 第一次打開是 0：一顆全新、空的球。放進第一個回憶或收下別人的球之後，它就會不見
const emptyBall = () => fresh({ name: '空的球', empty: 1 });
const dropEmpty = () => { balls = balls.filter(b => { if (b.empty) store.del(b.id); return !b.empty; }); };
// 一顆球從放下起就固定在一個場景，只長那個場景的東西。舊版搬過家的球，留在最後的場景，舊度總和不變
const settle = hist => [{ env: envId(hist.at(-1).env), days: Math.min(FULL, hist.reduce((a, h) => a + h.days, 0)) }];
const migrate = b => { if (b.hist.length > 1) b.layers = b.hist; b.hist = settle(b.hist); // layers：舊版疊過的紀錄，先留著，目前用不到
  if (!b.name) b.name = SAMPLE[b.id] || '未命名'; if (!b.medias) b.medias = b.media ? [b.media] : []; delete b.media; if (b.mask && b.mask.length !== MASK) b.mask = null; return b; };
let balls = [], cur = null, guest = null, kit = null, mode = '', busy = false, prog = 0, dirty = false, saveT = 0, gone = false; // gone：正在換人，畫面上這顆不能再寫回手機
// 舊度只有一個數字，0 到 100%：放著往上加（FULL 天加滿，不會再往上），清潔往下減，永遠從當下的狀態接著算
// hist 只有一筆：在哪個場景、放了幾天，最多 FULL；mask 是摸過的地方，清掉的比例由它決定
// 場景還沒解鎖的球（別人送來的）寄放在灰牆空間：照原場景的材質繼續變舊，解鎖前不能清潔、不能打開
let opened = IDS, noServer = false; // 打開的場景編號。後端還沒回答前先照手機記得的，都不知道就先全開
// 管理員可以自己把場景鎖起來看效果：只記在這台裝置，不動後端的紀錄
const shut = () => { if (!sync.user?.admin) return []; try { const a = JSON.parse(localStorage.ml_shut || '[]'); return Array.isArray(a) ? a : []; } catch { return []; } };
const readOpen = () => { const u = noServer ? null : sync.unlock; opened = u ? u.open.filter(e => !sync.fog.includes(e) && !shut().includes(e)) : IDS; }; readOpen();
const HOLD = 'gray', isHeld = b => !!b && !isOpen(envId(b.hist[0].env), opened), homeOf = b => isHeld(b) ? HOLD : envId(b.hist[0].env), soundOf = b => envOf(isHeld(b) ? 'city' : b.hist[0].env);
const nameOf = id => isOpen(envId(id), opened) ? envOf(id).name : '未知的場景'; // 還沒打開的場景，任何地方都不先說出名字
// 「擦亮幾顆」的條件：放了 POLISH 天以上的球才算。還有場景等著用這個條件打開時，球旁邊標出來
const wantShine = () => !noServer && !!sync.unlock && ENVS.some(e => e.unit === '顆' && !isOpen(e.id, opened) && !sync.fog.includes(e.id)), oldOf = b => b.hist.reduce((a, h) => a + h.days, 0) + away(b), counts = b => !b.empty && !b.sample && !isHeld(b) && oldOf(b) >= POLISH, shineTag = b => wantShine() && counts(b) ? '擦亮算 1 顆' : '';
const canShine = () => { const mine = balls.filter(b => !b.empty && !b.sample && !isHeld(b)), ok = mine.filter(counts).sort((a, b) => oldOf(b) - oldOf(a)); return { list: ok, wait: ok.length || !mine.length ? 0 : Math.max(1, Math.ceil(POLISH - Math.max(...mine.map(oldOf)))) }; };
const needKey = b => openLock(envOf(b.hist[0].env).id);
// 看未解鎖的場景：還差多少；達成了就在這裡擦開霧。try1：管理員預覽，不會動到紀錄
function openLock(id, try1) {
  const at1 = (x, seen) => { const e = envOf(x), [have, need] = try1 && e.lock ? [2, 5] : sync.unlock?.need[x] || [0, 1]; return { id: x, name: e.name, have, need, unit: e.unit || '次', part: Math.min(1, have / need), can: !try1 && e.unit === '顆' && !sync.fog.includes(x) && !isOpen(x, opened) ? canShine() : null, state: seen || (try1 ? !e.lock ? 'open' : 'locked' : isOpen(x, opened) ? 'open' : sync.fog.includes(x) ? 'ready' : 'locked') }; };
  const e = envOf(id), o = at1(id, try1 === 'ready' && 'ready'), S = o.state; $('fogTry').hidden = try1 !== true || S !== 'locked'; $('fogTry').onclick = () => openLock(id, 'ready');
  fog.open({ ...o, items: ENVS.map(x => at1(x.id, x.id === id && S)), pick: x => openLock(x, try1 && true), go: b => { if (!busy) { b.p = null; openBall(b, mode === 'room'); } }, title: S === 'open' ? e.name : S === 'ready' ? '用手把霧擦開' : '未知的場景', text: S === 'open' ? `${e.name}和${e.store?.name || '收納空間'}已經打開了` : S === 'ready' ? '霧的後面，是一個新的場景' : `${e.lock}，就會打開`, after: try1 ? '這是預覽，沒有改到你的紀錄' : `現在可以把回憶放在${e.name}了`, rub: () => { rubV = Math.max(rubV, .5); }, done: async () => { audio.chime(); navigator.vibrate?.([12, 60, 12]); if (try1) return; sync.cleared(id); const held = isHeld(cur); readOpen(); sceneUI(); if (held && mode !== 'room') await openBall(cur); else if (mode === 'room') { pose = null; await openShelf(); } view(); } });
}
function gotUnlock(had, u) { // 後端說有進展
  let near = null, ready = false; const was = opened.join(); readOpen(); sceneUI(); if (had) for (const e of ENVS) { const a = had.need[e.id], n = u.need[e.id]; if (sync.fog.includes(e.id) && !had.open.includes(e.id)) { audio.chime(); ready = true; } else if (n && !u.open.includes(e.id) && a && n[0] > a[0] && (!near || n[1] - n[0] < near[1] - near[0])) near = n; }
  if (ready) toast('有新的場景可以打開了，到「所有回憶」把霧擦開'); else if (near) toast(`離下一個場景又近了一步：${near[0]}/${near[1]}`);
  if (mode === 'room') openShelf(); else if (was !== opened.join() && kit && cur && HOME.includes(mode) && !cleaning && !busy && homeOf(cur) !== mode) openBall(cur);
}
const FILES = 5; const ROOM = 10, countIn = p => balls.filter(b => !b.empty && homeOf(b) === p).length, isFull = p => countIn(p) >= ROOM; // 每個空間最多 10 顆
const away = b => Math.max(0, Date.now() - b.last) / DAY, sumOf = hist => Math.min(FULL, hist.reduce((a, h) => a + h.days, 0));
const grow = (hist, d) => hist.map(h => ({ ...h, days: Math.min(FULL, h.days + d) })), shrink = (hist, d) => hist.map(h => ({ ...h, days: Math.max(0, h.days - d) }));
// 天數只有一套：舊度 × FULL。清潔讓天數往回退，之後每放一天就加一天，加到 FULL 剛好全舊
// 所以放了 d 天之後，摸過的地方要剩多少，由天數反推；keepOf 是剩下的比例
const effOf = (hist, p) => sumOf(hist) * (1 - p), keepOf = (hist, p, d) => p <= 0 ? 0 : Math.max(0, 1 - Math.min(FULL, effOf(hist, p) + d) / Math.min(FULL, sumOf(hist) + d)) / p;
const fade = (m, k, d) => m <= .25 ? m * k : .25 + .45 * k * Math.min(1, (m - .25) / .45) + Math.max(0, m - .7) * Math.max(0, 1 - d * 24); // 舊度算式和 maskProg 同一把尺
const wearMask = (mask, hist, d) => { const k = keepOf(hist, maskProg(mask), d); let any = 0; const m = mask.map(v => { v = Math.round(fade(v / 255, k, d) * 255); any |= v; return v; }); return any && k > .001 ? m : null; };
const maskNow = b => { const d = away(b); return !b.mask || d < .002 ? b.mask : wearMask(b.mask, b.hist, d); };
const live = b => grow(b.hist, away(b));
const skinOf = ([h], k = 1) => ({ k: envOf(h.env).kind, age: ageCurve(h.days * k), k2: null });
const maskProg = m => { if (!m) return 0; let a = 0, b = 0; for (let j = 0; j < 128; j += 2) { const w = Math.sin((j + .5) / 128 * Math.PI); for (let i = 0; i < 256; i += 4) { a += w; b += w * clamp((m[j * 256 + i] / 255 - .25) / .45); } } return b / a; };
const dirtOf = (hist, p) => sumOf(hist) / FULL * (1 - p); // 外觀、文字、雜訊、收納都用這個數字
const dLabel = d => d < .5 ? '剛剛' : d < FULL - .5 ? Math.max(1, Math.round(d)) + '\u00a0天' : '1\u00a0個月';
// 看起來乾不乾淨：整顆擦完，或根本還沒變舊。跟核心用同一條線（0.05），不能拿舊度去乘，不然剛放幾天的球沒擦完就會說亮了
const isLit = (hist, p) => p >= 1 || ageCurve(sumOf(hist)) <= .05;
const stage = (hist, p) => { const d = dirtOf(hist, p), h = hist.reduce((a, x) => x.days >= a.days ? x : a), a = ageCurve(d * FULL); return isLit(hist, p) ? '亮著' : envOf(h.env).stages[a < .30 ? 0 : a < .55 ? 1 : a < .84 ? 2 : 3] + `\u00a0${Math.max(1, Math.round(d * 100))}%`; };
// 真的放了幾天：從放進來那天算起，照日曆換日。跟舊度、清潔無關
const sinceOf = b => Math.max(0, Math.round((new Date().setHours(0, 0, 0, 0) - new Date(b.made).setHours(0, 0, 0, 0)) / DAY));
const stageName = (hist, p) => stage(hist, p).split('\u00a0')[0];
const dirtNow = b => dirtOf(live(b), maskProg(maskNow(b)));
const describe = (b, p) => `${b.empty ? '空的，' : b.sample ? '示範，' : b.from ? b.from + '分享的，' : ''}${nameOf(b.hist.at(-1).env)}，${stage(live(b), p)}`;
const toDays = v => (v / 1000) ** 1.5 * FULL, toR = d => (Math.min(FULL, d) / FULL) ** (1 / 1.5) * 1000;
function save() { if (guest || !cur) return; dirty = true; clearTimeout(saveT); saveT = setTimeout(saveNow, 900); }
const pull = () => { if (!cur || !kit || !HOME.includes(mode)) return; const b = kit.balls[0]; cur.q = [...b.q]; cur.p = [...b.p]; if (prog < 1) prog = kit.progress(); cur.mask = prog > .002 && prog < 1 ? kit.mask : null; };
async function saveNow() { clearTimeout(saveT); if (gone || !dirty || !cur || guest) return; dirty = false; pull(); tick(); const { p, ...o } = cur; if (sync.foreign) { gone = true; await sync.keepFor(o); location.reload(); return; } await store.put(o); sync.soon(); }

// 開著的時候也會繼續變舊
function tick() { if (!cur || !kit || mode === 'inside') return; const d = away(cur); if (d < .0007) return; const h0 = cur.hist; cur.last = Date.now(); cur.hist = grow(h0, d); if (!HOME.includes(mode)) { cur.mask = cur.mask && wearMask(cur.mask, h0, d); return; } if (prog >= 1) { if (dirtOf(cur.hist, 0) > .015) { prog = 0; kit.age(ageCurve(cur.hist.at(-1).days)); } } else if (cur.mask || prog > 0) { { const k = keepOf(h0, kit.progress(), d); kit.regrow(m => fade(m, k, d)); } prog = kit.progress(); } kit.set({ ball: skinOf(cur.hist) }); }

/* ---------- 場景切換 ---------- */
const img = {}; for (const k of ['aux', 'rust', 'rust_h', 'snow', 'snow_h', 'salt', 'salt_h', 'sand', 'sand_h', 'ivy', 'ivy_h']) img['skin_' + k] = asset(`assets/skin_${k}.webp`); for (const e of IDS) img[e + '_panoin'] = asset(`assets/${e}_panoin.webp`); for (const e of [...IDS, 'room', 'gray', ...ENVS.flatMap(e => e.store ? [e.store.id] : [])]) for (const [k, x] of [['amb', 'webp'], ['alb', 'webp'], ['nrm', 'webp'], ['ind', 'webp'], ['pano', 'webp'], ['z', 'bin'], ['sdf', 'bin'], ['cast', 'bin']]) img[e + '_' + k] = asset(`assets/${e}_${k}.${x}`);
// 還沒做收納空間的場景，球就直接堆在場景裡
async function go(m, msg, calm = 220) { busy = true; const e = m === 'room' && at !== 'all' && at !== HOLD && envOf(at), to = m !== 'room' ? m : at === HOLD ? HOLD : e ? e.store?.id || e.id : m; kit.opt.pile = m === 'room'; const t = setTimeout(() => { $('loadmsg').textContent = msg || '正在走過去'; $('load').classList.remove('off'); }, calm); try { await kit.go(to); mode = m; cleaning = false; } catch (e) { console.error(e); toast('場景沒有載入成功，請確認網路後再試一次'); } finally { clearTimeout(t); $('load').classList.add('off'); busy = false; } view(); }
const ballOpt = b => ({ name: b.name, seed: seedOf(b.id), ...skinOf(b.hist), ...(b.q ? { q: b.q } : {}), ...(b.p ? { p: b.p } : {}) });
function stageBall(b) { cur = b; b.mask = maskNow(b); b.hist = live(b); b.last = Date.now(); prog = maskProg(b.mask); dirty = false; return { ball: ballOpt(b), mask: b.mask, home: homeOf(b) }; }
async function openBall(b, out) { await saveNow(); if (out) await sendOff(); const o = stageBall(b); kit.set({ ...o, ball: null }); kit.opt.ball = o.ball; await go(o.home, '', out ? 4000 : 220); audio.env(soundOf(b)); if (out) await arrive(); }
// 拿出來是一趟傳送：球掉進一扇光之門，門開著等場景載入，再從另一頭被吐出來。黑洞只留給刪除。點一下可以加快；關掉動態效果的手機會直接換過去
const within = (p, ms) => { let t; return Promise.race([p, new Promise(r => { t = setTimeout(r, ms); })]).finally(() => clearTimeout(t)); };
async function sendOff() { busy = true; document.body.classList.add('suck'); audio.warp(); navigator.vibrate?.(14); try { await within(kit.send(sel), 9000); } catch (e) { console.error(e); } }
async function arrive() { busy = true; try { audio.pop(); await within(kit.arrive(), 9000); } finally { document.body.classList.remove('suck'); busy = false; syncNav(); } }
function view() {
  const inn = mode === 'inside', room = mode === 'room'; $('inside').hidden = !inn; $('shelf').hidden = !room; $('top').hidden = inn || room || cleaning; $('topNav').hidden = !!guest; $('panel').hidden = inn || room || !!guest; $('guestBar').hidden = inn || room || cleaning || !guest; $('clean').hidden = !cleaning; const held = isHeld(cur); for (const i of ['bClean', 'bEnter', 'gClean', 'gIn', 'bSend']) $(i).hidden = held; $('bKey').hidden = $('gKey').hidden = !held; $('rDays').disabled = held; if (cur) $('bKey').textContent = $('gKey').textContent = '解鎖它的場景後才能打開'; if (cleaning) $('panel').hidden = true; if (cur?.empty) $('bClean').hidden = true; if (inn || room) hint(''); ui(); syncNav(); bareUI();
}
/* 收起介面：只留場景和球，右下角可以叫回來。會記住。清潔、看別人的球、空的球時照常顯示 */
let bare = false; try { bare = localStorage.getItem('ml_bare') === '1'; } catch { }
function bareUI() { const off = bare && !guest && !cleaning && !cur?.empty && (HOME.includes(mode) || mode === 'room' && sel < 0); document.body.classList.toggle('bare', off); document.body.classList.toggle('full', off || mode === 'inside'); $('bareBar').hidden = !off; }
const setBare = v => { bare = v; try { localStorage.setItem('ml_bare', v ? '1' : '0'); } catch { } bareUI(); if (v) hint(''); };
document.querySelectorAll('.tuck').forEach(b => b.onclick = () => { setBare(true); if (mode === 'room') { kit.unpick(); pickShelf(-1); } $('bShow').focus({ preventScroll: true }); }); $('bShow').onclick = () => setBare(false);
/* 全螢幕：iPhone 的瀏覽器不支援網頁全螢幕，就不顯示 */
const fsOk = !!document.fullscreenEnabled; $('fsRow').hidden = $('bFull').hidden = !fsOk;
const fsUI = () => { const on = !!document.fullscreenElement; $('setFull').classList.toggle('on', on); $('setFull').setAttribute('aria-checked', on); $('bFull').setAttribute('aria-label', on ? '離開全螢幕' : '全螢幕'); $('bFull').classList.toggle('on', on); };
const fsGo = async () => { try { if (document.fullscreenElement) await document.exitFullscreen(); else { $('dSet').close(); await document.documentElement.requestFullscreen({ navigationUI: 'hide' }); } } catch { toast('這個瀏覽器不能切換全螢幕'); } };
$('setFull').onclick = $('bFull').onclick = fsGo; document.addEventListener('fullscreenchange', fsUI); fsUI();
/* 清潔：球停在畫面中央，球上摸是清潔，球外拖曳是旋轉 */
let cleaning = false;
const glowUI = () => { const b = $('setGlow'); b.className = pref.glow ? 'sw on' : 'sw'; b.setAttribute('aria-checked', pref.glow); };
const ecoUI = () => { const b = $('setEco'); b.className = pref.eco ? 'sw on' : 'sw'; b.setAttribute('aria-checked', pref.eco); };
$('setEco').onclick = () => { pref.eco = !pref.eco; kit.eco(pref.eco); ecoUI(); };
// 有視窗蓋在上面時，後面的 3D 先停在最後一格；關掉就繼續
const hush = () => kit?.hush(!!document.querySelector('dialog[open]')); new MutationObserver(hush).observe(document.body, { attributes: true, attributeFilter: ['open'], subtree: true });
$('setGlow').onclick = () => { pref.glow = kit.opt.glow = !pref.glow; glowUI(); };
function setClean(v) { if (v && isHeld(cur)) return needKey(cur); if (busy || cleaning === v || !HOME.includes(mode)) return; cleaning = v; left = ''; snap = null; kit.clean(v); hint(''); if (!v) { pull(); save(); } view(); }
$('bClean').onclick = $('gClean').onclick = () => setClean(true); $('cleanEnd').onclick = () => setClean(false); $('bKey').onclick = $('gKey').onclick = () => needKey(cur);
/* 走進球裡 */
let urls = [];
const kindOf = f => { const t = f.type || '', n = f.name || ''; return t.startsWith('audio') || /\.(m4a|mp3|wav|aac|ogg|opus|flac|amr)$/i.test(n) ? 'audio' : t.startsWith('video') || /\.(mp4|mov|webm|m4v)$/i.test(n) ? 'video' : 'image'; };
/* 聲音：放成一卷錄音帶。先算出波形 */
async function peaksOf(blob, n = 56) { const out = new Array(n).fill(.25); try { const C = new (window.OfflineAudioContext || window.webkitOfflineAudioContext)(1, 1, 22050), b = await C.decodeAudioData(await blob.arrayBuffer()), d = b.getChannelData(0), k = Math.floor(d.length / n); let top = 1e-4; for (let i = 0; i < n; i++) { let m = 0; for (let j = 0; j < k; j += 8) m += d[i * k + j] ** 2; out[i] = Math.sqrt(m / (k / 8)); top = Math.max(top, out[i]); } return out.map(x => x / top); } catch { return out.map((_, i) => .25 + .2 * Math.sin(i * 1.7) ** 2); } }
const audioOf = f => new Promise(ok => { const url = URL.createObjectURL(f); urls.push(url); const el = new Audio(), T = setTimeout(() => ok(null), 8000); el.loop = true; el.preload = 'auto'; el.onloadedmetadata = async () => { clearTimeout(T); ok({ audio: el, peaks: await peaksOf(f) }); }; el.onerror = () => { clearTimeout(T); ok(null); }; el.src = url; });
/* 只有打開的那張會出聲，從頭播、聲音漸漸進來；放回去或走出來就關掉。沒打開時最多兩支影片無聲播放，省電 */
let fadeT = 0, shown = -1;
function mix(i = -1) {
  shown = i; clearInterval(fadeT); const a = i >= 0 ? sounds[i] : null; audio.duck(!!a); let quiet = 0;
  for (const x of sounds) if (x && x !== a) { x.el.muted = true; if (x.k === 'video' && i < 0 && quiet++ < 2) x.el.play().catch(() => { }); else x.el.pause(); }
  if (!a) return; const el = a.el, t0 = performance.now(); try { el.currentTime = 0; } catch { } el.volume = 0; el.muted = !audio.on; el.play().catch(() => { el.muted = true; el.play().catch(() => { }); });
  fadeT = setInterval(() => { const v = Math.min(1, Math.max(0, (performance.now() - t0 - 350) / 600)); el.volume = v; if (v >= 1) clearInterval(fadeT); }, 40);
}
function silence() { clearInterval(fadeT); shown = -1; for (const x of sounds) if (x) { x.el.muted = true; x.el.pause(); } audio.duck(false); }
document.addEventListener('visibilitychange', () => { if (mode === 'inside') { if (document.hidden) for (const x of sounds) x?.el.pause(); else mix(shown); } });
// 閃卡：後端在照片或影片存上去時抽，這裡只負責顯示。新種類往後加
const FOIL = ['', '虹彩', '星砂', '窗花', '水波', '金箔']; let shine = [], tryK = 0;
const tip = i => { $('inTip').textContent = i >= 0 ? (shine[i] ? `閃卡・${FOIL[shine[i]] || '新的亮膜'}　` : '') + '再點一下翻面，點旁邊放回去' : '點卡片打開看，轉到後面看卡背'; $('bFoil').hidden = !(i >= 0 && sync.user?.admin && sounds[i]?.k !== 'audio' && i < shine.length); };
$('bFoil').onclick = () => { const i = kit.opened; if (i < 0) return; tryK = (tryK + 1) % FOIL.length; kit.foil(i, tryK); $('inTip').textContent = tryK ? `預覽・${FOIL[tryK]}` : '預覽・一般卡片'; };
const foilsOf = b => Object.entries(sync.foils(b.id)).filter(([i, k]) => k && b.medias?.[i]);
const cardsOf = () => balls.flatMap(b => foilsOf(b).map(([i, k]) => ({ k, ball: b, file: b.medias[i], dirt: dirtNow(b) })));
function foilUI() { const n = `${new Set(cardsOf().map(c => c.k)).size}/${FOIL.length - 1}`; $('foilN').textContent = `${n} 種`; }
// 收集櫃：管理員每一種都多一張預設圖片的樣張，不算進收集數
let fromSet = false; function openCase(set) { fromSet = set; kit.motion().catch(() => { }); /* iPhone 要在點擊時才能問 */ if (set) $('dSet').close(); kit.nap(true); cabinet.open({ names: FOIL, cards: [...cardsOf(), ...sync.user?.admin ? FOIL.slice(1).map((_, i) => ({ k: i + 1, sample: 1, file: asset('assets/photo.webp') })) : []], tilt: () => kit.lean, see: async b => { fromSet = false; $('dFoil').close(); if (busy) return; if (mode !== 'room') pull(); await openBall(b); } }); }
const lockable = ENVS.filter(e => e.lock); let lockMoved = false;
function lockUI() { const s = shut(); $('lockList').replaceChildren(...lockable.map(e => { const d = document.createElement('div'), n = document.createElement('b'), t = document.createElement('span'), b = document.createElement('button'), off = s.includes(e.id); d.className = 'lockRow'; n.textContent = e.name; t.textContent = off ? '上鎖中' : '已打開'; b.type = 'button'; b.dataset.id = e.id; b.textContent = off ? '解鎖' : '上鎖'; b.setAttribute('aria-label', `${b.textContent}${e.name}`); d.append(n, t, b); return d; })); $('lockNone').disabled = !s.length; $('lockAll').disabled = s.length === lockable.length; }
function setShut(a, back) { if (!sync.user?.admin) return; try { localStorage.ml_shut = JSON.stringify(a); } catch { toast('這個瀏覽器記不住設定'); return; } for (const e of lockable) if (sync.fog.includes(e.id)) sync.cleared(e.id); readOpen(); sceneUI(); lockUI(); lockMoved = true; if (back) $('lockList').querySelector(`[data-id="${back}"]`)?.focus({ preventScroll: true }); }
$('lockList').onclick = e => { const id = e.target.dataset?.id; if (!id) return; const s = shut(); setShut(s.includes(id) ? s.filter(x => x !== id) : [...s, id], id); };
$('lockNone').onclick = () => setShut([]); $('lockAll').onclick = () => setShut(lockable.map(e => e.id));
$('dSet').addEventListener('close', () => { if (!lockMoved) return; lockMoved = false; (async () => { for (let i = 0; i < 40 && busy; i++) await new Promise(r => setTimeout(r, 250)); if (mode === 'room') { pose = null; await openShelf(); } else if (mode !== 'inside' && !guest && cur && homeOf(cur) !== mode) await openBall(cur); else if (mode !== 'inside') view(); })(); });
$('setFog').onclick = () => { $('dSet').close(); openLock('snow', true); };
// 成就：進度都在這一頁
// 新手成就：第一次做到就記下來。讀進來的舊紀錄安靜補上，不跳通知
const FIRST = { memory: '放進第一段回憶', enter: '走進球裡', media: '放進照片、影片或聲音', fav: '加入我的最愛', share: '分享一段回憶', shine: '擦亮一顆球' };
function achieve(k) { if (guest || !sync.first(k)) return; const say = (n = 0) => { if ($('toast').classList.contains('on') && n < 20) return setTimeout(say, 400, n + 1); toast(`成就達成：${FIRST[k]}`); }; setTimeout(say, 600); }
function pastFirsts() { const L = balls.filter(b => !b.empty && !b.sample); for (const [k, f] of [['memory', b => !b.gift], ['media', b => b.medias?.length], ['fav', b => b.star], ['share', b => b.sent?.length], ['shine', b => b.polish > 0]]) if (L.some(f)) sync.first(k); }
let fromSet2 = false; function openAwards(set) { fromSet2 = set; if (set) $('dSet').close(); const u = noServer ? null : sync.unlock; pastFirsts(); awards.open({ first: FIRST, did: sync.firsts, tell: toast, need: id => u?.need[id] || [1, 1], open: id => isOpen(id, opened), ready: id => sync.fog.includes(id), look: id => { fromSet2 = false; openLock(id); }, cards: () => { fromSet2 = false; openCase(false); }, foils: new Set(cardsOf().map(c => c.k)).size, kinds: FOIL.length - 1 }); }
$('bAward').onclick = () => openAwards(false); $('bSet2').onclick = () => { if (!busy) $('bSet').onclick(); }; $('setAward').onclick = () => openAwards(true); $('dAward').addEventListener('close', () => { if (fromSet2) { fromSet2 = false; $('bSet').onclick(); } });
$('bCase').onclick = () => openCase(false); $('setCase').onclick = () => openCase(true); $('bSet3').onclick = () => { fromSet = true; $('dFoil').close(); }; $('dFoil').addEventListener('close', () => { cabinet.close(); kit.nap(false); if (fromSet) { fromSet = false; $('bSet').onclick(); } });
function gotFoil(id, k, i) { const b = balls.find(x => x.id === id); if (!b) return; if (mode === 'inside' && cur === b && i < shine.length) { shine[i] = k; kit.foil(i, k); } audio.chime(); navigator.vibrate?.([12, 60, 12]); toast(`是閃卡！「${b.name}」裡多了一張${FOIL[k] || '新的亮膜'}`); }
let sounds = [];
const mediaOf = f => typeof f !== 'string' && kindOf(f) === 'audio' ? audioOf(f) : new Promise(ok => {   const url = typeof f === 'string' ? f : URL.createObjectURL(f), vid = typeof f !== 'string' && kindOf(f) === 'video'; if (typeof f !== 'string') urls.push(url); const el = document.createElement(vid ? 'video' : 'img'), end = o => ok(o), T = setTimeout(() => end(null), 8000); if (vid) { el.loop = true; el.playsInline = true; el.muted = true; el.preload = 'auto'; el.onloadeddata = () => { clearTimeout(T); end({ src: el, w: el.videoWidth, h: el.videoHeight, video: 1 }); }; } else el.onload = () => { clearTimeout(T); end({ src: el, w: el.naturalWidth, h: el.naturalHeight }); }; el.onerror = () => { clearTimeout(T); end(null); }; el.src = url; });
async function enter() {
  if (busy || !cur || cleaning || mode === 'inside' || mode === 'room') return; if (isHeld(cur)) return needKey(cur); if (cur.empty) { openNew(); return; } if (parcels.has(cur.id) && !await parcel(cur)) return; busy = true; pull(); await saveNow(); const src = PHOTO[cur.id] ? [PHOTO[cur.id]] : cur.medias.slice(0, FILES), md = Promise.all(src.map(mediaOf)), d = dirtOf(cur.hist, prog); audio.chime(); hint('');
  await new Promise(r => kit.enter(r)); achieve('enter'); const media = (await md).map((m, i) => m && { ...m, fit: PHOTO[cur.id] || m.audio ? 0 : nearFit(m.w, m.h), foil: m.audio || PHOTO[cur.id] ? 0 : sync.foils(cur.id)[i] || 0 }).filter(Boolean); shine = media.map(m => m.foil); tryK = 0; sounds = media.map(m => m.audio ? { k: 'audio', el: m.audio } : m.video ? { k: 'video', el: m.src } : null);
  kit.set({ memory: { title: cur.name, text: cur.text, date: (cur.date || '').replace(/-/g, '.'), from: cur.from, media }, dirt: d, home: cur.hist.at(-1).env });
  mix(); tip(-1);
  $('inText').textContent = [cur.name, cur.text, cur.date, cur.from].filter(Boolean).join('，'); $('inState').textContent = d > .04 ? `還沒清乾淨，雜訊\u00a0${Math.max(1, Math.round(d * 100))}%` : ''; await go('inside', '正在走進去');
}
async function leave() { if (busy) return; silence(); sounds = []; const o = { ball: ballOpt(cur), mask: prog >= 1 ? null : cur.mask, home: homeOf(cur) }; kit.opt.ball = o.ball; kit.opt.mask = o.mask; const fx = kit.keepIn(); if (fx) { document.body.classList.add('suck'); audio.exit(); navigator.vibrate?.(10); } await go(o.home, '', fx ? 4000 : 220); if (fx) { busy = true; try { await within(kit.surface(), 5000); } finally { document.body.classList.remove('suck'); busy = false; syncNav(); } } urls.forEach(u => URL.revokeObjectURL(u)); urls = []; }
$('bOut').onclick = leave; $('bEnter').onclick = $('gIn').onclick = enter;
/* 摸到完全乾淨 */
function polished() { prog = 1; cur.polish++; achieve('shine'); cur.hist = [{ env: cur.hist.at(-1).env, days: 0 }]; cur.mask = null; cur.last = Date.now(); audio.chime(); setTimeout(() => { setClean(false); hint('亮了，輕點球走進去'); }, 1700); save(); ui(); }
const groundOf = () => mode !== 'room' ? mode : at === 'all' ? 'room' : at === HOLD ? HOLD : at; // 碰撞聲跟著場景走，倉庫和單顆用同一種；聲音在 js/hits.js
function onKit(ev, v, w) {
  if (ev === 'done') polished(); else if (ev === 'clean') { if (v < 1) { prog = v; save(); ui(); } } else if (ev === 'rub') { rubV = Math.max(rubV, v); hint(''); } else if (ev === 'left') { left = v; ui(); } else if (ev === 'enter') enter(); else if (ev === 'open') { mix(v); tip(v); } else if (ev === 'flip') audio.thud(4, 'card'); else if (ev === 'poke') audio.poke(v); else if (ev === 'pick') pickShelf(v); else if (ev === 'rest') save(); else if (ev === 'land' || ev === 'hit') { { const g = groundOf(); audio.thud(v, w && (g === 'room' || g === HOLD) ? 'ball' : g); } if (v > 4) navigator.vibrate?.(12); } else if (ev === 'throw' || ev === 'grab') { hint(''); save(); } else if (ev === 'hold') { navigator.vibrate?.(18); hint('往下拖拉近，往上拖推遠'); } else if (ev === 'put') { hint(''); save(); } else if (ev === 'fail') fail(); else if (ev === 'lost') lostView(); else if (ev === 'back') { clearTimeout(lostT); $('load').classList.add('off'); } else if (ev === 'stuck') again();
}

/* ---------- 介面 ---------- */
let at = 'all', hintT; function hint(t) { const h = $('hint'); clearTimeout(hintT); if (t) { h.textContent = t; h.hidden = false; h.style.opacity = 1; hintT = setTimeout(() => h.style.opacity = 0, 7000); } else h.style.opacity = 0; }
let toastT; $('toast').popover = 'manual'; // 放到最上層，視窗開著時也看得到
function toast(t) { const e = $('toast'); hint(''); e.textContent = t; try { if (e.matches(':popover-open')) e.hidePopover(); e.showPopover?.(); } catch { } requestAnimationFrame(() => e.classList.add('on')); clearTimeout(toastT); toastT = setTimeout(() => { e.classList.remove('on'); toastT = setTimeout(() => { try { e.hidePopover?.(); } catch { } }, 350); }, 2800); }
const isFog = e => sync.fog.includes(e.id), chip = e => isOpen(e.id, opened) ? `<button data-p="${e.id}">${e.name}<small></small></button>` : `<button class="locked${isFog(e) ? ' ready' : ''}" type="button" data-lock="${e.id}">未知<small>${isFog(e) ? '擦開它' : '未解鎖'}</small></button>`;
function sceneUI() { // 數字只代表放了幾顆，沒解鎖的不顯示數字；進度在成就頁
  $('places').innerHTML = `<button data-p="all">我的最愛<small></small></button><button data-p="${HOLD}" id="pHold" hidden>寄放<small></small></button>` + ENVS.map(chip).join('');
  $('nEnv').innerHTML = ENVS.map(e => !isOpen(e.id, opened) ? `<button type="button" class="locked" data-need="${e.id}"><i class="unknown" aria-hidden="true">？</i><span>未知<small>未解鎖</small></span></button>` : `<label><input type="radio" name="env" value="${e.id}"><img src="${asset(`assets/thumb/${e.id}.webp`)}" alt="" loading="lazy"><span>${e.name}<small></small></span></label>`).join('');
} sceneUI(); const placeStrip = strip($('places')), envStrip = strip($('nEnv'));
addEventListener('click', e => { const t = e.target.closest?.('[data-lock]')?.dataset.lock, n = e.target.closest?.('[data-need]')?.dataset.need; if (t && !busy) openLock(t); if (n) toast(sync.fog.includes(n) ? '先到「所有回憶」把霧擦開' : `${envOf(n).lock}，就會打開`); });
let tod = null; const nowTod = () => { const d = new Date(); return d.getHours() + d.getMinutes() / 60; };
const LEFT = { f: '快好了，發亮的地方再摸一摸', l: '還有一塊在右後方，從球外往左拖', r: '還有一塊在左後方，從球外往右拖', d: '還有一塊在上面後方，從球外往下拖', u: '還有一塊在底下，從球外往上拖' }; let left = '';
function ui() {
  if (!cur) return; const dirt = dirtOf(cur.hist, prog), nothing = isLit(cur.hist, prog), pc = nothing ? 0 : Math.max(1, Math.round(dirt * 100)), place = nameOf(cur.hist.at(-1).env), since = sinceOf(cur);
  $('ballT').textContent = $('cleanT').textContent = cur.name; $('state').textContent = [guest ? '' : place, cur.empty ? '還沒有回憶' : cur.from ? cur.from + '分享的' : '', cur.empty || guest ? '' : since ? `放了\u00a0${since}\u00a0天` : '今天放的'].filter(Boolean).join('　');
  $('stageT').textContent = cur.empty ? '乾淨透亮，等一段回憶' : nothing ? '擦亮了，可以走進去看' : stageName(cur.hist, prog); $('oldN').textContent = nothing ? '' : `${guest || !shineTag(cur) ? '' : shineTag(cur) + '　'}舊\u00a0${pc}%`; $('oldP').value = pc; const rest = nothing ? 0 : Math.max(1, Math.ceil((1 - prog) * 100)); $('cleanP').value = rest; $('cleanL').hidden = nothing; $('cleanN').textContent = nothing ? '亮了' : rest + '%'; $('cleanEnd').textContent = nothing ? '完成' : '先這樣';
  $('bEnter').textContent = cur.empty ? '添加回憶' : '回憶'; for (const [c, e] of [['bClean', 'bEnter'], ['gClean', 'gIn']]) { $(c).className = nothing ? 'line' : 'gold'; $(e).className = nothing ? 'gold' : 'line'; } // 一次只有一顆主要的按鈕：髒的時候是清潔，亮了就換成回憶
  $('cleanTip').textContent = nothing ? '已經很亮了，在球外拖曳可以旋轉' : LEFT[left] || '在球上摸是清潔，在球外拖曳是旋轉';
  const old = dirtOf(cur.hist, prog) * FULL; if (!snap) $('rDays').value = toR(old); $('oDays').textContent = dLabel(old); $('rDays').setAttribute('aria-valuetext', dLabel(old)); const t = tod ?? nowTod(), m = Math.round(t * 60) % 1440; $('rTod').value = t; $('oTod').textContent = tod == null ? '現在' : `${String(m / 60 | 0).padStart(2, 0)}:${String(m % 60).padStart(2, 0)}`; $('bNow').disabled = tod == null; kit?.light(lightAt(t));
}
let snap = null; $('rDays').oninput = e => { if (busy || !canTime()) return; if (!snap) { pull(); snap = cur.hist.map(h => ({ ...h, days: h.days * (prog >= 1 ? 0 : 1 - prog) })); } const d = toDays(+e.target.value), t = sumOf(snap); cur.hist = d >= t ? grow(snap, d - t) : shrink(snap, t - d); cur.mask = null; prog = 0; kit.age(ageCurve(cur.hist.at(-1).days)); kit.set({ ball: skinOf(cur.hist) }); cur.last = Date.now(); save(); ui(); }; $('rDays').onchange = $('rDays').onpointerup = $('rDays').onpointercancel = $('rDays').onblur = $('rDays').ontouchend = () => { if (snap) { snap = null; ui(); } }; // 有些手機放手時不會通知 change
$('rTod').oninput = e => { if (!canTime()) return; tod = Math.min(23.95, +e.target.value); ui(); }; $('oTod').onclick = $('bNow').onclick = e => { e.preventDefault(); if (tod == null) return; tod = null; ui(); toast('回到現在的時間'); };
const foldTime = f => { $('panel').classList.toggle('fold', f); $('bFold').textContent = f ? '調整時間' : '收起時間'; $('bFold').setAttribute('aria-expanded', !f); try { localStorage.setItem('ml_fold', f ? '1' : '0'); } catch { } }; // 打開時先收起其他列，才不會擋到球
$('bFold').onclick = () => foldTime(!$('panel').classList.contains('fold')); { let f = '1'; try { f = localStorage.getItem('ml_fold') ?? '1'; } catch { } foldTime(f !== '0'); }
$('bSound').onclick = () => { audio.start(envOf(cur.hist.at(-1).env)); const on = audio.toggle(); $('bSound').setAttribute('aria-pressed', on); toast(on ? '聲音打開了' : '聲音關掉了'); };
/* 設定：定位重設、動作感應。網頁只用得到動作感應器，不需要 GPS、相機或麥克風 */
const pref = { get sense() { try { return localStorage.getItem('ml_sense') !== '0'; } catch { return true; } }, get glow() { try { return localStorage.getItem('ml_glow') !== '0'; } catch { return true; } }, get eco() { try { return localStorage.getItem('ml_eco') === '1'; } catch { return false; } }, set eco(v) { try { localStorage.setItem('ml_eco', v ? '1' : '0'); } catch { } }, set glow(v) { try { localStorage.setItem('ml_glow', v ? '1' : '0'); } catch { } }, set sense(v) { try { localStorage.setItem('ml_sense', v ? '1' : '0'); } catch { } }, memName: '', get name() { try { return localStorage.getItem('ml_name') || this.memName; } catch { return this.memName; } }, set name(v) { this.memName = v; try { localStorage.setItem('ml_name', v); } catch { } } };
/* 音量：環境聲和音效分開調 */
for (const [id, k, d] of [['volAmb', 'amb', 40], ['volFx', 'fx', 50]]) {
  const el = $(id), out = $(id + 'N'), show = () => { out.textContent = el.value === '0' ? '靜音' : el.value + '%'; el.setAttribute('aria-valuetext', out.textContent); audio.volume(k, +el.value); }; let v = null; try { v = localStorage.getItem('ml_' + id); } catch { } el.value = v ?? d; show();
  el.oninput = () => { if (!audio.on) $('bSound').onclick(); show(); }; el.onchange = () => { try { localStorage.setItem('ml_' + id, el.value); } catch { } if (k === 'fx') audio.thud(6, 'city'); };
}
/* 備份與還原 */
$('bakSave').onclick = async () => {
  if (/\bLine\//.test(navigator.userAgent)) { toast('LINE 裡面不能下載檔案，請用瀏覽器打開再備份'); return; }
  pull(); await saveNow(); const { n, file } = pack(balls, pref.name); if (!n) { toast('還沒有回憶可以備份'); return; }
  const a = document.createElement('a'), u = URL.createObjectURL(file), d = new Date(); a.href = u; a.download = `拭光備份-${d.getFullYear()}${String(d.getMonth() + 1).padStart(2, 0)}${String(d.getDate()).padStart(2, 0)}.moliang`; a.click(); setTimeout(() => URL.revokeObjectURL(u), 60000); $('dSet').close(); toast(`備份了 ${n} 顆，請到下載項目確認檔案`);
};
$('bakLoad').onclick = () => $('bakFile').click();
$('bakFile').onchange = async e => {
  const f = e.target.files[0]; e.target.value = ''; if (!f || busy) return; pull(); await saveNow(); let d = null; try { d = await unpack(f, IDS); } catch { } if (!d) { $('dSet').close(); toast('這不是《拭光》的備份檔，或檔案不完整'); return; }
  let add = 0, same = 0, fail = 0; for (const b of d.balls) { const old = balls.find(x => x.id === b.id); if (old && old.last >= b.last) { same++; continue; } if (!await store.put(b)) { fail++; continue; } balls = old ? balls.map(x => x === old ? b : x) : [...balls, b]; add++; }
  if (balls.some(b => !b.empty)) dropEmpty(); if (!pref.name && d.name) pref.name = d.name; balls.sort((a, b) => a.made - b.made); keepSafe(); $('dSet').close(); dirty = false; if (add) await openBall(balls.at(-1));
  toast(fail ? `還原了 ${add} 顆，有 ${fail} 顆存不下，請清出手機空間再試一次` : `還原了 ${add} 顆${same ? `，${same} 顆已經是最新的` : ''}${d.lost ? `，${d.lost} 個項目損壞，已略過` : ''}`);
};
/* ---------- 帳號：一定要登入才能玩。只有後端還沒設定好（404 或 backend_off）時才放行，不然沒有人進得來 ---------- */
const WHO = { google: 'Google', line: 'LINE', apple: 'Apple' }, IN_APP = /\bLine\/|FBAN|FBAV|Instagram/i.test(navigator.userAgent); let ways = [], sureOf = '';
const wayList = () => IN_APP ? ways.filter(w => w !== 'google') : ways, wayBtn = (w, mode, t) => `<button type="button" data-way="${w}" data-mode="${mode}">${t} ${WHO[w]}${mode === 'login' ? ' 登入' : ''}</button>`;
const SAY = { saving: '正在存到雲端', saved: '全部存好了', offline: '現在連不上，恢復連線後會自動存', too_many: '帳號已滿 200 顆，新的球只留在這台裝置', local_full: '這台裝置的空間不夠，有些回憶沒有載下來', slow_down: '操作太頻繁，稍後會自動再存', quota: '有照片或影片超過 100 MB 的容量，只留在這台裝置', too_large: '有檔案超過 20 MB，只留在這台裝置', site_full: '雲端暫時停止收檔案，照片和影片只留在這台裝置' }; let said = '';
function accountUI() {
  const u = sync.user; $('setAcc').hidden = !ways.length && !noServer; if (!ways.length) { $('accN').textContent = '登入和登出還沒開通。現在回憶只存在這支手機的瀏覽器裡，清掉瀏覽資料就會不見，請先用下面的「另存一份」保存。'; $('accB').innerHTML = ''; return; } $('hWays').innerHTML = [...wayList()].sort((a, b) => (b === 'line') - (a === 'line')).map(w => wayBtn(w, 'login', '用')).join('');
  $('accN').textContent = u ? `${u.admin ? '你是管理員。' : ''}已用 ${u.providers.map(p => WHO[p]).join('、')} 登入。${SAY[said] || '有些變更還沒存上去，稍後會再試'}${said === 'saved' && sync.left ? '，但' + (SAY[sync.left] || '有檔案的格式雲端不收，只留在這台裝置') : ''}。` : (sync.expired ? '登入已經過期，請再登入一次。' : '登入後，回憶會加密存到雲端，換手機也找得回來。') + (IN_APP && ways.includes('google') ? '要用 Google 登入，請改用手機的瀏覽器開啟。' : '');
  $('accB').innerHTML = u ? '<button type="button" data-acc="out">登出</button><button type="button" data-acc="others">登出其他裝置</button>' + wayList().filter(w => !u.providers.includes(w)).map(w => wayBtn(w, 'link', '連結')).join('') + '<button type="button" data-acc="id">複製玩家編號</button><button type="button" data-acc="gone">刪除帳號</button>' : wayList().map(w => wayBtn(w, 'login', '用')).join('');
}
async function refresh(ids) { // 別台裝置改過的球換成新的；正在玩的那顆等回到場景才換
  const fresh = (await store.all()).map(migrate), on = cur; balls = [...fresh, ...balls.filter(b => b.empty && !fresh.length)]; if (!balls.length) balls = [emptyBall()]; if (balls.some(b => !b.empty)) dropEmpty(); const now = balls.find(b => b.id === on?.id); if (now && !ids.has(now.id)) { balls = balls.map(b => b === now ? on : b); return; }
  if (guest) return; for (let i = 0; i < 40 && (busy || mode === 'inside' || cleaning || dlg()); i++) await new Promise(r => setTimeout(r, 1500)); dirty = false; if (cur !== on) return; if (mode === 'room') { cur = now || balls.at(-1); openShelf(); } else openBall(now || balls.at(-1));
}
addEventListener('click', async e => {
  const w = e.target.dataset?.way, a = e.target.dataset?.acc; if (!w && !a) return; const bad = x => toast(x.status === 429 ? '試太多次了，請等一分鐘' : '沒有成功，請確認網路後再試一次');
  if (w) { await saveNow(); api.login(w, e.target.dataset.mode).catch(bad); return; }
  try {
    if (a === 'id') { try { await navigator.clipboard.writeText(sync.user.id); toast('複製好了'); } catch { toast(sync.user.id); } }
    if (a === 'others') { await api.others(); toast('其他裝置都登出了'); }
    if (a === 'out') { await saveNow(); await sync.run(); const n = await sync.unsaved(); if (n && sureOf !== 'out') { sureOf = 'out'; toast(`還有 ${n} 項沒存上去，登出會不見。確定就再按一次登出`); return; } await api.logout(); gone = true; await sync.leave(); startOver(); }
    if (a === 'gone') { if (sureOf !== 'gone') { sureOf = 'gone'; e.target.textContent = '確定刪除，雲端的回憶全部消失'; return; } await api.destroy(); gone = true; await sync.leave(); startOver(); }
  } catch (x) { if (x.message === 'confirm_first') { toast('為了安全，請再登入一次'); api.login(sync.user.providers[0], 'confirm').catch(bad); } else bad(x); }
});
const BACK = { linked: '連結好了，之後兩種方式都能登入', taken: '這個帳號已經連到別的玩家', confirmed: '確認好了，五分鐘內可以到設定刪除帳號', cancelled: '沒有登入', failed: '登入沒有成功，請再試一次' };
// 登入頁的短片：只有要登入的人才下載。播得起來才蓋上去並讓 3D 休息，播不了或要求減少動態時就看原本的場景
const film = $('lgFilm'), WIDE = matchMedia('(orientation:landscape) and (min-width:560px)');
function intro() {
  if (matchMedia('(prefers-reduced-motion:reduce)').matches || navigator.connection?.saveData) return;
  const src = asset(`assets/intro/${WIDE.matches ? 'l' : 'p'}.${film.canPlayType('video/webm; codecs="vp9"') ? 'webm' : 'mp4'}`); if (film.dataset.at === src) return; film.dataset.at = src; film.hidden = false; film.muted = true; const go = u => { if (film.dataset.at !== src) return; film.src = u; film.play().catch(() => { }); };
  if ('GestureEvent' in window) fetch(src).then(r => r.ok ? r.blob() : Promise.reject()).then(b => go(URL.createObjectURL(b))).catch(() => { }); else go(src); // Safari 只播能分段下載的影片，網站主機不支援，所以先整支抓下來
}
film.addEventListener('playing', () => { film.classList.add('on'); setTimeout(() => $('dLogin').open && film.classList.contains('on') && kit?.nap(true), 900); }); film.addEventListener('error', () => { film.classList.remove('on'); film.hidden = true; kit?.nap(false); });
WIDE.addEventListener('change', () => { if ($('dLogin').open) intro(); }); document.addEventListener('visibilitychange', () => { if ($('dLogin').open && !film.hidden) document.hidden ? film.pause() : film.play().catch(() => { }); });
function gate(msg, retry) { $('lgErr').textContent = msg; $('lgRetry').hidden = !retry; $('lgApp').hidden = !(IN_APP && ways.includes('google')); if ($('dHello').open) $('dHello').close(); document.querySelectorAll('dialog[open]').forEach(d => d.id !== 'dLogin' && d.close()); if (!$('dLogin').open) $('dLogin').showModal(); intro(); syncNav(); }
$('dLogin').addEventListener('cancel', e => e.preventDefault()); $('dLogin').addEventListener('close', () => $('dLogin').showModal()); $('lgRetry').onclick = () => location.reload();
// 調時間只給管理員。是不是管理員由後端判斷，這裡只決定要不要顯示；後端還沒開放時沒有帳號可分，先都看得到
const canTime = () => noServer || !!sync.user?.admin, roleUI = () => { $('times').hidden = !canTime(); $('fogAdmin').hidden = !sync.user?.admin; if (sync.user?.admin) lockUI(); if (!canTime()) { tod = null; snap = null; } };
const startOver = () => { gone = true; try { localStorage.removeItem('ml_name'); } catch { } location.reload(); }; // 換人或登出：名字也不留給下一位
async function account() {
  let back = new URLSearchParams(location.search).get('login'); if (back) history.replaceState(history.state, '', location.pathname + location.hash); try { back ||= sessionStorage.getItem('ml_login'); sessionStorage.removeItem('ml_login'); } catch { }
  let r = null, off = false; try { r = await sync.begin({ changed: refresh, foil: gotFoil, unlock: gotUnlock, other: async () => { await saveNow(); gone = true; location.reload(); }, status(s) { said = s; accountUI(); if (!sync.user && sync.expired) gate('登入已經過期，請再登入一次。'); } }); } catch (e) { off = e.status === 404 || e.message === 'backend_off'; }
  if (r?.switched) { startOver(); return new Promise(() => { }); } ways = r?.providers || []; noServer = off || (!!r && !ways.length); roleUI(); accountUI(); readOpen(); sceneUI(); if (off || (r && !ways.length)) return; if (!r && sync.known) { said = 'offline'; return; } // 登入過、只是斷線：先用手機裡的
  if (!r) return gate('連不上伺服器，請檢查網路後再試一次。', true); if (BACK[back]) toast(BACK[back]); const u = sync.user; if (!u) return gate(back === 'failed' || back === 'cancelled' ? BACK[back] : sync.expired ? '登入已經過期，請再登入一次。' : '');
  if (u.name) { pref.name = u.name; $('setNameN').textContent = $('sFrom').value = u.name; if ($('dHello').open) $('dHello').close(); } else if (pref.name) api.rename(pref.name).catch(() => { });
  const n = await sync.toAsk(); sync.answer(true).then(ok => { if (ok && n) toast(`手機裡的 ${n} 顆球已經存進帳號`); });
}
document.addEventListener('visibilitychange', () => { if (!document.hidden) sync.soon(600); }); addEventListener('online', () => sync.soon(600));
/* 舊網址的搬家提示 */
if (NEW_HOME && location.hostname.endsWith('.github.io')) { $('moveGo').href = NEW_HOME; $('move').hidden = false; $('moveNo').onclick = () => { $('move').hidden = true; }; }
/* 第一次進來先取名字。沒有帳號，名字只存在這台裝置，分享時當作署名 */
let afterHello = null;
function hello(then) { if (pref.name || guest || $('dLogin').open) return false; afterHello = then || (() => cur.empty && openNew()); $('hName').value = ''; $('hNo').hidden = true; $('hYes').textContent = '開始'; $('dHello').showModal(); return true; }
$('dHello').addEventListener('cancel', e => { if (!pref.name) e.preventDefault(); }); $('dHello').addEventListener('close', () => { if (!pref.name && !guest && !$('dLogin').open) $('dHello').showModal(); });
$('fHello').onsubmit = e => { e.preventDefault(); const n = $('hName').value.trim(); if (!n) { $('hName').value = ''; $('hName').reportValidity(); return; } pref.name = n; $('sFrom').value = n; $('setNameN').textContent = n; if (sync.user) api.rename(n).catch(() => { }); $('dHello').close(); const f = afterHello; afterHello = null; f?.(); };
$('setName').onclick = () => { $('dSet').close(); afterHello = () => toast('改好了'); $('hName').value = pref.name; $('hNo').hidden = false; $('hYes').textContent = '改名'; $('dHello').showModal(); };
// 請瀏覽器不要在空間不足時清掉回憶
const keepSafe = () => { navigator.storage?.persist?.().catch(() => { }); };
// 分享連結讀完就從網址列拿掉，免得回憶留在網址裡；還沒收下前重新整理仍然看得到
const inbox = { read() { let h = location.hash; if (h.includes('MOLIANG1.')) { try { sessionStorage.setItem('ml_in', h); history.replaceState(history.state, '', location.pathname + location.search); } catch { } } else try { h = sessionStorage.getItem('ml_in') || ''; } catch { } return h; }, clear() { try { sessionStorage.removeItem('ml_in'); } catch { } } };
let senseT, senseBlock = false;
const iOS = /iPhone|iPad/.test(navigator.userAgent) || (/Mac/.test(navigator.userAgent) && navigator.maxTouchPoints > 1);
function senseUI(wait) {
  const s = kit.sensor, b = $('setSense'), has = typeof DeviceMotionEvent !== 'undefined' && isSecureContext, live = s.on && s.seen;
  const [t, n] = !has ? ['不支援', '這個瀏覽器讀不到動作感應器。'] : live ? ['關掉', '已開啟。搖一搖或傾斜手機，球會跟著滾。'] : !s.on ? ['開啟', '已關閉。手機怎麼動，球都不會滾。'] : wait ? ['等一下', '正在等感應器回應。']
    : senseBlock === 'none' ? ['再試一次', '已經允許，但沒收到訊號。這台裝置可能沒有動作感應器。'] : senseBlock ? ['再試一次', iOS ? '被拒絕了。請完全關掉這個網頁再打開，重新按允許。' : '被瀏覽器擋住了。點網址列左邊的圖示，進入權限，把「動作感應器」打開，再重新整理。'] : ['授權', '還沒收到訊號。按授權，讓網頁讀取手機的搖晃和傾斜。'];
  if (b.textContent !== t) b.textContent = t; if ($('setSenseN').textContent !== n) $('setSenseN').textContent = n; b.className = live ? 'sw on' : has && !s.on ? 'sw' : has ? 'gold' : ''; if (live || (has && !s.on)) { b.setAttribute('role', 'switch'); b.setAttribute('aria-checked', live); } else { b.removeAttribute('role'); b.removeAttribute('aria-checked'); } b.disabled = !has || !!wait; $('level').hidden = !live;
  if (live) { const d = $('level').firstElementChild.style; d.setProperty('--x', s.tilt[0]); d.setProperty('--y', -s.tilt[1]); }
}
let senseWait = false;
$('bSet').onclick = () => { senseUI(); foilUI(); glowUI(); ecoUI(); $('setNameN').textContent = pref.name; $('dSet').showModal(); clearInterval(senseT); senseT = setInterval(() => $('dSet').open ? senseUI(senseWait) : clearInterval(senseT), 80); };
$('setPos').onclick = () => { kit.recenter(); $('dSet').close(); save(); toast('定位重設好了'); };
$('setSense').onclick = async () => {
  if (kit.sensor.on && kit.sensor.seen) { pref.sense = false; kit.sense(false); senseUI(); return; }
  pref.sense = true; kit.sense(true); senseBlock = false; const r = await kit.motion(); let q = ''; try { q = (await navigator.permissions.query({ name: 'accelerometer' })).state; } catch { }
  if (r !== 'granted' || q === 'denied') senseBlock = true; else if (!kit.sensor.seen) { senseWait = true; senseUI(true); await new Promise(f => setTimeout(f, 1500)); senseWait = false; if (!kit.sensor.seen) senseBlock = 'none'; } senseUI();
};
document.querySelectorAll('[data-close]').forEach(b => b.onclick = () => b.closest('dialog').close());
$('bName').onclick = () => { $('mName').value = cur.name; $('dName').showModal(); }; $('fName').onsubmit = e => { e.preventDefault(); const n = $('mName').value.trim(); if (!n) return; cur.name = n; kit.set({ ball: { name: n } }); $('dName').close(); save(); audio.thud(6, 'plate'); };

/* 添加回憶 */
let picked = []; const openNew = () => { const I = [...document.querySelectorAll('#nEnv input')], was = I.find(i => i.checked)?.value; for (const i of I) { i.disabled = isFull(i.value); i.checked = false; i.parentElement.querySelector('small').textContent = `${countIn(i.value)}/${ROOM}`; }
  const ok = I.filter(i => !i.disabled); if (!ok.length) return toast(`每個空間最多 ${ROOM} 顆，都滿了。先到所有回憶裡刪掉一顆`); (ok.find(i => mode === 'room' && i.value === at) || ok.find(i => i.value === was) || ok[0]).checked = true; if (cur?.empty && cur.name !== '空的球' && !$('nName').value) $('nName').value = cur.name; setStep(1); plate(); $('dNew').showModal(); }; $('bNew').onclick = openNew;
/* 三步：寫下、附檔案和日期、選地方。名牌邊打邊看 */
let step = 1; const TITLE = ['寫下這段回憶', '加上照片和日期', '放在哪裡'], plate = () => { const n = $('nName').value.trim(); $('nPlate').firstElementChild.textContent = n || '名牌預覽'; $('nPlate').classList.toggle('blank', !n); for (const [i, c, m] of [['nName', 'nNameC', 8], ['nText', 'nTextC', 100]]) { const k = $(i).value.length; $(c).textContent = `${k}/${m}`; $(c).classList.toggle('full', k >= m); } };
function setStep(n) { step = n; for (const i of $('nEnv').querySelectorAll('img')) i.loading = 'eager'; /* 選場景的圖等真的要新增時才下載 */ for (const d of document.querySelectorAll('[data-step]')) d.hidden = +d.dataset.step !== n; $('nStep').textContent = `第 ${n} 步，共 3 步`; $('dNewT').textContent = TITLE[n - 1]; $('nPrev').textContent = n === 1 ? '再想想' : '上一步'; $('nNext').hidden = n === 3; $('nGo').hidden = n !== 3; document.querySelector('.steps').scrollTop = 0; if (n === 3) envStrip.show(document.querySelector('#nEnv :checked')?.parentElement, true); }
function next() { if (step === 1) for (const i of ['nName', 'nText']) if (!$(i).value.trim()) { $(i).value = ''; $(i).setCustomValidity(i === 'nName' ? '先在名牌上寫幾個字' : '留一句話給以後的自己'); $(i).reportValidity(); return false; } if (step === 2 && !readDate()) { toast('日期請選完年、月、日，或三個都留空'); return false; } if (step < 3) { setStep(step + 1); $('dNewT').focus({ preventScroll: true }); } return true; }
$('nNext').onclick = next; $('nPrev').onclick = () => step === 1 ? $('dNew').close() : setStep(step - 1); $('nName').oninput = () => { $('nName').setCustomValidity(''); plate(); }; $('nText').oninput = () => { $('nText').setCustomValidity(''); plate(); }; $('nName').onkeydown = e => { if (e.key === 'Enter' && !e.isComposing) { e.preventDefault(); $('nText').focus(); } };
const opts = (el, t, a, b, d) => { const was = el.value, L = [`<option value="">${t}</option>`]; for (let i = a; i !== b + d; i += d) L.push(`<option value="${i}">${i} ${t}</option>`); el.innerHTML = L.join(''); el.value = was; if (el.selectedIndex < 0) el.value = ''; };
opts($('nY'), '年', new Date().getFullYear(), 1920, -1); opts($('nM'), '月', 1, 12, 1); const dayList = () => opts($('nD'), '日', 1, new Date(+$('nY').value || 2000, +$('nM').value || 1, 0).getDate(), 1); dayList(); $('nY').onchange = $('nM').onchange = dayList;
let when = ''; function readDate() { const [y, m, d] = ['nY', 'nM', 'nD'].map(i => $(i).value), n = [y, m, d].filter(Boolean).length; when = n === 3 ? `${y}-${m.padStart(2, 0)}-${d.padStart(2, 0)}` : ''; return n === 0 || n === 3; }
/* 鍵盤：輸入欄一律放在畫面上半部，鍵盤蓋住下面空的地方，什麼都不搬。有些瀏覽器會連網頁一起縮短，所以打字時先記住原本的高度，後面的場景就不會跟著跳 */
const typing = e => !!e?.matches?.('textarea,input:not([type=range],[type=radio],[type=file])'), H = v => document.body.style.setProperty('--H', v); let wide = innerWidth;
addEventListener('focusin', e => { if (typing(e.target) && !document.body.style.getPropertyValue('--H')) H(innerHeight + 'px'); });
const letGo = () => setTimeout(() => { if (typing(document.activeElement)) return; document.body.style.removeProperty('--H'); if (scrollY || document.body.scrollTop) { scrollTo(0, 0); document.body.scrollTop = 0; } }, 450); // 鍵盤收起後，把被推上去的頁面放回來
addEventListener('focusout', letGo); document.addEventListener('close', letGo, true); document.addEventListener('visibilitychange', letGo);
addEventListener('resize', () => { if (wide !== innerWidth) { wide = innerWidth; document.body.style.removeProperty('--H'); } });
const probe = f => new Promise(r => { const v = document.createElement('video'), u = URL.createObjectURL(f), end = x => { URL.revokeObjectURL(u); r(x); }; v.preload = 'metadata'; v.onloadedmetadata = () => end([v.duration, v.videoWidth, v.videoHeight]); v.onerror = () => end([-1]); v.src = u; setTimeout(() => end([0]), 6000); });
/* 附加檔案：可以分好幾次加，合計五個；有一個不行，其他的照樣留著 */
// 卡片形狀自動挑最接近原本的：16:9 或 3:2，直的或橫的。原檔不裁，卡片顯示中間那塊
const FITS = [16 / 9, 9 / 16, 3 / 2, 2 / 3], nearFit = (w, h) => FITS.reduce((a, f) => Math.abs(Math.log(f * h / w)) < Math.abs(Math.log(a * h / w)) ? f : a), about = new WeakMap(); // about：每個檔案的長度、大小和形狀，給清單顯示
const MB = 1048576, sizeOf = n => n < MB ? Math.max(1, Math.round(n / 1024)) + ' KB' : (n / MB).toFixed(n < 10 * MB ? 1 : 0) + ' MB', LONG = { video: 15, audio: 60 }, BIG = 20 * MB; // 和後端的單檔上限一樣
let thumbs = []; const KIND = { image: '照片', video: '影片', audio: '聲音' };
function filesUI(note) {
  thumbs.forEach(u => URL.revokeObjectURL(u)); thumbs = []; const L = $('nList'); L.textContent = ''; L.hidden = !picked.length;
  picked.forEach((f, i) => { const k = kindOf(f), li = document.createElement('li'), t = document.createElement(k === 'image' ? 'img' : k === 'video' ? 'video' : 'span'), n = document.createElement('span'), x = document.createElement('button'); if (k !== 'audio') { const u = URL.createObjectURL(f); thumbs.push(u); if (k === 'video') { t.muted = t.playsInline = true; t.preload = 'auto'; t.src = u + '#t=0.1'; } else { t.src = u; t.alt = ''; } } else t.textContent = '♪'; t.className = 'th'; { const a = about.get(f) || {}; n.innerHTML = `${KIND[k]}<small>${[a.sec ? Math.max(1, Math.round(a.sec)) + ' 秒' : '', sizeOf(f.size)].filter(Boolean).join('・')}</small>`; if (a.fit) { t.style.aspectRatio = a.fit; t.style.width = a.fit > 1 ? '56px' : 'auto'; t.style.height = a.fit > 1 ? 'auto' : '56px'; } } x.type = 'button'; x.textContent = '移除'; x.setAttribute('aria-label', `移除第 ${i + 1} 個，${KIND[k]}`); x.onclick = () => { picked.splice(i, 1); filesUI(); }; li.append(t, n, x); L.append(li); });
  const left = FILES - picked.length; $('nAdd').hidden = !left; $('nAddT').textContent = picked.length ? `再加一個（還能加 ${left} 個）` : '加照片、影片或聲音'; $('nNote').textContent = note || ''; $('nNote').classList.toggle('bad', !!note);
}
async function readFile(f) {
  const kd = kindOf(f);
  if (kd !== 'image') { const n = KIND[kd], max = LONG[kd]; if (f.size > BIG) throw `有一個${n}是 ${sizeOf(f.size)}，超過 20 MB，沒有加入。${kd === 'video' ? '可以先剪短，或改用較低的畫質。' : ''}`; const [d, w, h] = await probe(f); if (d < 0) throw `有一個${n}無法播放，沒有加入。`; if (d > max + .9 && isFinite(d)) throw `有一個${n}長 ${Math.round(d)} 秒，超過 ${max} 秒，沒有加入。`; const out = kd === 'audio' && !f.type.startsWith('audio') ? new File([f], f.name, { type: 'audio/mp4' }) : f; about.set(out, { sec: isFinite(d) ? d : 0, fit: kd === 'video' && w ? nearFit(w, h) : 0 }); return out; }
  try { const b = await createImageBitmap(f), s = Math.min(1, 1280 / Math.max(b.width, b.height)), c = document.createElement('canvas'); c.width = b.width * s; c.height = b.height * s; c.getContext('2d').drawImage(b, 0, 0, c.width, c.height); const out = await new Promise((ok, no) => c.toBlob(x => x ? ok(x) : no(0), 'image/jpeg', .86)); about.set(out, { fit: nearFit(c.width, c.height) }); return out; } catch { throw '有一張照片無法讀取，沒有加入。'; }
}
$('nMedia').onchange = async e => {
  const fs = [...e.target.files]; e.target.value = ''; if (!fs.length) return; const list = picked, go = $('nGo'); go.disabled = true; $('nMedia').disabled = true; $('nNote').textContent = '讀取中'; let note = '';
  try { for (const f of fs) { if (list.length >= FILES) { note = `一顆球最多放 ${FILES} 個，多的沒有加入。`; break; } try { list.push(await readFile(f)); } catch (x) { note = typeof x === 'string' ? x : '有一個檔案無法讀取，沒有加入。'; } } } finally { go.disabled = $('nMedia').disabled = false; } filesUI(note);
};
$('fNew').onsubmit = async e => { e.preventDefault(); const text = $('nText').value.trim(), name = $('nName').value.trim(); if (!text || !name) { setStep(1); next(); return; } if (!readDate()) { setStep(2); next(); return; } const to = new FormData(e.target).get('env'); if (!to || isFull(to)) return toast('這個空間滿了，換一個'); const b = fresh({ name, text, date: when, medias: picked, hist: [{ env: new FormData(e.target).get('env'), days: 0 }] }); balls.push(b); const ok = await store.put({ ...b }); sync.soon(800); if (cur?.empty) dirty = false; dropEmpty(); keepSafe(); $('dNew').close(); e.target.reset(); picked = []; filesUI(); dayList(); guest = null; await openBall(b); audio.start(envOf(b.hist[0].env)); audio.chime(); toast(ok ? '放進去了。它會從今天開始慢慢變舊' : '放進去了，但這個瀏覽器無法長期保存'); achieve('memory'); if (b.medias.length) achieve('media'); };

/* 分享回憶：就是它現在的樣子，天數、材質、清到哪裡都一樣 */
const packMask = m => { if (!m) return ''; const o = new Uint8Array(256); let any = 0; for (let j = 0; j < 16; j++) for (let i = 0; i < 32; i++) { let s = 0; for (let y = 0; y < 8; y += 2) for (let x = 0; x < 8; x += 2) s += m[(j * 8 + y) * 256 + i * 8 + x]; const v = Math.round(s / 16 / 17), k = j * 32 + i; any |= v; o[k >> 1] |= k & 1 ? v : v << 4; } return any ? btoa(String.fromCharCode(...o)) : ''; };
const openMask = t => { if (!t) return null; try { const s = atob(t); if (s.length !== 256) return null; const g = (i, j) => { i = (i + 32) % 32; j = clamp(j, 0, 15); const k = j * 32 + i, b = s.charCodeAt(k >> 1); return (k & 1 ? b & 15 : b >> 4) * 17; }, m = new Uint8Array(MASK); for (let y = 0; y < 128; y++) for (let x = 0; x < 256; x++) { const u = (x + .5) / 8 - .5, v = (y + .5) / 8 - .5, i = Math.floor(u), j = Math.floor(v), a = u - i, b = v - j; m[y * 256 + x] = (g(i, j) * (1 - a) + g(i + 1, j) * a) * (1 - b) + (g(i, j + 1) * (1 - a) + g(i + 1, j + 1) * a) * b; } return m; } catch { return null; } };
// 照片、影片、聲音放不進連結，改放一把鑰匙。視窗一開就先準備好，按下分享時才能馬上叫出手機的分享選單
let shareKey = '', prep = 0; const whatIn = l => Object.entries(KIND).map(([k, t]) => [l.filter(f => kindOf(f) === k).length, (k === 'image' ? '張' : '段') + t]).filter(x => x[0]).map(x => x.join(' ')).join('、'), inside = b => b.medias.length ? `裡面有 ${whatIn(b.medias)}` : '有人分享了一段記憶給你';
async function prepare() {
  const b = cur, me = ++prep, list = b.sample ? [] : b.medias.slice(0, FILES), say = (t, wait, bad) => { $('sWith').textContent = t; $('sCopy').disabled = !!wait; $('sAgain').hidden = !bad; $('sCopy').hidden = !!bad; }; shareKey = '';
  if (!list.length) return say('名牌和文字會一起送過去。'); const what = whatIn(list); if (!sync.user && !sync.known) return say('登入後才能連照片、影片和聲音一起送，現在只會送名牌和文字。');
  say(`正在準備 ${what}`, true); try { await saveNow(); const r = await sync.share(b); if (me !== prep) return; shareKey = r.t; say(`名牌、文字和 ${what}會一起送過去，對方要在 30 天內打開。` + (r.left ? `有 ${r.left} 個檔案沒能存上雲端，這次不會送。` : '')); } catch (e) { console.error(e); if (me === prep) say(`${what}還沒準備好，請確認網路再試一次。`, true, true); }
}
$('sAgain').onclick = prepare;
const giftOf = () => ({ n: cur.name, t: cur.text.slice(0, 100), f: $('sFrom').value.trim(), h: cur.hist.map(h => [h.env, Math.round(h.days * 10) / 10]), m: packMask(cur.mask), ...shareKey ? { k: shareKey } : {} });
const readGift = t => { const g = decodeGift(String(t).replace(/^#/, ''), [...IDS, 'window']); if (g) g.h = g.h.map(h => ({ ...h, env: envId(h.env) })); return g; };
$('bSend').onclick = () => { if (cur.empty) { toast('這顆還是空的，先添加回憶'); return; } pull(); $('sFrom').value ||= pref.name; const h = cur.hist.at(-1); $('sText').textContent = cur.name; $('sAge').textContent = `對方會收到它現在的樣子：${prog >= 1 ? '亮著的' : `${envOf(h.env).name}，${stage(cur.hist, prog)}`}。`; $('sOut').hidden = true; $('sLog').textContent = cur.sent.length ? '送出紀錄：' + cur.sent.map(s => new Date(s).toLocaleDateString('zh-TW')).join('、') : ''; prepare(); $('dSend').showModal(); };
$('fSend').onsubmit = async e => {
  e.preventDefault(); if ($('sCopy').disabled) return; const url = location.href.split('#')[0] + '#' + encodeGift(giftOf()), text = '有人分享了一段記憶給你', sent = () => { if (!cur.sample) { cur.sent.push(Date.now()); save(); achieve('share'); } };
  if (navigator.share) try { await navigator.share({ title: '拭光 Shiguang', text, url }); sent(); $('dSend').close(); return; } catch (x) { if (x.name === 'AbortError') return; }
  const msg = text + '\n' + url, o = $('sOut'); o.value = msg; o.hidden = false; let ok = true; try { await navigator.clipboard.writeText(msg); } catch { ok = false; o.focus(); o.select(); } sent(); toast(ok ? '這個瀏覽器沒有分享選單，已經複製好，貼給對方就可以' : '請長按下方文字複製'); };
$('sPrev').onclick = () => { const g = readGift(encodeGift(giftOf())); $('dSend').close(); receive(g, cur); };
const giftBall = g => fresh({ id: 'g' + uid(), name: g.n || '未命名', text: g.t, from: g.f, hist: settle(g.h), mask: openMask(g.m), gift: 1 });
function asGuest(b, preview) { guest = { ball: b, preview }; $('gKeep').hidden = $('gBack').hidden = !!preview; $('gEnd').hidden = !preview; }
const gotIt = g => balls.find(b => b.gift && b.name === (g.n || '未命名') && (b.text || '') === (g.t || '') && (b.from || '') === (g.f || '')); // 同一段分享再打開一次，看原本那顆，不要變兩顆
// 收到的照片、影片、聲音：球先出現，檔案在後面下載。要走進去或收下時還沒好，就等它
const parcels = new Map(), lostParts = new Set(); function fetchParcel(b, k) {
  const P = { k }; parcels.set(b.id, P); P.p = (async () => { const { media } = await api.shared(k), fs = []; for (const m of media.slice(0, FILES)) fs.push(new File([await api.sharedFile(k, m.id)], 'm', { type: m.type })); b.medias = fs; b.src = { t: k, ids: media.map(m => m.id) }; if (fs.length && guest?.ball === b && !cleaning) hint(inside(b)); })(); P.p.catch(() => { P.bad = true; });
}
async function parcel(b) { // 好了回 true；網路斷了回 false，下次再按會重新下載
  let P = parcels.get(b.id); if (!P) return true; if (P.bad) { fetchParcel(b, P.k); P = parcels.get(b.id); } const was = busy; busy = true; const t = setTimeout(() => { $('loadmsg').textContent = '正在拿照片和影片'; $('load').classList.remove('off'); }, 220);
  try { await P.p; parcels.delete(b.id); return true; } catch (e) { if (e.message === 'share_gone') { parcels.delete(b.id); lostParts.add(b.id); toast('照片和影片已經拿不到了，只留下文字'); return true; } toast('照片和影片還沒下載完，請確認網路再試一次'); return false; } finally { clearTimeout(t); $('load').classList.add('off'); busy = was; }
}
async function refill(b, g) { // 以前只收到文字的同一段回憶，對方這次連照片一起送：補進原本那顆
  if (!g.k || b.medias?.length) return toast('這段記憶已經收下了'); fetchParcel(b, g.k); if (!await parcel(b) || !b.medias.length) return; await store.put({ ...b }); sync.soon(800); toast(`補上了 ${whatIn(b.medias)}`);
}
async function receive(g, preview) { await saveNow(); const own = !preview && gotIt(g); if (own) { inbox.clear(); guest = null; await openBall(own); await refill(own, g); return; } const b = giftBall(g); if (preview) b.medias = [...preview.medias]; else if (g.k) fetchParcel(b, g.k); asGuest(b, preview); await openBall(b); hint(inside(b)); }
async function endGuest(to) { guest = null; await openBall(to); }
const keep = async () => { const b = guest.ball, h = homeOf(b); if (isFull(h)) { toast(`${h === HOLD ? '寄放的空間' : envOf(h).name}已經有 ${ROOM} 顆，放不下了。先刪掉一顆再收`); return null; } if (!await parcel(b) || guest?.ball !== b) return null; pull(); balls.push(b); dropEmpty(); keepSafe(); guest = null; inbox.clear(); dirty = true; await saveNow(); view(); return b; };
$('gEnd').onclick = () => endGuest(guest.preview); $('gKeep').onclick = async () => { const b = await keep(); if (b) hello() || toast(isHeld(b) ? '先放在寄放的空間。解鎖它的場景後就能打開' : lostParts.has(b.id) ? '收下了，但照片和影片已經拿不到，只有文字' : '收下了'); }; $('gBack').onclick = async () => { if (await keep()) hello(openNew) || openNew(); };
/* 共享記憶：貼上以後先認出是誰的哪一段，再決定要不要打開 */
let found = null; function look(t, sure) { found = readGift(t); $('gAsk').hidden = !!found; $('gFound').hidden = $('gOpen').hidden = !found; $('gErr').textContent = !found && sure ? '這裡面沒有記憶。請確認複製的是朋友傳來的整則訊息。' : ''; if (!found) return; const h = found.h.at(-1); $('gFrom').textContent = found.f ? `${found.f}分享了一段記憶給你` : '有人分享了一段記憶給你'; $('gName').textContent = found.n || '未命名'; $('gState').textContent = `來自${nameOf(h.env)}`; $('gOpen').focus({ preventScroll: true }); }
$('bGet').onclick = () => { $('gCode').value = ''; look(''); $('gPaste').hidden = !navigator.clipboard?.readText; $('dGet').showModal(); };
$('gPaste').onclick = async () => { try { look(await navigator.clipboard.readText(), true); } catch { $('gErr').textContent = '手機沒有允許讀取剪貼簿。請長按下面的格子，選「貼上」。'; } };
$('gCode').oninput = () => look($('gCode').value, $('gCode').value.length > 40);
$('fGet').onsubmit = e => { e.preventDefault(); if (!found) look($('gCode').value, true); if (!found) return; const g = found; $('dGet').close(); receive(g, null); };

const gl = $('gl');

/* ---------- 收納：每個場景只放自己的球；「我的最愛」（at 是 all）放加了星號的球，最多十顆 ---------- */
const SIDE = matchMedia('(orientation:landscape) and (min-width:560px)'); SIDE.addEventListener('change', () => kit?.floor(SIDE.matches ? 14 : 92));
let page = 0, list = [], sel = -1, pose = null; // pose：刪掉一顆後，其他的球留在原位
const inPlace = p => balls.filter(b => !b.empty && (p === 'all' ? b.star : homeOf(b) === (p === HOLD ? HOLD : p)));
// 收起來：球沉進光之門，鏡頭跟著穿進收藏的地方，球再落回它的位置
async function stow() {
  if (busy || cleaning || mode === 'inside' || mode === 'room') return; const b = cur, fx = !matchMedia('(prefers-reduced-motion:reduce)').matches; if (!fx) return openShelf(homeOf(b)); pull(); await saveNow();
  busy = true; document.body.classList.add('suck'); audio.stow(); navigator.vibrate?.(14); try { await within(kit.send(0, 1.45), 9000); } catch (e) { console.error(e); } busy = false;
  try { await openShelf(homeOf(b), 4000); busy = true; await within(kit.arrive(list.indexOf(b)), 9000); } finally { document.body.classList.remove('suck'); busy = false; syncNav(); }
}
async function openShelf(p, calm) {
  if (busy) return; if (mode !== 'room') { pull(); await saveNow(); } if (p && p !== at) { at = p; page = 0; } const all = inPlace(at).sort((a, b) => b.made - a.made), P = Math.max(1, Math.ceil(all.length / ROOM)), e = at === 'all' ? null : at === HOLD ? { name: '寄放的空間' } : envOf(at); $('pHold').hidden = !balls.some(b => !b.empty && isHeld(b)); page %= P; list = all.slice(page * ROOM, page * ROOM + ROOM); $('bPage').hidden = P < 2;
  kit.opt.floor = SIDE.matches ? 14 : 92; // 底部按鈕列佔掉的高度，球滾到它上緣為止
  kit.opt.shelf = list.map(b => { const s = skinOf(live(b), 1 - maskProg(maskNow(b))); return { name: b.name, seed: seedOf(b.id), ...s, ...pose?.get(b) }; }); pose = null; pickShelf(-1); for (const x of ['shelfT', 'today']) if (mode === 'room' && !matchMedia('(prefers-reduced-motion:reduce)').matches) $(x).animate([{ opacity: 0 }, { opacity: 1 }], 700); $('shelfT').textContent = e ? e.store?.name || e.name : '我的最愛'; foilUI(); $('today').textContent = at === HOLD ? '等你解鎖它們的場景' : all.length ? '點一顆看是誰，搖一搖會滾' : at === 'all' ? '點一顆球，加入最愛' : '這裡還沒有球';
  for (const b of $('places').children) { const on = b.dataset.p === at; b.setAttribute('aria-pressed', on); const n = b.dataset.p && inPlace(b.dataset.p).length, c = b.querySelector('small'); if (b.dataset.p) c.textContent = `${n}/${ROOM}`; if (on) placeStrip.show(b); } await go('room', e ? '正在走進' + (e.store?.name || e.name) : '正在打開房門', calm); audio.env(at === HOLD ? envOf('city') : e || soundOf(cur));
}
$('places').onclick = e => { const p = e.target.closest('button')?.dataset.p; if (p && p !== at) openShelf(p); };
function pickShelf(i) { sel = i; kit.floor(SIDE.matches ? 14 : list[i] ? 168 : 92); bareUI(); const b = list[i]; $('cardInfo').hidden = !b; $('cDel').hidden = true; $('cMore').setAttribute('aria-expanded', false); delete $('cDel').dataset.sure; $('cDel').textContent = '刪除這顆'; if (b) { starUI(b); const [y, m] = (b.date || '').split('-'); $('cName').textContent = b.name; $('cState').textContent = [y ? `${+y}\u00a0年\u00a0${+m}\u00a0月` : '', at === 'all' ? nameOf(b.hist[0].env) : '', b.from ? b.from + '分享的' : '', stageAge(b), shineTag(b), foilsOf(b).length ? `閃卡\u00a0×${foilsOf(b).length}` : ''].filter(Boolean).join('　'); } }
const starUI = b => { $('cStar').setAttribute('aria-pressed', !!b.star); $('cStar').lastElementChild.textContent = b.star ? '已加入最愛' : '加入最愛'; };
$('cStar').onclick = async () => { const b = list[sel]; if (!b || busy) return; const n = inPlace('all').length; if (!b.star && n >= ROOM) return toast(`最愛已經有 ${ROOM} 顆，先取消一顆再加`);
  b.star = b.star ? 0 : 1; starUI(b); if (b.star) achieve('fav'); $('places').querySelector('[data-p=all] small').textContent = `${inPlace('all').length}/${ROOM}`; if (sync.foreign) return saveNow(); const { p, ...o } = b; if (!await store.put(o)) toast('這台裝置的空間不夠，沒有存到'); else sync.soon(); }; // 在最愛裡取消時球先留著，按錯可以馬上加回來
const stageAge = b => { const d = dirtNow(b); return d < .015 ? '亮著' : `舊\u00a0${Math.max(1, Math.round(d * 100))}%`; };
$('cMore').onclick = () => { const h = $('cDel').hidden; $('cDel').hidden = !h; $('cMore').setAttribute('aria-expanded', h); delete $('cDel').dataset.sure; $('cDel').textContent = '刪除這顆'; };
/* toBall：沒有按鈕，手機返回鍵用 */ $('bShelf').onclick = stow; $('bPage').onclick = () => { page++; openShelf(); }; const toBall = () => openBall(balls.includes(cur) ? cur : balls.at(-1)); $('cOpen').onclick = () => { if (list[sel] && !busy) { list[sel].p = null; openBall(list[sel], true); } };
$('cDel').onclick = async () => { const b = list[sel]; if (!b || busy) return; if (!$('cDel').dataset.sure) { $('cDel').dataset.sure = 1; $('cDel').textContent = '確定刪除，無法復原'; return; } balls = balls.filter(q => q !== b); if (cur === b) { dirty = false; cur = balls.at(-1); } if (!balls.length) { balls = [emptyBall()]; cur = balls[0]; }
  const i = sel; busy = true; document.body.classList.add('suck'); let stop = 0; try { await store.del(b.id); sync.removed(b.id); audio.swallow(); navigator.vibrate?.([12, 90, 18, 70, 26, 60, 40]); await Promise.race([kit.swallow(i), new Promise(r => { stop = setTimeout(r, 15000); })]); } finally { clearTimeout(stop); document.body.classList.remove('suck'); busy = false; }
  pose = new Map(list.map((x, n) => [x, kit.balls[n]]).filter(([x, k]) => x !== b && k).map(([x, k]) => [x, { p: [...k.p], q: [...k.q], v: [0, 0, 0], keepQ: 1 }])); await openShelf(); toast(`「${b.name}」不見了`); };

/* ---------- 手機的返回鍵：一次退一層，退到底才問要不要離開 ----------
   歷史紀錄的深度 = 底層(0) + 主畫面(1) + 收納或球裡或清潔(+1) + 對話框(+1) */
let have = history.state?.ml ?? -1, armed = have > 0, skip = 0, popping = 0; if (have < 0) { history.replaceState({ ml: 0 }, ''); have = 0; }
const dlg = () => document.querySelector('dialog[open]'), want = () => !armed || $('dLogin').open || (!pref.name && $('dHello').open) ? 0 : 1 + (mode === 'inside' || mode === 'room' || cleaning ? 1 : 0) + (dlg() ? 1 : 0);
function syncNav() { if (busy || skip || popping || !$('leave').hidden) return; const w = want(); while (have < w) history.pushState({ ml: ++have }, ''); if (have > w) { skip = 1; const n = w - have; have = w; history.go(n); } }
addEventListener('popstate', async e => {
  if (e.state?.ml == null) return; if (skip) { skip = 0; have = e.state.ml; syncNav(); return; } have = e.state.ml; popping++; while (busy) await new Promise(r => setTimeout(r, 80)); popping--; // 動畫播到一半按返回：等播完再退一步，中間不補紀錄
  if (have >= want()) return; if (dlg()) dlg().close(); else if (cleaning) setClean(false); else if (mode === 'inside') await leave(); else if (mode === 'room') await toBall();
  if (have < 1) { armed = false; $('leave').hidden = false; $('leaveNo').focus(); } else syncNav();
});
new MutationObserver(syncNav).observe(document.body, { subtree: true, attributeFilter: ['open'] });
const arm = () => { if (!armed && $('leave').hidden) { armed = true; syncNav(); } }; addEventListener('click', arm); addEventListener('pointerup', arm);
$('leaveNo').onclick = () => { $('leave').hidden = true; arm(); };
$('leaveYes').onclick = () => { saveNow(); window.close(); setTimeout(() => history.back(), 120); setTimeout(() => { if (!document.hidden) { $('leave').hidden = true; toast('瀏覽器不讓網頁自己關閉，請直接關掉這個分頁'); } }, 900); };
addEventListener('hashchange', () => location.reload());

/* ---------- 開始 ---------- */
let rubV = 0; setInterval(() => { audio.rub(cur && envOf(cur.hist.at(-1).env), rubV); rubV *= .45; if (rubV < .02) rubV = 0; }, 100);
document.addEventListener('visibilitychange', () => { audio.hush(document.hidden); if (document.hidden) saveNow(); else if (cur) { tick(); ui(); } }); addEventListener('pagehide', saveNow); setInterval(() => { tick(); ui(); }, 60000);
addEventListener('pointerdown', () => cur && audio.start(envOf(cur.hist.at(-1).env)), { passive: true }); addEventListener('click', e => { if (pref.sense && !e.target.closest('#setSense')) kit?.motion(); }, { once: true });
// 手機把 3D 畫面的記憶體收走時（畫面會變白、左上角一個哭臉）：蓋住畫面、存好進度，核心會自己接回來；等太久才重新載入
let lostT = 0;
function lostView() { $('loadmsg').textContent = '正在把畫面接回來'; $('load').classList.remove('off'); dirty = dirty || !guest; saveNow(); clearTimeout(lostT); lostT = setTimeout(again, 6000); }
function again() { clearTimeout(lostT); if (document.hidden || document.querySelector('dialog[open]')) { lostT = setTimeout(again, 1500); return; } let n = 0; try { const [t, k] = JSON.parse(sessionStorage.ml_lost || '[0,0]'); n = Date.now() - t < 120000 ? k : 0; sessionStorage.ml_lost = JSON.stringify([Date.now(), n + 1]); } catch { n = 9; } if (n < 2) location.reload(); else $('loadmsg').textContent = '畫面暫時接不回來。先關掉幾個分頁，再重新整理。'; }
const fail = () => { $('load').classList.remove('off'); $('loadmsg').textContent = '這個瀏覽器無法顯示 3D 畫面，請換 Chrome 試試。'; };
if (!window.__gate) (async () => {
  await store.init(); balls = (await store.all()).map(migrate);
  balls = balls.filter(b => { const demo = SAMPLE[b.id] && b.name === SAMPLE[b.id]; if (demo) store.del(b.id); return !demo; }); if (!balls.length) balls = [emptyBall()]; // 舊版附的示範球收掉，改過名字的留著
  const own = balls.filter(b => !b.sample), due = own.filter(b => dirtNow(b) > .25).sort((a, b) => dirtNow(b) - dirtNow(a))[0], sent = readGift(inbox.read()), had = sent && gotIt(sent), g = had ? null : sent; let b = had || due || own.at(-1) || balls.at(-1); if (had) { inbox.clear(); setTimeout(() => refill(had, sent), 1500); } if (g) { b = giftBall(g); if (g.k) fetchParcel(b, g.k); asGuest(b, null); }
  const o = stageBall(b); await new Promise((ok, no) => { kit = window.MoliangKit.mount(gl, { mode: o.home, img, envs: window.MoliangEnvs, overlay: $('fx'), sense: pref.sense, glow: pref.glow, eco: pref.eco, ...o, on: (ev, v, w) => ev === 'ready' ? ok() : ev === 'fail' ? no(new Error('kit')) : onKit(ev, v, w) }); if (!kit) no(new Error('no webgl2')); }); hush();
  mode = o.home; view(); hint(g ? inside(b) : dirtOf(cur.hist, prog) > .1 ? '拖曳可以丟，按清潔擦亮它' : cur.empty ? '' : '輕點球走進去，拖曳可以抓起來丟'); await account(); pastFirsts(); hello(); window.__ok = true; window.__ml = { get kit() { return kit; }, get cur() { return cur; }, get mode() { return mode; }, get prog() { return prog; }, set tod(v) { tod = v; ui(); }, lock(id, why) { if (why) envOf(id).lock = why; opened = why ? opened.filter(x => x !== id) : [...opened, id]; sceneUI(); return openBall(cur); } }; $('load').classList.add('off');
})().catch(e => { console.error(e); fail(); });
