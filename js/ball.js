// 記憶球：金屬本體 + 最多三層可疊加的舊化材質 + 可以被手指改寫的遮罩
import * as THREE from 'three';
import { bakeCube, isPhone, rng, clamp } from './util.js';
import { ENVS, envOf, envIndex } from './envs/index.js';
export const MAXL = 3, MW = 256, MH = 128;
export const ageCurve = days => clamp(Math.log(1 + days) / Math.log(181));

const COMMON = lod => `
uniform samplerCube uA,uB;uniform sampler2D uMask;uniform vec4 uL[3];uniform vec4 uTr[3];uniform vec3 uBl[3];uniform int uN;uniform float uSeed;
#define TC(s,p) ${lod ? 'textureLod(s,p,2.)' : 'texture(s,p)'}
struct S{float h;vec3 col;float rough;float metal;float bare;float moss;float cap;};
${ENVS.map(e => e.glsl).join('\n')}
vec3 maskAt(vec3 d){return ${lod ? 'textureLod(uMask,' : 'textureLod(uMask,'}vec2(atan(d.z,d.x)*.15915494+.5,asin(clamp(d.y,-1.,1.))*.31830989+.5),0.).rgb;}
S evalS(vec3 d){
 S s;s.col=vec3(1.,.70,.27);s.rough=.17;s.metal=1.;s.h=0.;s.bare=1.;s.moss=0.;s.cap=0.;
 float cs=cos(uSeed),sn=sin(uSeed);vec3 q=vec3(cs*d.x-sn*d.z,d.y,sn*d.x+cs*d.z);
 vec4 a=TC(uA,q),b=TC(uB,q);vec3 m=maskAt(d);s.rough+=b.r*.12;s.h+=(b.r-.5)*.012;
 float wet=0.,bs=0.;vec3 bc=vec3(0.);
 for(int i=0;i<3;i++){if(i>=uN)break;int ty=int(uL[i].x+.5);float age=uL[i].y;if(age<=.001)continue;
  float sh=uTr[i].z*s.h*.35+wet*.07;float cov,h,rough,opac;vec3 col;
  ${ENVS.map((e, i) => `${i ? 'else ' : ''}if(ty==${i})lay_${e.id}(d,a,b,age,sh,cov,h,col,rough,opac);`).join('\n  ')}
  float mk=m[i];float rm=smoothstep(.28,.72,mk+(b.r-.5)*mk*(1.-mk)*3.);
  float bleed=clamp(bs*smoothstep(.42,.72,b.a),0.,1.)*.72;col=mix(col,col*.3+bc*.75,bleed);
  col=mix(col,vec3(dot(col,vec3(.6,.5,.2)))*vec3(1.5,1.05,.42),uL[i].z*step(.5,uL[i].w)*.85);
  float c=cov*(1.-rm),tr=cov*rm;
  s.h-=tr*.035*(1.-b.r);s.rough+=tr*.10;s.col=mix(s.col,s.col*(vec3(.62)+uBl[i]*.7),tr*.30);
  s.col=mix(s.col,col,clamp(c*opac,0.,1.));s.rough=mix(s.rough,rough,c);s.metal*=1.-c*opac;s.h+=(1.-rm)*h;s.bare*=1.-c;
  if(uL[i].w>.5){s.moss=max(s.moss,(1.-rm)*step(.5,cov)*smoothstep(.02,.35,h));}else s.moss*=1.-c*smoothstep(.3,.8,h)*opac;
  wet=max(wet*.6,uTr[i].x*c);bs=max(bs*.5,uTr[i].y*max(c,cov*.4));bc=uBl[i];
 }
 return s;}
const float AMP=.085;`;

