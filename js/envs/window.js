import * as THREE from 'three';
import { patch, CONTACT, bakeTex, mergeTris } from '../util.js';
export default {
  id: 'window', name: '老窗邊', stages: ['光澤霧了', '開始長鏽', '鏽斑蔓延', '整顆都是鏽'],
  traits: { moisture: .2, bleed: 1, affinity: -.3, opacity: 1, dry: 1, bleedColor: [.34, .1, .02] },
  glsl: `void lay_window(vec3 d,vec4 a,vec4 b,float age,float sh,out float cov,out float h,out vec3 col,out float rough,out float opac){
    float f=a.r*.8+a.a*.2+sh-(b.a-.5)*.12; float th=1.02-age*1.12;
    float r=smoothstep(th,th+.13,f); float dust=smoothstep(0.,.3,age);
    float deep=smoothstep(th+.08,th+.4,f);
    float fl=b.r*.6+b.g*.4;
    h=r*(.10+fl*.34*(.35+deep))-deep*smoothstep(.6,.3,b.r)*.2;
    vec3 rust=mix(vec3(.44,.17,.05),vec3(.20,.068,.024),smoothstep(.3,.7,a.a*.6+fl*.4));
    rust=mix(rust,vec3(.10,.035,.018),deep*smoothstep(.55,.3,b.r)); rust=mix(rust,vec3(.58,.29,.10),smoothstep(.62,.85,b.r)*.5);
    rust*=.8+.5*a.a;
    cov=max(r,dust*.55); col=mix(vec3(.42,.27,.12),rust,r); rough=mix(.62,.95,r); opac=mix(.75,1.,r);}`,
  gesture: { kind: 'rub', radius: .33, power: 1 },
  particle: { colors: ['#a4481a', '#6e2a10', '#d08a3c', '#8a3813'], size: [.012, .035], gravity: 1.5, spread: .5, soft: .3, rate: 7 },
  sound: { rub: [2600, .8], amb: [420, .012] },
  air: { mode: 0, count: 90, color: '#ffe2ac', size: .022, night: .25 },
  bg: `
    float az0=az,el0=el;az*=3.2;el=el*3.2+.12;
    for(int k=0;k<3;k++){float fk=float(k);float n=7.+fk*5.;float x=az*n/1.6+fk*3.7;float id=floor(x);float fx=fract(x);
      float hgt=.5-fk*.13+hh(vec3(id,fk,3.))*.34-.12*fk; float e=smoothstep(.02,.12,fx)*smoothstep(.98,.88,fx);
      float m=smoothstep(hgt+.035,hgt-.035,el)*(1.-fk*0.)*e; 
      vec3 bc=mix(vec3(.44,.40,.35),vec3(.50,.36,.28),hh(vec3(id,fk,8.)))*(.45+.3*hh(vec3(id,1.,fk)));
      vec3 lit=bc*(uHor*.75+uSun*.35)*(1.-uNight*.93)+uHor*uNight*.12; lit=mix(lit,uHor,(.42-fk*.17)*(1.-uNight*.4));
      float nc=floor(max(2.,1.6/n*17.+hh(vec3(id,4.,fk))*1.5));vec2 g=vec2(fx*nc,el*(15.+3.*hh(vec3(id,fk,2.))));vec2 gi=floor(g);vec2 gf=fract(g)-.5;float on=hh(vec3(gi+id*7.,fk));
      float w=disc(gf,.44,.3); lit*=1.-w*.16*(1.-uNight);
      lit+=w*step(.70,on)*(.35+.65*hh(vec3(gi,id)))*mix(vec3(1.,.62,.25),vec3(.75,.88,1.),step(.93,on))*uNight*.6;
      c=mix(c,lit,m);}
    vec2 q=vec2(az*5.,el*5.);vec2 qi=floor(q);vec2 qo=hh3(vec3(qi,5.)).xy*.5+.25;float bk=disc(fract(q)-qo,.3,.07);
    c+=bk*step(.55,hh(vec3(qi,2.)))*smoothstep(.25,-.05,el)*mix(vec3(1.,.55,.2),vec3(1.,.3,.2),step(.85,hh(vec3(qi,9.))))*uNight*.75;
    az=az0;el=el0;
    if(d.z>.0){vec3 room=mix(vec3(.34,.25,.17)*(uHor*.6+.12),vec3(.30,.16,.07),uNight)*(.55+.45*smoothstep(-.6,.8,el));
      float lamp=disc(vec2(atan(d.x,d.z)-.7,el-.45),.3,.22); room+=lamp*vec3(1.,.62,.28)*(.35+uNight*1.6);
      c=mix(c,room,smoothstep(0.,.25,d.z));}
    c=mix(c,vec3(.20,.16,.12)*(uHor+.1),smoothstep(-.02,-.35,el));`,
  sun(l) { return new THREE.Vector3(Math.sin(l.az) * 1.1, .34 + l.el * .62, -.62 + .25 * Math.abs(l.az)).normalize(); },
  build({ renderer }) {
    const g = new THREE.Group();
    // 磨石子窗台
    const terr = bakeTex(renderer, 2048, 1024, `vec3 p=vec3(vUv*vec2(2.,1.),0.);
      vec3 base=vec3(.40,.385,.345)*(.86+.2*fbm(p*9.))*(.93+.14*vn(p*300.));
      vec3 v=voro(p*52.);float e=smoothstep(.06,.13,v.y-v.x)*smoothstep(.62,.5,v.x);
      vec3 ch=v.z<.35?vec3(.70,.67,.60):v.z<.55?vec3(.10,.10,.095):v.z<.75?vec3(.42,.20,.13):v.z<.9?vec3(.52,.44,.30):vec3(.16,.24,.19);
      ch*=.8+.4*vn(p*90.);vec3 c=mix(base,ch,e*step(.2,hh3(floor(p*52.)+v.z).y+.35));
      vec3 w=voro(p*130.+4.);c=mix(c,w.z<.5?vec3(.62,.6,.54):vec3(.15,.14,.13),smoothstep(.1,.2,w.y-w.x)*step(.55,w.z*.6+vn(p*40.)*.5)*(1.-e));
      float stain=fbm(p*3.+9.);c*=.80+.35*stain; o=vec4(c,.18+.25*stain+.15*(1.-e));`);
    const top = new THREE.PlaneGeometry(14, 7); top.rotateX(-Math.PI / 2); top.translate(0, 0, 1.8);
    const sill = new THREE.Mesh(top, patch(new THREE.MeshStandardMaterial({ map: terr, roughness: .3 }), 'rg=.2+.45*sampledDiffuseColor.a;diffuseColor.a=1.;' + CONTACT));
    sill.receiveShadow = true; g.add(sill);
    // 木窗框
    const wood = patch(new THREE.MeshStandardMaterial({ color: '#5a3a22', roughness: .55 }), `float gr=vn(vec3(wp.x*3.,wp.y*3.,wp.z*3.)*vec3(9.,1.2,9.)+vn(wp*2.)*3.);diffuseColor.rgb*=.55+.7*gr;rg=.45+.3*gr;float ch=smoothstep(.70,.74,fbm(wp*vec3(5.,2.,5.)));diffuseColor.rgb=mix(diffuseColor.rgb,vec3(.36,.28,.19),ch*.7);`);
    const B = (w, h, d, x, y, z) => { const m = new THREE.Mesh(new THREE.BoxGeometry(w, h, d), wood); m.position.set(x, y, z); m.castShadow = m.receiveShadow = true; g.add(m); };
    B(12, .22, .3, 0, .11, -1.55); B(.24, 9, .3, -2.75, 4.3, -1.55); B(.24, 9, .3, 2.75, 4.3, -1.55); B(12, .22, .3, 0, 5.2, -1.55);
    // 鐵窗花
    const iron = patch(new THREE.MeshStandardMaterial({ color: '#7f9a8a', roughness: .5, metalness: .1 }), `float r=smoothstep(.52,.66,fbm(wp*6.)+.12*smoothstep(1.2,.2,wp.y));diffuseColor.rgb=mix(diffuseColor.rgb*(.85+.3*vn(wp*30.)),mix(vec3(.30,.1,.03),vec3(.5,.2,.06),vn(wp*40.)),r);rg=mix(.45,.95,r);`);
    const L = [], M = (x, y, z = 0, rz = 0, s = 1) => new THREE.Matrix4().compose(new THREE.Vector3(x, y, z), new THREE.Quaternion().setFromEuler(new THREE.Euler(0, 0, rz)), new THREE.Vector3(s, s, s));
    const bar = new THREE.CylinderGeometry(.028, .028, 7, 8), hbar = new THREE.CylinderGeometry(.028, .028, 11, 8);
    for (let x = -5; x <= 5; x++) L.push({ geo: bar, m: M(x * 1.0, 3.2) });
    for (const y of [.75, 1.75, 2.75, 3.75, 4.75]) L.push({ geo: hbar, m: M(0, y, 0, Math.PI / 2) });
    const spiral = s => { const p = []; for (let i = 0; i <= 40; i++) { const t = i / 40, a = t * Math.PI * 3.1, r = .235 * (1 - t * .78); p.push(new THREE.Vector3(s * (.22 - Math.cos(a) * r), Math.sin(a) * r, 0)); } return new THREE.TubeGeometry(new THREE.CatmullRomCurve3(p), 44, .017, 6); };
    const s1 = spiral(1), s2 = spiral(-1), ring = new THREE.TorusGeometry(.12, .017, 6, 26), dia = new THREE.TorusGeometry(.44, .017, 6, 4);
    for (let x = -4; x <= 3; x++) for (let r = 0; r < 4; r++) {
      const cx = x + .5, cy = 1.25 + r;
      if ((x + r) & 1) { L.push({ geo: ring, m: M(cx, cy) }, { geo: dia, m: M(cx, cy) }); for (let k = 0; k < 4; k++) L.push({ geo: ring, m: M(cx + Math.cos(k * 1.571 + .785) * .22, cy + Math.sin(k * 1.571 + .785) * .22, 0, 0, .8) }); }
      else L.push({ geo: s1, m: M(cx, cy + .22) }, { geo: s2, m: M(cx, cy + .22) }, { geo: s1, m: M(cx, cy - .22, 0, Math.PI) }, { geo: s2, m: M(cx, cy - .22, 0, Math.PI) });
    }
    const gr = new THREE.Mesh(mergeTris(L), iron); gr.position.z = -1.95; gr.castShadow = true; g.add(gr);
    return { group: g, update() { } };
  }
};
