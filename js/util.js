// 共用工具：雜訊、時間色盤、烘焙貼圖
import * as THREE from 'three';
export const isPhone = matchMedia('(pointer:coarse)').matches || innerWidth < 700;
export const clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x));
export const lerp = (a, b, t) => a + (b - a) * t;
export const smooth = (a, b, x) => { x = clamp((x - a) / (b - a)); return x * x * (3 - 2 * x); };
export function rng(s) { return () => { s |= 0; s = s + 0x6D2B79F5 | 0; let t = Math.imul(s ^ s >>> 15, 1 | s); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; }; }

const h2 = (x, y) => { const s = Math.sin(x * 127.1 + y * 311.7) * 43758.5453; return s - Math.floor(s); };
export function noise2(x, y) {
  const i = Math.floor(x), j = Math.floor(y); let f = x - i, g = y - j; f = f * f * (3 - 2 * f); g = g * g * (3 - 2 * g);
  return lerp(lerp(h2(i, j), h2(i + 1, j), f), lerp(h2(i, j + 1), h2(i + 1, j + 1), f), g);
}
export const fbm2 = (x, y) => noise2(x, y) * .5 + noise2(x * 2.1, y * 2.1) * .27 + noise2(x * 4.3, y * 4.3) * .15 + noise2(x * 8.7, y * 8.7) * .08;

export const NOISE = `
float hh(vec3 p){p=fract((p+13.7)*.1031);p+=dot(p,p.zyx+31.32);return fract((p.x+p.y)*p.z);}
vec3 hh3(vec3 p){return fract(sin(vec3(dot(p,vec3(127.1,311.7,74.7)),dot(p,vec3(269.5,183.3,246.1)),dot(p,vec3(113.5,271.9,124.6))))*43758.5453);}
float vn(vec3 p){vec3 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);
 return mix(mix(mix(hh(i),hh(i+vec3(1,0,0)),f.x),mix(hh(i+vec3(0,1,0)),hh(i+vec3(1,1,0)),f.x),f.y),
 mix(mix(hh(i+vec3(0,0,1)),hh(i+vec3(1,0,1)),f.x),mix(hh(i+vec3(0,1,1)),hh(i+vec3(1,1,1)),f.x),f.y),f.z);}
float fbm(vec3 p){float s=0.,a=.5;for(int i=0;i<5;i++){s+=a*vn(p);p=p*2.03+7.1;a*=.5;}return s/.97;}
vec3 voro(vec3 p){vec3 i=floor(p),f=fract(p);float a=9.,b=9.,id=0.;for(int x=-1;x<=1;x++)for(int y=-1;y<=1;y++)for(int z=-1;z<=1;z++){
 vec3 g=vec3(x,y,z);vec3 o=hh3(i+g);float d=length(g+o-f);if(d<a){b=a;a=d;id=o.x;}else if(d<b)b=d;}return vec3(a,b,id);}
`;

// 一天的光：[時, 天頂, 地平, 主光色, 主光強度, 環境強度]
const DAY = [
  [0, '#060b1c', '#141d38', '#8fa8ff', .55, .42], [4.6, '#0a1230', '#26304f', '#93a9ff', .5, .45],
  [6, '#4a6699', '#e6b3a0', '#ffc9a0', 1.6, .8], [8, '#5d95d2', '#dfe6e6', '#ffe9c8', 3.2, 1],
  [12, '#3f82cf', '#cfe3ee', '#fff6e4', 3.9, 1.1], [15, '#4b86c8', '#e9dcc0', '#ffe2ac', 3.8, 1.05],
  [17, '#5674ab', '#f6b46b', '#ffab55', 3.6, .92], [18.3, '#2b3767', '#d2694a', '#ff7c48', 1.7, .7],
  [19.5, '#0d1535', '#2f3358', '#8ea6ff', .5, .48], [24, '#060b1c', '#141d38', '#8fa8ff', .55, .42]
].map(k => [k[0], new THREE.Color(k[1]), new THREE.Color(k[2]), new THREE.Color(k[3]), k[4], k[5]]);
export function dayLight(h, month) {
  let i = 0; while (i < DAY.length - 2 && h >= DAY[i + 1][0]) i++;
  const a = DAY[i], b = DAY[i + 1], t = clamp((h - a[0]) / (b[0] - a[0]));
  const night = 1 - smooth(5, 6.6, h) * (1 - smooth(17.8, 19.4, h));
  const winter = .5 + .5 * Math.cos((month) / 12 * Math.PI * 2);          // 季節：冬天太陽較低
  const day = night < .5;
  const p = day ? clamp((h - 5.6) / 12.8) : ((h + 5.5) % 24) / 11;
  const el = (day ? .16 + Math.sin(p * Math.PI) * (.95 - winter * .3) : .35 + Math.sin(p * Math.PI) * .45);
  const az = lerp(-1.25, 1.25, p);
  return {
    h, night, winter, top: a[1].clone().lerp(b[1], t), hor: a[2].clone().lerp(b[2], t), sun: a[3].clone().lerp(b[3], t),
    int: lerp(a[4], b[4], t), amb: lerp(a[5], b[5], t), az, el
  };
}

