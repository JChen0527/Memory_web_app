// 閃卡收集櫃：一次看一張，拖曳或傾斜手機會轉動卡片。亮膜和球裡用的是同一份程式（MoliangKit.film）
const $ = id => document.getElementById(id), still = matchMedia('(prefers-reduced-motion:reduce)');
const VS = `#version 300 es
in vec2 p;out vec2 uv;void main(){uv=p*.5+.5;gl_Position=vec4(p,0.,1.);}`;
// hd：卡片半寬、半高，和球裡的卡片同一個尺度，花紋大小才會一樣
const FS = () => window.MoliangKit.film + `uniform sampler2D P;uniform vec2 hd,crop,tl;uniform float kind,shine,has;
void main(){vec2 q=(uv-.5)*2.*hd;vec2 a=abs(q)-hd+.05;float sd=length(max(a,0.))+min(max(a.x,a.y),0.)-.05,w=max(fwidth(sd),1e-4),bd=smoothstep(-.044-w,-.044+w,sd);
 vec3 c;if(has<.5){float g=vn(q*60.)*.5+vn(q*9.)*.5;c=vec3(.020,.052,.043)*(.8+.4*g);c=mix(c,vec3(.075,.13,.105),bd);}
 else{c=lin(texture(P,vec2(.5)+(vec2(uv.x,1.-uv.y)-.5)*crop).rgb);c=mix(c,film(kind,q,tl,max(0.,-sd-.05),c),shine);c=mix(c,mix(vec3(.80,.72,.58),mix(vec3(.62,.47,.22),vec3(1.05,.88,.56),.5+.5*sin(tl.x*9.+tl.y*6.+q.x*3.+q.y*4.)),shine*.75),bd);}
 float al=1.-smoothstep(-w,w*.5,sd);O=vec4(tone(c)*al,al);}`;
