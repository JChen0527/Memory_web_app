# ===== original layered rust / moss / snow, evaluated live on the glass ball =====
import re
N3=r'''
float hh(vec3 p){p=fract((p+13.7)*.1031);p+=dot(p,p.zyx+31.32);return fract((p.x+p.y)*p.z);}
vec3 hh3(vec3 p){return fract(sin(vec3(dot(p,vec3(127.1,311.7,74.7)),dot(p,vec3(269.5,183.3,246.1)),dot(p,vec3(113.5,271.9,124.6))))*43758.5453);}
float vn3(vec3 p){vec3 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(mix(hh(i),hh(i+vec3(1,0,0)),f.x),mix(hh(i+vec3(0,1,0)),hh(i+vec3(1,1,0)),f.x),f.y),mix(mix(hh(i+vec3(0,0,1)),hh(i+vec3(1,0,1)),f.x),mix(hh(i+vec3(0,1,1)),hh(i+vec3(1,1,1)),f.x),f.y),f.z);}
'''
BAKE=r'''
float fbm(vec3 p){float s=0.,a=.5;for(int i=0;i<5;i++){s+=a*vn3(p);p=p*2.03+7.1;a*=.5;}return s/.97;}
vec3 voro(vec3 p){vec3 i=floor(p),f=fract(p);float a=9.,b=9.,id=0.;for(int x=-1;x<=1;x++)for(int y=-1;y<=1;y++)for(int z=-1;z<=1;z++){vec3 g=vec3(x,y,z);vec3 o=hh3(i+g);float d=length(g+o-f);if(d<a){b=a;a=d;id=o.x;}else if(d<b)b=d;}return vec3(a,b,id);}
in vec2 uv;out vec4 o;uniform int face,kind;uniform vec4 FL[46];
void main(){vec2 c=uv*2.-1.;float s=c.x,t=c.y;vec3 d=normalize(face==0?vec3(1.,-t,-s):face==1?vec3(-1.,-t,s):face==2?vec3(s,1.,t):face==3?vec3(s,-1.,-t):face==4?vec3(s,-t,1.):vec3(-s,-t,-1.));
 if(kind==0){vec3 w=vec3(fbm(d*2.+3.),fbm(d*2.+11.),fbm(d*2.+23.))-.5;float r=fbm(d*2.3+w*2.6+5.);r=smoothstep(.24,.76,r);float g=fbm(d*1.9+w*1.5+31.);g=smoothstep(.26,.74,g*.8+.2*(1.-voro(d*3.5+w).x));vec3 v=voro(d*4.2+w*.6);float ice=1.-smoothstep(0.,.5,v.y-v.x);ice=mix(ice,fbm(d*5.),.5);o=vec4(r,g,ice,smoothstep(.2,.8,fbm(d*8.+w)));}
 else if(kind==1){float gr=fbm(d*17.)*.62+vn3(d*85.)*.2+vn3(d*170.)*.18;vec3 v=voro(d*15.);float moss=(1.-smoothstep(0.,.75,v.x))*.62+vn3(d*120.)*.38;vec3 w=vec3(vn3(d*5.),vn3(d*5.+9.),vn3(d*5.+17.))-.5;vec3 v1=voro(d*9.+w*3.);float c1=1.-smoothstep(0.,.16,v1.y-v1.x);vec3 v2=voro(d*26.+w*5.);float c2=1.-smoothstep(0.,.22,v2.y-v2.x);float c3=pow(1.-abs(vn3(d*48.+w*14.)*2.-1.),4.);float dr=vn3(vec3(d.x*13.,d.y*1.6,d.z*13.))*.7+.3*vn3(vec3(d.x*34.,d.y*3.,d.z*34.));o=vec4(smoothstep(.2,.8,gr),moss,clamp(c1*.75+c2*.5+c3*.35,0.,1.),dr);}
 else if(kind==3){ // rust: flaking plates, craters, grit | tone | bare steel | fine cavities
  vec3 w=vec3(fbm(d*2.2+3.),fbm(d*2.2+11.),fbm(d*2.2+23.))-.5;float n1=fbm(d*3.1+w*2.4),te=smoothstep(.22,.80,n1)*5.+(vn3(d*22.)-.5)*.35,ter=(floor(te)+smoothstep(0.,.10,fract(te)))/5.;float fi=fbm(d*24.+w*3.),gr=fbm(d*78.);
  vec3 v=voro(d*8.5+w*2.5);float cr=step(.62,v.z)*(1.-smoothstep(.16,.36,v.x+(fi-.5)*.25)),rim=step(.62,v.z)*smoothstep(.28,.38,v.x)*smoothstep(.52,.38,v.x);
  float mt=smoothstep(.56,.62,fbm(d*2.4+w*3.+70.)*.72+fi*.28);
  float t=fbm(d*1.9+w*3.4+40.)*.62+fbm(d*8.+w*2.+9.)*.38;t=smoothstep(.30,.72,t);
  o=vec4(clamp(ter*.50+fi*.34+(gr-.5)*.42+.1-cr*.30+rim*.12-mt*.16,0.,1.),clamp(t+(ter-.5)*.18+(fi-.5)*.5,0.,1.),mt,smoothstep(.25,.75,gr*.6+fi*.4));}
 else if(kind==4){ // snow lumps | powder | moss mounds | hue drift
  vec3 w=vec3(fbm(d*1.7+3.),fbm(d*1.7+11.),fbm(d*1.7+23.))-.5;float lu=fbm(d*2.6+w*1.8+5.)*.72+fbm(d*8.+w)*.28;float po=fbm(d*30.)*.6+vn3(d*120.)*.25+vn3(d*210.)*.15;
  vec3 v=voro(d*3.6+w*1.1);float dm=sqrt(max(0.,1.-pow(min(v.x/.82,1.),2.)));vec3 v2=voro(d*9.+w*2.);dm=dm*.72+.28*sqrt(max(0.,1.-pow(min(v2.x/.85,1.),2.)));o=vec4(smoothstep(.22,.78,lu),po,dm,smoothstep(.3,.7,fbm(d*3.3+w*2.+50.)));}
 else{o=vec4(0.);for(int i=0;i<46;i++){vec3 f=FL[i].xyz;float k=dot(d,f);if(k<.99)continue;vec3 tt=normalize(cross(vec3(.1,1.,.05),f)),bb=cross(f,tt);vec2 q=vec2(dot(d,tt),dot(d,bb))/(.75+.6*FL[i].w);float r=length(q),a=atan(q.y,q.x)+FL[i].w*6.;float pt=.030+.024*pow(abs(cos(a*2.5)),.55);if(r<pt)o=vec4(1.,step(r,.0125),.55+.45*smoothstep(.0,.05,r)*(1.-.35*smoothstep(.75,1.,abs(cos(a*2.5)))),FL[i].w);}}
}'''
MAT=N3+r'''uniform samplerCube CA,CB,CC,CD,CE;const float AMP=.032;
float g_ice,g_moss,g_bloom,g_rough,g_met,g_pow;
void layR(vec3 d,vec4 a,vec4 b,vec4 e,float age,float sh,out float r,out float film,out float h,out vec3 col,out float met){float f=a.r*.74+a.a*.14+e.x*.14+sh-(b.a-.5)*.10,th=1.02-age*1.14;r=smoothstep(th,th+.07,f);float deep=smoothstep(th+.05,th+.42,f);
 met=e.z*r*(1.-.75*smoothstep(.75,1.,age)*a.g);h=r*(.09+e.x*.52*(.45+.55*deep));
 float t=e.y;vec3 u=mix(vec3(.030,.013,.009),vec3(.115,.034,.016),smoothstep(0.,.28,t));u=mix(u,vec3(.185,.064,.026),smoothstep(.24,.50,t));u=mix(u,vec3(.265,.115,.040),smoothstep(.54,.80,t));u=mix(u,vec3(.34,.235,.115),smoothstep(.86,1.,t));
 u*=mix(.34,1.22,e.w)*mix(.55,1.1,smoothstep(.12,.55,e.x));u=mix(u,mix(vec3(.10,.105,.115),vec3(.27,.275,.285),e.w)*mix(vec3(1.),vec3(1.05,.82,.62),smoothstep(.45,.75,t)*.6),met);
 u=mix(u,vec3(.33,.13,.035),(1.-smoothstep(.25,.9,r))*.6);col=mix(vec3(.30,.17,.07),u,smoothstep(.0,.35,r));film=smoothstep(0.,.3,age)*(.08+.20*a.a*e.w);}
void layM(vec3 d,vec4 a,vec4 b,vec4 e,float age,float sh,out float r,out float film,out float h,out vec3 col){float f=a.g*.70+.14*(d.y*.5+.5)+e.z*.16+sh,th=1.-age*1.04;r=smoothstep(th,th+.1,f);float tk=smoothstep(th,th+.45,f);h=r*(.06+e.z*.62*(.4+.6*tk)+tk*.36+b.g*.07);
 vec3 g=mix(vec3(.030,.058,.012),vec3(.085,.115,.018),smoothstep(.2,.6,e.w));g=mix(g,vec3(.17,.15,.030),smoothstep(.62,.95,e.w));g*=mix(.38,1.15,smoothstep(.0,.8,e.z));col=mix(vec3(.085,.10,.045),g,r);film=smoothstep(0.,.3,age)*(.08+.16*a.a);}
void layS(vec3 d,vec4 a,vec4 b,vec4 e,float age,float sh,out float r,out float film,out float h,out vec3 col,out float ice){float f=e.x*.52+a.r*.16+.26*(d.y*.5+.5)+e.y*.14+sh,th=1.0-age*1.06;r=smoothstep(th,th+.09,f);float tk=smoothstep(th+.02,th+.40,f);float fr=smoothstep(.45,1.,b.b)*smoothstep(.12,.5,age)*(1.-r);
 h=r*(.10+tk*.62+e.x*.62+(e.y-.5)*.34)+fr*.03;col=mix(vec3(.50,.64,.76),vec3(.86,.89,.925),smoothstep(.02,.35,tk+(e.y-.5)*.3));ice=max(fr*.8,r*(1.-smoothstep(.0,.22,tk)));film=max(smoothstep(0.,.25,age)*(.14+.22*e.y),fr*.75);r*=mix(.80,1.,tk);}
// l: direction on the ball (z up). k0: newest layer, k1: the older one beneath it (kind, age, seed). m: how far it has been rubbed off
vec4 matter(vec3 l,vec2 k0,vec3 k1,float m,float lod,out float H){vec3 d=vec3(l.x,l.z,-l.y);float cs=cos(k1.z),sn=sin(k1.z);vec3 q=vec3(cs*d.x-sn*d.z,d.y,sn*d.x+cs*d.z);vec4 a=textureLod(CA,q,lod),b=textureLod(CB,q,lod);H=0.;g_ice=g_moss=g_bloom=g_met=g_pow=0.;bool ru=(k0.x<.5&&k0.y>.001)||(k1.x<.5&&k1.y>.001),so=(k0.x>.5&&k0.y>.001)||(k1.x>.5&&k1.y>.001);vec4 e3=ru?textureLod(CD,q,lod):vec4(0.),e4=so?textureLod(CE,q,lod):vec4(0.);g_rough=1.;vec3 C=vec3(0.);float A=0.,wet=0.,bs=0.;
 float rm=smoothstep(.28,.72,m+(b.r-.5)*m*(1.-m)*3.);
 for(int i=0;i<2;i++){vec2 k=i==0?k1.xy:k0;if(k.y<=.001)continue;float sh=(k.x<.5?-.3:k.x<1.5?-.5:.25)*H*.35+wet*.07,r,film,h,x=0.;vec3 col;
  if(k.x<.5)layR(d,a,b,e3,k.y,sh,r,film,h,col,x);else if(k.x<1.5)layM(d,a,b,e4,k.y,sh,r,film,h,col);else layS(d,a,b,e4,k.y,sh,r,film,h,col,x);
  if(i==1&&k1.y>.001){col=mix(col,col*.3+(k1.x<.5?vec3(.34,.1,.02):k1.x<1.5?vec3(.05,.08,.02):vec3(.6,.75,.85))*.75,clamp(bs*smoothstep(.42,.72,b.a),0.,1.)*(k0.x>1.5?.18:.72));if(k1.x>.5&&k1.x<1.5&&k0.x!=1.)C=mix(C,vec3(dot(C,vec3(.6,.5,.2)))*vec3(1.5,1.05,.42),clamp(k0.y*1.3*(k0.x<.5?1.:.35),0.,1.)*.85);}
  float c=max(r,film)*(1.-rm);float na=c+A*(1.-c);C=na>0.?(col*c+C*A*(1.-c))/na:C;A=na;H=(1.-rm)*h+H*mix(1.,.75,r);bs=max(bs*.5,(k.x<.5?1.:k.x<1.5?.5:.15)*c);wet=(k.x<.5?.2:k.x<1.5?1.:.8)*c;
  if(k.x>.5&&k.x<1.5){g_moss=(1.-rm)*smoothstep(.02,.35,h)*r;g_bloom=smoothstep(.72,.96,k.y)*smoothstep(.35,.8,g_moss);}else{g_moss*=1.-r*(1.-rm)*smoothstep(.3,.8,h);g_bloom*=1.-r;}
  if(k.x>1.5){g_ice=x*(1.-rm);g_pow=r*(1.-rm)*(1.-x);}else{g_ice*=1.-c;g_pow*=1.-c;}if(k.x<.5)g_met=x*(1.-rm);else g_met*=1.-c;}
 return vec4(C,A);}
'''
def apply(s,rep_):
    def rep(a,b,n=1):
        nonlocal s
        assert a in s,a[:90]; s=s.replace(a,b,n) if n else s.replace(a,b)
    rep("const LIB=","const MATTER=`"+MAT+"`,CUBE=`#version 300 es\nprecision highp float;precision highp int;"+N3+BAKE+"`;\nconst LIB=")
    # world shader
    rep("uniform vec2 K2[N];","uniform vec3 K2[N];"); rep("PANO,SKIN,DATA,Z,MAP","PANO,Z,MAP")
    i=s.index("vec4 lay(float kd"); j=s.index("const vec3 PD=",i); s=s[:i]+"${MATTER}float fur;\nfloat rpx(int i){return S[i].w/max(.5,dot(S[i].xyz-co,cf))/fov.y*.5*R.y;}\n"+s[j:]
    i=s.index(" vec2 e0=vec2(atan(l.y,l.x)",s.index("vec4 skin(int i")); j=s.index("vec3 solid(int i",i)
    s=s[:i]+r''' vec2 e0=vec2(atan(l.y,l.x)*.15915494+.5,clamp(acos(clamp(l.z,-1.,1.))*.31830989,.004,.996));float m=MANY==0?textureLod(MASK,e0,0.).r:0.;vec4 a=matter(l,K[i].xy,K2[i],m,clamp(log2(490./rpx(i)),0.,4.),H);
 if(l.y<-.80){vec2 u=vec2(l.x,dot(l,vec3(0.,.141,.990)));vec2 d=abs(u)-PH;float sd=length(max(d,0.));H*=mix(.30,1.,smoothstep(.0,.11,sd));g_moss*=smoothstep(.02,.10,sd);}
 return a;}
'''+s[j:]
    rep("iron=1.-ru*.85;H=.70+smoothstep(0.,-.010,sd)*.10+riv*.40-ink*.16+wr*.030;","iron=1.-ru*.85;H=.46+smoothstep(0.,-.010,sd)*.07+riv*.30-ink*.12+wr*.022;g_moss=g_ice=g_bloom=g_met=g_pow=0.;")
    i=s.index("vec3 solid(int i"); j=s.index(" if(irn>0.){",i)
    s=s[:i]+r'''vec3 solid(int i,vec3 p,vec3 n,vec3 al,float H,vec3 rd){float irn=iron,ice=g_ice,mo=g_moss,me=g_met,po=g_pow,fz=fur;vec3 u=normalize(cross(n,vec3(.31,.2,.93))),v=cross(n,u);float a,b,st=max(.0055,1.1/rpx(i));skin(i,normalize(n+u*st),a);skin(i,normalize(n+v*st),b);
 vec3 m=normalize(n-(u*(a-H)+v*(b-H))*(.060/st)*mix(1.,.6,max(mo,po)));vec3 ln=rq(Q[i],n);if(fz>=0.){vec3 z=vec3(vn3(ln*150.),vn3(ln*150.+7.),vn3(ln*150.+19.))-.5;m=normalize(m+z*.8+vec3(0.,0.,.2));}
 float sf=max(max(mo,po),ice);float o=ao(p,m,i)*(.40+.60*smoothstep(-1.,.4,m.z))*mix(.34,1.08,smoothstep(mix(.04,-.10,sf),mix(.33,.45,sf),H));if(fz>=0.)o*=.35+.85*fz;
 float wr=max(.25*mo,.40*po),sn=max(po,ice);vec3 am=pano(m,6.);am=mix(am,vec3(dot(am,vec3(.35,.45,.2)))*vec3(.90,1.,1.16),.75*sn);float bm=max(beam(p),.5*snow);vec3 sh=sha(p+n*.01,i);
 // light bleeding through snow turns blue, moss glows when lit from behind
 float nl=dot(m,L);vec3 df=vec3(max(0.,nl*(1.-wr)+wr));df=mix(df,vec3(smoothstep(-.62,1.,nl),smoothstep(-.70,1.,nl),smoothstep(-.82,1.,nl))*vec3(.92,.98,1.08),po*.85);
 vec3 c=al*(am*mix(1.45,mix(1.5,2.7,snow),sn)*o+sc*vec3(1.,.80,.52)*13.*df*mix(.36,1.05,smoothstep(mix(.03,-.12,sf),mix(.28,.35,sf),H))*bm*sh);
 // sheen of oxidised metal and bare steel
 vec3 r=reflect(rd,m);float fr=pow(1.-max(0.,dot(-rd,m)),5.);if(irn<=0.&&sf<.5){c+=pano(r,4.6)*(.022+.20*fr)*o;c+=sc*vec3(1.,.8,.52)*bm*sh*(pow(max(0.,dot(r,L)),16.)*.12);if(me>.01)c=mix(c,c*.40+pano(r,3.4)*vec3(.58,.58,.60)*o+sc*vec3(1.,.82,.58)*bm*sh*pow(max(0.,dot(r,L)),30.)*5.,me*.85);}
 if(po>.2){vec3 g=ln*150.,id=floor(g);float hs=hh(id);vec3 fa=normalize(hh3(id+3.)-.5);float gl=step(.80,hs)*smoothstep(.42,.12,length(fract(g)-.5))*pow(max(0.,dot(fa,normalize(rq(Q[i],L-rd)))),9.);c+=vec3(1.,.98,.94)*sc*gl*22.*max(bm,.45)*po;}
'''+s[j:]
    i=s.index(" if(K[i].x>1.5){float f=pow(1.-max(0.,dot(-rd,m)),4.);"); j=s.index("return c;}",i)
    s=s[:i]+" c+=ice*pano(reflect(rd,m),3.)*(.05+.4*pow(1.-max(0.,dot(-rd,m)),4.))*o+ice*sc*vec3(1.,.8,.52)*3.*pow(max(0.,dot(reflect(rd,m),L)),60.)*beam(p);c+=mo*al*pow(1.-max(0.,dot(-rd,n)),3.)*pano(-L,6.)*1.6;"+s[j:]
    i=s.index(" if(MANY==0){ // relief march"); j=s.index(" // ground pixel, bent",i)
    s=s[:i]+r''' vec3 furc=vec3(0.);fur=-1.;float ms=-1.;
 if(MANY==0){ // walk through the crust: pits, clumps, moss blades and little flowers all stand out of the outline
  vec3 cc=co-S[0].xyz;float r0=S[0].w,top=(K[0].x>.5&&K[0].y>.25)||(K2[0].x>.5&&K2[0].y>.25)?.070:.024,r1=r0*(1.+top),b=dot(cc,rd),h=b*b-dot(cc,cc)+r1*r1;if(h>0.){float ta=-b-sqrt(h),tb=k==0?t:-b+sqrt(h);float x=ta+.004*h1(gl_FragCoord.xy);
   for(int i=0;i<60;i++){if(x>tb)break;vec3 p=cc+rd*x;float len=length(p)/r0;vec3 n=p/(len*r0);float H;vec4 s=skin(0,n,H);float g=len-1.-AMP*H;
    if(H>.012&&g<0.&&s.a>.3){t=x;k=0;ms=1.;break;}
    float F=.030*g_moss;if(F>.004&&g<F+.012){vec3 l=rq(Q[0],n);float z=g/F;if(z<1.){float lg=.45+.55*vn3(l*19.);vec3 fl=vec3(vn3(l*5.),vn3(l*5.+9.),vn3(l*5.+17.))-.5;fl.z-=.25;float bl=vn3((l-fl*.055*z*z)*150.)*.72+vn3((l-fl*.055*z*z)*76.+5.)*.28;if(bl>.40+.40*z/lg){t=x;k=0;ms=1.;fur=z;furc=mix(s.rgb*.55,s.rgb*1.75+vec3(.045,.045,.004),z*z)*(.75+.5*vn3(l*90.));break;}}
     if(g_bloom>0.&&g>F*.55){vec4 w=textureLod(CC,vec3(l.x,l.z,-l.y),0.);if(w.x>.5&&w.a*.8<g_bloom&&g<F*.55+.011){t=x;k=0;ms=1.;fur=.9;furc=mix(mix(vec3(.92,.90,.84),vec3(.92,.66,.70),step(.6,w.a))*w.b,vec3(.9,.55,.05),w.g);break;}}
     x+=.0027*r0;}else x+=clamp(g*.55,.0020,.02)*r0;}}}
'''+s[j:]
    rep("vec4 s=skin(k,n,H);\n","vec4 s=skin(k,n,H);if(fur>=0.){s=vec4(furc,1.);iron=0.;}else if(ms>0.)s.a=max(s.a,.98);\n") if "vec4 s=skin(k,n,H);\n" in s else None
    # inside
    rep("P0,P1,P2,SKIN,DATA,MASK;uniform vec4 bq;uniform vec3 bk;","P0,P1,P2,MASK;uniform vec4 bq;uniform vec2 bk;uniform vec3 bk2;")
    i=s.index("vec4 crust(vec3 n){"); j=s.index("\n",i)
    s=s[:i]+"${MATTER}vec4 crust(vec3 n){vec3 l=rq(bq,n);vec2 e0=vec2(atan(l.y,l.x)*.15915494+.5,clamp(acos(clamp(l.z,-1.,1.))*.31830989,.004,.996));float H;vec4 a=matter(l,bk,bk2,textureLod(MASK,e0,0.).r,1.,H);a.rgb*=mix(.6,1.1,smoothstep(-.1,.4,H));return a;}"+s[j:]
    # js
    rep("SKIN:tex.skin,DATA:tex.data,MASK:tex.mask,TR:tex.tr","MASK:tex.mask,TR:tex.tr"); rep("gl.uniform2fv(pr.u.K2,balls.flatMap(o=>o.k2||[0,0]));","gl.uniform3fv(pr.u.K2,balls.flatMap(o=>[...(o.k2||[0,0]),o.seed||0]));cubes(pr,9);")
    rep("SKIN:tex.skin,DATA:tex.data,MASK:tex.mask||tex.skin}","MASK:tex.mask||tex.mk1}"); rep("gl.uniform3f(pr.u.bk,b.k,b.age,0);","gl.uniform2f(pr.u.bk,b.k,b.age);gl.uniform3f(pr.u.bk2,...(b.k2||[0,0]),b.seed||0);cubes(pr,5);")
    rep("(mode==='inside'?['skin','data']:","(mode==='inside'?[]:"); rep(".concat('skin','data')),env+'_pano']","),env+'_pano']")
    rep(" const bind=(pr,m)=>",r''' let CU=null;const cubes=(pr,u0)=>{if(!CU)CU=bakeCubes();[['CA',0],['CB',1],['CC',2],['CD',3],['CE',4]].forEach(([n,i])=>{gl.activeTexture(gl.TEXTURE0+u0+i);gl.bindTexture(gl.TEXTURE_CUBE_MAP,CU[i]);gl.uniform1i(pr.u[n],u0+i);});gl.activeTexture(gl.TEXTURE0);};
 const bakeCubes=()=>{const hf=gl.getExtension('EXT_color_buffer_float')||gl.getExtension('EXT_color_buffer_half_float'),pr=mk('cube',VS,CUBE),fb=gl.createFramebuffer(),phone=matchMedia('(pointer:coarse)').matches,FL=[];let s=11;const R=()=>(s=(s*16807)%2147483647)/2147483647;R();for(let i=0;i<46;i++){const y=-.25+1.2*R(),r=Math.sqrt(Math.max(0,1-y*y)),a=R()*6.283;FL.push(Math.cos(a)*r,y,Math.sin(a)*r,R());}
  gl.useProgram(pr.p);gl.uniform4fv(gl.getUniformLocation(pr.p,'FL[0]'),FL);gl.disable(gl.BLEND);const out=[[384,1],[phone?512:768,1],[512,0],[phone?512:768,1],[phone?512:768,1]].map(([n,h],kind)=>{const t=gl.createTexture(),f=h&&hf;gl.activeTexture(gl.TEXTURE0);gl.bindTexture(gl.TEXTURE_CUBE_MAP,t);for(let i=0;i<6;i++)gl.texImage2D(gl.TEXTURE_CUBE_MAP_POSITIVE_X+i,0,f?gl.RGBA16F:gl.RGBA8,n,n,0,gl.RGBA,f?gl.HALF_FLOAT:gl.UNSIGNED_BYTE,null);gl.texParameteri(gl.TEXTURE_CUBE_MAP,gl.TEXTURE_MIN_FILTER,gl.LINEAR);gl.texParameteri(gl.TEXTURE_CUBE_MAP,gl.TEXTURE_MAG_FILTER,gl.LINEAR);
   gl.bindFramebuffer(gl.FRAMEBUFFER,fb);gl.viewport(0,0,n,n);gl.bindTexture(gl.TEXTURE_CUBE_MAP,null);gl.uniform1i(gl.getUniformLocation(pr.p,'kind'),kind);for(let i=0;i<6;i++){gl.framebufferTexture2D(gl.FRAMEBUFFER,gl.COLOR_ATTACHMENT0,gl.TEXTURE_CUBE_MAP_POSITIVE_X+i,t,0);gl.uniform1i(gl.getUniformLocation(pr.p,'face'),i);quad(pr);}
   gl.bindFramebuffer(gl.FRAMEBUFFER,null);gl.bindTexture(gl.TEXTURE_CUBE_MAP,t);gl.generateMipmap(gl.TEXTURE_CUBE_MAP);gl.texParameteri(gl.TEXTURE_CUBE_MAP,gl.TEXTURE_MIN_FILTER,gl.LINEAR_MIPMAP_LINEAR);return t;});gl.deleteFramebuffer(fb);return out;};
 const bind=(pr,m)=>''')
    rep("  st.mode=mode;wake=T;ready=true;on('mode',mode);}","  tex.mk1=tex.mk1||mkTex(null,{w:1,h:1,data:new Uint8Array(4)});if(!CU)CU=bakeCubes();st.mode=mode;wake=T;ready=true;on('mode',mode);}")
    return s
