/* 摸亮 3D kit: path-traced plates + live interaction, a small ray tracer for the ball pile, and the inside of the glass ball.
   MoliangKit.mount(canvas, {mode, img:{...}, on}) -> controller. World is z-up, one unit = the ball's radius. */
(function(){
const VS=`#version 300 es
in vec2 p;out vec2 uv;void main(){uv=p*.5+.5;gl_Position=vec4(p,0.,1.);}`;
const LIB=`#version 300 es
precision highp float;precision highp int;in vec2 uv;out vec4 O;uniform vec2 R;uniform float T;
float h1(vec2 p){p=fract(p*vec2(.1031,.1030));p+=dot(p,p.yx+33.33);return fract((p.x+p.y)*p.x);}
float vn(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(h1(i),h1(i+vec2(1,0)),f.x),mix(h1(i+vec2(0,1)),h1(i+vec2(1,1)),f.x),f.y);}
float fb(vec2 p){return vn(p)*.5+vn(p*2.1+3.)*.27+vn(p*4.3+7.)*.15+vn(p*9.1)*.08;}
vec3 lin(vec3 c){return pow(c,vec3(2.2));}
vec3 tone(vec3 x){x*=.95;x=(x*(2.51*x+.03))/(x*(2.43*x+.59)+.14);return pow(clamp(x,0.,1.),vec3(1./2.2));}
`;
/* ---------- plate: same camera, two path-traced states of the ball; the finger decides which one shows ---------- */
const PLATE=LIB+`uniform sampler2D A,B,M,F;uniform vec3 C;uniform float age,snow,zoom,pulse,pa;uniform vec2 par;
void main(){
 float sa=R.x/R.y;vec2 q=vec2(uv.x,1.-uv.y);q-=.5;if(sa>pa)q.y*=pa/sa;else q.x*=sa/pa;q+=.5;
 vec2 ax=vec2(pa,1.);vec2 cc=C.xy;
 if(zoom>0.){vec2 d=(q-cc)*ax;float l=length(d);float k=1./(1.+zoom*zoom*16.);float sw=zoom*(1.-zoom)*1.6*exp(-l*3.);float c=cos(sw),s=sin(sw);d=mat2(c,-s,s,c)*d;q=cc+d*k*(1.+zoom*.8*l*l)/ax;}
 q=(q-.5)*.985+.5+par*(q.y-.46)*.02;
 vec2 d=(q-cc)*ax;float rr=length(d)/C.z;float inball=smoothstep(1.02,.96,rr);
 vec4 f=texture(F,q);vec2 w=vec2(0.);float sh=1.;vec3 add=vec3(0.);
 if(snow<.5){float g=smoothstep(.475,.56,q.y)*(1.-inball*smoothstep(cc.y+C.z*.80,cc.y+C.z*.55,q.y));float dep=smoothstep(.47,1.,q.y);
  float st=vn(vec2(q.x*(230.-150.*dep),q.y*(26.-14.*dep)));float wind=sin(T*1.25+q.x*7.+q.y*11.+st*1.6)*.55+sin(T*2.3+q.x*17.)*.2;
  float gust=smoothstep(.45,.8,vn(vec2(q.x*2.2-T*.42,q.y*4.+T*.05)));
  vec2 push=(f.rg-.5)*2.;w=(vec2(wind*(.0016+.0042*gust),0.)*(.35+dep)+push*vec2(.085,.05)*(.45+.9*st)*(.35+dep))*g;sh=1.+g*(gust*.13*(st-.2)+dot(push,vec2(-.5,-.5))*.35*(st+.2));}
 else{vec2 e=vec2(1./160.,1./340.);float h=f.b;float gx=texture(F,q+vec2(e.x,0.)).b-texture(F,q-vec2(e.x,0.)).b,gy=texture(F,q+vec2(0.,e.y)).b-texture(F,q-vec2(0.,e.y)).b;
  float k=dot(vec2(gx,gy),vec2(-.78,.62));float pit=max(0.,.5-h)*2.;float rim=max(0.,h-.5)*2.;float gr=vn(q*vec2(420.,800.))-.5;
  sh=1.;add=vec3(1.,.86,.66)*max(k,0.)*1.5-vec3(.62,.50,.34)*max(-k,0.)*1.5-vec3(.30,.23,.13)*pit+rim*.06+gr*.10*smoothstep(.02,.2,abs(h-.5));add*=(1.-inball)*smoothstep(.49,.54,q.y);}
 vec2 p=q-w;vec3 a=texture(A,p).rgb,b=texture(B,p).rgb;
 float m=texture(M,p).r;float n=fb(p*vec2(pa,1.)*46.);float n2=fb(p*vec2(pa,1.)*13.+4.);
 float cover=smoothstep(.0,.09,age*1.25-n2*1.02-(1.-age)*.12);float rub=smoothstep(.34,.60,m+(n-.5)*.55*step(.02,m));
 float near=smoothstep(1.55,1.05,rr);float k=mix(1.,cover*(1.-rub),near);
 vec3 c=mix(a,b,k);float edge=near*rub*(1.-rub)*4.;c*=1.-edge*.28;
 c=c*sh+add*(.35+c*.75);
 float body=exp(-rr*rr*1.7);c+=vec3(1.,.58,.2)*pulse*body*.55*(1.-k*.6);c+=vec3(1.,.72,.4)*pulse*exp(-rr*1.6)*.10;
 float vg=1.-.22*smoothstep(.45,1.05,length((uv-.5)*vec2(.8,1.)));c*=vg;
 c=mix(c,vec3(1.,.86,.62),smoothstep(.72,1.,zoom));O=vec4(c,1.);}`;
/* ---------- pile: ray traced in the fragment shader ---------- */
const PILE=LIB+`#define N 14
uniform vec4 S[N];uniform vec4 Q[N];uniform vec4 K[N];uniform sampler2D AMB,SUN,PANO,SKIN,DATA;uniform vec3 co,cr,cu,cf;uniform vec2 fov;uniform float pick,pa;
const vec3 L=vec3(.6995,-.3198,.6395);const float X=2.15,BK=2.3;
vec3 rq(vec4 q,vec3 v){return v+2.*cross(q.xyz,cross(q.xyz,v)+q.w*v);}
int hit(vec3 o,vec3 d,out float t,int sk){t=1e9;int k=-1;for(int i=0;i<N;i++){if(i==sk)continue;vec3 c=o-S[i].xyz;float b=dot(c,d),h=b*b-dot(c,c)+S[i].w*S[i].w;if(h>0.){float s=-b-sqrt(h);if(s>.001&&s<t){t=s;k=i;}}}return k;}
float ao(vec3 p,vec3 n,int sk){float a=1.;for(int i=0;i<N;i++){if(i==sk)continue;vec3 v=S[i].xyz-p;float l2=dot(v,v),r=S[i].w;float c=max(0.,.18+.82*dot(n,v)/sqrt(l2));a*=1.-min(.92,c*r*r/l2)*mix(.55,.95,K[i].y);}
 return a;}
float beam(vec3 p){float t=(X-p.x)/L.x;vec3 w=p+L*t;float e=.05+.012*t;return smoothstep(-1.7-e,-1.7+e,w.y)*smoothstep(.7+e,.7-e,w.y)*smoothstep(.8-e,.8+e,w.z)*smoothstep(6.2+e,6.2-e,w.z)*(1.-smoothstep(.06+e,.06-e,abs(w.y+.5)));}
vec3 sha(vec3 p,int sk){vec3 a=vec3(1.);for(int i=0;i<N;i++){if(i==sk)continue;vec3 v=S[i].xyz-p;float t=dot(v,L);if(t<0.)continue;float b=length(v-L*t)/S[i].w;float e=.03+.05*t;float s=smoothstep(1.+e,1.-e,b);
  float g=1.-K[i].y;vec3 tr=vec3(.42,.36,.27)*g+g*vec3(1.9,1.35,.7)*exp(-b*b*9.)*smoothstep(2.6,.5,t);a*=mix(vec3(1.),tr+.02,s);}return a;}
vec2 eq(vec3 d){return vec2(atan(d.x,d.y)*.15915494+.5,acos(clamp(d.z,-1.,1.))*.31830989);}
vec3 pano(vec3 d,float l){return lin(textureLod(PANO,eq(d),l).rgb)*4.;}
vec2 proj(vec3 p){vec3 v=p-co;float z=dot(v,cf);return vec2(dot(v,cr)/z/fov.x,-dot(v,cu)/z/fov.y)*.5+.5;}
vec3 room(vec3 o,vec3 d,int sk){ // floor and walls, lit by the two baked light layers
 float t=1e9;vec3 n=vec3(0.);if(d.z<0.){t=-o.z/d.z;n=vec3(0,0,1);}if(d.y>0.){float s=(BK-o.y)/d.y;if(s<t){t=s;n=vec3(0,-1,0);}}
 if(d.x<0.){float s=(-X-o.x)/d.x;if(s<t){t=s;n=vec3(1,0,0);}}else if(d.x>0.){float s=(X-o.x)/d.x;if(s<t){t=s;n=vec3(-1,0,0);}}
 vec3 p=o+d*t;vec2 q=proj(p);if(t>1e8||q.x<.01||q.x>.99||q.y<.01||q.y>.99||(n.x<0.&&p.z>.7))return pano(d,0.);
 return lin(texture(AMB,q).rgb)*2.*ao(p,n,sk)+lin(texture(SUN,q).rgb)*2.*mix(vec3(1.),sha(p,sk),beam(p));}
vec4 skin(int i,vec3 n,out float H){vec3 l=rq(Q[i],n);vec2 e=vec2(atan(l.y,l.x)*.15915494+.5,(clamp(acos(clamp(l.z,-1.,1.))*.31830989,.004,.996)+K[i].x)/3.);vec2 dt=textureLod(DATA,e,0.).rg;H=dt.g;
 float a=smoothstep(.5,.7,dt.r+(K[i].y-.62)*1.8)*step(.01,K[i].y);return vec4(lin(textureLod(SKIN,e,0.).rgb),a);}
vec3 solid(int i,vec3 p,vec3 n,vec3 al,float H,vec3 rd){vec3 u=normalize(cross(n,vec3(.31,.2,.93))),v=cross(n,u);float a,b;skin(i,normalize(n+u*.012),a);skin(i,normalize(n+v*.012),b);
 vec3 m=normalize(n-(u*(a-H)+v*(b-H))*(K[i].x>1.5?2.:3.4));float o=ao(p,m,i)*(.45+.55*smoothstep(-1.,.5,m.z))*(.55+.75*H);
 vec3 c=al*(pano(m,6.)*1.5*o+vec3(5.2,4.0,2.5)*max(0.,dot(m,L))*beam(p)*sha(p+n*.01,i));
 if(K[i].x>1.5){float f=pow(1.-max(0.,dot(-rd,m)),4.);c+=pano(reflect(rd,m),3.)*(.04+.4*f)*o;}return c;}
vec3 ember(int i,vec3 o,vec3 d){vec3 v=S[i].xyz-o;float t=dot(v,d),r=S[i].w;vec3 q=(o+d*t-S[i].xyz)/r;float b=dot(q,q);vec3 l=rq(Q[i],q);float g=exp(-b*46.)*3.2+exp(-b*7.)*.20;
 // three thin sheets of gold leaf, each a real plane inside the ball
 vec3 ld=rq(Q[i],d),lo=rq(Q[i],(o-S[i].xyz)/r);float s=0.;for(int j=0;j<3;j++){float fj=float(j);vec3 pn=normalize(vec3(.35*cos(fj*2.1),.35*sin(fj*2.1),1.));float w=dot(ld,pn);float tt=(fj*.10-.10-dot(lo,pn))/(abs(w)<.05?.05:w);vec3 x=lo+ld*tt;float rr=length(x);if(tt>0.&&rr<.78){float an=atan(x.y,x.x);float arm=.5+.5*sin(an*2.-rr*9.+fj*2.);vec2 g2=x.xy*17.+fj*9.;vec2 id=floor(g2);float z=h1(id);float dd=length(fract(g2)-.5-.3*(vec2(z,h1(id+9.))-.5));s+=smoothstep(.34*z+.05,.0,dd)*step(.35,z)*arm*smoothstep(.78,.2,rr)*(1.+1.5*sin(T*1.3+z*40.)*.4);}}
 return vec3(1.,.56,.17)*(g+s*1.6)*K[i].z;}
vec3 flat2(int i,vec3 p,vec3 rd){vec3 n=(p-S[i].xyz)/S[i].w;float H;vec4 s=skin(i,n,H);vec3 c=s.rgb*(pano(n,6.)*1.4*ao(p,n,i)+vec3(5.2,4.,2.5)*max(0.,dot(n,L))*beam(p));vec3 g=pano(refract(rd,n,.68),1.)*.75+ember(i,p,refract(rd,n,.68));float f=.04+.96*pow(1.-max(0.,dot(-rd,n)),5.);g=mix(g,pano(reflect(rd,n),0.),f);return mix(g,c,s.a);}
vec3 second(vec3 o,vec3 d,int sk){float t;int k=hit(o,d,t,sk);if(k<0)return room(o,d,sk);return flat2(k,o+d*t,d);}
void main(){float sa=R.x/R.y;vec2 q=vec2(uv.x,1.-uv.y)-.5;if(sa>pa)q.y*=pa/sa;else q.x*=sa/pa;q+=.5;
 vec3 rd=normalize(cf+cr*(q.x*2.-1.)*fov.x-cu*(q.y*2.-1.)*fov.y);float t;int k=hit(co,rd,t,-1);vec3 c;
 if(k<0)c=room(co,rd,-1);
 else{vec3 p=co+rd*t,n=(p-S[k].xyz)/S[k].w;float H;vec4 s=skin(k,n,H);
  vec3 g=vec3(0.);if(s.a<.99){float f=.035+.965*pow(1.-max(0.,dot(-rd,n)),5.);vec3 rf=reflect(rd,n);vec3 rl=second(p+n*.002,rf,k);float sp=pow(max(0.,dot(rf,L)),900.)*60.*beam(p);
   vec3 d1=refract(rd,n,1./1.46);float th=-2.*dot(p-S[k].xyz,d1);vec3 x=p+d1*th,n2=-(x-S[k].xyz)/S[k].w;float H2;vec4 bk=skin(k,-n2,H2);vec3 d2=refract(d1,n2,1.46);
   vec3 out2=dot(d2,d2)<.1?pano(reflect(d1,n2),0.)*.6:second(x-n2*.002,d2,k);out2=mix(out2*vec3(1.,.985,.95),bk.rgb*(.10+K[k].z*.5*vec3(1.,.6,.25)),bk.a);
   g=mix(out2+ember(k,p,d1),rl,f)+sp;}
  c=mix(g,s.a>.01?solid(k,p,n,s.rgb,H,rd):vec3(0.),s.a);if(float(k)==pick)c+=vec3(1.,.62,.25)*pow(1.-max(0.,dot(-rd,n)),2.5)*.9;}
 c*=1.-.25*smoothstep(.5,1.05,length((uv-.5)*vec2(.8,1.1)));O=vec4(tone(c*1.12),1.);}`;
/* ---------- inside the glass ball ---------- */
const IN=LIB+`uniform sampler2D PANO,P0,P1,P2;uniform vec3 co;uniform mat3 cm;uniform float fv,born,calm;uniform vec4 G[3];uniform float op[3];uniform vec2 asp[3];
const float SR=4.;vec3 pano(vec3 d,float l){vec3 c=lin(textureLod(PANO,vec2(atan(d.x,d.y)*.15915494+.5,acos(clamp(d.z,-1.,1.))*.31830989),l).rgb);return c*1.35+c*c*1.6;}
vec3 shell(vec3 o,vec3 d){vec3 acc=vec3(0.);float w=1.;for(int i=0;i<3;i++){float b=dot(o,d),t=-b+sqrt(max(0.,b*b-dot(o,o)+SR*SR));vec3 p=o+d*t,n=-p/SR;
  n=normalize(n+.018*(vec3(vn(p.xy*1.3),vn(p.yz*1.3),vn(p.zx*1.3))-.5));vec3 r=refract(d,n,1.22);float f=1.;if(dot(r,r)>.1){f=.03+.97*pow(1.-max(0.,dot(-d,n)),4.);acc+=w*(1.-f)*pano(r,calm*3.5);}
  w*=f*.9;d=reflect(d,n);o=p*.999;if(w<.04)break;}return acc+w*pano(d,2.)*.6;}
vec4 pic(int i,vec2 u){return i==0?texture(P0,u):i==1?texture(P1,u):texture(P2,u);}
void main(){vec2 s=(uv*2.-1.)*vec2(R.x/R.y,1.);vec3 rd=normalize(cm*vec3(s*fv,1.));vec3 o=co;
 float best=1e9;int k=-1;for(int i=0;i<3;i++){vec3 v=o-G[i].xyz;float b=dot(v,rd),h=b*b-dot(v,v)+G[i].w*G[i].w;if(h>0.){float t=-b-sqrt(h);if(t>.01&&t<best){best=t;k=i;}}}
 vec3 c;
 if(k<0)c=shell(o,rd);
 else{vec3 ce=G[k].xyz;float r=G[k].w;vec3 p=o+rd*best,n=(p-ce)/r;float e=op[k];float ior=mix(1.38,1.012,e);vec3 d1=refract(rd,n,1./ior);float th=-2.*dot(p-ce,d1);vec3 x=p+d1*th,n2=-(x-ce)/r;vec3 d2=refract(d1,n2,ior);if(dot(d2,d2)<.1)d2=reflect(d1,n2);
  c=shell(x,d2);
  // the memory itself: a sheet hanging inside the bubble, facing the visitor
  vec3 f=normalize(co-ce);vec3 rt=normalize(cross(vec3(0,0,1),f)),up=cross(f,rt);float w=dot(d1,f);float t=dot(ce-p,f)/w;vec3 q=(p+d1*t-ce)/r;vec2 u=vec2(dot(q,rt),dot(q,up));vec2 hs=asp[k]*mix(.64,.74,e);
  vec2 dd=abs(u)-hs+.05;float sd=length(max(dd,0.))+min(max(dd.x,dd.y),0.)-.05;float a=smoothstep(.012,-.004,sd);
  if(t>0.&&t<th*1.01){vec4 m=pic(k,vec2(.5+u.x/hs.x*.5,.5-u.y/hs.y*.5));vec3 mc=lin(m.rgb)*1.55;float sheen=pow(max(0.,1.-abs(dot(u,vec2(.8,.6))-.9+1.8*fract(T*.07+float(k)*.33))),14.);c=mix(c,mc+sheen*.12,a*m.a);c+=vec3(1.,.6,.25)*exp(-abs(sd)*38.)*.45;}
  float fr=.04+.96*pow(1.-max(0.,dot(-rd,n)),mix(4.,6.,e));c=mix(c,shell(p,reflect(rd,n)),min(1.,fr));c+=vec3(1.,.72,.4)*pow(1.-max(0.,dot(-rd,n)),3.)*.35*(1.-e*.4);
  vec3 l=normalize(vec3(.7,-.32,.75));c+=pow(max(0.,dot(reflect(rd,n),l)),420.)*7.;}
 c=mix(vec3(1.3,1.0,.62),c,born);c*=1.-.35*smoothstep(.55,1.2,length(uv-.5)*1.5);O=vec4(tone(c),1.);}`;
const PV=`#version 300 es
precision highp float;in vec4 a;in vec4 b;uniform mat3 cm;uniform vec3 co;uniform float fv,T,form,px,burst;uniform vec2 R;uniform vec4 fg;out float al;out float hot;
void main(){float s=b.w;float an=a.x+T*(.10+.12*(1.-a.y));float r=.35+a.y*2.5;vec3 g=vec3(cos(an)*r,sin(an)*r,a.z*(.35+r*.45)+.16*sin(an*2.+T*.4));
 float d=smoothstep(0.,1.,clamp(form*1.7-s*.7,0.,1.));vec3 q=mix(g,b.xyz,d);q+=d*.012*vec3(sin(T*1.7+s*50.),cos(T*1.3+s*70.),sin(T*1.1+s*90.));q+=(1.-d)*d*4.*vec3(sin(s*60.),cos(s*81.),sin(s*37.))*.5;
 q*=1.+burst*(1.5+3.*s);vec3 v=q-co;vec3 e=vec3(dot(v,cm[0]),dot(v,cm[1]),dot(v,cm[2]));vec2 n=e.xy/e.z/fv*vec2(R.y/R.x,1.);
 vec2 m=(n-fg.xy)*vec2(R.x/R.y,1.);float l=length(m);n+=normalize(m+1e-4)*fg.z*.34*exp(-l*l*14.)*(.4+s)*vec2(R.y/R.x,1.);
 gl_Position=vec4(n,0.,1.);if(e.z<.15)gl_Position=vec4(9.);hot=.55+.45*sin(T*(1.+3.*s)+s*99.);gl_PointSize=clamp(px*mix(.018+.02*s*s,.0165,d)/e.z,1.,26.);al=mix(.5,.95,d)*smoothstep(.15,.6,e.z);}`;
const PF=`#version 300 es
precision highp float;in float al,hot;out vec4 O;uniform float dim;void main(){float d=length(gl_PointCoord-.5)*2.;float a=smoothstep(1.,.1,d);O=vec4(mix(vec3(1.,.50,.12),vec3(1.,.90,.62),hot*a)*a*al*(.55+.75*hot)*dim,0.);}`;
const load=async u=>{const r=await fetch(u);if(!r.ok)throw Error('image '+r.status);return createImageBitmap(await r.blob());};
const V={sub:(a,b)=>a.map((x,i)=>x-b[i]),dot:(a,b)=>a[0]*b[0]+a[1]*b[1]+a[2]*b[2],cross:(a,b)=>[a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0]],nor:a=>{const l=Math.hypot(...a)||1;return a.map(x=>x/l)},mix:(a,b,t)=>a.map((x,i)=>x+(b[i]-x)*t)};
const clamp=(x,a=0,b=1)=>Math.min(b,Math.max(a,x)),ease=x=>x*x*(3-2*x);
const PA=624/1350;
function cam(o,l,h){const f=V.nor(V.sub(l,o)),r=V.nor(V.cross(f,[0,0,1])),u=V.cross(r,f),x=Math.tan(h/2);return{o,f,r,u,fov:[x,x/PA]};}
const SCN={meadow:{cam:cam([-.15,-6.3,2.35],[0,0,1.72],35*Math.PI/180),z:.93},snow:{cam:cam([.1,-6.2,2.2],[0,0,1.62],35*Math.PI/180),z:.80}},PC=cam([0,-7.6,4.3],[0,.1,1.05],35*Math.PI/180);
function circle(s){const c=s.cam,v=V.sub([0,0,s.z],c.o),z=V.dot(v,c.f);return[.5+.5*V.dot(v,c.r)/z/c.fov[0],.5-.5*V.dot(v,c.u)/z/c.fov[1],.5/Math.sqrt(z*z-1)/c.fov[1]*1.0];}
function mount(cv,opt){
 const still=matchMedia('(prefers-reduced-motion: reduce)');const on=opt.on||(()=>{});let gl=cv.getContext('webgl2',{antialias:false,alpha:false,powerPreference:'high-performance',preserveDrawingBuffer:!!opt.keep});if(!gl){on('fail');return{destroy(){},set(){},go(){},shake(){},open(){}};}
 let dead=false,raf=0,vis=true,last=0,T=0,wake=0,scale=1,slow=0;const prog={},tex={},buf=gl.createBuffer();gl.bindBuffer(gl.ARRAY_BUFFER,buf);gl.bufferData(gl.ARRAY_BUFFER,new Float32Array([-1,-1,3,-1,-1,3]),gl.STATIC_DRAW);
 const mk=(n,v,f)=>{if(prog[n])return prog[n];const p=gl.createProgram();for(const[t,s]of[[gl.VERTEX_SHADER,v],[gl.FRAGMENT_SHADER,f]]){const o=gl.createShader(t);gl.shaderSource(o,s);gl.compileShader(o);if(!gl.getShaderParameter(o,gl.COMPILE_STATUS))console.error(n,gl.getShaderInfoLog(o));gl.attachShader(p,o);}gl.linkProgram(p);if(!gl.getProgramParameter(p,gl.LINK_STATUS))console.error(n,gl.getProgramInfoLog(p));const u={};for(let i=0;i<gl.getProgramParameter(p,gl.ACTIVE_UNIFORMS);i++){const a=gl.getActiveUniform(p,i);u[a.name.replace('[0]','')]=gl.getUniformLocation(p,a.name);}return prog[n]={p,u};};
 const mkTex=(src,{mip,rep,w,h,data,fmt}={})=>{const t=gl.createTexture();gl.bindTexture(gl.TEXTURE_2D,t);if(src)gl.texImage2D(gl.TEXTURE_2D,0,gl.RGBA,gl.RGBA,gl.UNSIGNED_BYTE,src);else gl.texImage2D(gl.TEXTURE_2D,0,gl.RGBA,w,h,0,gl.RGBA,gl.UNSIGNED_BYTE,data);gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_MIN_FILTER,mip?gl.LINEAR_MIPMAP_LINEAR:gl.LINEAR);gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_MAG_FILTER,gl.LINEAR);gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_WRAP_S,rep?gl.REPEAT:gl.CLAMP_TO_EDGE);gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_WRAP_T,gl.CLAMP_TO_EDGE);if(mip)gl.generateMipmap(gl.TEXTURE_2D);return t;};
 const bind=(pr,m)=>{let i=0;for(const k in m){gl.activeTexture(gl.TEXTURE0+i);gl.bindTexture(gl.TEXTURE_2D,m[k]);gl.uniform1i(pr.u[k],i++);}};
 const quad=pr=>{gl.bindBuffer(gl.ARRAY_BUFFER,buf);const l=gl.getAttribLocation(pr.p,'p');gl.enableVertexAttribArray(l);gl.vertexAttribPointer(l,2,gl.FLOAT,false,0,0);gl.drawArrays(gl.TRIANGLES,0,3);gl.disableVertexAttribArray(l);};
 const st={mode:'',age:opt.age??1,zoom:0,zoomTo:0,pulse:0,done:false,par:[0,0]};let M={},ready=false;
 /* plate state */
 const MW=128,MH=277,mask=new Float32Array(MW*MH),mb=new Uint8Array(MW*MH*4);const FW=80,FH=172,fd=new Float32Array(FW*FH*2),fvv=new Float32Array(FW*FH*2);const SW=160,SH=340,hf=new Float32Array(SW*SH),fb=new Uint8Array(SW*SH*4);let circ=null,mDirty=true,parts=[],ov=opt.overlay?opt.overlay.getContext('2d'):null;
 const toQ=(x,y)=>{const sa=cv.clientWidth/cv.clientHeight;x-=.5;y-=.5;if(sa>PA)y*=PA/sa;else x*=sa/PA;return[x+.5,y+.5];},fromQ=(x,y)=>{const sa=cv.clientWidth/cv.clientHeight;x-=.5;y-=.5;if(sa>PA)y/=PA/sa;else x/=sa/PA;return[(x+.5)*cv.clientWidth,(y+.5)*cv.clientHeight];};
 const brush=(q,amt,r)=>{for(let j=Math.max(0,(q[1]-r)*MH|0);j<Math.min(MH,(q[1]+r)*MH);j++)for(let i=Math.max(0,(q[0]-r/PA)*MW|0);i<Math.min(MW,(q[0]+r/PA)*MW);i++){const d=Math.hypot((i/MW-q[0])*PA,j/MH-q[1])/r;if(d<1)mask[j*MW+i]=Math.min(1,mask[j*MW+i]+amt*(1-d*d));}mDirty=true;};
 const progress=()=>{let a=0,b=0;const[c,d,r]=circ;for(let j=0;j<MH;j+=3)for(let i=0;i<MW;i+=2){if(Math.hypot((i/MW-c)*PA,j/MH-d)<r*.9){a++;if(mask[j*MW+i]>.42)b++;}}return b/a;};
 const crumbs=(q,n,v)=>{const s=M.name==='snow',cs=s?['#fff','#dcebf7','#c2d9ec']:['#4e6b1c','#2d4210','#829331','#6b4a22'];const p=fromQ(...q);for(let i=0;i<n;i++)parts.push({x:p[0]+(Math.random()-.5)*26,y:p[1]+(Math.random()-.5)*26,vx:v[0]*70+(Math.random()-.5)*70,vy:v[1]*30-Math.random()*70,r:(s?.8:1.1)+Math.random()*(s?2:2.6),l:1,c:cs[Math.random()*cs.length|0],a:Math.random()*6,g:s?190:330});if(parts.length>240)parts.splice(0,parts.length-240);};
 const press=(q,v,p)=>{ // grass bends away from the finger; snow keeps the mark
  if(M.name==='snow'){const dep=clamp((q[1]-.47)/.5),r=.020+.034*dep;for(let j=Math.max(0,(q[1]-r*1.6)*SH|0);j<Math.min(SH,(q[1]+r*1.6)*SH);j++)for(let i=Math.max(0,(q[0]-r*2/PA)*SW|0);i<Math.min(SW,(q[0]+r*2/PA)*SW);i++){const d=Math.hypot((i/SW-q[0])*PA,(j/SH-q[1])*1.7)/r,k=j*SW+i;if(d<1)hf[k]=Math.min(hf[k],-(1-d*d)*.9-(Math.random()-.5)*.05);else if(d<1.75&&hf[k]>-.12)hf[k]=Math.max(hf[k],Math.sin((d-1)/.75*3.14)*.42*(.8+Math.random()*.3));}}
  else{const r=.085;for(let j=Math.max(0,(q[1]-r)*FH|0);j<Math.min(FH,(q[1]+r*1.5)*FH);j++)for(let i=Math.max(0,(q[0]-r/PA)*FW|0);i<Math.min(FW,(q[0]+r/PA)*FW);i++){const dx=(i/FW-q[0])*PA,dy=j/FH-q[1],d=Math.hypot(dx,dy)/r;if(d<1.4){const w=Math.exp(-d*d*2.4),k=(j*FW+i)*2;fvv[k]+=(v[0]*2.4+dx/r*.9)*w*p;fvv[k+1]+=(v[1]*1.4+.35)*w*p;}}}};
 /* pile state */
 const NB=14;let balls=[],grav=[0,0,-9.8],tilt=[0,0],sel=-1,drag=null,rest=0;
 const mulq=(a,b)=>[a[3]*b[0]+a[0]*b[3]+a[1]*b[2]-a[2]*b[1],a[3]*b[1]-a[0]*b[2]+a[1]*b[3]+a[2]*b[0],a[3]*b[2]+a[0]*b[1]-a[1]*b[0]+a[2]*b[3],a[3]*b[3]-a[0]*b[0]-a[1]*b[1]-a[2]*b[2]];
 function reset(){let s=7;const rnd=()=>(s=(s*16807)%2147483647)/2147483647;const kinds=[1,0,2,1,0,2,0,1,2,1,0,2,1,0],ages=[.62,0,.6,.45,.66,0,.5,0,.66,.7,0,.45,.58,.62];balls=Array.from({length:NB},(_,i)=>{const q=V.nor([rnd()-.5,rnd()-.5,rnd()-.5]),a=rnd()*3;return{i,p:[(rnd()-.5)*2.4,(rnd()-.35)*2.4,1.2+i*.62],v:[0,0,-1],w:[0,0,0],r:.44+.17*rnd(),q:[...q.map(x=>x*Math.sin(a)),Math.cos(a)],k:kinds[i],age:ages[i]};});rest=0;if(still.matches)for(let k=0;k<900;k++)phys(1/90);}
 function phys(dt){let e=0;for(const b of balls){for(let k=0;k<3;k++)b.v[k]+=(grav[k]+(k<2?tilt[k]*7:0))*dt;if(drag&&drag.b===b){const d=V.sub(drag.t,b.p);for(let k=0;k<3;k++)b.v[k]+=(d[k]*60-b.v[k]*11)*dt+(k===2?9.8*dt:0);}for(let k=0;k<3;k++){b.v[k]*=1-dt*.35;b.p[k]+=b.v[k]*dt;}}
  const con=(b,n,pen,o)=>{const m=o?.5:1;for(let k=0;k<3;k++){b.p[k]+=n[k]*pen*m;if(o)o.p[k]-=n[k]*pen*m;}const rv=[0,1,2].map(k=>b.v[k]-(o?o.v[k]:0)),wr=V.cross(b.w.map((x,k)=>x*b.r+(o?o.w[k]*o.r:0)),n.map(x=>-x));const vn=V.dot(rv,n);if(vn<0){const j=-vn*(vn<-1?1.28:1)*m;for(let k=0;k<3;k++){b.v[k]+=n[k]*j;if(o)o.v[k]-=n[k]*j;}}
   const vt=[0,1,2].map(k=>rv[k]-n[k]*vn+wr[k]);const f=.16*m;for(let k=0;k<3;k++){b.v[k]-=vt[k]*f;if(o)o.v[k]+=vt[k]*f;}const tq=V.cross(n,vt);for(let k=0;k<3;k++){b.w[k]+=tq[k]*f*2.2/b.r;if(o)o.w[k]+=tq[k]*f*2.2/o.r;b.w[k]*=.996;}};
  for(let it=0;it<3;it++){for(let i=0;i<NB;i++)for(let j=i+1;j<NB;j++){const a=balls[i],b=balls[j],d=V.sub(a.p,b.p),l=Math.hypot(...d),r=a.r+b.r;if(l<r)con(a,d.map(x=>x/(l||1)),(r-l)*.8,b);}
   for(const b of balls){if(b.p[2]<b.r)con(b,[0,0,1],b.r-b.p[2]);if(b.p[0]<-2.15+b.r)con(b,[1,0,0],b.r-2.15-b.p[0]);if(b.p[0]>2.15-b.r)con(b,[-1,0,0],b.p[0]-2.15+b.r);if(b.p[1]>2.3-b.r)con(b,[0,-1,0],b.p[1]-2.3+b.r);if(b.p[1]<-2.0+b.r)con(b,[0,1,0],b.r-2.0-b.p[1]);}}
  for(const b of balls){const w=[...b.w.map(x=>x*dt*.5),0],d=mulq(w,b.q);b.q=b.q.map((x,k)=>x+d[k]);const l=Math.hypot(...b.q);b.q=b.q.map(x=>x/l);e=Math.max(e,Math.hypot(...b.v));}rest=e<.09?rest+dt:0;}
 const ray=(x,y)=>{const q=toQ(x,y),c=PC;return V.nor([0,1,2].map(k=>c.f[k]+c.r[k]*(q[0]*2-1)*c.fov[0]-c.u[k]*(q[1]*2-1)*c.fov[1]));};
 const pickB=(x,y)=>{const d=ray(x,y);let best=1e9,r=null;for(const b of balls){const v=V.sub(PC.o,b.p),k=V.dot(v,d),h=k*k-V.dot(v,v)+b.r*b.r;if(h>0&&-k-Math.sqrt(h)<best){best=-k-Math.sqrt(h);r={b,d,t:best};}}return r;};
 /* inside state */
 const I={yaw:0,pit:0,vy:0,vp:0,form:0,formTo:1,born:0,open:-1,op:[0,0,0],burst:0,fg:[9,9,0],n:0};let IG=[[0,0,0,.6],[0,0,0,.6],[0,0,0,.6]],vcan=null,vtx=null,vimg=null,flakes=[];
 function words(t){const c=document.createElement('canvas'),x=c.getContext('2d',{willReadFrequently:true});c.width=720;c.height=560;const ls=t.split('\n');x.fillStyle='#fff';x.textAlign='center';x.textBaseline='middle';const fs=Math.min(120,640/Math.max(...ls.map(l=>l.length)));x.font=`${fs}px "LXGW WenKai TC","Kaiti TC",serif`;ls.forEach((l,i)=>x.fillText(l,360,280+(i-(ls.length-1)/2)*fs*1.32));const d=x.getImageData(0,0,720,560).data,pts=[];for(let j=0;j<560;j+=2)for(let i=0;i<720;i+=2)if(d[(j*720+i)*4+3]>110)pts.push([(i-360)/360*1.12,(280-j)/360*1.12]);return pts;}
 function dust(){const pts=words(opt.text||'摸亮'),n=9000,A=new Float32Array(n*8);for(let i=0;i<n;i++){const s=Math.random();const p=i<n*.86&&pts.length?pts[Math.random()*pts.length|0]:null;A.set([Math.random()*6.283+(i%3)*2.094,Math.pow(Math.random(),.8),(Math.random()+Math.random()-1)*.5,0],i*8);if(p)A.set([p[0]+(Math.random()-.5)*.008,-.1+(Math.random()-.5)*.03,p[1]+.62,s],i*8+4);else{const a=Math.random()*6.28,r=.4+Math.random()*2.4;A.set([Math.cos(a)*r,Math.sin(a)*r,(Math.random()-.5)*2.6,s],i*8+4);}}I.n=n;I.buf=I.buf||gl.createBuffer();gl.bindBuffer(gl.ARRAY_BUFFER,I.buf);gl.bufferData(gl.ARRAY_BUFFER,A,gl.STATIC_DRAW);}
 function camIn(){const y=I.yaw,p=I.pit,f=[Math.sin(y)*Math.cos(p),Math.cos(y)*Math.cos(p),Math.sin(p)],r=[Math.cos(y),-Math.sin(y),0],u=V.cross(r,f);return{f,r,u,o:[-f[0]*3.05,-f[1]*3.05,-f[2]*3.05]};}
 async function go(mode){ // load what the mode needs, then switch
  const im=opt.img;const need={meadow:['meadowA','meadowB'],snow:['snowA','snowB'],pile:['amb','sun','pano','skin','data'],inside:['inPano','photo','clip']}[mode];await Promise.all(need.map(async k=>{if(tex[k])return;const b=await load(im[k]);if(dead)return;if(k==='clip')vimg=b;tex[k]=mkTex(b,{mip:k==='pano'||k==='inPano'||k==='photo',rep:k==='pano'||k==='inPano'||k==='skin'||k==='data'});}));if(dead)return;
  if(mode==='meadow'||mode==='snow'){mk('plate',VS,PLATE);M={name:mode};circ=circle(SCN[mode]);mask.fill(0);hf.fill(0);fd.fill(0);fvv.fill(0);mDirty=true;tex.mask=tex.mask||mkTex(null,{w:MW,h:MH,data:mb});tex.f=tex.f||mkTex(null,{w:1,h:1,data:new Uint8Array(4)});st.zoom=st.zoomTo=0;st.done=false;}
  if(mode==='pile'){mk('pile',VS,PILE);reset();}
  if(mode==='inside'){mk('in',VS,IN);mk('dust',PV,PF);try{await document.fonts.load('60px "LXGW WenKai TC"',opt.text);}catch{}dust();I.born=still.matches?1:0;I.form=still.matches?1:0;I.formTo=1;I.open=-1;I.op=[0,0,0];const c=document.createElement('canvas');c.width=512;c.height=640;const x=c.getContext('2d'),g=x.createLinearGradient(0,0,0,640);g.addColorStop(0,'#fff4dc');g.addColorStop(1,'#f0d9ae');x.fillStyle=g;x.fillRect(0,0,512,640);x.fillStyle='#3a2410';x.textAlign='center';x.font='58px "LXGW WenKai TC","Kaiti TC",serif';(opt.letter||[]).forEach((l,i)=>x.fillText(l,256,170+i*92));x.font='30px "LXGW WenKai TC",serif';x.fillStyle='#7a5a34';x.fillText(opt.sign||'',256,560);tex.letter=mkTex(c);vcan=document.createElement('canvas');vcan.width=384;vcan.height=512;vtx=vcan.getContext('2d');flakes=Array.from({length:90},()=>[Math.random()*384,Math.random()*512,.8+Math.random()*2.4,Math.random()*6]);clipFrame(0);tex.vid=mkTex(vcan);}
  st.mode=mode;wake=T;ready=true;on('mode',mode);}
 function clipFrame(t){const w=vimg.width,h=vimg.height,z=1.0+.06*Math.sin(t*.25),sw=w/1.12/z,sh=sw*512/384;vtx.drawImage(vimg,(w-sw)/2+10*Math.sin(t*.4),h*.18,sw,sh,0,0,384,512);vtx.fillStyle='rgba(255,255,255,.9)';for(const f of flakes){f[1]+=f[2]*.8;f[0]+=Math.sin(t+f[3])*.6;if(f[1]>516){f[1]=-4;f[0]=Math.random()*384;}vtx.beginPath();vtx.arc(f[0],f[1],f[2],0,7);vtx.fill();}}
 /* input */
 const P={on:false,x:0,y:0,mv:0,t:0};const pos=e=>{const r=cv.getBoundingClientRect();return[(e.clientX-r.left)/r.width,(e.clientY-r.top)/r.height];};
 const inB=q=>circ&&Math.hypot((q[0]-circ[0])*PA,q[1]-circ[1])<circ[2]*1.02;
 const down=e=>{if(!ready)return;const p=pos(e);try{cv.setPointerCapture(e.pointerId);}catch{}Object.assign(P,{on:true,x:p[0],y:p[1],mv:0,t:T});wake=T;if(st.mode==='pile'){const h=pickB(...p);if(h){const y=h.b.p[1];drag={b:h.b,y,t:[...h.b.p]};}}if(st.mode==='meadow'||st.mode==='snow'){const q=toQ(...p);if(!inB(q)&&q[1]>.49)press(q,[0,0],1);}};
 const move=e=>{if(!ready)return;const p=pos(e),dx=p[0]-P.x,dy=p[1]-P.y;if(!P.on&&e.pointerType!=='mouse')return;wake=T;
  if(st.mode==='meadow'||st.mode==='snow'){const a=toQ(P.x,P.y),b=toQ(...p),d=Math.hypot((b[0]-a[0])*PA,b[1]-a[1]),n=Math.min(12,Math.ceil(d/.012));if(P.on||st.mode==='meadow')for(let i=1;i<=n;i++){const q=V.mix(a,b,i/n);if(inB(q)&&P.on&&!st.done){brush(q,.30*Math.min(1,d/n/.008),.052);if(st.age>.1&&Math.random()<.5&&mask[(q[1]*MH|0)*MW+(q[0]*MW|0)]<.95)crumbs(q,2,[dx*8,dy*8]);const o=circ;press([o[0]+(q[0]-o[0])*1.25,o[1]+o[2]*.92],[dx*3,.05],.35*(M.name==='snow'?0:1));}else if(!inB(q)&&q[1]>.49){press(q,[clamp(dx*14,-1,1),clamp(dy*14,-1,1)],P.on?1:.4);if(st.mode==='snow'&&P.on&&Math.random()<.35)crumbs(q,1,[dx*8,dy*6]);}}}
  if(P.on&&drag){const r=ray(...p),t=(drag.y-PC.o[1])/r[1];drag.t=[PC.o[0]+r[0]*t,drag.y,Math.max(.4,PC.o[2]+r[2]*t)];}
  if(st.mode==='inside'){I.fg=[p[0]*2-1,1-p[1]*2,Math.max(I.fg[2],P.on||e.pointerType==='mouse'?1:0)];if(P.on){const k=I.open<0?1:.35;I.vy=-dx*1.6*k;I.vp=dy*1.6*k;I.yaw+=I.vy;I.pit=clamp(I.pit+I.vp,-.9,.9);}}
  P.mv+=Math.abs(dx)+Math.abs(dy);P.x=p[0];P.y=p[1];};
 const up=e=>{if(!P.on)return;P.on=false;const tap=P.mv<.025;if(st.mode==='pile'){if(tap){const h=pickB(P.x,P.y);sel=h?h.b.i:-1;on('pick',sel);}drag=null;}
  if((st.mode==='meadow'||st.mode==='snow')){if(!st.done&&st.age>.1&&progress()>.62)finish();else if(tap&&st.done&&inB(toQ(P.x,P.y)))on('enter');}
  if(st.mode==='inside'&&tap){if(I.open>=0)api.open(-1);else{const c=camIn(),s=[(P.x*2-1)*cv.clientWidth/cv.clientHeight*.62,(1-P.y*2)*.62],d=V.nor([0,1,2].map(k=>c.r[k]*s[0]+c.u[k]*s[1]+c.f[k]));let b=1e9,k=-1;IG.forEach((g,i)=>{const v=V.sub(c.o,g),q=V.dot(v,d),h=q*q-V.dot(v,v)+g[3]*g[3];if(h>0&&-q-Math.sqrt(h)<b){b=-q-Math.sqrt(h);k=i;}});if(k>=0)api.open(k);else I.burst=.5;}}};
 function finish(){st.done=true;st.pulse=1;on('done');}
 cv.addEventListener('pointerdown',down);cv.addEventListener('pointermove',move);cv.addEventListener('pointerup',up);cv.addEventListener('pointercancel',up);cv.style.touchAction='none';
 let lastA=null;const mo=e=>{const g=e.accelerationIncludingGravity;if(!g||g.x==null)return;tilt=[clamp(-g.x/9.8,-1,1),clamp((g.z-6)/14,-.6,.6)];if(lastA){const j=Math.abs(g.x-lastA[0])+Math.abs(g.y-lastA[1])+Math.abs(g.z-lastA[2]);if(j>14)shake(j/26);}lastA=[g.x,g.y,g.z];st.par=[tilt[0],0];wake=T;};addEventListener('devicemotion',mo);
 function shake(k=1){for(const b of balls){b.v[0]+=(Math.random()-.5)*7*k;b.v[1]+=(Math.random()-.5)*5*k;b.v[2]+=(1.5+Math.random()*4)*k;}rest=0;wake=T;}
 function frame(dt){const w=cv.clientWidth,h=cv.clientHeight,dp=Math.min(devicePixelRatio||1,2)*(st.mode==='pile'?.8:1)*scale,W=Math.max(2,w*dp|0),H=Math.max(2,h*dp|0);if(cv.width!==W||cv.height!==H){cv.width=W;cv.height=H;}gl.viewport(0,0,W,H);
  const com=pr=>{gl.useProgram(pr.p);gl.uniform2f(pr.u.R,W,H);gl.uniform1f(pr.u.T,still.matches?2:T);};
  if(st.mode==='meadow'||st.mode==='snow'){const pr=prog.plate,s=st.mode==='snow';com(pr);
   if(s){for(let i=0;i<hf.length;i++){hf[i]*=1-dt*.012;fb[i*4+2]=127.5+hf[i]*127;}}
   else for(let i=0;i<fd.length;i++){fvv[i]+=(-fd[i]*46-fvv[i]*4.2)*dt;fd[i]=clamp(fd[i]+fvv[i]*dt*3.2,-1,1);}
   if(!s){for(let i=0;i<FW*FH;i++){fb[i*4]=127.5+fd[i*2]*127;fb[i*4+1]=127.5+fd[i*2+1]*127;}}
   gl.bindTexture(gl.TEXTURE_2D,tex.f);gl.texImage2D(gl.TEXTURE_2D,0,gl.RGBA,s?SW:FW,s?SH:FH,0,gl.RGBA,gl.UNSIGNED_BYTE,s?fb:fb.subarray(0,FW*FH*4));
   if(st.done){for(let i=0;i<mask.length;i++)mask[i]=Math.min(1,mask[i]+dt*.9);mDirty=true;}
   if(mDirty){for(let i=0;i<mask.length;i++)mb[i*4]=mask[i]*255;gl.bindTexture(gl.TEXTURE_2D,tex.mask);gl.texImage2D(gl.TEXTURE_2D,0,gl.RGBA,MW,MH,0,gl.RGBA,gl.UNSIGNED_BYTE,mb);mDirty=false;}
   st.pulse=st.done?Math.max(.22+.10*Math.sin(T*1.8),st.pulse-dt*.45):Math.max(0,st.pulse-dt);if(st.zoomTo>st.zoom){st.zoom=Math.min(1,st.zoom+dt/(still.matches?.01:1.35));if(st.zoom>=1){const f=st.then;st.then=null;f&&f();}}
   bind(pr,{A:tex[st.mode+'A'],B:tex[st.mode+'B'],M:tex.mask,F:tex.f});gl.uniform3fv(pr.u.C,circ);gl.uniform1f(pr.u.age,st.age);gl.uniform1f(pr.u.snow,s?1:0);gl.uniform1f(pr.u.zoom,ease(st.zoom));gl.uniform1f(pr.u.pulse,st.pulse);gl.uniform1f(pr.u.pa,PA);gl.uniform2fv(pr.u.par,st.par);quad(pr);}
  else if(st.mode==='pile'){const pr=prog.pile;if(!(rest>1.2&&!drag&&Math.abs(tilt[0])<.05)){const n=3;for(let i=0;i<n;i++)phys(Math.min(dt,.033)/n);}com(pr);bind(pr,{AMB:tex.amb,SUN:tex.sun,PANO:tex.pano,SKIN:tex.skin,DATA:tex.data});const a=new Float32Array(56),b=new Float32Array(56),c=new Float32Array(56);balls.forEach((o,i)=>{a.set([...o.p,o.r],i*4);b.set([-o.q[0],-o.q[1],-o.q[2],o.q[3]],i*4);c.set([o.k,o.age,o.age>0?.45:1,0],i*4);});gl.uniform4fv(pr.u.S,a);gl.uniform4fv(pr.u.Q,b);gl.uniform4fv(pr.u.K,c);gl.uniform3fv(pr.u.co,PC.o);gl.uniform3fv(pr.u.cr,PC.r);gl.uniform3fv(pr.u.cu,PC.u);gl.uniform3fv(pr.u.cf,PC.f);gl.uniform2fv(pr.u.fov,PC.fov);gl.uniform1f(pr.u.pick,sel);gl.uniform1f(pr.u.pa,PA);quad(pr);}
  else if(st.mode==='inside'){const pr=prog.in;if(!P.on){I.yaw+=I.vy;I.pit=clamp(I.pit+I.vp,-.9,.9);I.vy*=.93;I.vp*=.93;I.pit*=1-dt*.5;}I.born=Math.min(1,I.born+dt*.8);I.form+=((I.open>=0?0:I.formTo)-I.form)*Math.min(1,dt*(I.open>=0?2.2:.9));I.burst*=1-dt*2;I.fg[2]*=1-dt*2.4;
   const c=camIn(),cen=[c.o[0]+c.f[0]*2.35,c.o[1]+c.f[1]*2.35,c.o[2]+c.f[2]*2.35];const home=[[-.70,-.35,-.52,.50],[.68,-.20,-.60,.50],[.02,-.85,-1.10,.42]];IG=home.map((g,i)=>{I.op[i]+=((I.open===i?1:0)-I.op[i])*Math.min(1,dt*3.6);const e=ease(clamp(I.op[i])),oth=I.open>=0&&I.open!==i?1:0;const b=[g[0]*(1+oth*.5),g[1]+oth*1.2,g[2]+.05*Math.sin(T*.8+i*2),g[3]*(1-.35*(I.open>=0&&I.open!==i?1:0))];const t=[cen[0],cen[1],cen[2]+0,1.12];return b.map((x,k)=>x+(t[k]-x)*e);});
   const nv=I.op[2]>.02||(T*15|0)%3===0;if(nv){clipFrame(T);gl.bindTexture(gl.TEXTURE_2D,tex.vid);gl.texImage2D(gl.TEXTURE_2D,0,gl.RGBA,gl.RGBA,gl.UNSIGNED_BYTE,vcan);}
   com(pr);bind(pr,{PANO:tex.inPano,P0:tex.photo,P1:tex.vid,P2:tex.letter});gl.uniform3fv(pr.u.co,c.o);gl.uniformMatrix3fv(pr.u.cm,false,[...c.r,...c.u,...c.f]);gl.uniform1f(pr.u.fv,.62);gl.uniform1f(pr.u.born,ease(I.born));gl.uniform1f(pr.u.calm,Math.max(...I.op));gl.uniform4fv(pr.u.G,IG.flat());gl.uniform1fv(pr.u.op,I.op);gl.uniform2fv(pr.u.asp,[1,1,.84,1.12,.86,1.075]);quad(pr);
   const d=prog.dust;gl.useProgram(d.p);gl.enable(gl.BLEND);gl.blendFunc(gl.ONE,gl.ONE);gl.uniform2f(d.u.R,W,H);gl.uniform1f(d.u.T,still.matches?2:T);gl.uniform1f(d.u.px,H);gl.uniform1f(d.u.form,I.form);gl.uniform1f(d.u.burst,I.burst);gl.uniform1f(d.u.fv,.62);gl.uniform1f(d.u.dim,(1-.72*Math.max(...I.op))*I.born);gl.uniform4f(d.u.fg,...I.fg,0);gl.uniform3fv(d.u.co,c.o);gl.uniformMatrix3fv(d.u.cm,false,[...c.r,...c.u,...c.f]);gl.bindBuffer(gl.ARRAY_BUFFER,I.buf);const la=gl.getAttribLocation(d.p,'a'),lb=gl.getAttribLocation(d.p,'b');gl.enableVertexAttribArray(la);gl.enableVertexAttribArray(lb);gl.vertexAttribPointer(la,4,gl.FLOAT,false,32,0);gl.vertexAttribPointer(lb,4,gl.FLOAT,false,32,16);gl.drawArrays(gl.POINTS,0,I.n);gl.disableVertexAttribArray(la);gl.disableVertexAttribArray(lb);gl.disable(gl.BLEND);}
  if(ov){const o=opt.overlay;if(o.width!==w||o.height!==h){o.width=w;o.height=h;}ov.clearRect(0,0,w,h);for(const p of parts){p.vy+=p.g*dt;p.x+=p.vx*dt;p.y+=p.vy*dt;p.l-=dt*.9;p.a+=dt*5;ov.globalAlpha=clamp(p.l*2);ov.fillStyle=p.c;ov.beginPath();ov.ellipse(p.x,p.y,p.r,p.r*.62,p.a,0,7);ov.fill();}parts=parts.filter(p=>p.l>0);if(st.mode==='snow'&&!still.matches){ov.fillStyle='#fff';for(let i=0;i<46;i++){const z=.4+(i%7)/7,y=((i*97.3+T*26*z)%(h+20))-10,x=(i*61.7+Math.sin(T*.6+i)*16+T*5*z)%(w+10);ov.globalAlpha=.55*z;ov.beginPath();ov.arc(x,y,1.5*z,0,7);ov.fill();}}ov.globalAlpha=1;}}
 function loop(t){if(dead)return;raf=requestAnimationFrame(loop);const raw=(t-last)/1000;if(!vis||!ready||document.hidden){last=t;return;}const idle=T-wake>4;if((idle||still.matches&&!P.on&&T-wake>1.5)&&raw<(st.mode==='pile'&&rest>1.2?.12:.030))return;last=t;const dt=Math.min(.05,raw);T+=dt;frame(dt);if(!idle&&raw<.4){slow+=raw>.036?1:-1;slow=Math.max(0,slow);if(slow>18&&scale>.5){scale*=.85;slow=0;}}}
 const io=new IntersectionObserver(e=>{vis=e[e.length-1].isIntersecting;});io.observe(cv);
 const api={st,I,go,shake,finish,reset(){reset();wake=T;},step(n=1,dt=.033){for(let i=0;i<n;i++){T+=dt;frame(dt);}},open(i){I.open=i;I.burst=i>=0?.25:0;wake=T;on('open',i);},
  age(a){if(st.done||a>st.age)for(let i=0;i<mask.length;i++)mask[i]*=.0;mDirty=true;st.age=a;st.done=false;wake=T;},enter(f){st.zoomTo=1;st.then=f;wake=T;},
  async motion(){try{if(typeof DeviceMotionEvent!=='undefined'&&DeviceMotionEvent.requestPermission)await DeviceMotionEvent.requestPermission();}catch{}},
  destroy(){dead=true;cancelAnimationFrame(raf);io.disconnect();removeEventListener('devicemotion',mo);gl.getExtension('WEBGL_lose_context')?.loseContext();},rub(pts){for(const p of pts)brush(p,.6,.052);},press};
 go(opt.mode).then(()=>on('ready')).catch(e=>{console.error(e);on('fail');});raf=requestAnimationFrame(loop);return api;}
window.MoliangKit={mount};
})();
