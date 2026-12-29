s=open('kit.js').read()
a=s.index("/* ---------- plate:"); b=s.index("/* ---------- inside the glass ball")
WORLD=r'''/* ---------- world: baked light layers + depth, with ray traced balls standing in them ---------- */
const WORLD=n=>LIB.replace('precision highp int;','precision highp int;\n#define N '+n)+`
uniform vec4 S[N];uniform vec4 Q[N];uniform vec4 K[N];uniform sampler2D AMB,SUN,PANO,SKIN,DATA,Z,MAP,MASK,TR,F;uniform vec3 co,cr,cu,cf,L;uniform vec2 fov;uniform float pick,pa,soft,wet,snow,zoom,pulse,ex,sunk;uniform vec2 zc;
vec3 agx(vec3 v){v=mat3(.842479,.0423283,.0423757,.0784336,.8784686,.0784336,.0792237,.0791661,.8791430)*v;v=clamp(log2(max(v,1e-10)),-12.47393,4.026069);v=(v+12.47393)/16.5;vec3 a=v*v,b=a*a;v=15.5*b*a-40.14*b*v+31.96*b-6.868*a*v+.4298*a+.1191*v-.00232;v=pow(max(v,0.),vec3(1.28));float l=dot(v,vec3(.2126,.7152,.0722));v=l+1.22*(v-l);return clamp(mat3(1.196879,-.0528969,-.0529716,-.0980209,1.1519031,-.0980435,-.0990297,-.0989612,1.1510737)*v,0.,1.);}
vec3 rq(vec4 q,vec3 v){return v+2.*cross(q.xyz,cross(q.xyz,v)+q.w*v);}
int hit(vec3 o,vec3 d,out float t,int sk){t=1e9;int k=-1;for(int i=0;i<N;i++){if(i==sk)continue;vec3 c=o-S[i].xyz;float b=dot(c,d),h=b*b-dot(c,c)+S[i].w*S[i].w;if(h>0.){float s=-b-sqrt(h);if(s>.001&&s<t){t=s;k=i;}}}return k;}
float ao(vec3 p,vec3 n,int sk){float a=1.;for(int i=0;i<N;i++){if(i==sk)continue;vec3 v=S[i].xyz-p;float l2=max(dot(v,v),S[i].w*S[i].w*.8),r=S[i].w;float c=max(0.,.18+.82*dot(n,v)/sqrt(l2));a*=1.-min(.93,c*r*r/l2)*mix(.6,.97,K[i].y>.01?1.:0.);}return a;}
float beam(vec3 p){vec2 u=vec2((p.x+4.)/8.,(p.y+4.)/12.);vec3 m=texture(MAP,u).rgb;float z=p.z;float a=z<1.?mix(m.r,m.g,smoothstep(.35,1.,z)):mix(m.g,m.b,smoothstep(1.,2.,z));return smoothstep(.08,.92,a);}
vec3 sha(vec3 p,int sk){vec3 a=vec3(1.);for(int i=0;i<N;i++){if(i==sk)continue;vec3 v=S[i].xyz-p;float t=dot(v,L);if(t<-S[i].w*.5)continue;float b=length(v-L*t)/S[i].w;float e=.03+.05*max(t,0.);float s=smoothstep(1.+e,1.-e,b);
  float g=K[i].y>.01?1.-smoothstep(.0,.6,K[i].y)*(1.-K[i].w):1.;vec3 tr=vec3(.36,.31,.23)*g+g*vec3(2.6,1.9,1.)*exp(-b*b*10.)*smoothstep(3.6,.4,t);a*=mix(vec3(1.),tr+.02,s);}return a;}
vec2 eq(vec3 d){return vec2(atan(d.x,d.y)*.15915494+.5,acos(clamp(d.z,-1.,1.))*.31830989);}
vec3 pano(vec3 d,float l){return lin(textureLod(PANO,eq(d),l).rgb)*4.;}
vec2 proj(vec3 p){vec3 v=p-co;float z=dot(v,cf);return z<.1?vec2(-9.):vec2(dot(v,cr)/z/fov.x,-dot(v,cu)/z/fov.y)*.5+.5;}
float zat(vec2 q){vec2 z=texelFetch(Z,ivec2(clamp(q,vec2(.001),vec2(.999))*vec2(textureSize(Z,0))),0).rg;float s=(z.x*255.*256.+z.y*255.)/65535.;return s*s*60.;}
vec3 room(vec3 o,vec3 d,int sk){ // what a reflected or refracted ray sees: the ground around the balls from the plate, the rest from the panorama
 if(d.z<-.02){vec3 p=o-d*(o.z-.02)/d.z;vec2 q=proj(p);if(q.x>.01&&q.x<.99&&q.y>.01&&q.y<.99&&p.y<6.){vec2 lod=vec2(0.);vec3 g=lin(texture(AMB,q).rgb)*2.*ao(p,vec3(0,0,1),-1)+lin(texture(SUN,q).rgb)*4.*mix(vec3(1.),sha(p,-1),beam(p));return mix(g,pano(d,0.),smoothstep(3.,6.,length(p.xy-o.xy)));}}
 return pano(d,0.);}
vec4 skin(int i,vec3 n,out float H){vec3 l=rq(Q[i],n);vec2 e0=vec2(atan(l.y,l.x)*.15915494+.5,clamp(acos(clamp(l.z,-1.,1.))*.31830989,.004,.996));vec2 e=vec2(e0.x,(e0.y+K[i].x)/3.);vec2 dt=textureLod(DATA,e,0.).rg;
 float n2=dt.g;float a=smoothstep(.5,.7,dt.r+(K[i].y-.62)*2.2)*step(.01,K[i].y);if(i==0&&N==1){float m=textureLod(MASK,e0,0.).r;a*=1.-smoothstep(.30,.62,m+(n2-.25)*.7*step(.02,m)*(1.-m));}H=dt.g*a;return vec4(lin(textureLod(SKIN,e,0.).rgb),a);}
vec3 solid(int i,vec3 p,vec3 n,vec3 al,float H,vec3 rd){vec3 u=normalize(cross(n,vec3(.31,.2,.93))),v=cross(n,u);float a,b,st=N==1?.007:.012;skin(i,normalize(n+u*st),a);skin(i,normalize(n+v*st),b);
 vec3 m=normalize(n-(u*(a-H)+v*(b-H))*(K[i].x>1.5?1.6:2.6)*(.012/st));float o=ao(p,m,i)*(.40+.60*smoothstep(-1.,.4,m.z))*mix(.40,1.15,smoothstep(.0,.55,H));
 vec3 c=al*(pano(m,6.)*1.55*o+vec3(1.,.80,.52)*13.*max(0.,dot(m,L)*.85+.15*step(K[i].x,1.5)*step(.5,K[i].x))*mix(.55,1.1,smoothstep(0.,.5,H))*beam(p)*sha(p+n*.01,i));
 if(K[i].x>1.5){float f=pow(1.-max(0.,dot(-rd,m)),4.);c+=pano(reflect(rd,m),3.)*(.05+.4*f)*o;}else if(K[i].x>.5)c+=al*pow(1.-max(0.,dot(-rd,n)),3.)*pano(-L,6.)*2.;return c;}
vec3 ember(int i,vec3 o,vec3 d){vec3 v=S[i].xyz-o;float t=dot(v,d),r=S[i].w;vec3 q=(o+d*t-S[i].xyz)/r;float b=dot(q,q);float g=exp(-b*60.)*4.5+exp(-b*8.)*.22;
 vec3 ld=rq(Q[i],d),lo=rq(Q[i],(o-S[i].xyz)/r);float s=0.;for(int j=0;j<4;j++){float fj=float(j);vec3 pn=normalize(vec3(.35*cos(fj*2.1),.35*sin(fj*2.1),1.));float w=dot(ld,pn);float tt=(fj*.10-.15-dot(lo,pn))/(abs(w)<.05?.05:w);vec3 x=lo+ld*tt;float rr=length(x);if(tt>0.&&rr<.80){float an=atan(x.y,x.x);float arm=.25+.75*pow(.5+.5*sin(an*2.-rr*8.+fj*1.3),2.);vec2 g2=x.xy*(N==1?27.:17.)+fj*9.;vec2 id=floor(g2);float z=h1(id);float dd=length(fract(g2)-.5-.4*(vec2(z,h1(id+9.))-.5));s+=smoothstep(.30*z+.06,.0,dd)*step(.45,z)*arm*smoothstep(.80,.15,rr)*(1.+.7*sin(T*1.3+z*40.));}}
 return vec3(1.,.55,.16)*(g+s*2.1)*K[i].z;}
vec3 flat2(int i,vec3 p,vec3 rd){vec3 n=(p-S[i].xyz)/S[i].w;float H;vec4 s=skin(i,n,H);vec3 c=s.rgb*(pano(n,6.)*1.4*ao(p,n,i)+vec3(1.,.8,.52)*12.*max(0.,dot(n,L))*beam(p));vec3 r=refract(rd,n,.68);vec3 g=pano(r,1.)*.75+ember(i,p,r);float f=.04+.96*pow(1.-max(0.,dot(-rd,n)),5.);g=mix(g,pano(reflect(rd,n),0.),f);return mix(g,c,s.a);}
vec3 second(vec3 o,vec3 d,int sk){float t;int k=hit(o,d,t,sk);if(k<0)return room(o,d,sk);return flat2(k,o+d*t,d);}
void main(){float sa=R.x/R.y;vec2 q=vec2(uv.x,1.-uv.y)-.5;if(sa>pa)q.y*=pa/sa;else q.x*=sa/pa;q+=.5;
 if(zoom>0.){vec2 d=(q-zc)*vec2(pa,1.);float l=length(d);float k=1./(1.+zoom*zoom*15.);float sw=zoom*(1.-zoom)*1.4*exp(-l*3.);float c=cos(sw),s=sin(sw);d=mat2(c,-s,s,c)*d;q=zc+d*k*(1.+zoom*.8*l*l)/vec2(pa,1.);}
 vec3 ray=cf+cr*(q.x*2.-1.)*fov.x-cu*(q.y*2.-1.)*fov.y;vec3 rd=normalize(ray);float t;int k=hit(co,rd,t,-1);
 if(N==1&&K[0].y>.01){ // relief march so moss, rust and ice really stand out of the outline
  vec3 cc=co-S[0].xyz;float r0=S[0].w,r1=r0*1.075,b=dot(cc,rd),h=b*b-dot(cc,cc)+r1*r1;if(h>0.){float ta=-b-sqrt(h),tb=k==0?t:-b+sqrt(h);float st=(tb-ta)/18.;float x=ta+st*h1(gl_FragCoord.xy)*.6;for(int i=0;i<18;i++){vec3 p=cc+rd*x;float H;vec4 s=skin(0,normalize(p),H);if(length(p)<r0*(1.+H*.105*(K[0].x<.5?.55:1.))&&s.a>.5){t=x;k=0;break;}x+=st;}}}
 // ground pixel, bent by balls, wind and fingers
 vec2 g=q;float ze=zat(q);vec3 gp=co+ray*ze;float grass=0.;vec4 f=texture(F,q);vec2 push=(f.rg-.5)*2.;
 if(soft>0.&&ze<22.){float st=vn(vec2(q.x*210.,q.y*24.));float am=soft*smoothstep(24.,5.,ze);vec2 w=vec2(sin(T*1.2+gp.x*1.4+gp.y*.8+st*1.5)*.5+sin(T*2.4+gp.x*3.)*.18,0.)*(.0010+.0034*smoothstep(.45,.8,vn(gp.xy*.5-vec2(T*.45,0.))))*am;w+=push*vec2(.075,.045)*(.4+.9*st)*am;
  for(int i=0;i<N;i++){vec2 d=gp.xy-S[i].xy;float l=length(d),r=S[i].w;float lift=smoothstep(r*2.2,r*.9,S[i].z);float e=smoothstep(r*1.75,r*.75,l)*lift;w+=vec2(d.x/(l+.01),.35-d.y/(l+.01)*.35)*e*r*.055*(.5+.8*st)*am*(6./max(ze,3.));}
  vec2 tr=(texture(TR,vec2((gp.x+4.)/8.,(gp.y+4.)/12.)).rg-.5)*2.;w+=vec2(tr.g*.02,abs(tr.r)*.026)*(.4+.9*st)*am*(6./max(ze,3.))*(1.-snow);g=q-w;grass=dot(push,vec2(.5,.5))*st;float z2=zat(g);if(z2<ze+.6)ze=mix(ze,z2,.0);}
 vec3 A=lin(texture(AMB,g).rgb)*2.,B=lin(texture(SUN,g).rgb)*4.;float bm=beam(gp);vec3 c;
 if(snow>.5&&ze<20.&&gp.z<.9){vec2 u=vec2((gp.x+4.)/8.,(gp.y+4.)/12.),e=vec2(1./320.,1./480.);if(u.x>.01&&u.x<.99&&u.y>.01&&u.y<.99){float h=texture(TR,u).b;vec2 gr=vec2(texture(TR,u+vec2(e.x,0.)).b-texture(TR,u-vec2(e.x,0.)).b,texture(TR,u+vec2(0.,e.y)).b-texture(TR,u-vec2(0.,e.y)).b)*2.;
   float gz=(h-.5)*2.;vec3 nn=normalize(vec3(-gr*2.6,1.));float k1=dot(nn,L)/L.z;float pit=max(0.,-gz);float ed=smoothstep(.03,.2,abs(gz));float gn=(vn(gp.xy*46.)-.5)*.35*ed;
   A*=1.-.42*pit+gn*.5;A*=1.+.25*(nn.z-1.);B*=clamp(k1+gn,0.,1.9)*(1.-.25*pit);A+=lin(vec3(.55,.66,.82))*.05*pit;}}
 if(snow<.5&&soft>0.)A*=1.+grass*.5,B*=1.+grass*.9;
 if(wet>0.&&gp.z<.06&&ze<16.){float fr=.025+.5*pow(1.-max(0.,-rd.z),5.);float t2;vec3 rr=vec3(rd.xy,-rd.z);int k2=hit(gp,rr,t2,-1);float pud=smoothstep(.52,.62,fb(gp.xy*.9+3.));if(k2>=0)A+=flat2(k2,gp+rr*t2,rr)*(fr+.10*pud+.05)*wet;}
 float low=smoothstep(1.3,.0,gp.z);c=A*mix(1.,ao(gp,vec3(0,0,1),-1),low)+B*mix(vec3(1.),sha(gp,-1),bm*low);
 for(int i=0;i<N;i++){vec3 v=gp-S[i].xyz;float l2=dot(v,v)/(S[i].w*S[i].w);c+=(A+.02)*vec3(1.,.55,.2)*K[i].z*1.6/(1.+l2*l2*.8)*low*(K[i].y>.01?(1.-smoothstep(.0,.6,K[i].y)*(1.-K[i].w))*1.:1.);}
 float zb=t*dot(rd,cf);if(k>=0&&zb<ze+.02){vec3 p=co+rd*t,n=normalize(p-S[k].xyz);float H;vec4 s=skin(k,n,H);
  vec3 gl=vec3(0.);if(s.a<.99){vec3 p0=S[k].xyz+n*S[k].w;float f=.035+.965*pow(1.-max(0.,dot(-rd,n)),5.);vec3 rf=reflect(rd,n);vec3 rl=second(p0+n*.002,rf,k);float sp=pow(max(0.,dot(rf,L)),1100.)*90.*beam(p0);
   vec3 d1=refract(rd,n,1./1.46);float th=-2.*dot(p0-S[k].xyz,d1);vec3 x=p0+d1*th,n2=-(x-S[k].xyz)/S[k].w;float H2;vec4 bk=skin(k,-n2,H2);vec3 d2=refract(d1,n2,1.46);
   vec3 o2=dot(d2,d2)<.1?pano(reflect(d1,n2),0.)*.6:second(x-n2*.002,d2,k);o2=mix(o2*vec3(1.,.985,.95),bk.rgb*(.10+K[k].z*.8*vec3(1.,.6,.25)),bk.a);
   gl=mix(o2+ember(k,p0,d1)*(1.+pulse*1.6),rl,f)+sp;}
  vec3 bc=mix(gl,s.a>.01?solid(k,p,n,s.rgb,H,rd):vec3(0.),s.a);if(float(k)==pick)bc+=vec3(1.,.62,.25)*pow(1.-max(0.,dot(-rd,n)),2.5)*1.1;c=mix(bc,c,sunk*smoothstep(.10,.0,p.z));}
 c+=vec3(1.,.6,.25)*pulse*.10*exp(-length((q-zc)*vec2(pa,1.))*5.);
 c*=1.-.30*smoothstep(.45,1.05,length((uv-.5)*vec2(.8,1.1)));vec3 o3=agx(c*ex);O=vec4(mix(o3,vec3(1.,.88,.66),smoothstep(.72,1.,zoom)),1.);}`;
'''
s=s[:a]+WORLD+s[b:]
s=s.replace("const float SR=4.;vec3 pano(vec3 d,float l){vec3 c=lin(textureLod(PANO,vec2(atan(d.x,d.y)*.15915494+.5,acos(clamp(d.z,-1.,1.))*.31830989),l).rgb);return c*1.35+c*c*1.6;}","const float SR=4.;vec3 pano(vec3 d,float l){return lin(textureLod(PANO,vec2(atan(d.x,d.y)*.15915494+.5,acos(clamp(d.z,-1.,1.))*.31830989),l).rgb)*2.6;}")
# ---- JS side
a=s.index("const SCN={meadow"); b=s.index("function mount(cv,opt)")
s=s[:a]+"const ENVK={forest:{soft:1,snow:0,wet:0,ex:1.0},city:{soft:.42,snow:0,wet:1,ex:1.05},snow:{soft:.35,snow:1,wet:0,ex:1.0},room:{soft:0,snow:0,wet:.9,ex:1.1}};\n"+s[b:]
a=s.index(" /* plate state */"); b=s.index(" /* inside state */")
JS=r''' /* world state */
 const MW=256,MH=128,mask=new Float32Array(MW*MH),mb=new Uint8Array(MW*MH*4);const FW=80,FH=172,fd=new Float32Array(FW*FH*2),fvv=new Float32Array(FW*FH*2),ffb=new Uint8Array(FW*FH*4);const TW=160,TH=240,tr=new Float32Array(TW*TH*3),tb=new Uint8Array(TW*TH*4).fill(127);
 let mDirty=true,tDirty=true,parts=[],E=null,C=null,ov=opt.overlay?opt.overlay.getContext('2d'):null,balls=[],tilt=[0,0],sel=-1,drag=null,rest=0,many=false,holdT=0;
 const toQ=(x,y)=>{const sa=cv.clientWidth/cv.clientHeight;x-=.5;y-=.5;if(sa>PA)y*=PA/sa;else x*=sa/PA;return[x+.5,y+.5];},fromQ=(x,y)=>{const sa=cv.clientWidth/cv.clientHeight;x-=.5;y-=.5;if(sa>PA)y/=PA/sa;else x/=sa/PA;return[(x+.5)*cv.clientWidth,(y+.5)*cv.clientHeight];};
 const proj=p=>{const v=V.sub(p,C.o),z=V.dot(v,C.f);return[.5+.5*V.dot(v,C.r)/z/C.fov[0],.5-.5*V.dot(v,C.u)/z/C.fov[1],z];};
 const ray=(x,y)=>{const q=toQ(x,y);return V.nor([0,1,2].map(k=>C.f[k]+C.r[k]*(q[0]*2-1)*C.fov[0]-C.u[k]*(q[1]*2-1)*C.fov[1]));};
 const ground=(x,y)=>{const a=clamp((x+4)/8,0,.999)*40,b=clamp((y+4)/12,0,.999)*40,i=a|0,j=b|0,u=a-i,v=b-j,h=E.h;return(h[j][i]*(1-u)+h[j][i+1]*u)*(1-v)+(h[j+1][i]*(1-u)+h[j+1][i+1]*u)*v;};
 const pickB=(x,y)=>{const d=ray(x,y);let best=1e9,r=null;for(const b of balls){const v=V.sub(C.o,b.p),k=V.dot(v,d),R=b.r*(many?1.05:1.04),h=k*k-V.dot(v,v)+R*R;if(h>0&&-k-Math.sqrt(h)<best){best=-k-Math.sqrt(h);r={b,d,t:best};}}return r;};
 const floorAt=(x,y)=>{const d=ray(x,y);if(d[2]>-.03)return null;const t=-C.o[2]/d[2];return[C.o[0]+d[0]*t,C.o[1]+d[1]*t];};
 const mulq=(a,b)=>[a[3]*b[0]+a[0]*b[3]+a[1]*b[2]-a[2]*b[1],a[3]*b[1]-a[0]*b[2]+a[1]*b[3]+a[2]*b[0],a[3]*b[2]+a[0]*b[1]-a[1]*b[0]+a[2]*b[3],a[3]*b[3]-a[0]*b[0]-a[1]*b[1]-a[2]*b[2]];
 const rotq=(q,v)=>{const c=V.cross(q,v).map((x,i)=>x+q[3]*v[i]),d=V.cross(q,c);return v.map((x,i)=>x+2*d[i]);};
 const rub=(b,n,amt,r)=>{const l=rotq([-b.q[0],-b.q[1],-b.q[2],b.q[3]],n);let hit=0;for(let j=0;j<MH;j++){const th=(j+.5)/MH*Math.PI,cz=Math.cos(th),sz=Math.sin(th);if(Math.abs(th-Math.acos(clamp(l[2],-1,1)))>r)continue;for(let i=0;i<MW;i++){const ph=((i+.5)/MW-.5)*6.28319,d=sz*(Math.cos(ph)*l[0]+Math.sin(ph)*l[1])+cz*l[2];if(d>Math.cos(r)){const k=j*MW+i,w=1-Math.acos(Math.min(1,d))/r;if(mask[k]<.6)hit=1;mask[k]=Math.min(1,mask[k]+amt*w*1.8);}}}mDirty=true;return hit;};
 const progress=()=>{let a=0,b=0;for(let j=0;j<MH;j+=2){const w=Math.sin((j+.5)/MH*Math.PI);for(let i=0;i<MW;i+=4){a+=w;if(mask[j*MW+i]>.45)b+=w;}}return b/a;};
 const debris=(p,n,v,kind)=>{const cs={snow:['#fff','#dcebf7','#c2d9ec'],moss:['#4e6b1c','#2d4210','#829331','#6b4a22'],rust:['#8a3d14','#5e240c','#c77a30','#3a1608'],dust:['#c9b48a','#a88f64']}[kind];const q=proj(p),s=fromQ(q[0],q[1]);for(let i=0;i<n;i++)parts.push({x:s[0]+(Math.random()-.5)*30,y:s[1]+(Math.random()-.5)*22,vx:v[0]*50+(Math.random()-.5)*90,vy:-v[2]*30-Math.random()*90,r:(kind==='rust'?.6:.9)+Math.random()*2.2,l:1,c:cs[Math.random()*cs.length|0],a:Math.random()*6,g:kind==='snow'?210:360});if(parts.length>260)parts.splice(0,parts.length-260);};
 const skinK=b=>b.k===2?'snow':b.k===1?'moss':'rust';
 // marks in world space: r,g = flattened grass, b = snow height
 const mark=(x,y,rad,dep,dir)=>{const R=rad*1.7,cx=(x+4)/8*TW,cy=(y+4)/12*TH,rx=R/8*TW,ry=R/12*TH;for(let j=Math.max(0,cy-ry|0);j<Math.min(TH,cy+ry+1);j++)for(let i=Math.max(0,cx-rx|0);i<Math.min(TW,cx+rx+1);i++){const d=Math.hypot(((i+.5)/TW*8-4)-x,((j+.5)/TH*12-4)-y)/rad,k=(j*TW+i)*3;if(d<1){tr[k]=Math.max(tr[k],(1-d*d)*dep);tr[k+1]+=(dir-tr[k+1])*.3*(1-d);tr[k+2]=Math.min(tr[k+2],-Math.sqrt(1-d*d)*dep);}else if(d<1.65&&tr[k+2]>-.08)tr[k+2]=Math.max(tr[k+2],Math.sin((d-1)/.65*3.1416)*.34*dep*(.75+.5*Math.random()));}tDirty=true;};
 const press=(q,v,p)=>{const r=.075;for(let j=Math.max(0,(q[1]-r)*FH|0);j<Math.min(FH,(q[1]+r*1.5)*FH);j++)for(let i=Math.max(0,(q[0]-r/PA)*FW|0);i<Math.min(FW,(q[0]+r/PA)*FW);i++){const dx=(i/FW-q[0])*PA,dy=j/FH-q[1],d=Math.hypot(dx,dy)/r;if(d<1.4){const w=Math.exp(-d*d*2.4),k=(j*FW+i)*2;fvv[k]+=(v[0]*2.4+dx/r*.9)*w*p;fvv[k+1]+=(v[1]*1.4+.35)*w*p;}}};
 function make(){const kinds=[1,0,2,1,0,2,0,1,2,1,0,2,1,0],ages=[.62,0,.6,.5,.66,0,.55,0,.66,.7,0,.5,.6,.62];let s=7;const rnd=()=>(s=(s*16807)%2147483647)/2147483647,rq=()=>{const q=V.nor([rnd()-.5,rnd()-.5,rnd()-.5]),a=rnd()*3;return[...q.map(x=>x*Math.sin(a)),Math.cos(a)];};
  if(many)balls=Array.from({length:14},(_,i)=>({i,p:[(rnd()-.5)*2.6,(rnd()-.4)*2.6,1.4+i*.62],v:[0,0,-1],w:[0,0,0],r:.40+.18*rnd(),q:rq(),k:kinds[i],age:ages[i],air:1}));
  else balls=[{i:0,p:[0,0,still.matches||opt.rest?ground(0,0)+.8:3.4],v:[0,0,0],w:[0,0,0],r:.8,q:[.18,-.32,.1,.92],k:opt.skin??1,age:opt.age??.62,air:1}];
  const l=Math.hypot(...balls[0].q);balls[0].q=balls[0].q.map(x=>x/l);rest=0;if(still.matches||opt.rest)for(let k=0;k<700;k++)phys(1/90,1);}
 function land(b,j){const k=st.mode;if(j<1.1)return;const g=ground(b.p[0],b.p[1]);if(k==='snow'){mark(b.p[0],b.p[1],b.r*Math.min(.95,.55+j*.06),Math.min(1,.5+j*.08),0);debris([b.p[0],b.p[1],g+.1],Math.min(34,j*7|0),[0,0,j*.5],'snow');}else if(k==='forest'){const q=proj([b.p[0],b.p[1],g]);press(q,[0,.4],Math.min(2,j*.35));debris([b.p[0],b.p[1],g+.1],Math.min(16,j*3|0),[0,0,j*.4],'moss');}else debris([b.p[0],b.p[1],g+.05],Math.min(8,j*1.5|0),[0,0,j*.2],'dust');on('land',j);}
 function phys(dt,quiet){const B=E.box||[-1.75,1.75,-1.5,5.2],rr={forest:1.5,snow:1.9,city:.42,room:.34}[st.mode]||.5,el={forest:1.22,snow:1.08,city:1.5,room:1.42}[st.mode]||1.3;let e=0;
  for(const b of balls){const gx=tilt[0]*7.5,gy=tilt[1]*7.5,acc=[gx,gy,-9.8];for(let k=0;k<3;k++)b.v[k]+=acc[k]*dt;if(drag&&drag.b===b&&drag.on){const d=V.sub(drag.t,b.p);for(let k=0;k<3;k++)b.v[k]+=(d[k]*150-b.v[k]*20)*dt+(k===2?9.8*dt:0);}for(let k=0;k<3;k++){b.p[k]+=b.v[k]*dt;}b.air=1;}
  const con=(b,n,pen,o,flr)=>{const m=o?.5:1;for(let k=0;k<3;k++){b.p[k]+=n[k]*pen*m;if(o)o.p[k]-=n[k]*pen*m;}const rv=[0,1,2].map(k=>b.v[k]-(o?o.v[k]:0)),vn=V.dot(rv,n);if(vn<0){const j=-vn*(vn<-.9?el:1)*m;for(let k=0;k<3;k++){b.v[k]+=n[k]*j;if(o)o.v[k]-=n[k]*j;}if(flr&&!quiet&&vn<-1.1)land(b,-vn);else if(!quiet&&vn<-1.5)on('hit',-vn,o?1:0);}
   const wr=V.cross(b.w.map((x,k)=>x*b.r+(o?o.w[k]*o.r:0)),n.map(x=>-x));const vt=[0,1,2].map(k=>rv[k]-n[k]*vn+wr[k]),f=.20*m;for(let k=0;k<3;k++){b.v[k]-=vt[k]*f;if(o)o.v[k]+=vt[k]*f;}const tq=V.cross(n,vt);for(let k=0;k<3;k++){b.w[k]+=tq[k]*f*2.4/b.r;if(o)o.w[k]+=tq[k]*f*2.4/o.r;}};
  for(let it=0;it<3;it++){for(let i=0;i<balls.length;i++)for(let j=i+1;j<balls.length;j++){const a=balls[i],b=balls[j],d=V.sub(a.p,b.p),l=Math.hypot(...d),r=a.r+b.r;if(l<r)con(a,d.map(x=>x/(l||1)),(r-l)*.8,b);}
   for(const b of balls){const h=ground(b.p[0],b.p[1])-(st.mode==='snow'?.10:st.mode==='forest'?.05:0);if(b.p[2]<b.r+h){const d=.12,n=V.nor([-(ground(b.p[0]+d,b.p[1])-ground(b.p[0]-d,b.p[1]))/(2*d),-(ground(b.p[0],b.p[1]+d)-ground(b.p[0],b.p[1]-d))/(2*d),1]);con(b,n,(b.r+h-b.p[2])*n[2],null,1);b.air=0;}
    if(b.p[0]<B[0]+(E.box?b.r:0))con(b,[1,0,0],B[0]+(E.box?b.r:0)-b.p[0]);if(b.p[0]>B[1]-(E.box?b.r:0))con(b,[-1,0,0],b.p[0]-B[1]+(E.box?b.r:0));if(b.p[1]>B[3]-(E.box?b.r:0))con(b,[0,-1,0],b.p[1]-B[3]+(E.box?b.r:0));if(b.p[1]<B[2]+(E.box?b.r:0))con(b,[0,1,0],B[2]+(E.box?b.r:0)-b.p[1]);if(b.p[2]>5.2)con(b,[0,0,-1],b.p[2]-5.2);
    for(const s of E.solids){const dx=b.p[0]-s[0],dy=b.p[1]-s[1],l=Math.hypot(dx,dy),r=s[2]+b.r*(s[2]<.45?Math.sqrt(Math.max(0,1-((b.p[2]-s[2]*.7)/(b.r+s[2]*.7))**2)):1);if(l<r&&(s[2]>.45||b.p[2]<b.r+s[2]*1.4))con(b,[dx/l,dy/l,0],(r-l)*.7);}}}
  for(const b of balls){const roll=b.air?.12:rr;for(let k=0;k<3;k++){b.v[k]*=1-Math.min(.5,dt*(k===2?.1:roll*.55));b.w[k]*=1-Math.min(.5,dt*roll*.8);}const w=[...b.w.map(x=>x*dt*.5),0],d=mulq(w,b.q);b.q=b.q.map((x,k)=>x+d[k]);const l=Math.hypot(...b.q);b.q=b.q.map(x=>x/l);const sp=Math.hypot(...b.v);e=Math.max(e,sp);if(sp>30)b.v=b.v.map(x=>x*30/sp);
   if(!b.air&&!quiet&&Math.hypot(b.v[0],b.v[1])>.12&&(st.mode==='snow'||st.mode==='forest')){mark(b.p[0],b.p[1],b.r*(st.mode==='snow'?.60:.72),.8,Math.sign(b.v[0]));if(Math.random()<.10*Math.hypot(b.v[0],b.v[1]))debris([b.p[0]-b.v[0]*.1,b.p[1]-b.r*.4,ground(b.p[0],b.p[1])+.1],2,[-b.v[0]*.3,0,.6],st.mode==='snow'?'snow':'moss');}}
  if(!quiet)rest=e<.10?rest+dt:0;}
'''
s=s[:a]+JS+s[b:]
# loading
s=s.replace("const need={meadow:['meadowA','meadowB'],snow:['snowA','snowB'],pile:['amb','sun','pano','skin','data'],inside:['inPano','photo','clip']}[mode]","const env=mode==='inside'?(opt.home||'city'):mode;const need=[...(mode==='inside'?['photo','clip']:['amb','sun','z','map'].map(x=>env+'_'+x).concat('skin','data')),env+'_pano']")
s=s.replace("rep:k==='pano'||k==='inPano'||k==='skin'||k==='data'","rep:/pano|skin|data/.test(k),near:/_z$/.test(k)").replace("mip:k==='pano'||k==='inPano'||k==='photo'","mip:/pano|photo/.test(k)").replace("{mip,rep,w,h,data,fmt}={}","{mip,rep,near,w,h,data}={}").replace("mip?gl.LINEAR_MIPMAP_LINEAR:gl.LINEAR)","near?gl.NEAREST:mip?gl.LINEAR_MIPMAP_LINEAR:gl.LINEAR)").replace("gl.TEXTURE_MAG_FILTER,gl.LINEAR)","gl.TEXTURE_MAG_FILTER,near?gl.NEAREST:gl.LINEAR)")
s=s.replace("createImageBitmap(await r.blob())","createImageBitmap(await r.blob(),{premultiplyAlpha:'none',colorSpaceConversion:'none'})")
a=s.index("  if(mode==='meadow'||mode==='snow'){mk('plate'"); b=s.index("  if(mode==='inside'){mk('in'")
s=s[:a]+"""  if(mode!=='inside'){E=opt.envs[mode];C=cam(E.cam[0],E.cam[1],35*Math.PI/180);many=mode==='room';const n=many?14:1;mk('w'+n,VS,WORLD(n));mask.fill(0);tr.fill(0);fd.fill(0);fvv.fill(0);mDirty=tDirty=true;tex.mask=tex.mask||mkTex(null,{w:MW,h:MH,data:mb,rep:1});tex.tr=tex.tr||mkTex(null,{w:TW,h:TH,data:tb});tex.f=tex.f||mkTex(null,{w:FW,h:FH,data:ffb});st.zoom=st.zoomTo=0;st.done=false;st.pulse=0;st.mode=mode;make();}
"""+s[b:]
s=s.replace("tex.inPano","tex[(opt.home||'city')+'_pano']")
# input
a=s.index(" const inB=q=>"); b=s.index("  if(st.mode==='inside'){I.fg=")
s=s[:a]+""" const lift=()=>{if(!drag||drag.on)return;drag.on=true;drag.t=[drag.b.p[0],drag.b.p[1]-.2,drag.b.p[2]+.55];drag.y=drag.b.p[1]-.2;on('grab',drag.b.i);};
 const down=e=>{if(!ready)return;const p=pos(e);try{cv.setPointerCapture(e.pointerId);}catch{}Object.assign(P,{on:true,x:p[0],y:p[1],mv:0,t:T,h:[]});wake=T;if(st.mode!=='inside'){const h=pickB(...p);if(h){drag={b:h.b,on:false,y:h.b.p[1],t:[...h.b.p]};holdT=T;}else{const f=floorAt(...p);if(f)touchG(p,f,[0,0]);}}};
 const touchG=(p,f,v)=>{const q=toQ(...p);if(st.mode==='snow'){mark(f[0],f[1],.17,.8,0);}else if(st.mode!=='room')press(q,v,1);};
 const move=e=>{if(!ready)return;const p=pos(e),dx=p[0]-P.x,dy=p[1]-P.y;if(!P.on&&e.pointerType!=='mouse')return;wake=T;
  if(st.mode!=='inside'){if(P.on){P.h.push([T,...p]);if(P.h.length>8)P.h.shift();}
   if(P.on&&drag){const clean=many||st.done||drag.b.age<.02;if(!drag.on){if(clean){if(P.mv>.012)lift();}else{const h=pickB(...p);if(h){const n=V.nor(V.sub(V.sub(C.o,h.d.map(x=>-x*h.t)),h.b.p)),N=Math.max(1,Math.ceil(Math.hypot(dx,dy)/.02)),h0=pickB(P.x,P.y);let got=0;for(let i=1;i<=N;i++){const pt=[P.x+dx*i/N,P.y+dy*i/N],hh=pickB(...pt);if(hh)got|=rub(hh.b,V.nor(V.sub(C.o.map((x,k)=>x+hh.d[k]*hh.t),hh.b.p)),.34,.36);}if(got&&Math.random()<.7)debris(C.o.map((x,k)=>x+h.d[k]*h.t),3,[dx*30,0,dy*-10],skinK(h.b));h.b.w[2]+=dx*3.2;h.b.w[0]+=dy*1.2;rest=0;}}}
    if(drag.on){const r=ray(...p),t=(drag.y-C.o[1])/r[1];drag.t=[clamp(C.o[0]+r[0]*t,-2.4,2.4),drag.y,clamp(C.o[2]+r[2]*t,drag.b.r*.8,4.6)];rest=0;}}
   else if(P.on||st.mode!=='snow'){const N=Math.min(10,Math.max(1,Math.ceil(Math.hypot(dx,dy)/.015)));for(let i=1;i<=N;i++){const pt=[P.x+dx*i/N,P.y+dy*i/N],f=floorAt(...pt);if(f)touchG(pt,f,[clamp(dx*14,-1,1),clamp(dy*14,-1,1)].map(x=>x*(P.on?1:.35)));}}}
"""+s[b:]
a=s.index(" const up=e=>{"); b=s.index("  if(st.mode==='inside'&&tap)")
s=s[:a]+""" const up=e=>{if(!P.on)return;P.on=false;const tap=P.mv<.025&&T-P.t<.35;
  if(st.mode!=='inside'){if(drag){const b=drag.b;if(drag.on){const a=P.h[0],z=P.h[P.h.length-1];if(a&&z&&z[0]>a[0]){const dt=Math.max(.04,z[0]-a[0]),vx=(z[1]-a[1])/dt,vy=-(z[2]-a[2])/dt;b.v=[clamp(vx*4.2,-9,9),clamp(Math.max(0,vy)*4.6,0,11),clamp(vy*4.4,-6,8.5)];b.w=[-b.v[1]*1.1,b.v[0]*1.1,0];if(Math.hypot(vx,vy)>.5)on('throw',b.i);}}else if(tap){if(many){sel=b.i===sel?-1:b.i;on('pick',sel);}else if(st.done)on('enter');}drag=null;rest=0;}else if(tap&&many){sel=-1;on('pick',-1);}if(!many&&!st.done&&balls[0].age>.05&&progress()>.58)finish();}
"""+s[b:]
s=s.replace("tilt=[clamp(-g.x/9.8,-1,1),clamp((g.z-6)/14,-.6,.6)]","{const m=e.rotationRate===undefined?1:1,an=(screen.orientation&&screen.orientation.angle||0)*Math.PI/180,x=g.x*Math.cos(an)+g.y*Math.sin(an),sgn=/iPhone|iPad/.test(navigator.userAgent)?1:-1;base=base==null?g.z:base+(g.z-base)*.004;const tx=clamp(sgn*x/9.8*1.3,-1,1),ty=clamp(sgn*(g.z-base)/9.8*-1.1,-1,1);tilt=[Math.abs(tx)<.05?0:tx,Math.abs(ty)<.06?0:ty];if(!seen){seen=1;on('sensor');}rest=0;}").replace("st.par=[tilt[0],0];wake=T;}","wake=T;}").replace("let lastA=null;","let lastA=null,base=null,seen=0;")
s=s.replace("b.v[0]+=(Math.random()-.5)*7*k;b.v[1]+=(Math.random()-.5)*5*k;b.v[2]+=(1.5+Math.random()*4)*k;","b.v[0]+=(Math.random()-.5)*8*k;b.v[1]+=(Math.random()-.5)*(many?6:4)*k;b.v[2]+=(1.8+Math.random()*3.6)*k;")
# frame
a=s.index("  if(st.mode==='meadow'||st.mode==='snow'){const pr=prog.plate"); b=s.index("  else if(st.mode==='inside'){const pr=prog.in")
s=s[:a]+"""  if(st.mode!=='inside'){const pr=prog['w'+balls.length],K=ENVK[st.mode];if(P.on&&drag&&!drag.on&&P.mv<.03&&T-holdT>.28)lift();
   if(!(rest>1&&!drag&&!tilt[0]&&!tilt[1])){const n=3;for(let i=0;i<n;i++)phys(Math.min(dt,.04)/n);}
   if(st.mode!=='snow'){for(let i=0;i<fd.length;i++){fvv[i]+=(-fd[i]*46-fvv[i]*4.2)*dt;fd[i]=clamp(fd[i]+fvv[i]*dt*3.2,-1,1);}for(let i=0;i<FW*FH;i++){ffb[i*4]=127.5+fd[i*2]*127;ffb[i*4+1]=127.5+fd[i*2+1]*127;}gl.bindTexture(gl.TEXTURE_2D,tex.f);gl.texSubImage2D(gl.TEXTURE_2D,0,0,0,FW,FH,gl.RGBA,gl.UNSIGNED_BYTE,ffb);}
   if(st.mode==='forest'||st.mode==='snow'){const f=1-dt*(st.mode==='snow'?.006:.10);for(let i=0;i<TW*TH;i++){const k=i*3;tr[k]*=f;tr[k+1]*=f;tr[k+2]*=f;tb[i*4]=127.5+tr[k]*127;tb[i*4+1]=127.5+tr[k+1]*127;tb[i*4+2]=127.5+tr[k+2]*127;}gl.bindTexture(gl.TEXTURE_2D,tex.tr);gl.texSubImage2D(gl.TEXTURE_2D,0,0,0,TW,TH,gl.RGBA,gl.UNSIGNED_BYTE,tb);}
   if(st.done){for(let i=0;i<mask.length;i++)mask[i]=Math.min(1,mask[i]+dt*.8);mDirty=mask[0]<1||mDirty;}
   if(mDirty){for(let i=0;i<mask.length;i++)mb[i*4]=mask[i]*255;gl.bindTexture(gl.TEXTURE_2D,tex.mask);gl.texSubImage2D(gl.TEXTURE_2D,0,0,0,MW,MH,gl.RGBA,gl.UNSIGNED_BYTE,mb);mDirty=false;}
   st.pulse=st.done?Math.max(.25+.12*Math.sin(T*1.8),st.pulse-dt*.45):Math.max(0,st.pulse-dt);if(st.zoomTo>st.zoom){st.zoom=Math.min(1,st.zoom+dt/(still.matches?.01:1.35));if(st.zoom>=1){const f=st.then;st.then=null;f&&f();}}
   com(pr);const e=st.mode;bind(pr,{AMB:tex[e+'_amb'],SUN:tex[e+'_sun'],Z:tex[e+'_z'],MAP:tex[e+'_map'],PANO:tex[e+'_pano'],SKIN:tex.skin,DATA:tex.data,MASK:tex.mask,TR:tex.tr,F:tex.f});
   const n=balls.length,a=new Float32Array(n*4),b=new Float32Array(n*4),c=new Float32Array(n*4),pg=many?0:progress();balls.forEach((o,i)=>{a.set([...o.p,o.r],i*4);b.set([-o.q[0],-o.q[1],-o.q[2],o.q[3]],i*4);c.set([o.k,o.age,o.age>.02?(many?.4:.35+.65*(st.done?1:pg)):1,many?0:st.done?1:pg],i*4);});gl.uniform4fv(pr.u.S,a);gl.uniform4fv(pr.u.Q,b);gl.uniform4fv(pr.u.K,c);gl.uniform3fv(pr.u.co,C.o);gl.uniform3fv(pr.u.cr,C.r);gl.uniform3fv(pr.u.cu,C.u);gl.uniform3fv(pr.u.cf,C.f);gl.uniform3fv(pr.u.L,E.sun);gl.uniform2fv(pr.u.fov,C.fov);gl.uniform2fv(pr.u.zc,proj(balls[0].p).slice(0,2));
   for(const[k,v]of Object.entries({pick:sel,pa:PA,soft:K.soft,wet:K.wet,snow:K.snow,ex:K.ex,sunk:st.mode==='snow'?1:0,zoom:ease(st.zoom),pulse:st.pulse}))if(pr.u[k])gl.uniform1f(pr.u[k],v);quad(pr);}
"""+s[b:]
s=s.replace("(st.mode==='pile'?.8:1)*scale","(st.mode==='room'?.72:.9)*scale").replace("(st.mode==='pile'&&rest>1.2?.12:.030)","(st.mode==='room'&&rest>1?.12:.030)")
s=s.replace("reset(){reset();wake=T;}","reset(){make();wake=T;},get balls(){return balls;},tilt(x,y){tilt=[x,y];rest=0;wake=T;}")
a=s.index("  age(a){"); b=s.index("enter(f){")
s=s[:a]+"  age(a){mask.fill(0);mDirty=true;balls[0].age=a;st.done=false;st.pulse=0;wake=T;},\n"+s[b:]
s=s.replace("rub(pts){for(const p of pts)brush(p,.6,.052);},press};","rub(n,r=.4){rub(balls[0],V.nor(n),1,r);},throwB(i,v){balls[i].v=v;rest=0;wake=T;}};")
open('moliang-kit.js','w').write(s)
# ===== second pass: iron name plate, stubborn dirt, layered skins, daylight, free spin, noisy memories =====
s=open('moliang-kit.js').read()
def rep(a,b,n=1):
    global s
    assert s.count(a)>=1,a[:80]; s=s.replace(a,b) if n==0 else s.replace(a,b,n)
