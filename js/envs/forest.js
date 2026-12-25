import * as THREE from 'three';
import { patch, CONTACT, fbm2, noise2, rng, isPhone } from '../util.js';
export default {
  id: 'forest', name: '森林', stages: ['蒙上水氣', '冒出青苔', '青苔覆蓋', '開出小花'],
  traits: { moisture: 1, bleed: .5, affinity: -.5, opacity: 1, dry: 0, bleedColor: [.05, .08, .02] }, moss: true, nightLift: 2.4,
  glsl: `void lay_forest(vec3 d,vec4 a,vec4 b,float age,float sh,out float cov,out float h,out vec3 col,out float rough,out float opac){
    float f=a.g*.82+.16*(d.y*.5+.5)+sh; float th=1.0-age*1.02;
    float r=smoothstep(th,th+.1,f); float damp=smoothstep(0.,.3,age); float thick=smoothstep(th,th+.45,f);
    h=r*(.12+b.g*.75*(.35+thick)+thick*.5);
    vec3 g=mix(vec3(.022,.042,.008),vec3(.115,.17,.028),smoothstep(.15,.9,b.g)); g=mix(g,vec3(.20,.21,.045),smoothstep(.55,.8,b.r)*.5);
    cov=max(r,damp*.5); col=mix(vec3(.085,.10,.045),g,r); rough=mix(.38,1.,r); opac=mix(.55,1.,r);}`,
  gesture: { kind: 'rub', radius: .37, power: .85 },
  particle: { colors: ['#4d6b1e', '#2f4712', '#7d8d36', '#5b4a26'], size: [.025, .06], gravity: 3.2, spread: .8, soft: 0, rate: 4 },
  sound: { rub: [900, .7], amb: [1500, .009] },
  air: { mode: 1, count: 70, color: '#d8ff8a', size: .05, night: 1 },
  bg: `
    float el0=el;az*=1.9;el*=1.9;
    vec3 leaf=mix(vec3(.035,.07,.02),vec3(.16,.26,.06),smoothstep(-.3,.7,el))*(uHor*1.1+uSun*.35)*(1.-uNight*.86)+vec3(.045,.09,.12)*uNight*(.7+.9*smoothstep(-.2,.7,el));
    float gap=smoothstep(.47,.68,fbm(vec3(az*3.4,el*4.,1.))+el*.15); c=mix(leaf,c*.95,gap*.72);
    for(int k=0;k<3;k++){float fk=float(k);vec2 q=vec2(az*(3.2+fk*1.5)+fk*9.,el*(4.6+fk*2.));vec2 qi=floor(q);vec3 r=hh3(vec3(qi,fk+2.));
      float b=disc(fract(q)-(r.xy*.4+.3),.24+.08*r.z,.05); c+=b*step(.42,r.z)*(uSun*.17+vec3(.03,.06,.0))*(1.-uNight*.9)*smoothstep(-.15,.3,el);}
    for(int k=0;k<3;k++){float fk=float(k);float x=az*(2.1+fk*1.3)+fk*2.3+el*.12;float id=floor(x);float w=.07+.10*hh(vec3(id,fk,1.));float px=fract(x)-.3-.4*hh(vec3(id,fk,6.));
      float m=smoothstep(w,w-.05,abs(px))*step(.3,hh(vec3(id,fk,4.))); vec3 tc=mix(vec3(.075,.05,.032),vec3(.05,.07,.035),smoothstep(.5,-.1,el))*(uHor*1.2+.02+uSun*.4*smoothstep(-.6*w,w,px*sign(uDir.x)))*(1.-uNight*.85);
      c=mix(c,mix(tc,leaf,.55-fk*.22),m);}
    float mist=smoothstep(.32,-.1,abs(el-.05))*.5; c=mix(c,uHor*(.55-.45*uNight),mist*(.42+.2*sin(az*3.+uT*.05)));
    el=el0;c=mix(c,vec3(.03,.035,.012)*(uHor+.1),smoothstep(0.,-.3,el));`,
  sun(l) { return new THREE.Vector3(Math.sin(l.az) * 1.05, .5 + l.el * .6, .28 - .3 * Math.abs(l.az)).normalize(); },
  build() {
    const g = new THREE.Group(), R = rng(7);
    const hgt = (x, z) => { const r = Math.hypot(x, z); const k = Math.min(1, Math.max(0, (r - .5) / 1.6)); return k * ((fbm2(x * .7 + 5, z * .7 + 3) - .42) * 1.1 + (noise2(x * 3, z * 3) - .5) * .12) - .05 * (1 - k); };
    const geo = new THREE.PlaneGeometry(14, 11, 110, 90); geo.rotateX(-Math.PI / 2); geo.translate(0, 0, -.8);
    const p = geo.attributes.position; for (let i = 0; i < p.count; i++) p.setY(i, hgt(p.getX(i), p.getZ(i))); geo.computeVertexNormals();
    const soil = new THREE.Mesh(geo, patch(new THREE.MeshStandardMaterial({ color: '#fff', roughness: 1 }), `float f=fbm(wp*1.6),k=fbm(wp*13.),s=vn(wp*60.);vec3 s0=mix(vec3(.05,.03,.017),vec3(.14,.09,.05),k)*(.6+.8*s);vec3 m0=mix(vec3(.025,.045,.01),vec3(.11,.16,.035),k*.6+s*.5);diffuseColor.rgb=mix(s0,m0,smoothstep(.36,.5,f));rg=.95;` + CONTACT));
    soil.receiveShadow = true; g.add(soil);
    // 地表青苔與草
    const bl = new THREE.BufferGeometry(), P = [], N = [];
    for (let i = 0; i < 6; i++) { const a = R() * 6.28, l = .05 + R() * .05, w = .006, h = .07 + R() * .09, ox = (R() - .5) * .06, oz = (R() - .5) * .06, cx = Math.cos(a), sz = Math.sin(a); P.push(ox - sz * w, 0, oz + cx * w, ox + sz * w, 0, oz - cx * w, ox + cx * l, h, oz + sz * l); for (let k = 0; k < 3; k++) N.push(cx * .35, .9, sz * .35); }
    bl.setAttribute('position', new THREE.Float32BufferAttribute(P, 3)); bl.setAttribute('normal', new THREE.Float32BufferAttribute(N, 3));
    const n = isPhone ? 5000 : 9000, im = new THREE.InstancedMesh(bl, new THREE.MeshStandardMaterial({ side: THREE.DoubleSide, roughness: .85 }), n), o = new THREE.Object3D(), col = new THREE.Color();
    for (let i = 0; i < n; i++) { let x, z, t = 0; do { x = (R() - .5) * 9; z = R() * 6 - 3.6; } while ((Math.hypot(x, z) < .52 || noise2(x * 1.3 + 9, z * 1.3) < .36) && t++ < 20); o.position.set(x, hgt(x, z) - .01, z); o.rotation.set((R() - .5) * .5, R() * 6.28, (R() - .5) * .5); o.scale.setScalar(.5 + R() * 1.0); o.updateMatrix(); im.setMatrixAt(i, o.matrix); im.setColorAt(i, col.setHSL(.2 + R() * .06, .5 + R() * .2, .1 + R() * .13)); }
    im.receiveShadow = true; g.add(im);
    // 蕨類
    const fp = [], fn = [], tri = (a, b, c) => { fp.push(...a, ...b, ...c); for (let i = 0; i < 3; i++) fn.push(0, .95, .3); };
    const spine = t => [0, .95 * Math.sin(t * 1.9) * .62, t * 1.25];
    for (let i = 0; i < 26; i++) { const t = .08 + i / 26 * .92, s = spine(t), L = .34 * Math.sin(Math.PI * Math.min(1, t * .9 + .12)) + .02; for (const k of [-1, 1]) { const tip = [k * L, s[1] - L * .28, s[2] + L * .34], a = [0, s[1], s[2] - .018], b = [0, s[1], s[2] + .026], m1 = [k * L * .42, s[1] - L * .06, s[2] + L * .14 - .03], m2 = [k * L * .42, s[1] - L * .06, s[2] + L * .14 + .032]; tri(a, m1, b); tri(b, m1, m2); tri(m2, m1, tip); } if (i) { const q = spine(t - .04); tri([-.008, q[1], q[2]], [.008, q[1], q[2]], [0, s[1], s[2]]); } }
    const fg = new THREE.BufferGeometry(); fg.setAttribute('position', new THREE.Float32BufferAttribute(fp, 3)); fg.setAttribute('normal', new THREE.Float32BufferAttribute(fn, 3));
    const spots = [[-1.75, -.9], [1.8, -1.1], [-2.9, .1], [2.9, .2], [.2, -2.6]], fern = new THREE.InstancedMesh(fg, new THREE.MeshStandardMaterial({ side: THREE.DoubleSide, roughness: .7 }), spots.length * 8); let q = 0;
    for (const [x, z] of spots) for (let i = 0; i < 8; i++) { o.position.set(x, hgt(x, z) - .03, z); o.rotation.set(-.25 - R() * .35, i / 8 * 6.28 + R() * .5, 0, 'YXZ'); o.scale.setScalar(.65 + R() * .5); o.updateMatrix(); fern.setMatrixAt(q, o.matrix); fern.setColorAt(q++, col.setHSL(.24 + R() * .04, .55, .13 + R() * .1)); }
    fern.castShadow = fern.receiveShadow = true; g.add(fern);
    // 石頭
    const rk = new THREE.SphereGeometry(1, 48, 32), rp = rk.attributes.position; for (let i = 0; i < rp.count; i++) { const x = rp.getX(i), y = rp.getY(i), z = rp.getZ(i), s = .75 + fbm2(x * 1.3 + z, y * 1.3 + z * .7) * .55; rp.setXYZ(i, x * s, y * s * .7, z * s); } rk.computeVertexNormals();
    const rm = patch(new THREE.MeshStandardMaterial({ roughness: .9 }), `float k=fbm(wp*7.);vec3 r=mix(vec3(.09,.085,.075),vec3(.25,.24,.21),k);float m=smoothstep(.42,.6,fbm(wp*2.4)+.25*wp.y);diffuseColor.rgb=mix(r,mix(vec3(.03,.05,.01),vec3(.13,.18,.04),vn(wp*40.)),m);`);
    for (const [x, z, s] of [[-2.15, .55, .42], [1.65, .75, .24], [2.3, -.3, .5], [-1.2, -1.7, .55]]) { const m = new THREE.Mesh(rk, rm); m.position.set(x, hgt(x, z) + s * .15, z); m.scale.setScalar(s); m.rotation.y = x * 3; m.castShadow = m.receiveShadow = true; g.add(m); }
    return { group: g, update() { } };
  }
};
