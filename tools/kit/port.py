# ===== taking a ball out: a door of light, like the skin of warm water. The ball falls in, the door carries us to its scene, and it is popped out there =====
SH = r'''const PORT=LIB+`uniform sampler2D A,B,C2,D;uniform vec2 b0,d0;uniform float R0,R1,r1,r2,k1,k2,bs,lit,tm,done,wl;
float rim(vec2 q,vec2 c,float r,float s){vec2 v=q-c;float a=atan(v.y,v.x),n=.035*sin(a*3.+tm*2.1+s)+.022*sin(a*5.-tm*2.9+s*2.)+.012*sin(a*9.+tm*4.3);return length(v)-r*(1.+n*(1.-smoothstep(1.1,2.2,r)));}
vec3 tex(sampler2D t,vec2 q,float ar){vec2 u=q/vec2(ar,1.)*.5+.5;u=1.-abs(1.-mod(u,2.));vec3 c=texture(t,u).rgb;return c*c;}
vec3 glow(vec2 v){float l=length(v);vec2 d=v/max(l,.001);float tw=l*1.6-tm*.5,c=cos(tw),z=sin(tw);d=mat2(c,z,-z,c)*d;float f=vn(d*1.7+vec2(l*3.-tm*1.1,l*2.+7.))*.65+vn(d*3.6+vec2(l*6.-tm*1.9,3.))*.35;return mix(vec3(.80,.40,.12),vec3(1.,.84,.54),smoothstep(.22,.85,f+.45*exp(-l*l*5.)))*(.50+.55*f);}
vec4 ball(sampler2D t,vec2 q,vec2 at,float sz,vec2 b,float R,float ar,float ang){vec2 l=(q-at)/max(sz,.001);float c=cos(ang),s=sin(ang);l=mat2(c,s,-s,c)*l;return vec4(tex(t,b+l*R,ar),1.-smoothstep(.955,.995,length(l)));}
float dots(vec2 q,vec2 c,float r,float k,float s){float v=0.;for(int i=0;i<26;i++){float f=float(i),h=h1(vec2(f,s)),g=h1(vec2(f+9.,s));float a=h*6.283+tm*(.5+g)*(g>.5?1.:-1.);vec2 p=c+vec2(cos(a),sin(a))*r*(1.02+.5*k*g+.07*sin(tm*3.+f));vec2 d=q-p;v+=.000032*(1.+2.*g)/(dot(d,d)+.00004);}return v;}
void main(){float ar=R.x/R.y;vec2 q=(uv*2.-1.)*vec2(ar,1.);vec3 c;
 // where we come from, and through the door where we are going
 vec2 v=q-b0;float s=rim(q,b0,r1,0.),near=exp(-abs(s)*9.)*smoothstep(0.,.1,r1);vec2 n=v/max(length(v),.001);
 c=tex(B,q-n*near*.10*step(0.,s),ar);c+=vec3(1.,.72,.36)*exp(-max(s,0.)*7.)*.30*smoothstep(0.,.2,r1);
 if(r1>.002){float w=smoothstep(.006,-.006,s);vec2 g=q+n*near*.16+.02*near*vec2(sin(v.y*22.+tm*5.),cos(v.x*22.-tm*4.));vec3 in0=mix(glow(v/max(r1,.05)),tex(C2,g,ar),lit);c=mix(c,in0,w);}
 if(k1<1.){vec4 b=ball(A,q,b0,R0*(1.-.92*k1),b0,R0,ar,k1*k1*2.2);b.rgb=mix(b.rgb,vec3(1.,.90,.68)*1.2,smoothstep(.35,1.,k1)*.9);c=mix(c,b.rgb,b.a*(1.-smoothstep(.82,1.,k1)));}
 float e=exp(-s*s*4200.)+.24*exp(-abs(s)*24.);float vis=smoothstep(0.,.12,r1)*(1.-smoothstep(1.6,2.8,r1));c+=vec3(1.,.82,.50)*e*1.5*vis;c+=vec3(1.,.80,.45)*dots(q,b0,r1,1.,1.)*vis*2.5;
 // over there: a pool opens in the air, bulges, and lets the ball go
 if(lit>.99&&r2>.002){vec2 u=q-d0;float t=rim(q,d0,r2,4.);float w=smoothstep(.006,-.006,t),z=exp(-abs(t)*11.);vec2 m=u/max(length(u),.001);vec3 bg=tex(C2,q-m*z*.09,ar);c=mix(c,bg,smoothstep(.5,.0,t));c=mix(c,glow(u/max(r2,.05)),w*(1.-.55*k2));c+=vec3(1.,.82,.50)*(exp(-t*t*4200.)*1.3+.20*exp(-abs(t)*18.));}
 if(lit>.99&&bs>.001){vec4 b=ball(D,q,d0,R1*bs,d0,R1,ar,(1.-k2)*-1.4*(1.-wl));{vec2 l=(q-d0)/max(R1*bs,.001);float f=dot(l,l);b.rgb+=vec3(1.,.72,.38)*(.10+.75*f*f)*(1.-k2)*wl+vec3(.9,.68,.4)*.10*wl*(1.-done);}b.rgb=mix(vec3(1.,.92,.72)*1.2,b.rgb,smoothstep(.0,.30,k2));c=mix(c,b.rgb,b.a);
  float t=length(q-d0)-R1*(1.+k2*1.9);c+=vec3(1.,.84,.55)*(exp(-t*t*900.)*.55*(1.-k2)+dots(q,d0,R1*(1.+k2*1.3),1.,5.)*3.*(1.-k2))*smoothstep(.02,.2,k2);}
 c=mix(c,tex(D,q,ar),done);O=vec4(sqrt(clamp(c/(1.+max(vec3(0.),c-.75)*.6),0.,1.)),1.);}`;
'''
JS = r'''
 const pop=x=>{const c=1.9;return 1+(c+1)*Math.pow(x-1,3)+c*Math.pow(x-1,2);};
 // ball i goes through the door; the promise settles when it is in, and the door stays open until arrive()
 function send(i,rate){const b=balls[i];if(!b||b.ghost||still.matches||SW)return Promise.resolve();mk('port',VS,PORT);sel=-1;drag=null;tilt=[0,0];rest=9;const at=balls.map(o=>o.p),far=[0,0,-99];frame(0);const W=cv.width,H=cv.height,[u,v,z]=onScreen(b.p);
  const A=grab('a');balls.forEach((o,j)=>{o.p=j===i?far:at[j];});frame(0);const B=grab('b');parts=[];const back=()=>balls.forEach((o,j)=>{o.p=at[j]||o.p;});return new Promise(ok=>{SW={port:1,rate:rate||1,s:0,tm:0,A,B,back,b0:[(u*2-1)*W/H,1-v*2],R0:b.r/z/C.fov[1]*Math.max(1,W/H/PA),ok};wake=T;});}
 // j: which ball comes out here (-1: none of them). In a room the others stay where they are
 function arrive(j=0){const S=SW;if(!S||!S.port)return Promise.resolve();SW=null;if(st.mode==='inside'){S.back();return Promise.resolve();}const b=balls[j],W=cv.width,H=cv.height;S.ar=W/H;sel=-1;
  if(!b||b.ghost){frame(0);S.C=S.D=grab('d');S.none=1;S.d0=S.b0;S.R1=0;}else{const g=ground(b.p[0],b.p[1])+b.r+(many?.30:.55);b.p[2]=many?Math.max(b.p[2],g):Math.min(b.p[2],g);b.v=[0,0,0];frame(0);const at=b.p,[u,v,z]=onScreen(at);S.D=grab('d');const r0=rest;rest=9;b.p=[0,0,-99];frame(0);S.C=grab('c');b.p=at;rest=many?0:r0;S.d0=[(u*2-1)*W/H,1-v*2];S.R1=b.r/z/C.fov[1]*Math.max(1,W/H/PA);}
  parts=[];return new Promise(ok=>{S.ok=ok;S.there=1;SW=S;wake=T;});}
 function porting(dt,W,H){const S=SW,pr=prog.port,f=(a,b)=>clamp((S.s-a)/(b-a));S.tm+=dt;S.s+=dt*S.rate*(S.quick?2.5:1);if(!S.there&&S.s>=1.15){S.s=1.15;if(!S.held){S.held=1;S.ok();}}const s=S.s;wake=T;
  gl.useProgram(pr.p);gl.uniform2f(pr.u.R,W,H);[['A',S.A],['B',S.B],['C2',S.C||S.B],['D',S.D||S.A]].forEach(([n,t],i)=>{gl.activeTexture(gl.TEXTURE0+i);gl.bindTexture(gl.TEXTURE_2D,t);gl.uniform1i(pr.u[n],i);});gl.activeTexture(gl.TEXTURE0);
  const k2=f(2.15,2.75),big=Math.hypot(W/H,1)*2+.4;gl.uniform2fv(pr.u.b0,S.b0);gl.uniform2fv(pr.u.d0,S.d0||S.b0);
  for(const[k,v]of Object.entries({R0:S.R0,R1:S.R1??S.R0,r1:pop(f(0,.6))*S.R0*1.55+Math.pow(f(1.3,2.05),2.2)*big,r2:(S.R1||0)*1.45*pop(f(1.75,2.15))*(1-ease(f(2.4,2.85))),k1:f(.35,1.1),k2,bs:s<2.12||S.none?0:.12+.88*pop(f(2.12,2.6)),lit:S.there?ease(f(1.15,1.5)):0,tm:S.tm,wl:many&&S.there?1:0,done:ease(f(2.75,2.95))}))gl.uniform1f(pr.u[k],v);quad(pr);if(s>=(S.none?2.1:2.97)){SW=null;S.ok();}}
'''
def apply(s):
    def rep(a,b,n=1):
        nonlocal s
        assert a in s,a[:80]; s=s.replace(a,b,n)
    i=s.index("const PV=`#version"); s=s[:i]+SH+s[i:]
    rep(" const swAt=",JS+" const swAt=")
    rep("if(SW)return sucking(dt,W,H,w,h);","if(SW)return SW.port?porting(dt,W,H):sucking(dt,W,H,w,h);")
    rep("const down=e=>{if(!ready||SW)return;","const down=e=>{if(SW&&SW.port)SW.quick=1;if(!ready||SW)return;")
    rep("finish,swallow,","finish,swallow,send,arrive,")
    return s