i=s.index("vec4 skin(int i,vec3 n,out float H)"); j=s.index("vec3 solid(int i,")
s=s[:i]+r'''vec4 lay(float kd,float ag,vec2 e0,out float h){vec2 e=vec2(e0.x,(e0.y+kd)/3.);vec2 dt=textureLod(DATA,e,0.).rg;h=dt.g;return vec4(lin(textureLod(SKIN,e,0.).rgb),smoothstep(.5,.7,dt.r+(ag-.62)*2.2)*step(.01,ag));}
const vec3 PD=vec3(0.,-.990,.141);const vec2 PH=vec2(.235,.082);
float iron; // set by skin(): >0 on the name plate
vec4 skin(int i,vec3 n,out float H){vec3 l=rq(Q[i],n);iron=0.;
 if(l.y<-.9){vec2 u=vec2(l.x,dot(l,vec3(0.,.141,.990)));vec2 d=abs(u)-PH+.018;float sd=length(max(d,0.))+min(max(d.x,d.y),0.)-.018;if(sd<.0){
  vec2 t=vec2(u.x/PH.x*.5+.5,.5-u.y/PH.y*.5);float fi=float(i);vec2 cell=N==1?vec2(1.):vec2(2.,7.);vec2 tt=(t+(N==1?vec2(0.):vec2(mod(fi,2.),floor(fi*.5))))/cell;float ink=textureLod(NAME,tt,N==1?0.:0.).r;
  vec2 rv=vec2(abs(u.x)-PH.x+.026,u.y);float rr=length(rv);float riv=smoothstep(.0135,.006,rr);float wr=vn(u*46.+fi*7.)*.6+vn(u*150.)*.4;float ru=smoothstep(.56,.80,wr+smoothstep(-.03,0.,sd)*.24);
  iron=1.-ru*.85;H=.70+smoothstep(0.,-.010,sd)*.10+riv*.40-ink*.16+wr*.030;vec3 c=mix(vec3(.30,.295,.28)*(.65+.6*wr),vec3(.21,.075,.028),ru);c=mix(c,vec3(.018,.014,.011),ink*.93);iron*=1.-ink;return vec4(c,1.);}
  if(sd<.02){H=.0;vec2 dummy=vec2(0.);}}
 vec2 e0=vec2(atan(l.y,l.x)*.15915494+.5,clamp(acos(clamp(l.z,-1.,1.))*.31830989,.004,.996));float h,h2=0.;vec4 a=lay(K[i].x,K[i].y,e0,h);
 if(K2[i].y>.01){vec4 b=lay(K2[i].x,K2[i].y,vec2(e0.x+.37,e0.y),h2);float over=a.a*smoothstep(.20,.34,h+.10*vn(e0*60.));a=vec4(mix(b.rgb,a.rgb,b.a>.5?over:1.),max(a.a,b.a));h=mix(h2*b.a,h,max(over,1.-b.a));}
 if(N==1){float m=textureLod(MASK,e0,0.).r;float th=.40+.50*h;a.a*=1.-smoothstep(th,th+.14,m);h*=1.-.55*smoothstep(.05,th,m);a.rgb*=1.+.5*m*(1.-smoothstep(th,th+.1,m));}
 H=h*a.a;return a;}
'''+s[j:]
rep("uniform sampler2D AMB,SUN,PANO,SKIN,DATA,Z,MAP,MASK,TR,F;","uniform vec2 K2[N];uniform sampler2D AMB,SUN,PANO,SKIN,DATA,Z,MAP,MASK,TR,F,NAME;uniform vec3 sc,ac,pc;")
rep("return lin(textureLod(PANO,eq(d),l).rgb)*4.;}","return lin(textureLod(PANO,eq(d),l).rgb)*4.*pc;}")
s=s.replace("lin(texture(AMB,q).rgb)*2.","lin(texture(AMB,q).rgb)*2.*ac").replace("lin(texture(AMB,g).rgb)*2.","lin(texture(AMB,g).rgb)*2.*ac").replace("lin(texture(SUN,q).rgb)*4.","lin(texture(SUN,q).rgb)*4.*sc").replace("lin(texture(SUN,g).rgb)*4.","lin(texture(SUN,g).rgb)*4.*sc")
s=s.replace("vec3(1.,.80,.52)*13.","sc*vec3(1.,.80,.52)*13.").replace("vec3(1.,.8,.52)*12.","sc*vec3(1.,.8,.52)*12.").replace("*90.*beam(p0)","*90.*beam(p0)*sc")
# plate shading
rep("vec3 solid(int i,vec3 p,vec3 n,vec3 al,float H,vec3 rd){","vec3 solid(int i,vec3 p,vec3 n,vec3 al,float H,vec3 rd){float irn=iron;")
rep(" if(K[i].x>1.5){float f=pow(1.-max(0.,dot(-rd,m)),4.);"," if(irn>0.){vec3 r=reflect(rd,m);c=al*(pano(m,6.)*.9*o+sc*vec3(1.,.8,.52)*7.*max(0.,dot(m,L))*beam(p)*sha(p+n*.01,i))+irn*(pano(r,3.2)*vec3(.50,.48,.45)*o+sc*vec3(1.,.8,.52)*9.*pow(max(0.,dot(r,L)),26.)*beam(p));return c;}\n if(K[i].x>1.5){float f=pow(1.-max(0.,dot(-rd,m)),4.);")
rep("s.a>.01?solid(k,p,n,s.rgb,H,rd)","s.a>.01?solid(k,p,n,s.rgb,Hs,rd)"); rep("vec3 gl=vec3(0.);if(s.a<.99)","float Hs=H,irk=iron;vec3 gl=vec3(0.);if(s.a<.99)"); rep("vec3 bc=mix(gl,","iron=irk;vec3 bc=mix(gl,")
rep("if(N==1&&K[0].y>.01){","if(N==1){"); rep("(K[0].x<.5?.55:1.)","1.*(K[0].x<.5&&iron<=0.?.6:1.)")
# ---- inside: dirt still on the glass blocks the light, memories carry noise
rep("uniform sampler2D PANO,P0,P1,P2;","uniform sampler2D PANO,P0,P1,P2,SKIN,DATA,MASK;uniform vec4 bq;uniform vec3 bk;uniform float dirt;uniform vec3 pc;")
rep("rgb)*2.6;}","rgb)*2.6*pc;}\nvec3 rq(vec4 q,vec3 v){return v+2.*cross(q.xyz,cross(q.xyz,v)+q.w*v);}\nvec4 crust(vec3 n){vec3 l=rq(bq,n);vec2 e0=vec2(atan(l.y,l.x)*.15915494+.5,clamp(acos(clamp(l.z,-1.,1.))*.31830989,.004,.996));vec2 e=vec2(e0.x,(e0.y+bk.x)/3.);vec2 d=textureLod(DATA,e,0.).rg;float m=textureLod(MASK,e0,0.).r,th=.40+.50*d.g;float a=smoothstep(.5,.7,d.r+(bk.y-.62)*2.2)*step(.01,bk.y)*(1.-smoothstep(th,th+.14,m));return vec4(lin(textureLod(SKIN,e,0.).rgb),a);}")
rep("acc+=w*(1.-f)*pano(r,calm*3.5);}","vec4 cr=crust(-n);acc+=w*(1.-f)*mix(pano(r,calm*3.5),cr.rgb*(vec3(.30,.20,.11)+.35*pow(max(0.,1.-length(p.xz-vec2(0.,.4))/5.),2.)),cr.a);}")
rep("vec4 pic(int i,vec2 u){return","vec4 pic0(int i,vec2 u){return")
rep("void main(){vec2 s=(uv*2.-1.)*vec2(R.x/R.y,1.);","""vec4 pic(int i,vec2 u){if(dirt<.03)return pic0(i,u);float tk=floor(T*11.),d=dirt;float ln=floor(u.y*90.);float tear=step(1.-.10*d,h1(vec2(floor(u.y*13.),tk)));vec2 w=u+vec2((h1(vec2(ln,tk))-.5)*.018*d+tear*(h1(vec2(tk,floor(u.y*13.)))-.5)*.13*d,0.);
 vec4 c=pic0(i,w);float ch=.006*d;c.r=mix(c.r,pic0(i,w+vec2(ch,0.)).r,.9);c.b=mix(c.b,pic0(i,w-vec2(ch,0.)).b,.9);float g=h1(u*vec2(311.,287.)+tk*.13);float l=dot(c.rgb,vec3(.3,.6,.1));c.rgb=mix(c.rgb,vec3(l)*vec3(1.08,.93,.72),.65*d);c.rgb+=(g-.5)*.46*d;c.rgb*=1.-.16*d*step(.5,fract(u.y*85.));
 float bl=smoothstep(.60,.72,fb(u*3.2+7.))*d;c.rgb=mix(c.rgb,vec3(.23,.12,.06)*(.6+.8*g),bl*.72);float sr=step(.9965,h1(vec2(floor(u.x*230.),floor(T*3.))))*d;c.rgb+=sr*.35;return c;}
void main(){vec2 s=(uv*2.-1.)*vec2(R.x/R.y,1.);""")
rep("uniform float fv,T,form,px,burst;","uniform float fv,T,form,px,burst,dirt;"); rep("q*=1.+burst*(1.5+3.*s);","q+=d*dirt*.075*vec3(sin(s*311.+floor(T*9.)*1.7),0.,cos(s*173.+floor(T*9.)*2.3))*step(.45,fract(s*17.+floor(T*9.)*.37));q*=1.+burst*(1.5+3.*s);")
rep("in float al,hot;out vec4 O;","in float al,hot;out vec4 O;")
# ---- JS: names, memory content, layers
i=s.index(" function words(t)"); j=s.index(" function dust(){")
s=s[:i]+r''' const wrap=(t,n)=>{const o=[];for(const l of String(t).split('\n')){let r='';for(const c of l){if(r.length>=n&&!/[，。、！？；：,.!?]/.test(c)){o.push(r);r='';}r+=c;}if(r)o.push(r);}return o;};
 function words(t){const c=document.createElement('canvas'),x=c.getContext('2d',{willReadFrequently:true});c.width=720;c.height=600;const n=[...t].length,ls=wrap(t,n<=14?7:n<=36?9:12);x.fillStyle='#fff';x.textAlign='center';x.textBaseline='middle';const fs=Math.min(112,650/Math.max(...ls.map(l=>l.length)),560/ls.length/1.3);x.font=`${fs}px "LXGW WenKai TC","Kaiti TC","BiauKai",serif`;ls.forEach((l,i)=>x.fillText(l,360,300+(i-(ls.length-1)/2)*fs*1.32));const d=x.getImageData(0,0,720,600).data,pts=[];for(let j=0;j<600;j+=2)for(let i=0;i<720;i+=2)if(d[(j*720+i)*4+3]>110)pts.push([(i-360)/360*1.12,(300-j)/360*1.12]);return pts;}
 let mem=opt.memory||{text:'拭光'},MD=[],vids=[];
 function letter(){const c=document.createElement('canvas');c.width=512;c.height=640;const x=c.getContext('2d'),g=x.createLinearGradient(0,0,0,640);g.addColorStop(0,'#f6ead0');g.addColorStop(1,'#e6cfa2');x.fillStyle=g;x.fillRect(0,0,512,640);x.strokeStyle='rgba(150,60,40,.35)';x.lineWidth=1.5;for(let i=0;i<9;i++){x.beginPath();x.moveTo(44+i*53,40);x.lineTo(44+i*53,600);x.stroke();}x.fillStyle='#2f1d0e';x.textAlign='center';x.textBaseline='middle';const n=[...mem.text].length,ls=wrap(mem.text,n<=24?7:n<=60?9:11),fs=Math.min(60,430/Math.max(...ls.map(l=>l.length)),400/ls.length/1.35);x.font=`${fs}px "LXGW WenKai TC","Kaiti TC","BiauKai",serif`;ls.forEach((l,i)=>x.fillText(l,256,270+(i-(ls.length-1)/2)*fs*1.4));x.font='28px "LXGW WenKai TC","Kaiti TC",serif';x.fillStyle='#6d4a28';x.fillText([mem.date,mem.from].filter(Boolean).join('　'),256,568);return c;}
 function content(){for(const m of MD)gl.deleteTexture(m.t);MD=[];vids=[];const add=(src,w,h,live)=>{const a=Math.sqrt(w/h);const m={t:mkTex(src,{mip:!live}),asp:[Math.min(1.12,a),Math.min(1.12,1/a)],src,live};MD.push(m);if(live)vids.push(m);};for(const m of mem.media||[]){if(m.kind==='clip'){vimg=m.image;clipFrame(0);add(vcan,384,512,1);}else add(m.src,m.w,m.h,m.video?1:0);}add(letter(),512,640);}
 const NW=512,NH=180;let ncan=null;function names(){const n=many?14:1,c=ncan=document.createElement('canvas');const sc=many?.5:1;c.width=NW*sc*(many?2:1);c.height=NH*sc*(many?7:1);const x=c.getContext('2d');x.fillStyle='#000';x.fillRect(0,0,c.width,c.height);x.scale(sc,sc);x.fillStyle='#fff';x.textAlign='center';x.textBaseline='middle';for(let i=0;i<n;i++){const t=(balls[i]&&balls[i].name)||'';if(!t)continue;const l=[...t].length,fs=Math.min(104,372/l*1.0);x.font=`700 ${fs}px "LXGW WenKai TC","Kaiti TC","BiauKai",serif`;x.fillText(t,(many?i%2:0)*NW+NW/2,(many?i>>1:0)*NH+NH/2+4,380);}if(tex.name)gl.deleteTexture(tex.name);tex.name=mkTex(c);}
'''+s[j:]
rep("words(opt.text||'拭光')","words(mem.text||'')")
i=s.index("const c=document.createElement('canvas');c.width=512;c.height=640;const x=c.getContext('2d'),g=x.createLinearGradient(0,0,0,640);g.addColorStop(0,'#fff4dc')"); j=s.index("vcan=document.createElement('canvas')")
s=s[:i]+s[j:]; rep("clipFrame(0);tex.vid=mkTex(vcan);}","content();}")
rep("await document.fonts.load('60px \"LXGW WenKai TC\"',opt.text);","await document.fonts.load('60px \"LXGW WenKai TC\"',mem.text+(mem.from||''));")
rep("if(k==='clip')vimg=b;",""); rep("(mode==='inside'?['photo','clip']:","(mode==='inside'?['skin','data']:"); rep(".concat('skin','data')),env+'_pano']",".concat('skin','data')),env+'_pano']")
rep("st.mode=mode;make();}","st.mode=mode;make();try{await document.fonts.load('700 60px \"LXGW WenKai TC\"',balls.map(b=>b.name||'').join('')+'回');}catch{}names();}")
# media bubbles: up to three, laid out by count
i=s.index("const home=[["); j=s.index("IG=home.map(")
s=s[:i]+"const HM=[[[0,-.72,-.70,.56]],[[-.56,-.45,-.60,.52],[.56,-.45,-.66,.50]],[[-.70,-.35,-.52,.50],[.68,-.20,-.60,.50],[.02,-.85,-1.10,.42]]][MD.length-1],home=[0,1,2].map(i=>HM[i]||[0,0,-99,.01]);"+s[j:]
i=s.index("const nv=I.op[2]>.02"); j=s.index("com(pr);bind(pr,{PANO:tex[(opt.home")
s=s[:i]+"for(const m of vids){if(m.src===vcan)clipFrame(T);gl.bindTexture(gl.TEXTURE_2D,m.t);try{gl.texImage2D(gl.TEXTURE_2D,0,gl.RGBA,gl.RGBA,gl.UNSIGNED_BYTE,m.src);}catch{}}\n   const md=i=>(MD[i]||MD[0]).t,di=st.dirt;"+s[j:]
rep("P0:tex.photo,P1:tex.vid,P2:tex.letter}","P0:md(0),P1:md(1),P2:md(2),SKIN:tex.skin,DATA:tex.data,MASK:tex.mask||tex.skin}"); rep("[1,1,.84,1.12,.86,1.075]","[0,1,2].flatMap(i=>(MD[i]||MD[0]).asp)")
rep("gl.uniform1f(pr.u.fv,.62);","gl.uniform1f(pr.u.fv,.62);gl.uniform1f(pr.u.dirt,di);{const b=balls[0]||{q:[0,0,0,1],k:0,age:0};gl.uniform4f(pr.u.bq,-b.q[0],-b.q[1],-b.q[2],b.q[3]);gl.uniform3f(pr.u.bk,b.k,b.age,0);}gl.uniform3fv(pr.u.pc,LT.p);")
rep("gl.uniform1f(d.u.burst,I.burst);","gl.uniform1f(d.u.burst,I.burst);gl.uniform1f(d.u.dirt,di);")
rep("const st={mode:'',","let LT={s:[1,1,1],a:[1,1,1],p:[1,1,1]};const st={dirt:opt.dirt||0,mode:'',")
# balls from data
rep("  if(many)balls=Array.from({length:14}","  const face=(i)=>{const y=V.nor([[.04,.985,-.16],[-.35,.93,-.10],[.30,.94,-.12]][i%3]);return qTo(y);};\n  if(many)balls=Array.from({length:14}")
rep("k:kinds[i],age:ages[i],air:1}));","k:kinds[i],age:ages[i],air:1,...(opt.shelf?(opt.shelf[i]||{hide:1}):{})})).filter(b=>!b.hide);")
rep("q:[.18,-.32,.1,.92],k:opt.skin??1,age:opt.age??.62,air:1}];","q:opt.q||qTo(V.nor([.03,.975,-.22])),k:1,age:.62,air:1,name:'',...(opt.ball||{})}];")
rep(" function make(){"," // turn the ball so its plate (local -y) looks along -d\n const qTo=d=>{const f=[0,1,0],c=V.cross(f,d),w=1+V.dot(f,d),q=[...c,w],l=Math.hypot(...q);return q.map(x=>x/l);};\n function make(){")
rep("const n=many?14:1;mk(","const n=many?Math.max(1,Math.min(14,(opt.shelf||Array(14)).length)):1;mk(")
rep("vec2 cell=N==1?vec2(1.):vec2(2.,7.);","vec2 cell=N==1?vec2(1.):vec2(2.,7.);")
s=s.replace("N==1?","MANY==0?").replace("N==1&&","MANY==0&&").replace("if(N==1)","if(MANY==0)").replace("&&N==1","&&MANY==0")
rep("const WORLD=n=>LIB.replace('precision highp int;','precision highp int;\\n#define N '+n)+`","const WORLD=(n,m)=>LIB.replace('precision highp int;','precision highp int;\\n#define N '+n+'\\n#define MANY '+(m?1:0)+'\\n')+`")
rep("mk('w'+n,VS,WORLD(n));","pk='w'+n+many;mk(pk,VS,WORLD(n,many));"); rep("const pr=prog['w'+balls.length]","const pr=prog[pk]"); rep("let mDirty=true,","let pk='',mDirty=true,")
rep("MASK:tex.mask,TR:tex.tr,F:tex.f});","MASK:tex.mask,TR:tex.tr,F:tex.f,NAME:tex.name});gl.uniform3fv(pr.u.sc,LT.s);gl.uniform3fv(pr.u.ac,LT.a);gl.uniform3fv(pr.u.pc,LT.p);gl.uniform2fv(pr.u.K2,balls.flatMap(o=>o.k2||[0,0]));")
rep("if(!many&&!st.done&&balls[0].age>.05&&progress()>.58)finish();","if(!many&&!st.done&&balls[0].age>.05&&progress()>.93)finish();if(!many)on('clean',st.done?1:progress());")
rep("else if(st.done)on('enter');","else on('enter');"); rep("if(mask[j*MW+i]>.45)b+=w;","b+=w*clamp((mask[j*MW+i]-.25)/.45);")
rep(".34,.36);}if(got","(.022+.015*(1-clamp(h.b.age))),.25);}if(got")
# free spin: from the rim, just outside the ball, or with two fingers; the ball stays where it is left
rep("if(h){drag={b:h.b,on:false,y:h.b.p[1],t:[...h.b.p]};holdT=T;}","P.n=(P.n||0)+0;const c0=!many&&balls[0]?proj(balls[0].p):null,qq=toQ(...p),rd=c0?Math.hypot((qq[0]-c0[0])*PA,qq[1]-c0[1])/(balls[0].r/c0[2]/C.fov[1]*.5):9;spinning=c0&&rd>.80&&rd<1.38;if(spinning){drag=null;}else if(h){drag={b:h.b,on:false,y:h.b.p[1],t:[...h.b.p]};holdT=T;}")
rep(" const lift=()=>{"," let spinning=false;const fingers=new Map();\n const lift=()=>{")
rep("if(!ready)return;const p=pos(e);try{cv.setPointerCapture(e.pointerId);}catch{}Object.assign(P,{on:true","if(!ready)return;const p=pos(e);try{cv.setPointerCapture(e.pointerId);}catch{}fingers.set(e.pointerId,p);if(fingers.size>1){spinning=st.mode!=='inside'&&!many;if(spinning)drag=null;return;}Object.assign(P,{on:true")
rep("if(!ready)return;const p=pos(e),dx=p[0]-P.x,dy=p[1]-P.y;if(!P.on&&e.pointerType!=='mouse')return;wake=T;","if(!ready)return;const p=pos(e);if(fingers.size>1){const o=fingers.get(e.pointerId);if(!o)return;fingers.set(e.pointerId,p);wake=T;if(spinning)turn((p[0]-o[0])*.6,(p[1]-o[1])*.6);P.mv=1;return;}if(fingers.has(e.pointerId))fingers.set(e.pointerId,p);const dx=p[0]-P.x,dy=p[1]-P.y;if(!P.on&&e.pointerType!=='mouse')return;wake=T;if(P.on&&spinning){turn(dx,dy);P.mv+=Math.abs(dx)+Math.abs(dy);P.x=p[0];P.y=p[1];return;}")
rep(" const move=e=>{"," const turn=(dx,dy)=>{const b=balls[0],k=5.2,ax=[0,1,2].map(i=>C.u[i]*dx*k+C.r[i]*dy*k*1.9),l=Math.hypot(...ax);if(l<1e-6)return;const q=[...ax.map(x=>x/l*Math.sin(l/2)),Math.cos(l/2)];b.q=mulq(q,b.q);b.sp=ax.map(x=>x*22);b.w=[0,0,0];rest=0;};\n const move=e=>{")
rep(" const up=e=>{if(!P.on)return;"," const up=e=>{fingers.delete(e.pointerId);if(!P.on||fingers.size)return;if(spinning){spinning=false;P.on=false;drag=null;if(P.mv<.02&&!many)on('enter');on('rest');return;}")
rep("const w=[...b.w.map(x=>x*dt*.5),0]","if(b.sp){if(!spinning){b.sp=b.sp.map(x=>x*(1-Math.min(.5,dt*1.7)));if(Math.hypot(...b.sp)<.05)b.sp=null;}}const w=[...b.w.map((x,k)=>(x+(b.sp&&!spinning?b.sp[k]:0))*dt*.5),0]")
rep("h.b.w[2]+=dx*3.2;h.b.w[0]+=dy*1.2;rest=0;","")
# api
rep("get balls(){return balls;},","get balls(){return balls;},get mask(){return Uint8Array.from(mask,x=>x*255);},setMask(a){if(a&&a.length===mask.length)for(let i=0;i<a.length;i++)mask[i]=a[i]/255;else mask.fill(0);mDirty=true;st.done=!!a&&progress()>.93;wake=T;},progress(){return st.done?1:progress();},set(o){Object.assign(opt,o);if(o.memory)mem=o.memory;if(o.ball&&balls[0]&&!many){Object.assign(balls[0],o.ball);if('name' in o.ball)names();rest=0;}if('dirt' in o)st.dirt=o.dirt;wake=T;},light(l){LT=l;wake=T;},regrow(a){for(let i=0;i<mask.length;i++)mask[i]=Math.max(0,mask[i]-a);mDirty=true;st.done=false;wake=T;},content(){content();dust();},")
rep("base=base==null?g.z:base+(g.z-base)*.004;","base=base||[x,g.z];base[0]+=(x-base[0])*.006;base[1]+=(g.z-base[1])*.006;")
rep("clamp(sgn*x/9.8*1.3,-1,1)","clamp(sgn*(x-base[0]*.8)/9.8*1.3,-1,1)"); rep("(g.z-base)/9.8","(g.z-base[1])/9.8"); rep("const m=e.rotationRate===undefined?1:1,an=","const an=")
rep("float sp=pow(max(0.,dot(rf,L)),1100.)","vec3 sp=pow(max(0.,dot(rf,L)),1100.)")
rep("for(let k=0;k<700;k++)phys(1/90,1);","{for(let k=0;k<700;k++)phys(1/90,1);if(many)balls.forEach((b,i)=>{if(!b.keepQ)b.q=face(i);b.w=[0,0,0];b.v=[0,0,0];});}")
rep("k:kinds[i],age:ages[i],air:1,...(","q0:0,k:kinds[i],age:ages[i],air:1,...(")
rep("on('pick',sel);}","on('pick',sel);}",1)
rep("else if(tap&&many){sel=-1;on('pick',-1);}","else if(tap&&many){sel=-1;on('pick',-1);}else if(tap&&P.y<.42)shed(P.x,P.y);")
rep(" const touchG=","""const shed=(x,y)=>{const c={forest:['#4d6a26','#7d8f35','#a8702c','#6b4a22'],snow:['#fff','#e6eff8','#cfe0ee'],city:['#7d9a3a','#c9a24a','#5f7d2c']}[st.mode];if(!c)return;const X=x*cv.clientWidth,Y=y*cv.clientHeight;for(let i=0;i<(st.mode==='snow'?70:16);i++)parts.push({x:X+(Math.random()-.5)*110,y:Y+(Math.random()-.5)*50,vx:(Math.random()-.5)*46,vy:Math.random()*40,r:st.mode==='snow'?.8+Math.random()*2.6:2+Math.random()*2.6,l:st.mode==='snow'?1.8:2.6,c:c[Math.random()*c.length|0],a:Math.random()*6,g:st.mode==='snow'?120:38});on('shed');};
 const touchG=""")
