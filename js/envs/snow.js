import * as THREE from 'three';
import { patch, fbm2, noise2 } from '../util.js';
export default {
  id: 'snow', name: '雪地', stages: ['起了薄霜', '結出冰花', '被冰包住', '埋進雪裡'],
  traits: { moisture: .8, bleed: .15, affinity: .25, opacity: .62, dry: .35, bleedColor: [.6, .75, .85] },
  glsl: `void lay_snow(vec3 d,vec4 a,vec4 b,float age,float sh,out float cov,out float h,out vec3 col,out float rough,out float opac){
    float f=a.b*.5+b.b*.35+a.a*.15+sh; float th=.95-age*1.05; float r=smoothstep(th,th+.16,f);
    float cry=smoothstep(.35,.95,b.b); float cap=smoothstep(1.25-age*1.05,1.5-age*1.05,d.y*.75+a.r*.6+.12);
    cap*=smoothstep(.45,.7,age); float ice=smoothstep(.35,.8,age);
    h=r*(.05+cry*.34)+ice*r*.22+cap*(.75+a.g*.55);
    vec3 fr=mix(vec3(.52,.68,.80),vec3(.93,.97,1.),cry); col=mix(fr*mix(1.,.9,ice),vec3(.90,.94,.98)*(.93+.1*b.r),cap);
    cov=max(max(r,cap),smoothstep(0.,.25,age)*.45); rough=mix(mix(.5,.14,ice*(1.-cry*.7)),.85,cap); opac=mix(mix(.45,.92,cry),1.,cap);
    opac=mix(opac,opac*.8,ice*(1.-cap)*(1.-cry));}`,
  gesture: { kind: 'hold', radius: .3, power: 1 },
  particle: { colors: ['#eaf6ff', '#cfe8f7', '#ffffff'], size: [.012, .03], gravity: 2.6, spread: .28, soft: .15, rate: 3, steam: true },
  sound: { rub: [5200, 2.2], amb: [260, .02] },
  air: { mode: 2, count: 170, color: '#ffffff', size: .035, night: .7 },
  bg: `
    float st=pow(hh(floor(d*150.)),260.)*uNight*smoothstep(.02,.12,el); c+=st*1.4;
    float w1=vn(vec3(az*1.6+uT*.015,uT*.03,2.)),w2=vn(vec3(az*7.-uT*.05,3.,uT*.04));float bx=el-.10-.12*w1;
    float au=exp(-max(bx,0.)*9.)*smoothstep(-.05,.02,bx)*(.35+.65*w2); c+=mix(vec3(.08,.85,.45),vec3(.35,.2,.75),clamp(bx*4.5,0.,1.))*au*uNight*.5;
    float az0=az,el0=el;az*=2.6;el=el*2.6;
    for(int k=0;k<2;k++){float fk=float(k);float r=.30-fk*.12+.17*(fbm(vec3(az*(1.5+fk),fk*4.,1.))-.4)*2.; float m=smoothstep(r+.012,r-.012,el);
      float sl=fbm(vec3(az*7.,el*13.+az*3.,fk)); vec3 sn=mix(uTop*.55+uHor*.25,uHor*.75+uSun*.38,smoothstep(.36,.62,sl+.12*sign(uDir.x)*sin(az*5.)))*(1.-uNight*.62); c=mix(c,mix(sn,uHor,.38-.22*fk),m);}
    float e2=el+.13;for(int k=0;k<3;k++){float fk=float(k);float px=az*(15.-fk*3.)+fk*7.3;float id=floor(px);float hs=hh(vec3(id,fk,1.));float w=1.5+.5*hs;
      float x=abs(fract(px)-.5+.3*(hs-.5))*w;float hill=.05+.06*vn(vec3(az*2.5,fk,4.));float th=.06+.12*hs;float y=(e2-hill)/th;float tier=.10*abs(fract(y*5.)-.0);
      float tree=smoothstep(.05,-.05,x-(1.-y)*.46-tier*(1.-y)+.04);float pine=max(tree*smoothstep(1.02,.9,y),smoothstep(.02,-.02,e2-hill));
      c=mix(c,mix(uHor,vec3(.05,.085,.09),.30+.17*fk)*(.35*uHor+.05+.38*(1.-uNight)),pine*.9);}
    el=el0;c=mix(c,(uHor*.65+uTop*.3)*(1.-uNight*.5),smoothstep(.015,-.06,el));`,
  sun(l) { return new THREE.Vector3(Math.sin(l.az) * 1.15, .26 + l.el * .5, .12 - .1 * Math.abs(l.az)).normalize(); },
  build() {
    const g = new THREE.Group();
    const hgt = (x, z) => { const r = Math.hypot(x, z); const far = Math.min(1, r / 3); return (fbm2(x * .42 + 8, z * .55 + 2) - .45) * 1.5 * far * far + .17 * Math.exp(-((r - .92) ** 2) * 9) + .012 * (noise2(x * 9, z * 9) - .5) - .02; };
    const geo = new THREE.PlaneGeometry(18, 13, 150, 120); geo.rotateX(-Math.PI / 2); geo.translate(0, 0, -1.5);
    const p = geo.attributes.position; for (let i = 0; i < p.count; i++) p.setY(i, hgt(p.getX(i), p.getZ(i))); geo.computeVertexNormals();
    const SN = `vec3 cl=floor(wp*85.);vec3 rr=hh3(cl);vec3 vd=normalize(cameraPosition-wp);float gl=step(.982,rr.x)*pow(max(0.,dot(normalize(rr-.5),normalize(vd+vec3(.4,.9,.2)))),12.);diffuseColor.rgb=vec3(.86,.90,.95)*(.94+.1*vn(wp*50.));diffuseColor.rgb+=gl*5.;rg=.8;`;
    const s = new THREE.Mesh(geo, patch(new THREE.MeshStandardMaterial({ roughness: .8 }), SN + 'diffuseColor.rgb*=1.-vec3(.55,.45,.32)*exp(-dot(wp.xz,wp.xz)*2.2);')); s.receiveShadow = true; g.add(s);
    const rk = new THREE.SphereGeometry(1, 48, 32), rp = rk.attributes.position; for (let i = 0; i < rp.count; i++) { const x = rp.getX(i), y = rp.getY(i), z = rp.getZ(i), q = .7 + fbm2(x * 1.4 + z, y * 1.6 + z * .8) * .6; rp.setXYZ(i, x * q, y * q * .75, z * q); } rk.computeVertexNormals();
    const rm = patch(new THREE.MeshStandardMaterial({ roughness: .8 }), `float k=fbm(wp*8.);diffuseColor.rgb=mix(vec3(.05,.052,.06),vec3(.17,.17,.18),k);float up=smoothstep(.45,.62,inverseTransformDirection(normalize(vNormal),viewMatrix).y+.4*(k-.5));diffuseColor.rgb=mix(diffuseColor.rgb,vec3(.86,.9,.95),up);`);
    for (const [x, z, q] of [[-2.3, -.6, .55], [2.05, -1.3, .75], [1.75, .85, .2], [-1.6, -2.4, .8]]) { const m = new THREE.Mesh(rk, rm); m.position.set(x, hgt(x, z) + q * .12, z); m.scale.setScalar(q); m.rotation.y = x * 2; m.castShadow = m.receiveShadow = true; g.add(m); }
    return { group: g, update() { } };
  }
};