export class Ball {
  constructor(renderer) {
    const size = isPhone ? 512 : 1024;
    this.u = {
      uA: { value: bakeCube(renderer, isPhone ? 384 : 512, `
        vec3 w=vec3(fbm(d*2.+3.),fbm(d*2.+11.),fbm(d*2.+23.))-.5; float r=fbm(d*2.3+w*2.6+5.);r=smoothstep(.24,.76,r);
        float g=fbm(d*1.9+w*1.5+31.);g=smoothstep(.26,.74,g*.8+.2*(1.-voro(d*3.5+w).x));
        vec3 v=voro(d*4.2+w*.6);float ice=1.-smoothstep(0.,.5,v.y-v.x);ice=mix(ice,fbm(d*5.),.5);
        o=vec4(r,g,ice,smoothstep(.2,.8,fbm(d*8.+w)));`) },
      uB: { value: bakeCube(renderer, size, `
        float gr=fbm(d*17.)*.62+vn(d*85.)*.2+vn(d*170.)*.18; vec3 v=voro(d*15.);float moss=(1.-smoothstep(0.,.75,v.x))*.62+vn(d*120.)*.38;
        vec3 w=vec3(vn(d*5.),vn(d*5.+9.),vn(d*5.+17.))-.5;vec3 v1=voro(d*vec3(9.,9.,9.)+w*3.);float c1=1.-smoothstep(0.,.16,v1.y-v1.x);
        vec3 v2=voro(d*26.+w*5.);float c2=1.-smoothstep(0.,.22,v2.y-v2.x);float c3=pow(1.-abs(vn(d*48.+w*14.)*2.-1.),4.);
        float dr=vn(vec3(d.x*13.,d.y*1.6,d.z*13.))*.7+.3*vn(vec3(d.x*34.,d.y*3.,d.z*34.));
        o=vec4(smoothstep(.2,.8,gr),moss,clamp(c1*.75+c2*.5+c3*.35,0.,1.),dr);`) },
      uMask: { value: null }, uN: { value: 0 }, uSeed: { value: 0 },
      uL: { value: [0, 1, 2].map(() => new THREE.Vector4()) }, uTr: { value: [0, 1, 2].map(() => new THREE.Vector4()) }, uBl: { value: [0, 1, 2].map(() => new THREE.Color()) },
      uText: { value: null }, uGlow: { value: 0 }, uDone: { value: 0 }, uMedia: { value: null }, uMediaOn: { value: 0 }, uTime: { value: 0 }
    };
    this.mask = new Float32Array(MW * MH * 4); this.bytes = new Uint8Array(MW * MH * 4);
    const t = this.u.uMask.value = new THREE.DataTexture(this.bytes, MW, MH, THREE.RGBAFormat); t.wrapS = THREE.RepeatWrapping; t.minFilter = t.magFilter = THREE.LinearFilter; t.needsUpdate = true;
    this.cv = document.createElement('canvas'); this.cv.width = this.cv.height = 1024; this.u.uText.value = new THREE.CanvasTexture(this.cv); this.u.uText.value.anisotropy = 4;
    this.black = new THREE.DataTexture(new Uint8Array([0, 0, 0, 255]), 1, 1); this.black.needsUpdate = true; this.u.uMedia.value = this.black;
    // 方向表
    this.dirs = new Float32Array(MW * MH * 3);
    for (let j = 0; j < MH; j++) for (let i = 0; i < MW; i++) { const la = ((j + .5) / MH - .5) * Math.PI, lo = ((i + .5) / MW - .5) * Math.PI * 2, k = (j * MW + i) * 3; this.dirs[k] = Math.cos(la) * Math.cos(lo); this.dirs[k + 1] = Math.sin(la); this.dirs[k + 2] = Math.cos(la) * Math.sin(lo); }
    this.group = new THREE.Group(); this.group.position.y = .97;
    this.mesh = new THREE.Mesh(new THREE.SphereGeometry(1, isPhone ? 160 : 224, isPhone ? 110 : 150), this.#mat()); this.mesh.castShadow = true; this.mesh.receiveShadow = true;
    this.group.add(this.mesh); this.#tufts(); this.#flowers(); this.hist = [];
  }
  #mat() {
    const m = new THREE.MeshStandardMaterial({ roughness: .3, metalness: 1 });
    m.onBeforeCompile = sh => {
      Object.assign(sh.uniforms, this.u);
      sh.vertexShader = sh.vertexShader.replace('#include <common>', '#include <common>\nvarying vec3 vD;' + COMMON(true)).replace('#include <begin_vertex>', 'vD=normalize(position);S vs=evalS(vD);vec3 transformed=vD*(1.+AMP*vs.h);');
      sh.fragmentShader = sh.fragmentShader.replace('#include <common>', '#include <common>\nvarying vec3 vD;uniform mat3 normalMatrix;uniform sampler2D uText,uMedia;uniform float uGlow,uDone,uMediaOn,uTime;' + COMMON(false))
        .replace('#include <map_fragment>', `vec3 D=normalize(vD);S s=evalS(D);
          vec3 T=normalize(cross(vec3(.013,1.,.007),D)),B=cross(D,T);const float E=.0055;S sx=evalS(normalize(D+T*E)),sy=evalS(normalize(D+B*E));
          float front=smoothstep(.05,.3,D.z);vec2 tu=D.xy*.56+.5;float tx=texture2D(uText,tu).r*front;float tx2=texture2D(uText,tu+vec2(.0016,-.0016)).r*front;
          float gold=smoothstep(.35,.9,s.bare);float ink=tx*gold;
          diffuseColor.rgb=s.col;diffuseColor.rgb*=mix(1.,.62+.38*smoothstep(-.25,.35,s.h),1.-s.bare);diffuseColor.rgb=mix(diffuseColor.rgb,vec3(.16,.06,.015),ink*.92*(1.-uMediaOn));diffuseColor.rgb*=1.-uDone*(1.-ink)*.32*smoothstep(1.,.35,length(D.xy))*front;`)
        .replace('#include <roughnessmap_fragment>', 'float roughnessFactor=clamp(mix(s.rough,.5,ink),.05,1.);')
        .replace('#include <metalnessmap_fragment>', 'float metalnessFactor=s.metal;')
        .replace('#include <normal_fragment_maps>', `float gx=(sx.h-s.h)/E,gy=(sy.h-s.h)/E;float eg=(tx-tx2)*gold*.9*(1.-uMediaOn);normal=normalize(normalMatrix*normalize(D*(1.+AMP*s.h)-AMP*(gx*T+gy*B)+vec3(eg,-eg,0.)));`)
        .replace('#include <emissivemap_fragment>', `float pulse=.9+.1*sin(uTime*1.3);float edge=ink*(1.-smoothstep(.2,1.,tx));
          float fc=abs(dot(normal,normalize(vViewPosition)));totalEmissiveRadiance+=vec3(1.,.42,.075)*gold*uGlow*(.05+.13*fc*fc)*pulse*(1.-ink*uDone);totalEmissiveRadiance+=vec3(1.,.80,.42)*ink*uDone*2.6*(1.-uMediaOn);
          vec2 mu=D.xy/1.5+.5;float mm=uMediaOn*gold*smoothstep(.74,.62,length(D.xy))*step(0.,D.z);vec3 md=texture2D(uMedia,mu).rgb;
          diffuseColor.rgb*=1.-mm;metalnessFactor*=1.-mm;roughnessFactor=mix(roughnessFactor,.12,mm);totalEmissiveRadiance=mix(totalEmissiveRadiance,md*1.05,mm);`);
    };
    return m;
  }
  #tufts() { // 青苔絨毛
    const R = rng(3), P = [], N = [];
    for (let i = 0; i < 7; i++) { const a = R() * 6.28, l = .018 + R() * .03, w = .0042 + R() * .003, h = .035 + R() * .04, ox = (R() - .5) * .05, oz = (R() - .5) * .05, c = Math.cos(a), s = Math.sin(a); P.push(ox - s * w, 0, oz + c * w, ox + s * w, 0, oz - c * w, ox + c * l, h, oz + s * l); for (let k = 0; k < 3; k++) N.push(c * .5, .85, s * .5); }
    const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(P, 3)); g.setAttribute('normal', new THREE.Float32BufferAttribute(N, 3));
    const n = isPhone ? 5200 : 9000, dir = new Float32Array(n * 4); for (let i = 0; i < n; i++) { const y = 1 - 2 * (i + .5) / n, r = Math.sqrt(1 - y * y), a = i * 2.39996; dir.set([Math.cos(a) * r, y, Math.sin(a) * r, R()], i * 4); }
    const ig = new THREE.InstancedBufferGeometry(); ig.attributes = g.attributes; ig.setAttribute('aD', new THREE.InstancedBufferAttribute(dir, 4)); ig.instanceCount = n;
    const m = new THREE.MeshStandardMaterial({ side: THREE.DoubleSide, roughness: .9 });
    m.onBeforeCompile = sh => {
      Object.assign(sh.uniforms, this.u);
      sh.vertexShader = sh.vertexShader.replace('#include <common>', '#include <common>\nattribute vec4 aD;varying vec3 vC;' + COMMON(true))
        .replace('#include <beginnormal_vertex>', `vec3 dd=aD.xyz;S vs=evalS(dd);vec3 tt=normalize(cross(vec3(.1,1.,.05),dd)),bb=cross(dd,tt);float an=aD.w*6.283;vec3 t1=tt*cos(an)+bb*sin(an),b1=cross(dd,t1);vec3 objectNormal=normalize(t1*normal.x+dd*normal.y+b1*normal.z);`)
        .replace('#include <begin_vertex>', `float sc=smoothstep(.25,.9,vs.moss)*(.55+.8*aD.w);vec3 lp=position*sc;vec3 transformed=dd*(1.+AMP*vs.h-.012)+t1*lp.x+dd*lp.y+b1*lp.z;transformed.y-=lp.y*lp.y*2.;
          float tip=clamp(position.y/.06,0.,1.);vC=mix(vs.col*.8,vs.col*1.9+vec3(.03,.035,.0),tip)*(.75+.5*fract(aD.w*7.));`);
      sh.fragmentShader = sh.fragmentShader.replace('#include <common>', '#include <common>\nvarying vec3 vC;').replace('#include <map_fragment>', 'diffuseColor.rgb=vC;');
    };
    this.tufts = new THREE.Mesh(ig, m); this.tufts.frustumCulled = false; this.tufts.receiveShadow = true; this.group.add(this.tufts);
  }
  #flowers() {
    const P = [], N = [], C = []; const v = (r, a, y) => [Math.cos(a) * r, y, Math.sin(a) * r];
    for (let k = 0; k < 5; k++) { const a = k * 1.2566, pts = [v(0, 0, .05), v(.028, a - .42, .057), v(.05, a - .2, .06), v(.053, a + .2, .06), v(.028, a + .42, .057)]; for (let i = 1; i < 4; i++) { P.push(...pts[0], ...pts[i], ...pts[i + 1]); for (let q = 0; q < 3; q++) { N.push(0, 1, 0); C.push(.92, .9, .84); } } }
    for (let i = 0; i < 8; i++) { P.push(...v(0, 0, .064), ...v(.011, i * .785, .058), ...v(.011, (i + 1) * .785, .058)); for (let q = 0; q < 3; q++) { N.push(0, 1, 0); C.push(.9, .55, .05); } }
    P.push(-.003, -.02, 0, .003, -.02, 0, 0, .052, 0); for (let q = 0; q < 3; q++) { N.push(0, 1, 0); C.push(.12, .2, .04); }
    const n = 46, R = rng(11), D = new Float32Array(n * 4); for (let i = 0; i < n; i++) { const y = -.25 + 1.2 * R(), r = Math.sqrt(1 - y * y), a = R() * 6.283; D.set([Math.cos(a) * r, y, Math.sin(a) * r, R()], i * 4); }
    const g = new THREE.InstancedBufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(P, 3)); g.setAttribute('normal', new THREE.Float32BufferAttribute(N, 3)); g.setAttribute('aC', new THREE.Float32BufferAttribute(C, 3)); g.setAttribute('aD', new THREE.InstancedBufferAttribute(D, 4)); g.instanceCount = n;
    const m = new THREE.MeshStandardMaterial({ side: THREE.DoubleSide, roughness: .7 }); this.bloom = { value: 0 };
    m.onBeforeCompile = sh => {
      Object.assign(sh.uniforms, this.u, { uBloom: this.bloom });
      sh.vertexShader = sh.vertexShader.replace('#include <common>', '#include <common>\nattribute vec4 aD;attribute vec3 aC;varying vec3 vC;uniform float uBloom;' + COMMON(true))
        .replace('#include <beginnormal_vertex>', `vec3 dd=aD.xyz;S vs=evalS(dd);vec3 up=normalize(dd+vec3(aD.w-.5,.35,.25)*.5);vec3 tt=normalize(cross(vec3(.1,1.,.05),up)),bb=cross(up,tt);vec3 objectNormal=normalize(up+dd);`)
        .replace('#include <begin_vertex>', `float sc=smoothstep(aD.w*.7,aD.w*.7+.3,uBloom)*smoothstep(.4,.8,vs.moss)*(.75+.6*aD.w);vec3 lp=position*sc;vec3 transformed=dd*(1.+AMP*vs.h)+tt*lp.x+up*(lp.y+.015*sc)+bb*lp.z;vC=mix(aC,aC*vec3(1.,.72,.8),step(.6,aD.w));`);
      sh.fragmentShader = sh.fragmentShader.replace('#include <common>', '#include <common>\nvarying vec3 vC;').replace('#include <map_fragment>', 'diffuseColor.rgb=vC;');
    };
    this.flowers = new THREE.Mesh(g, m); this.flowers.frustumCulled = false; this.group.add(this.flowers);
  }
  /* hist: [{env,days}]，最後一個是現在的環境 */
  setLayers(hist, seed) {
    this.hist = hist; const u = this.u; u.uSeed.value = seed; u.uN.value = hist.length; let moss = false, bloom = 0;
    hist.forEach((h, i) => {
      const e = envOf(h.env), t = e.traits; let dry = 0, k = 1; for (let j = i + 1; j < hist.length; j++) dry = Math.max(dry, envOf(hist[j].env).traits.dry * ageCurve(hist[j].days) * 1.3);
      const age = ageCurve(h.days); u.uL.value[i].set(envIndex(h.env), age, Math.min(1, dry), e.moss ? 1 : 0); u.uTr.value[i].set(t.moisture, t.bleed, t.affinity, t.opacity); u.uBl.value[i].setRGB(...t.bleedColor);
      if (e.moss && age > .3) { moss = true; bloom = Math.max(bloom, clamp((age - .74) / .22)); }
    });
    this.tufts.visible = moss; this.flowers.visible = bloom > 0; this.bloom.value = bloom;
  }
  setMask(arr) { if (arr) for (let i = 0; i < this.mask.length; i++) this.mask[i] = arr[i]; else this.mask.fill(0); this.upload(); }
  upload() { const m = this.mask, b = this.bytes; for (let i = 0; i < m.length; i++) b[i] = m[i] > 255 ? 255 : m[i] < 0 ? 0 : m[i]; this.u.uMask.value.needsUpdate = true; }
  shiftMask() { const m = this.mask; for (let i = 0; i < m.length; i += 4) { m[i] = m[i + 1]; m[i + 1] = m[i + 2]; m[i + 2] = 0; } }
  topLayer(x, y, z) { // 手指底下最外層還沒擦掉的材質
    const i = clamp(Math.floor((Math.atan2(z, x) / 6.28318 + .5) * MW), 0, MW - 1), j = clamp(Math.floor((Math.asin(clamp(y, -1, 1)) / Math.PI + .5) * MH), 0, MH - 1), k = (j * MW + i) * 4;
    for (let l = this.hist.length - 1; l >= 0; l--) if (ageCurve(this.hist[l].days) > .04 && this.mask[k + l] < 200) return l; return -1;
  }
  brush(x, y, z, layer, radius, amount) {
    const m = this.mask, d = this.dirs, c0 = Math.cos(radius * 1.35), la = Math.asin(clamp(y, -1, 1)), j0 = Math.max(0, Math.floor(((la - radius * 1.4) / Math.PI + .5) * MH)), j1 = Math.min(MH - 1, Math.ceil(((la + radius * 1.4) / Math.PI + .5) * MH));
    for (let j = j0; j <= j1; j++) for (let i = 0; i < MW; i++) { const n = j * MW + i, q = n * 3, c = d[q] * x + d[q + 1] * y + d[q + 2] * z; if (c < c0) continue; const f = Math.min(1, (c - c0) / (1 - c0) * 1.7), k = n * 4; m[k + layer] = Math.min(255, m[k + layer] + 255 * amount * f); if (layer > 0) m[k + layer - 1] = Math.min(255, m[k + layer - 1] + 255 * amount * f * .12); }
  }
  progress() { // 正面有多亮
    const m = this.mask, d = this.dirs, act = this.hist.map((h, i) => ageCurve(h.days) > .04 ? i : -1).filter(i => i >= 0); if (!act.length) return 1; let s = 0, w = 0;
    for (let j = 2; j < MH; j += 4) for (let i = 2; i < MW; i += 4) { const n = j * MW + i; if (d[n * 3 + 2] < .25) continue; const c = Math.sqrt(1 - d[n * 3 + 1] ** 2); let v = 0; for (const l of act) v += Math.min(1, m[n * 4 + l] / 180); s += c * v / act.length; w += c; } return s / w;
  }
  fill(amount) { const m = this.mask, d = this.dirs; for (let n = 0; n < MW * MH; n++) { const f = amount * (.5 + .5 * d[n * 3 + 2] + .35); for (let l = 0; l < 3; l++) m[n * 4 + l] = Math.min(255, m[n * 4 + l] + 255 * f); } }
  regrow(amount) { const m = this.mask, l = this.hist.length - 1; for (let i = l; i < m.length; i += 4) m[i] = Math.max(0, m[i] - 255 * amount); }
  async setText(text) {
    try { await Promise.race([document.fonts.load('60px "LXGW WenKai TC"', text || '字'), new Promise(r => setTimeout(r, 2500))]); } catch { }
    const c = this.cv.getContext('2d'); c.fillStyle = '#000'; c.fillRect(0, 0, 1024, 1024); c.fillStyle = '#fff'; c.textAlign = 'center'; c.textBaseline = 'middle';
    const n = [...text].length, size = n <= 8 ? 104 : n <= 18 ? 84 : n <= 36 ? 66 : n <= 64 ? 52 : 44, maxW = n <= 18 ? 610 : 680; c.font = `${size}px "LXGW WenKai TC","PingFang TC","Noto Sans TC",serif`;
    const lines = []; for (const para of text.split('\n')) { let l = ''; for (const w of para.match(/[A-Za-z0-9'’.\-]+\s?|[\s\S]/gu) || ['']) { const no = /^[，。、！？；：」』）]/.test(w); if (!no && c.measureText(l + w).width > maxW && l) { lines.push(l); l = w.trimStart(); } else l += w; } lines.push(l); }
    const lh = size * 1.42; lines.forEach((l, i) => c.fillText(l, 512, 512 + (i - (lines.length - 1) / 2) * lh)); this.u.uText.value.needsUpdate = true;
  }
  setMedia(el) { const u = this.u; if (u.uMedia.value !== this.black) u.uMedia.value.dispose(); if (!el) { u.uMedia.value = this.black; return; }
    const w = el.videoWidth || el.naturalWidth, h = el.videoHeight || el.naturalHeight; const t = el.videoWidth ? new THREE.VideoTexture(el) : new THREE.Texture(el); t.colorSpace = THREE.SRGBColorSpace; t.minFilter = THREE.LinearFilter; t.generateMipmaps = false;
    this.mediaCrop = [w, h]; const c = document.createElement('canvas'); c.width = c.height = 512; const g = c.getContext('2d'), s = Math.min(w, h); this.mediaDraw = () => { try { g.drawImage(el, (w - s) / 2, (h - s) / 2, s, s, 0, 0, 512, 512); ct.needsUpdate = true; } catch { } }; const ct = new THREE.CanvasTexture(c); ct.colorSpace = THREE.SRGBColorSpace; t.dispose(); this.mediaDraw(); this.isVideo = !!el.videoWidth; u.uMedia.value = ct; }
}