rep("mk(pk,VS,WORLD(n,many));mask.fill(0);","mk(pk,VS,WORLD(n,many));mask.fill(0);if(!many&&opt.mask&&opt.mask.length===mask.length)for(let i=0;i<mask.length;i++)mask[i]=opt.mask[i]/255;")
rep("if(got&&Math.random()<.7)","on('rub',Math.min(1,Math.hypot(dx,dy)*30));if(got&&Math.random()<.7)")
rep("const api={st,I,go,","const api={st,I,opt,go,")
rep("float am=soft*smoothstep(24.,5.,ze);","float am=soft*smoothstep(24.,5.,ze);if(wet>0.){vec3 c0=lin(texture(AMB,q).rgb);am*=max(smoothstep(.22,.5,(c0.g-c0.b)/(c0.g+.002))*smoothstep(.86,1.1,c0.g/(c0.r+.002)),step(2.,gp.z)*smoothstep(.5,.75,(c0.r-c0.g)/(c0.r+.002)))*1.6;st=mix(st,.5,.6);}")
rep("*(fr+.10*pud+.05)*wet","*(fr+.10*pud+.05)*wet*exp(-t2*.9)")
rep("const vec2 PH=vec2(.235,.082);","const vec2 PH=vec2(.345,.118);"); rep("if(l.y<-.9){","if(l.y<-.86){")
rep("v:[0,0,0],w:[0,0,0],r:.8,","v:[0,0,0],w:[0,0,0],r:1.,")
rep("mix(vec3(.30,.295,.28)*(.65+.6*wr)","mix(vec3(.17,.168,.16)*(.5+.8*wr)"); rep("vec3(.50,.48,.45)*o+sc","vec3(.30,.29,.28)*o+sc"); rep("iron*=1.-ink;return vec4(c,1.);","float ring=smoothstep(.0135,.0165,rr)*smoothstep(.024,.0175,rr);c*=1.-.85*ring;iron*=1.-.8*ring;c=mix(c,vec3(.34,.32,.29),riv*.7);iron*=1.-ink;return vec4(c,1.);")
rep("(i-360)/360*1.12,(300-j)/360*1.12","(i-360)/360*.80,(300-j)/360*.80"); rep("p[1]+.62,s]","p[1]+.72,s]"); rep("p[0]+(Math.random()-.5)*.008","p[0]+(Math.random()-.5)*.005")
rep("[[-.56,-.45,-.60,.52],[.56,-.45,-.66,.50]]","[[-.23,-.45,-.24,.44],[.30,-.45,-.94,.36]]"); rep("[[-.70,-.35,-.52,.50],[.68,-.20,-.60,.50],[.02,-.85,-1.10,.42]]","[[-.29,-.45,-.16,.39],[.31,-.45,-.58,.36],[-.24,-.45,-1.03,.34]]"); rep("[[0,-.72,-.70,.56]]","[[0,-.55,-.52,.52]]")
rep("dirt*.075*","dirt*.022*"); rep("(h1(vec2(ln,tk))-.5)*.018*d","(h1(vec2(ln,tk))-.5)*.011*d"); rep("*.13*d,0.)","*.09*d,0.)"); rep("bl*.72)","bl*.42)"); rep("(g-.5)*.46*d","(g-.5)*.38*d")
rep("r:.40+.18*rnd()","r:(.40+.18*rnd())*((opt.shelf||[]).length&&opt.shelf.length<6?1.35:opt.shelf&&opt.shelf.length<10?1.15:1)")
rep("cen[2]+0,1.12]","cen[2]+0,clamp(cv.clientWidth/cv.clientHeight*2.15,.9,1.12)]"); rep("*s*s,.0165,d)","*s*s,.0098,d)"); rep("(1-.72*Math.max","(1-.90*Math.max")
rep("drag.t=[clamp(C.o[0]+r[0]*t,-2.4,2.4),drag.y,clamp(C.o[2]+r[2]*t,drag.b.r*.8,4.6)]","const gx=C.o[0]+r[0]*t,gz=C.o[2]+r[2]*t;if(!drag.o){const r0=ray(P.x,P.y),t0=(drag.y-C.o[1])/r0[1];drag.o=[drag.t[0]-C.o[0]-r0[0]*t0,drag.t[2]-C.o[2]-r0[2]*t0];}drag.t=[clamp(gx+drag.o[0],-2.4,2.4),drag.y,clamp(gz+drag.o[1],drag.b.r*.8,4.6)]")
rep("E.box||[-1.75,1.75,-1.5,5.2]","E.box||[-1.75,1.75,-.7,5.2]")
rep("if(b.p[0]<B[0]+(E.box?b.r:0))con(b,[1,0,0],B[0]+(E.box?b.r:0)-b.p[0]);if(b.p[0]>B[1]-(E.box?b.r:0))con(b,[-1,0,0],b.p[0]-B[1]+(E.box?b.r:0));","const bx=E.box?B[1]-b.r:clamp(.315*(b.p[1]+6.5)-b.r*.62,.6,2.3);if(b.p[0]<-bx)con(b,[1,0,0],-bx-b.p[0]);if(b.p[0]>bx)con(b,[-1,0,0],b.p[0]-bx);")
i0=s.index("vec4 pic(int i,vec2 u){if(dirt<.03)"); j0=s.index("void main(){vec2 s=(uv*2.-1.)*vec2(R.x/R.y,1.);",i0)
s=s[:i0]+"""float tri(float x){return abs(fract(x)-.5)*4.-1.;}
// how strongly the signal slips at this height (bands drift through, calm water between them) and by how much
float slip(float y){return smoothstep(.40,.74,vn(vec2(y*2.3-T*.42,T*.13)));}
float wav(float y,float k){float a=sin(y*9.+T*.7)*.5+.5;return (mix(sin(y*17.-T*1.1),tri(y*3.4+T*.16),a)*.085+sin(y*41.+T*2.1)*.018*a+(vn(vec2(y*150.,floor(T*9.)))-.5)*.011)*(.10+k);}
vec3 thread(vec2 u,float k){float x=u.x+wav(u.y,k)*1.5,y=u.y*2.2;vec3 q=vec3(x-.0045,x,x+.0045);vec3 c;for(int i=0;i<3;i++){float a=vn(vec2(q[i]*88.,y+T*.10)),b=vn(vec2(q[i]*210.+9.,y*2.-T*.2)),m=vn(vec2(q[i]*9.+4.,y*1.7+T*.15));c[i]=pow(a,5.)*2.0*smoothstep(.35,.8,m)+pow(b,7.)*1.5*m;}return c*vec3(1.,.97,1.08);}
vec4 pic(int i,vec2 u){if(dirt<.03)return pic0(i,u);float d=sqrt(dirt),k=slip(u.y);vec2 w=u+vec2(wav(u.y,k)*d,0.);float sm=(.006+.050*k)*d;vec3 c=vec3(0.),n=vec3(0.);float al=0.;
 for(int j=0;j<9;j++){float t=float(j)/8.*2.-1.;vec3 g=max(vec3(0.),1.-abs(vec3(t+.55,t,t-.55))*1.35);vec4 p=pic0(i,w+vec2(t*sm,0.));c+=p.rgb*g;n+=g;al+=p.a/9.;}c/=n;
 float l=dot(c,vec3(.3,.6,.1));c=mix(c,vec3(l),.35*d);c=mix(c,c*c*.75,k*.75*d);vec3 th=thread(u,k);c=c*(1.-.45*k*d)+th*(.10+1.05*k)*d;return vec4(c,al);}
"""+s[j0:]
rep("q+=d*dirt*.022*vec3(sin(s*311.+floor(T*9.)*1.7),0.,cos(s*173.+floor(T*9.)*2.3))*step(.45,fract(s*17.+floor(T*9.)*.37));","{float y=q.z*1.7,b=smoothstep(.15,.9,sin(y*2.1-T*.8)*.6+sin(y*1.1+T*.43)*.5);q.x+=d*sqrt(dirt)*((abs(fract(y*2.3+T*.16)-.5)*4.-1.)*.11*b+sin(y*23.+T*2.)*.016*(.3+b)+(s-.5)*.16*b);}")
rep("c=mix(vec3(1.3,1.0,.62),c,born);","if(dirt>.03){float k0=slip(uv.y*1.1+.3);c=c*(1.-.3*k0*dirt)+lin(min(thread(vec2(uv.x*.8,uv.y*.9+.3),k0),1.))*k0*.55*sqrt(dirt)*(k<0?1.:.35);}c=mix(vec3(1.3,1.0,.62),c,born);")
# --- noise only inside the bubbles
a=s.index("if(dirt>.03){float k0=slip"); b=s.index("c=mix(vec3(1.3,1.0,.62),c,born);",a); s=s[:a]+s[b:]
a=s.index("{float y=q.z*1.7,b=smoothstep(.15,.9,"); b=s.index("q*=1.+burst*(1.5+3.*s);",a); s=s[:a]+s[b:]
# --- cleaning is its own mode: ball held in the middle of the view, turns freely, never moves
rep("spinning=c0&&rd>.80&&rd<1.38;","const bare=st.done||balls[0].age<.02;spinning=st.cleaning&&(!h||bare);")
rep("const clean=many||st.done||drag.b.age<.02;if(!drag.on){if(clean){","const clean=!st.cleaning;if(!drag.on){if(clean){")
rep("if(!drag||drag.on)return;drag.on=true;","if(!drag||drag.on||st.cleaning)return;drag.on=true;"); rep("drag.b.p[2]+.55]","drag.b.p[2]+.35]")
rep("spinning=false;P.on=false;drag=null;if(P.mv<.02&&!many)on('enter');on('rest');return;","spinning=false;P.on=false;drag=null;on('rest');return;")
rep("else on('enter');","else if(!st.cleaning)on('enter');"); rep("else if(tap&&P.y<.42)shed","else if(tap&&P.y<.42&&!st.cleaning)shed")
rep("if(!(rest>1&&!drag&&!tilt[0]&&!tilt[1]))","if(st.cleaning)hold(dt);else if(!(rest>1&&!drag&&!tilt[0]&&!tilt[1]))")
rep(" const turn=",""" const hold=dt=>{const b=balls[0],a=cv.clientWidth/cv.clientHeight,f=1-Math.exp(-dt*7),D=Math.max(4.7,1.45/(C.fov[1]*Math.min(1,a)));for(let k=0;k<3;k++)b.p[k]+=(C.o[k]+C.f[k]*D+C.u[k]*.12-b.p[k])*f;b.v=[0,0,0];b.w=[0,0,0];if(b.sp&&!spinning){const w=b.sp.map(x=>x*dt),l=Math.hypot(...w);if(l>1e-5){b.q=mulq([...w.map(x=>x/l*Math.sin(l/2)),Math.cos(l/2)],b.q);const n=Math.hypot(...b.q);b.q=b.q.map(x=>x/n);}b.sp=b.sp.map(x=>x*(1-Math.min(.5,dt*2.2)));if(Math.hypot(...b.sp)<.05)b.sp=null;}};
 const turn=""")