const quad = new THREE.Mesh(new THREE.PlaneGeometry(2, 2));
export function bakeTex(renderer, w, h, body, { srgb } = {}) {
  const rt = new THREE.WebGLRenderTarget(w, h, { type: THREE.HalfFloatType, generateMipmaps: true, minFilter: THREE.LinearMipmapLinearFilter, magFilter: THREE.LinearFilter, depthBuffer: false });
  rt.texture.anisotropy = 8; rt.texture.wrapS = rt.texture.wrapT = THREE.RepeatWrapping;
  const m = new THREE.ShaderMaterial({ vertexShader: 'varying vec2 vUv;void main(){vUv=uv;gl_Position=vec4(position.xy,0.,1.);}', fragmentShader: NOISE + 'varying vec2 vUv;void main(){vec4 o=vec4(1.);' + body + 'gl_FragColor=o;}', depthTest: false });
  quad.material = m; const s = new THREE.Scene(); s.add(quad);
  const old = renderer.toneMapping; renderer.toneMapping = THREE.NoToneMapping;
  renderer.setRenderTarget(rt); renderer.render(s, new THREE.OrthographicCamera(-1, 1, 1, -1, 0, 1)); renderer.setRenderTarget(null);
  renderer.toneMapping = old; m.dispose(); return rt.texture;
}
export function bakeCube(renderer, size, body) {
  const rt = new THREE.WebGLCubeRenderTarget(size, { type: THREE.HalfFloatType, generateMipmaps: true, minFilter: THREE.LinearMipmapLinearFilter });
  const m = new THREE.ShaderMaterial({ side: THREE.BackSide, vertexShader: 'varying vec3 vP;void main(){vP=position;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}', fragmentShader: NOISE + 'varying vec3 vP;void main(){vec3 d=normalize(vP);vec4 o;' + body + 'gl_FragColor=o;}' });
  const s = new THREE.Scene(); s.add(new THREE.Mesh(new THREE.BoxGeometry(2, 2, 2), m));
  const old = renderer.toneMapping; renderer.toneMapping = THREE.NoToneMapping;
  new THREE.CubeCamera(.1, 5, rt).update(renderer, s); renderer.toneMapping = old; m.dispose(); return rt.texture;
}

// 在標準材質上加一小段著色：可用 wp(世界座標)、diffuseColor、rg(粗糙度)
export function patch(mat, frag, uniforms = {}) {
  mat.onBeforeCompile = sh => {
    Object.assign(sh.uniforms, uniforms);
    sh.vertexShader = sh.vertexShader.replace('#include <common>', '#include <common>\nvarying vec3 wp;')
      .replace('#include <project_vertex>', `#include <project_vertex>
       vec4 wq=vec4(transformed,1.);
       #ifdef USE_INSTANCING
       wq=instanceMatrix*wq;
       #endif
       wp=(modelMatrix*wq).xyz;`);
    const decl = Object.entries(uniforms).map(([k, u]) => `uniform ${u.t || 'float'} ${k};`).join('');
    sh.fragmentShader = sh.fragmentShader.replace('#include <common>', '#include <common>\nvarying vec3 wp;' + decl + NOISE)
      .replace('#include <map_fragment>', '#include <map_fragment>\nfloat rg=roughness;' + frag)
      .replace('#include <roughnessmap_fragment>', 'float roughnessFactor=rg;');
  };
  mat.customProgramCacheKey = () => frag; return mat;
}
// 球底下的接觸陰影
export const CONTACT = 'diffuseColor.rgb*=1.-.78*exp(-dot(wp.xz,wp.xz)*2.4);';

export function bgMaterial(body) {
  return new THREE.ShaderMaterial({
    side: THREE.BackSide, depthWrite: false,
    uniforms: { uTop: { value: new THREE.Color() }, uHor: { value: new THREE.Color() }, uSun: { value: new THREE.Color() }, uDir: { value: new THREE.Vector3() }, uNight: { value: 0 }, uT: { value: 0 } },
    vertexShader: 'varying vec3 vP;void main(){vP=position;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}',
    fragmentShader: NOISE + `uniform vec3 uTop,uHor,uSun,uDir;uniform float uNight,uT;varying vec3 vP;
    float disc(vec2 p,float r,float s){return smoothstep(r,r-s,length(p));}
    void main(){vec3 d=normalize(vP);float az=atan(d.x,-d.z);float el=d.y;vec3 c=mix(uHor,uTop,smoothstep(0.,.75,el));
    float sd=max(dot(d,uDir),0.);c+=uSun*(pow(sd,14.)*.35+pow(sd,300.)*4.*(1.-uNight*.6));
    ${body}
    gl_FragColor=vec4(c,1.);
    #include <tonemapping_fragment>
    #include <colorspace_fragment>
    }`
  });
}
export function mergeTris(list) { // list:[{geo,mat4,color}] → 單一幾何
  const P = [], N = [], C = [];
  for (const { geo, m, c } of list) {
    let g = geo.index ? geo.toNonIndexed() : geo.clone(); if (m) g.applyMatrix4(m);
    const p = g.attributes.position.array, n = g.attributes.normal.array; for (let i = 0; i < p.length; i++) { P.push(p[i]); N.push(n[i]); }
    const k = c || new THREE.Color(1, 1, 1); for (let i = 0; i < p.length / 3; i++) C.push(k.r, k.g, k.b);
  }
  const o = new THREE.BufferGeometry(); o.setAttribute('position', new THREE.Float32BufferAttribute(P, 3)); o.setAttribute('normal', new THREE.Float32BufferAttribute(N, 3)); o.setAttribute('color', new THREE.Float32BufferAttribute(C, 3)); return o;
}
