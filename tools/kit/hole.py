# ===== deleting: a black hole takes the ball · title without a box · cards cropped to a chosen shape =====
HOLE = r'''const HOLE=LIB+`uniform sampler2D A,B;uniform vec2 hc,b0,bp;uniform float R0,sz,g,u,ang,tm,fl;
float fbh(vec2 p){return vn(p)*.55+vn(p*2.1+7.)*.28+vn(p*4.3+3.)*.17;}
vec2 mir(vec2 v){return 1.-abs(1.-mod(v,2.));}
void main(){float ar=R.x/R.y;vec2 q=(uv*2.-1.)*vec2(ar,1.),p=q-hc;vec3 c;float gg=max(g,.004),k=11.2/gg;
 // light bends around the hole: walk each ray past it, picking up the disc where it crosses
 const float CI=.52,SI=.854;vec3 nn=normalize(vec3(-.83*SI,.56*SI,-CI)),e1=normalize(cross(nn,vec3(0.,0.,1.))),e2=cross(nn,e1);
 vec3 x=vec3(p*k,-17.),d=vec3(0.,0.,1.);float L=dot(cross(x,d),cross(x,d)),w=1.;vec3 acc=vec3(0.);bool cap=false;
 if(L<900.){for(int i=0;i<64;i++){float r=length(x);if(r<1.02){cap=true;break;}if(x.z>17.||r>40.)break;float h=clamp(r*.15,.05,2.4);vec3 y=x+d*h;float a0=dot(x,nn),a1=dot(y,nn);
   if(a0*a1<0.){vec3 z=mix(x,y,a0/(a0-a1));float rd=length(z);if(rd>2.1&&rd<17.){float an=atan(dot(z,e2),dot(z,e1)),lr=log(rd),t=tm*7./pow(rd,1.1)+tm*.9,a=an-t+lr*2.6;vec2 cs=vec2(cos(a),sin(a));
     float n=fbh(cs*1.7+vec2(lr*8.,-lr*6.5)),f=fbh(cs*4.+vec2(-lr*22.,lr*19.));float al=smoothstep(2.1,3.,rd)*(1.-smoothstep(10.,17.,rd))*clamp(smoothstep(.26,.72,n)*(.55+.75*f)+.16*smoothstep(7.,3.,rd),0.,1.);
     float hot=pow(3.2/rd,1.5);vec3 v=normalize(cross(nn,z));float dop=pow(1.-.42*dot(v,d),2.6);vec3 col=mix(vec3(.85,.22,.05),vec3(1.,.62,.24),smoothstep(.10,.42,hot));col=mix(col,vec3(1.,.93,.80),smoothstep(.42,1.05,hot));
     al*=smoothstep(.02,.5,g);acc+=w*al*col*(.34+1.35*hot)*dop*(.55+.8*f);w*=1.-al*.88;}}
   d+=-1.5*L*x/(r*r*r*r*r)*h;x=y;}}
 vec2 s=p;if(L<900.&&!cap)s=(x.xy+d.xy*max(0.,17.-x.z)/max(d.z,.12))/k;float r=length(p),tw=g*(1.5*exp(-r*2.6)+.25*fl);float ca=cos(tw),sa=sin(tw);s=mat2(ca,sa,-sa,ca)*s*(1.+.10*g);
 vec3 bg=texture(B,mir(((s+hc)/vec2(ar,1.))*.5+.5)).rgb;bg*=bg;bg*=mix(1.,smoothstep(3.,9.5,sqrt(L)),smoothstep(.1,.7,g));bg*=mix(1.,.20+.22*smoothstep(.1,1.1,r),smoothstep(0.,.8,g));
 c=(cap?vec3(0.):bg*w)+acc;c+=vec3(1.,.70,.36)*.02*g/(.12+r*r*3.)*(cap?0.:1.);
 // the ball: broken up and drawn out towards the hole
 if(sz>.001){vec2 l=q-bp,e=normalize(hc-bp+1e-4),o=vec2(-e.y,e.x);vec2 m=vec2(dot(l,e)/(1.+2.4*u*u),dot(l,o)*(1.+1.1*u));l=e*m.x+o*m.y;float cb=cos(ang),sb=sin(ang);l=mat2(cb,sb,-sb,cb)*l/sz;
  if(dot(l,l)<1.7){vec2 id=floor(l*4.5+vn(l*3.)*1.5),j=vec2(h1(id+3.),h1(id+8.))-.5;float br=smoothstep(.03,.5,u);vec2 l2=l-j*br*.75;float n=h1(id+1.7)*.75+vn(l*9.)*.25,al=(1.-smoothstep(.965,1.,length(l2)))*smoothstep(u*1.25-.12,u*1.25-.02,n+.03);
   vec3 b=texture(A,((b0+l2*R0)/vec2(ar,1.))*.5+.5).rgb;b*=b;vec2 cc=fract(l*4.5+vn(l*3.)*1.5);float ed=min(min(cc.x,1.-cc.x),min(cc.y,1.-cc.y));b*=mix(1.,smoothstep(0.,.10,ed),br*.8);b+=vec3(1.,.55,.18)*(smoothstep(.10,.0,n-u*1.25)*step(.02,u)*1.4+br*.35*smoothstep(.09,.0,ed));c=mix(c,b,al);}}
 float rr=(fl>0.?abs(r-fl*1.9):9.);c+=vec3(1.,.80,.5)*(exp(-rr*rr*160.)*(1.-fl)*.8+exp(-r*r*mix(500.,30.,fl))*(fl>0.?1.-fl:0.)*2.);
 c=c/(1.+max(vec3(0.),c-.55)*.55);O=vec4(sqrt(clamp(c,0.,1.)),1.);}`;
'''
KIT = r'''
 /* a black hole takes ball i: two still pictures (only that ball / everything else) are bent and mixed by HOLE */
 let SW=null;const GRAB={};const grab=n=>{const t=GRAB[n]=GRAB[n]||gl.createTexture();gl.bindTexture(gl.TEXTURE_2D,t);gl.copyTexImage2D(gl.TEXTURE_2D,0,gl.RGB,0,0,cv.width,cv.height,0);for(const[k,v]of[[gl.TEXTURE_MIN_FILTER,gl.LINEAR],[gl.TEXTURE_MAG_FILTER,gl.LINEAR],[gl.TEXTURE_WRAP_S,gl.CLAMP_TO_EDGE],[gl.TEXTURE_WRAP_T,gl.CLAMP_TO_EDGE]])gl.texParameteri(gl.TEXTURE_2D,k,v);return t;};
 function swallow(i){const b=balls[i];if(!b||b.ghost||still.matches||st.mode==='inside'||SW)return Promise.resolve();mk('hole',VS,HOLE);sel=-1;drag=null;tilt=[0,0];rest=9;const at=balls.map(o=>o.p),far=[0,0,-99];frame(0);const W=cv.width,H=cv.height,ar=W/H,[u,v,z]=proj(b.p),R0=b.r/z/C.fov[1]*1.0;
  balls.forEach((o,j)=>{if(j!==i)o.p=far;});frame(0);const A=grab('a'),b0=[(u*2-1)*ar,1-v*2],bits=[],px=new Uint8Array(4);for(let n=0;n<190;n++){const a=Math.random()*6.283,r=Math.sqrt(Math.random())*.9,o=[Math.cos(a)*r,Math.sin(a)*r];gl.readPixels(clamp((b0[0]+o[0]*R0)/ar*.5+.5)*(W-1)|0,clamp((b0[1]+o[1]*R0)*.5+.5)*(H-1)|0,1,1,gl.RGBA,gl.UNSIGNED_BYTE,px);const l=1.15;bits.push({o,t:1.15+Math.random()*1.35,d:.75+Math.random()*.6,s:1.6+Math.random()**2*5,a:Math.random()*6,c:`rgb(${px[0]*l|0},${px[1]*l|0},${px[2]*l|0})`,h:Math.random()});}
  balls.forEach((o,j)=>{o.p=j===i?far:at[j];});frame(0);const B=grab('b');parts=[];return new Promise(ok=>{SW={s:0,A,B,b0,R0,bits,ok,hc:[0,.10]};wake=T;});}
 const swAt=(W,s)=>{const e=ease(clamp(s/1.05)),u=clamp((s-1.05)/1.85),dx=W.b0[0]-W.hc[0],dy=W.b0[1]-W.hc[1],r0=Math.hypot(dx,dy),r=(r0+(.46-r0)*e)*Math.pow(1-u,.85),a=Math.atan2(dy,dx)+.9*e*e+7.4*u*u*.75+1.6*u;return{e,u,p:[W.hc[0]+Math.cos(a)*r*.8,W.hc[1]+Math.sin(a)*r],r,a};};
 function sucking(dt,W,H,w,h){const S=SW,pr=prog.hole;S.s+=dt;const s=S.s,b=swAt(S,s);wake=T;gl.useProgram(pr.p);gl.uniform2f(pr.u.R,W,H);gl.activeTexture(gl.TEXTURE0);gl.bindTexture(gl.TEXTURE_2D,S.A);gl.uniform1i(pr.u.A,0);gl.activeTexture(gl.TEXTURE1);gl.bindTexture(gl.TEXTURE_2D,S.B);gl.uniform1i(pr.u.B,1);gl.activeTexture(gl.TEXTURE0);
  gl.uniform2fv(pr.u.hc,S.hc);gl.uniform2fv(pr.u.b0,S.b0);gl.uniform2fv(pr.u.bp,b.p);const fl=clamp((s-3.85)/.75);for(const[k,v]of Object.entries({R0:S.R0,sz:b.u>=1?0:(S.R0+(.17-S.R0)*b.e)*Math.pow(1-b.u,.6),g:ease(clamp(s/1.25))*(1-ease(clamp((s-3.2)/.7)))*(1+.10*Math.exp(-(((s-2.85)/.16)**2))),u:b.u,ang:-.5*b.e-3.2*b.u*b.u,tm:s,fl}))gl.uniform1f(pr.u[k],v);quad(pr);
  if(ov){const o=opt.overlay;if(o.width!==w||o.height!==h){o.width=w;o.height=h;}ov.clearRect(0,0,w,h);for(const q of S.bits){const v=(s-q.t)/q.d;if(v<0||v>1)continue;const k=swAt(S,q.t),z=(S.R0+(.17-S.R0)*k.e)*Math.pow(1-k.u,.6),x0=k.p[0]+q.o[0]*z-S.hc[0],y0=k.p[1]+q.o[1]*z-S.hc[1],r=Math.hypot(x0,y0)*Math.pow(1-v,.75)*(1+.35*Math.sin(v*3.14)*(q.h-.2)),a=Math.atan2(y0,x0)+v*(1.2+3.2*v),x=(S.hc[0]+Math.cos(a)*r)*h/2+w/2,y=h/2-(S.hc[1]+Math.sin(a)*r)*h/2,m=q.s*(1-v*.75);
    if(r<.055)continue;ov.save();ov.translate(x,y);ov.rotate(-a+1.57);ov.scale(1+v*2.2,1);ov.rotate(q.a+v*6);ov.globalAlpha=Math.min(1,v*8);ov.fillStyle=q.h<.22?'#ffcf87':q.c;ov.beginPath();ov.moveTo(-m,-m*.5);ov.lineTo(m*.9,-m*.2);ov.lineTo(-m*.1,m*.8);ov.fill();ov.restore();}ov.globalAlpha=1;}
  if(s>=4.6){SW=null;ov&&ov.clearRect(0,0,w,h);S.ok();}}
'''
def apply(s):
    def rep(a,b,n=1):
        nonlocal s
        assert a in s,a[:90]; s=s.replace(a,b) if n==0 else s.replace(a,b,n)
    rep("const PV=`#version 300 es",HOLE+"const PV=`#version 300 es")
    rep(" function frame(dt){",KIT+" function frame(dt){")
    rep("gl.viewport(0,0,W,H);\n  const com=","gl.viewport(0,0,W,H);if(SW)return sucking(dt,W,H,w,h);\n  const com=")
    rep("const down=e=>{if(!ready)return;","const down=e=>{if(!ready||SW)return;")
    rep("st,I,opt,go,shake,finish,","st,I,opt,go,shake,finish,swallow,")
    # title: the dark halo behind the words melts away before the edge of its picture
    rep("vec2 g=texture(TT,u).rg;","vec2 g=texture(TT,u).rg;{vec2 w=smoothstep(vec2(0.),vec2(.17,.24),u)*smoothstep(vec2(0.),vec2(.17,.24),1.-u);g.g*=w.x*w.y*.8;}")
    # cards: show the middle of a file in the chosen shape
    rep("uniform vec2 asp[6];","uniform vec2 asp[6],crp[6];")
    rep("vec4 pic0(int i,vec2 u,float l){return","vec4 pic0(int i,vec2 u,float l){u=(clamp(u,.002,.998)-.5)*crp[i]+.5;return")
    rep("const a=clamp(Math.sqrt(w/h),.6,1.7),","const fit=x&&x.fit||w/h,crp=x&&x.fit?[Math.min(1,fit*h/w),Math.min(1,w/h/fit)]:[1,1],a=clamp(Math.sqrt(fit),.6,1.7),")
    rep("asp,src,live,kd,...x}","asp,crp,src,live,kd,...x}")
    rep("m.w,m.h,m.video?1:0)","m.w,m.h,m.video?1:0,{fit:m.fit})")
    rep("gl.uniform2fv(pr.u.asp,","gl.uniform2fv(pr.u.crp,[0,1,2,3,4,5].flatMap(i=>(MD[i]||MD[0]).crp));gl.uniform2fv(pr.u.asp,")
    # 思源宋體: name plate, title of sparks. The letter inside stays handwritten
    rep('''x.font='100px "LXGW WenKai TC","Kaiti TC","BiauKai",serif';''','''x.font='700 100px "Noto Serif TC","Songti TC",serif';''')
    rep('700 ${fs}px "LXGW WenKai TC","Kaiti TC","BiauKai",serif','700 ${fs}px "Noto Serif TC","Songti TC",serif',0)
    rep('''document.fonts.load('700 60px "LXGW WenKai TC"',balls''','''document.fonts.load('700 60px "Noto Serif TC"',balls''')
    rep('''await document.fonts.load('60px "LXGW WenKai TC"',mem.text''','''await document.fonts.load('700 60px "Noto Serif TC"',mem.title||mem.text);await document.fonts.load('60px "LXGW WenKai TC"',mem.text''')
    return s