rep("function shake(k=1){","function shake(k=1){if(st.cleaning)return;")
rep("st.zoom=st.zoomTo=0;","st.cleaning=false;st.zoom=st.zoomTo=0;")
rep("const api={st,","const api={clean(v){if(many||st.mode==='inside')return;st.cleaning=!!v;drag=null;spinning=false;if(!v){balls[0].v=[0,1.9,.4];balls[0].sp=null;}rest=0;wake=T;},st,")
# background no longer reacts to fingers; only the ball touches the world. While cleaning, only drags that start off the ball turn it
a=s.index(" const touchG=(p,f,v)=>"); b=s.index("\n",a); s=s[:a]+" const touchG=()=>{};"+s[b:]
rep("else if(tap&&P.y<.42&&!st.cleaning)shed(P.x,P.y);","")
rep("const bare=st.done||balls[0].age<.02;spinning=st.cleaning&&(!h||bare);","spinning=st.cleaning&&!h&&rd>1.16;")
rep("if(fingers.size>1){spinning=st.mode!=='inside'&&!many;if(spinning)drag=null;return;}","if(fingers.size>1)return;")
rep("if(fingers.size>1){const o=fingers.get(e.pointerId);if(!o)return;fingers.set(e.pointerId,p);wake=T;if(spinning)turn((p[0]-o[0])*.6,(p[1]-o[1])*.6);P.mv=1;return;}","if(P.on&&e.pointerId!==P.id)return;")
rep("Object.assign(P,{on:true","Object.assign(P,{id:e.pointerId,on:true")
rep("fingers.delete(e.pointerId);if(!P.on||fingers.size)return;","fingers.delete(e.pointerId);if(!P.on||e.pointerId!==P.id)return;")
rep("snow:{soft:.35,","snow:{soft:0,"); rep("*e*r*.055*","*e*r*.026*")
# settings: put the ball back + take the present grip as level; sensor on/off and its state
rep("let lastA=null,base=null,seen=0;const mo=e=>{const g=e.accelerationIncludingGravity;if(!g||g.x==null)return;","let lastA=null,base=null,seen=0,cal=0,sense=opt.sense!==false;const mo=e=>{const g=e.accelerationIncludingGravity;if(!g||g.x==null)return;if(!sense){seen=T||1;lastA=null;return;}")
rep("(x-base[0]*.8)","(x-base[0]*(cal?1:.8))")
rep(" const api={"," const api={get sensor(){return{seen:!!seen,on:sense,tilt};},sense(v){sense=!!v;tilt=[0,0];base=null;wake=T;},recenter(){base=null;cal=1;tilt=[0,0];lastA=null;drag=null;if(!many&&balls[0])Object.assign(balls[0],{p:[0,0,ground(0,0)+1.7],v:[0,0,0],w:[0,0,0],q:qTo(V.nor([.03,.975,-.22])),sp:null,air:1});rest=0;wake=T;},")
rep("await DeviceMotionEvent.requestPermission();}catch{}}","return await DeviceMotionEvent.requestPermission();}catch{return'blocked';}return'granted';}")
import mat; s=mat.apply(s,rep)
import inside; s=inside.apply(s)
import seek; s=seek.apply(s)
import place; s=place.apply(s)
open('moliang-kit.js','w').write(s)
import solid; s=solid.apply(s)
open('moliang-kit.js','w').write(s)
import sun; s=sun.apply(s)
open('moliang-kit.js','w').write(s)
import six; s=six.apply(s)
open('moliang-kit.js','w').write(s)
import hole; s=hole.apply(s)
open('moliang-kit.js','w').write(s)
import wipe; s=wipe.apply(s)
open('moliang-kit.js','w').write(s)
import lens; s=lens.apply(s)
import port; s=port.apply(s)
import foil; s=foil.apply(s)
import floor; s=floor.apply(s)
import veil; s=veil.apply(s)
import roll; s=roll.apply(s)
import out; s=out.apply(s)
import depth; s=depth.apply(s)
import more; s=more.apply(s)
import tiny; s=tiny.apply(s)
import keep; s=keep.apply(s)
import skin2; s=skin2.apply(s)
import split; s=split.apply(s)
import onefont; s=onefont.apply(s)
import calm; s=calm.apply(s)
open('moliang-kit.js','w').write(s)
