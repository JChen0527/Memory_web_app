// 掉落的粒子，以及空氣中的塵埃／螢火蟲／雪
import * as THREE from 'three';
export class Debris {
  constructor(n = 520) {
    this.n = n; this.i = 0; this.life = new Float32Array(n); this.max = new Float32Array(n).fill(1); this.v = new Float32Array(n * 3); this.g = new Float32Array(n);
    this.p = new Float32Array(n * 3); this.c = new Float32Array(n * 4); this.s = new Float32Array(n * 3); const g = this.geo = new THREE.BufferGeometry();
    g.setAttribute('position', new THREE.BufferAttribute(this.p, 3)); g.setAttribute('aC', new THREE.BufferAttribute(this.c, 4)); g.setAttribute('aS', new THREE.BufferAttribute(this.s, 3));
    this.u = { uLit: { value: new THREE.Color() }, uH: { value: 800 } };
    this.mesh = new THREE.Points(g, new THREE.ShaderMaterial({ transparent: true, depthWrite: false, uniforms: this.u,
      vertexShader: 'attribute vec4 aC;attribute vec3 aS;varying vec4 vC;varying vec2 vR;varying float vS;uniform float uH;void main(){vC=aC;vS=aS.y;vR=vec2(cos(aS.z),sin(aS.z));vec4 m=modelViewMatrix*vec4(position,1.);gl_Position=projectionMatrix*m;gl_PointSize=aS.x*uH*projectionMatrix[1][1]/-m.z;}',
      fragmentShader: 'varying vec4 vC;varying vec2 vR;varying float vS;uniform vec3 uLit;void main(){vec2 p=gl_PointCoord*2.-1.;p=mat2(vR.x,-vR.y,vR.y,vR.x)*p;p.y*=1.5;p.x+=.25*p.y*p.y;float r=length(p);float a=smoothstep(1.,1.-max(vS,.12),r)*vC.a;if(a<.01)discard;gl_FragColor=vec4(vC.rgb*uLit*(.8+.45*-p.y),a);\n#include <tonemapping_fragment>\n#include <colorspace_fragment>\n}' }));
    this.mesh.frustumCulled = false; this.col = new Map();
  }
  spawn(env, pos, dir, vel, n) {
    const q = env.particle; for (let k = 0; k < n; k++) {
      const i = this.i = (this.i + 1) % this.n, R = Math.random, steam = q.steam && R() < .45; this.max[i] = this.life[i] = steam ? 1.6 + R() : 1.1 + R() * 1.4;
      for (let a = 0; a < 3; a++) { this.p[i * 3 + a] = pos.getComponent(a) + (R() - .5) * .22 + dir.getComponent(a) * .05; this.v[i * 3 + a] = dir.getComponent(a) * (.25 + R() * .5) * q.spread * 1.6 + vel.getComponent(a) * (.1 + R() * .18) + (R() - .5) * q.spread; }
      if (steam) { this.v[i * 3 + 1] = .3 + R() * .3; this.v[i * 3] *= .3; this.v[i * 3 + 2] *= .4; } this.g[i] = steam ? -.05 : q.gravity;
      const h = steam ? '#dfeaf2' : q.colors[R() * q.colors.length | 0]; if (!this.col.has(h)) this.col.set(h, new THREE.Color(h)); const c = this.col.get(h);
      this.c.set([c.r, c.g, c.b, steam ? .09 : .95], i * 4); this.s.set([steam ? .3 + R() * .3 : q.size[0] + R() * R() * (q.size[1] - q.size[0]), steam ? 1 : q.soft, R() * 6.28], i * 3);
    }
  }
  update(dt) {
    for (let i = 0; i < this.n; i++) { if (this.life[i] <= 0) continue; this.life[i] -= dt; const k = i * 3; this.v[k + 1] -= this.g[i] * dt; const d = 1 - dt * 1.4; this.v[k] *= d; this.v[k + 1] *= d; this.v[k + 2] *= d; this.p[k] += this.v[k] * dt; this.p[k + 1] += this.v[k + 1] * dt; this.p[k + 2] += this.v[k + 2] * dt;
      if (this.p[k + 1] < .015 && this.g[i] > 0) { this.p[k + 1] = .015; this.v[k] *= .8; this.v[k + 2] *= .8; this.v[k + 1] = 0; } else this.s[k + 2] += dt * 3;
      if (this.life[i] <= 0) this.c[i * 4 + 3] = 0; else if (this.g[i] > 0) this.c[i * 4 + 3] = Math.min(.95, this.life[i] * 2.5); else { this.c[i * 4 + 3] = .1 * Math.min(1, this.life[i]); this.s[k] += dt * .15; } }
    for (const a of ['position', 'aC', 'aS']) this.geo.attributes[a].needsUpdate = true;
  }
}
export class Air {
  constructor() {
    const n = 180, r = new Float32Array(n * 3); for (let i = 0; i < r.length; i++) r[i] = Math.random(); const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.BufferAttribute(r, 3));
    this.u = { uT: { value: 0 }, uM: { value: 0 }, uC: { value: new THREE.Color() }, uS: { value: .02 }, uA: { value: 1 }, uN: { value: 0 }, uH: { value: 800 }, uK: { value: 180 } }; this.geo = g;
    this.mesh = new THREE.Points(g, new THREE.ShaderMaterial({ transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, uniforms: this.u,
      vertexShader: `uniform float uT,uM,uS,uA,uN,uH;varying float vA;void main(){vec3 r=position;vec3 p=(r-.5)*vec3(7.,4.6,4.5)+vec3(0.,2.2,.6);float ph=r.x*40.+r.y*17.;
        if(uM<.5){p+=vec3(sin(uT*.11+ph),sin(uT*.09+ph*2.),cos(uT*.08+ph))*.4;vA=.25+.3*sin(uT*.8+ph);}
        else if(uM<1.5){p.y=.3+r.y*2.6;p+=vec3(sin(uT*.35+ph),.4*sin(uT*.5+ph*2.),cos(uT*.3+ph))*.5;vA=mix(.22,pow(max(0.,sin(uT*(.7+r.z)+ph)),3.)*1.6,uN);}
        else{p.y=4.5-mod(r.y*4.5+uT*(.22+.25*r.z),4.5);p.x+=sin(uT*.5+ph)*.25+mod(uT*.05,1.);vA=.75;}
        vA*=uA;vec4 m=modelViewMatrix*vec4(p,1.);gl_Position=projectionMatrix*m;gl_PointSize=uS*(.5+r.z)*uH*projectionMatrix[1][1]/-m.z;}`,
      fragmentShader: 'uniform vec3 uC;varying float vA;void main(){float r=length(gl_PointCoord*2.-1.);float a=pow(max(0.,1.-r),1.6)*vA;gl_FragColor=vec4(uC*a,a);\n#include <colorspace_fragment>\n}' }));
    this.mesh.frustumCulled = false;
  }
  set(a, night) { this.u.uM.value = a.mode; this.u.uC.value.set(a.color); this.u.uS.value = a.size * (a.mode === 1 && night < .5 ? .45 : 1); this.u.uN.value = night; this.u.uA.value = a.mode === 1 ? 1 : 1 - night * (1 - a.night); this.geo.setDrawRange(0, a.count); }
}