let gl, pr, U = {}, tex, raf = 0, last = 0, T = 0, names, tiltOf = () => null, onSee, all = [], kind = 1, idx = 0, src = null, url = '', live = 0, asp = 1.5, yaw = 0, pit = 0, drag = null, seen = 0;
const FITS = [16 / 9, 9 / 16, 3 / 2, 2 / 3], fitOf = r => FITS.reduce((a, f) => Math.abs(Math.log(f / r)) < Math.abs(Math.log(a / r)) ? f : a);
function init() {
  gl = $('fcCard').getContext('webgl2', { alpha: true, antialias: false }); if (!gl) return false; pr = gl.createProgram();
  for (const [t, s] of [[gl.VERTEX_SHADER, VS], [gl.FRAGMENT_SHADER, FS()]]) { const o = gl.createShader(t); gl.shaderSource(o, s); gl.compileShader(o); if (!gl.getShaderParameter(o, gl.COMPILE_STATUS)) console.error('cabinet', gl.getShaderInfoLog(o)); gl.attachShader(pr, o); }
  gl.linkProgram(pr); gl.useProgram(pr); for (const n of ['P', 'hd', 'crop', 'tl', 'kind', 'shine', 'has', 'T']) U[n] = gl.getUniformLocation(pr, n);
  gl.bindBuffer(gl.ARRAY_BUFFER, gl.createBuffer()); gl.bufferData(gl.ARRAY_BUFFER, new Float32Array([-1, -1, 3, -1, -1, 3]), gl.STATIC_DRAW); const a = gl.getAttribLocation(pr, 'p'); gl.enableVertexAttribArray(a); gl.vertexAttribPointer(a, 2, gl.FLOAT, false, 0, 0);
  tex = gl.createTexture(); gl.bindTexture(gl.TEXTURE_2D, tex); for (const [k, v] of [[gl.TEXTURE_WRAP_S, gl.CLAMP_TO_EDGE], [gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE], [gl.TEXTURE_MAG_FILTER, gl.LINEAR]]) gl.texParameteri(gl.TEXTURE_2D, k, v); return true;
}
const mine = () => all.filter(c => c.k === kind), upload = () => { gl.bindTexture(gl.TEXTURE_2D, tex); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MIN_FILTER, src.video ? gl.LINEAR : gl.LINEAR_MIPMAP_LINEAR); gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA, gl.RGBA, gl.UNSIGNED_BYTE, src.el); if (!src.video) gl.generateMipmap(gl.TEXTURE_2D); };
const drop = () => { if (src?.video) { src.el.pause(); src.el.removeAttribute('src'); src.el.load(); } src = null; if (url) URL.revokeObjectURL(url); url = ''; };
const open1 = f => new Promise(ok => { const s = typeof f === 'string', vid = !s && f.type.startsWith('video'), el = document.createElement(vid ? 'video' : 'img'), u = s ? f : URL.createObjectURL(f), t = setTimeout(() => ok({ u: s ? '' : u }), 8000), end = o => { clearTimeout(t); ok({ u: s ? '' : u, ...o }); }; el.onerror = () => end(); if (vid) { el.muted = el.loop = el.playsInline = true; el.preload = 'auto'; el.onloadeddata = () => end({ el, video: 1, r: el.videoWidth / el.videoHeight }); } else el.onload = () => end({ el, r: el.naturalWidth / el.naturalHeight }); el.src = u; });
async function show() {
  const L = mine(), c = L[idx = Math.max(0, Math.min(idx, L.length - 1))], my = ++live; drop(); asp = 1.5;
  for (const b of $('fcKinds').children) { const on = +b.dataset.k === kind; b.setAttribute('aria-pressed', on); if (on) b.scrollIntoView({ block: 'nearest', inline: 'nearest' }); }
  $('fcNone').hidden = !!c; $('fcName').textContent = c ? names[kind] : '還沒遇到'; $('fcFrom').textContent = !c ? '放進照片或影片，每張有 1% 的機會是閃卡' : c.sample ? '樣張，只有管理員看得到' : `${c.ball.name}${c.dirt > .02 ? `　球舊\u00a0${Math.round(c.dirt * 100)}%，擦亮會更閃` : ''}`;
  $('fcPage').hidden = L.length < 2; $('fcN').textContent = `${idx + 1}/${L.length}`; $('fcGo').hidden = !c || !!c.sample; if (!c) return size();
  const s = await open1(c.file); if (my !== live) { if (s.u) URL.revokeObjectURL(s.u); return; } url = s.u; if (!s.el) { $('fcFrom').textContent = '這張打不開'; return size(); }
  src = { ...s, dirt: c.dirt || 0 }; asp = fitOf(s.r); if (s.video) s.el.play().catch(() => { }); upload(); size();
}
function size() { const b = $('fcStage').getBoundingClientRect(), w = Math.min(b.width * .86, b.height * .84 * asp, 560), h = w / asp, d = Math.min(2, devicePixelRatio || 1), c = $('fcCard'); c.style.width = w + 'px'; c.style.height = h + 'px'; c.width = Math.round(w * d); c.height = Math.round(h * d); $('fcNone').style.fontSize = h * .42 + 'px'; seen = 0; }
function frame(t) {
  raf = requestAnimationFrame(frame); if (document.hidden || seen && t - last < 30) return; const dt = Math.min(.05, (t - last) / 1000 || 0); last = t; if (still.matches && seen && !drag && !src?.video) return; T += dt; seen = 1; draw(dt);
}
function draw(dt) {
  const s = tiltOf(), away = still.matches ? [0, 0] : [Math.sin(T * .7) * .30, Math.sin(T * .53 + 1) * .13], to = drag ? [drag.y, drag.p] : s ? [away[0] * .25 - s[0] * .32, away[1] * .25 + s[1] * .28] : away, k = Math.min(1, dt * (drag ? 16 : s ? 9 : 4)) || (still.matches ? 1 : 0); yaw += (to[0] - yaw) * k; pit += (to[1] - pit) * k;
  const c = $('fcCard'); $('fcTurn').style.transform = `perspective(900px) rotateY(${yaw}rad) rotateX(${-pit}rad)`; if (src?.video && src.el.readyState > 1) upload(); const n = .83 / Math.hypot(asp, 1), r = src ? src.r / asp : 1, d = src?.dirt || 0, x = Math.min(1, Math.max(0, (d - .02) / .53));
  gl.viewport(0, 0, c.width, c.height); gl.uniform1f(U.T, T); gl.uniform2f(U.hd, asp * n, n); gl.uniform2f(U.crop, Math.min(1, 1 / r), Math.min(1, r)); gl.uniform2f(U.tl, Math.sin(yaw), Math.sin(pit)); gl.uniform1f(U.kind, kind); gl.uniform1f(U.shine, 1 - .65 * x * x * (3 - 2 * x)); gl.uniform1f(U.has, src ? 1 : 0); gl.drawArrays(gl.TRIANGLES, 0, 3);
}
export const cabinet = {
  // cards：[{ k 種類, ball, file, dirt, sample }]；tilt：手機傾斜；see：去看這顆球
  open(o) {
    ({ names, tilt: tiltOf, see: onSee } = o); all = o.cards; if (!gl && !init()) return; const own = all.filter(c => !c.sample), have = new Set(own.map(c => c.k)); kind = have.size ? Math.min(...have) : 1; idx = 0; yaw = pit = 0; $('fcCount').textContent = `${have.size}/${names.length - 1} 種`;
    $('fcKinds').replaceChildren(...names.slice(1).map((t, i) => { const k = i + 1, n = own.filter(c => c.k === k).length, open = n || all.some(c => c.k === k), b = document.createElement('button'), s = document.createElement('i'), l = document.createElement('span'), m = document.createElement('small'); b.type = 'button'; b.dataset.k = k; s.className = open ? 'f' + k : ''; l.textContent = open ? t : '？'; m.textContent = n ? `×${n}` : open ? '樣張' : '沒有'; b.append(s, l, m); if (!open) b.setAttribute('aria-label', '還沒遇到的閃卡'); return b; }));
    $('dFoil').showModal(); show(); cancelAnimationFrame(raf); raf = requestAnimationFrame(frame);
  },
  close() { cancelAnimationFrame(raf); live++; drop(); drag = null; }, draw, turn(y, p) { cancelAnimationFrame(raf); yaw = y; pit = p; drag = { y, p }; draw(.03); }
};
$('fcKinds').onclick = e => { const k = +e.target.closest('button')?.dataset.k; if (k && k !== kind) { kind = k; idx = 0; show(); } };
const step = d => { const n = mine().length; idx = (idx + d + n) % n; show(); }; $('fcPrev').onclick = () => step(-1); $('fcNext').onclick = () => step(1); $('fcGo').onclick = () => { const c = mine()[idx]; if (c?.ball) onSee(c.ball); };
const st = $('fcStage'), lim = (v, m) => Math.max(-m, Math.min(m, v)); st.onpointerdown = e => { st.setPointerCapture(e.pointerId); drag = { x0: e.clientX, y0: e.clientY, a: yaw, b: pit, y: yaw, p: pit }; }; st.onpointermove = e => { if (drag?.x0 != null) { drag.y = lim(drag.a + (e.clientX - drag.x0) * .006, .75); drag.p = lim(drag.b + (e.clientY - drag.y0) * .006, .6); } }; st.onpointerup = st.onpointercancel = () => { drag = null; }; addEventListener('resize', () => $('dFoil').open && size());
