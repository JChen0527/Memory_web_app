# Windows Chrome hands every shader to an old compiler whose time grows far faster than the shader: the one big picture took 105 s there and froze the tab.
# So on Direct3D the picture is painted in layers, each a small shader, with the same formulas and the same result:
#   5 walk    where the eye meets the crust of the single ball (a storeroom has no such pass)
#   1 skin    what grows there: colour, slope, metal, moss, and the far wall of the glass
#   4 minis   a small map of every ball, for its reflection in puddles and in other balls
#   2 ground  the scene plate with wind, water, tracks, shadows and glow
#   3 join    glass, light on the ball, mist, tone
# PASS 0 is the undivided shader, still used everywhere else (phones, Mac, Linux).
def apply(s):
    def rep(a,b,n=1):
        nonlocal s
        assert s.count(a)==n,(s.count(a),a[:90]); s=s.replace(a,b)
    i=s.index('const WORLD=(n,m)=>LIB.replace('); j=s.index('`',s.index('smoothstep(.72,1.,zoom)),1.);}`',i)); w=s[i:j]
    def r(a,b,n=1):
        nonlocal w
        assert w.count(a)==n,(w.count(a),a[:90]); w=w.replace(a,b)
    r("const WORLD=(n,m)=>LIB.replace(","const NOUT=[1,5,2,1,1,2],WORLD=(n,m,ps=0)=>LIB.replace('out vec4 O;',ps?Array.from({length:NOUT[ps]},(_,i)=>`layout(location=${i}) out vec4 O${i||''};`).join(''):'out vec4 O;').replace(")
    r("'\\n#define MANY '+(m?1:0)+'\\n'","'\\n#define MANY '+(m?1:0)+'\\n#define PASS '+ps+'\\n'")
    r("uniform float FA,seek,sandy,star;","uniform float FA,seek,sandy,star;uniform int JOBS;")
    r("uniform vec4 aq;float g_m;","""uniform vec4 aq;float g_m;
#if PASS==1
uniform sampler2D WA,WB;
#elif PASS==2||PASS==3
uniform sampler2D GA,GB,GC,GD,GE,GF,GG,AT;vec4 SG;
vec2 oct1(vec3 q){q/=abs(q.x)+abs(q.y)+abs(q.z);vec2 u=q.xy;if(q.z<0.)u=(1.-abs(q.yx))*vec2(q.x<0.?-1.:1.,q.y<0.?-1.:1.);return u*.5+.5;}
vec4 mini(int i,vec3 n){vec2 u=clamp(oct1(n),.006,.994);return textureLod(AT,vec2((float(i)+u.x)/float(N),u.y),0.);}
#endif
""")
    r("m,clamp(log2(490./rpx(i)),0.,4.),H);","m,PASS==4?2.:clamp(log2(490./rpx(i)),0.,4.),H);")
    r("float a,b,st=max(.0055,1.1/rpx(i));skin(i,normalize(n+u*st),a);skin(i,normalize(n+v*st),b);","""float a,b,st=max(.0055,1.1/rpx(i));
#if PASS==3
 a=H+SG.y;b=H+SG.z;
#else
 skin(i,normalize(n+u*st),a);skin(i,normalize(n+v*st),b);
#endif
""")
    r("float H;vec4 s=skin(i,n,H);vec3 c=s.rgb*(pano(n,6.)","""float H;
#if PASS==2||PASS==3
 vec4 s=mini(i,n);
#else
 vec4 s=skin(i,n,H);
#endif
 vec3 c=s.rgb*(pano(n,6.)""")
    r("void main(){float sa=R.x/R.y;","""#if PASS==4
void main(){float x=uv.x*float(N);int i=int(x);vec2 u=vec2(fract(x),uv.y)*2.-1.;vec3 n=vec3(u,1.-abs(u.x)-abs(u.y));if(n.z<0.)n.xy=(1.-abs(n.yx))*vec2(n.x<0.?-1.:1.,n.y<0.?-1.:1.);float H;O=skin(i,normalize(n),H);}
#else
void main(){float sa=R.x/R.y;""")
    r("vec3 rd=normalize(ray);float t;int k=hit(co,rd,t,-1);\n vec3 furc=vec3(0.);fur=-1.;float ms=-1.;\n if(MANY==0){","""vec3 rd=normalize(ray);float t;int k;
#if PASS==2||PASS==3
 ivec2 px=ivec2(gl_FragCoord.xy);SG=texelFetch(GB,px,0);vec4 s3=texelFetch(GD,px,0);t=SG.w;k=int(floor(s3.w+.5));fur=s3.y;
#else
 vec3 furc=vec3(0.);fur=-1.;float ms=-1.;
#if PASS==1&&MANY==0
 {ivec2 px=ivec2(gl_FragCoord.xy);vec4 w=texelFetch(WA,px,0);t=w.x;fur=w.y;k=int(floor(w.z+.5));ms=w.w;furc=texelFetch(WB,px,0).rgb;}
#else
 k=hit(co,rd,t,-1);
#endif
#if PASS!=1
 if(MANY==0){""")
    r(" // ground pixel, bent by balls, wind and fingers\n","""#endif
#endif
#if PASS==5
 O=vec4(t,fur,float(k),ms);O1=vec4(furc,1.);}
#elif PASS==1
 O=O2=O4=vec4(0.);O1=vec4(0.,0.,0.,t);O3=vec4(0.,-1.,0.,float(k));if(k<0)return;
 vec3 p=co+rd*t,n=normalize(p-S[k].xyz),u=normalize(cross(n,vec3(.31,.2,.93))),v=cross(n,u),p0=S[k].xyz+n*S[k].w,d1=refract(rd,n,1./1.46),n2=-(p0+d1*(-2.*dot(p0-S[k].xyz,d1))-S[k].xyz)/S[k].w;float st=max(.0055,1.1/rpx(k)),H0=0.;
 for(int j=0;j<JOBS;j++){float H;vec4 s=skin(k,j==0?n:j==1?normalize(n+u*st):j==2?normalize(n+v*st):-n2,H);
  if(j==0){H0=H;if(fur>=0.){s=vec4(furc,1.);iron=0.;}else if(ms>0.)s.a=max(s.a,.98);O=s;O1.x=H;O2=vec4(iron,g_ice,g_moss,g_met);O3=vec4(g_pow,fur,g_m,float(k));}else if(j==1)O1.y=H-H0;else if(j==2)O1.z=H-H0;else O4=s;}}
#else
#if PASS!=3
 // ground pixel, bent by balls, wind and fingers
""")
    r("}else cv=step(zb,ze+.02);}if(cv>0.){vec3 c0=c;","""}else cv=step(zb,ze+.02);}
#if PASS==2
 O=vec4(c,cv);O1=vec4(ze,0.,0.,1.);}
#endif
#else
 vec4 c4=texelFetch(GF,px,0);vec3 c=c4.rgb;float cv=c4.a,ze=texelFetch(GG,px,0).r;
#endif
#if PASS!=2
 if(cv>0.){vec3 c0=c;""")
    r("float H;vec4 s=skin(k,n,H);if(fur>=0.){s=vec4(furc,1.);iron=0.;}else if(ms>0.)s.a=max(s.a,.98);float lm=g_m;","""
#if PASS==3
 float H=SG.x;vec4 s=texelFetch(GA,px,0),s2=texelFetch(GC,px,0);iron=s2.x;g_ice=s2.y;g_moss=s2.z;g_met=s2.w;g_pow=s3.x;g_m=s3.z;
#else
 float H;vec4 s=skin(k,n,H);if(fur>=0.){s=vec4(furc,1.);iron=0.;}else if(ms>0.)s.a=max(s.a,.98);
#endif
 float lm=g_m;""")
    r("float H2;vec4 bk=skin(k,-n2,H2);","""
#if PASS==3
 vec4 bk=texelFetch(GE,px,0);
#else
 float H2;vec4 bk=skin(k,-n2,H2);
#endif
 """)
    w+="\n#endif\n#endif\n#endif\n"
    s=s[:i]+w+s[j:]

    # ---- inside the ball: the wall is looked up in one place for all rays instead of three
    rep("vec3 shell(vec3 o,vec3 d){vec3 acc=vec3(0.);float w=1.;for(int i=0;i<3;i++){","uniform int LN;\nvec3 shell(vec3 o,vec3 d){vec3 acc=vec3(0.);float w=1.;for(int i=0;i<LN+1;i++){")
    rep(""" vec3 c;
 if(k<0)c=shell(o,rd);
 else{vec3 ce=G[k].xyz;float r=G[k].w;vec3 p=o+rd*best,n=(p-ce)/r;float e=op[k];float ior=mix(1.17,1.012,e);vec3 d1=refract(rd,n,1./ior);float th=-2.*dot(p-ce,d1);vec3 x=p+d1*th,n2=-(x-ce)/r;vec3 d2=refract(d1,n2,ior);if(dot(d2,d2)<.1)d2=reflect(d1,n2);
  c=shell(x,d2);
""",""" vec3 c,rl=vec3(0.),ce=vec3(0.),p=o,n=rd,d1=rd,so=o,sd0=rd;float r=1.,e=0.;
 if(k>=0){ce=G[k].xyz;r=G[k].w;p=o+rd*best;n=(p-ce)/r;e=op[k];float ior=mix(1.17,1.012,e);d1=refract(rd,n,1./ior);float th=-2.*dot(p-ce,d1);vec3 x=p+d1*th,n2=-(x-ce)/r;vec3 d2=refract(d1,n2,ior);if(dot(d2,d2)<.1)d2=reflect(d1,n2);so=x;sd0=d2;}
 for(int j=0;j<LN;j++){if(j==1&&k<0)break;vec3 w=shell(j==0?so:p,j==0?sd0:reflect(rd,n));if(j==0)c=w;else rl=w;}
 if(k>=0){
""")
    rep("c=mix(c,shell(p,reflect(rd,n)),min(1.,fr));","c=mix(c,rl,min(1.,fr));")
    rep("com(pr);bind(pr,{PANO:tex[(opt.home||'city')+'_panoin']","com(pr);gl.uniform1i(pr.u.LN,2);bind(pr,{PANO:tex[(opt.home||'city')+'_panoin']")

    # ---- compiling: start everything at once, let the driver work beside the page, and only then ask for the result
    a=s.index(" const mk=(n,v,f)=>{"); b=s.index(" const mkTex=",a)
    s=s[:a]+""" const D3=(()=>{if(opt.layers!=null)return!!opt.layers;const x=gl.getExtension('WEBGL_debug_renderer_info');return/Direct3D|D3D\\d/.test(String(x&&gl.getParameter(x.UNMASKED_RENDERER_WEBGL)))||/Windows NT/.test(navigator.userAgent);})();
 const PX=gl.getExtension('KHR_parallel_shader_compile'),pend={};
 const start=(n,v,f)=>{if(prog[n]||pend[n])return;const p=gl.createProgram(),os=[];for(const[t,s]of[[gl.VERTEX_SHADER,v],[gl.FRAGMENT_SHADER,f]]){const o=gl.createShader(t);gl.shaderSource(o,s);gl.compileShader(o);gl.attachShader(p,o);os.push(o);}gl.linkProgram(p);pend[n]={p,os};};
 const warm=async l=>{for(const x of l)start(...x);if(PX)while(!dead&&!gl.isContextLost()&&l.some(([n])=>pend[n]&&!gl.getProgramParameter(pend[n].p,PX.COMPLETION_STATUS_KHR)))await new Promise(r=>setTimeout(r,16));};
 const mk=(n,v,f)=>{if(prog[n])return prog[n];start(n,v,f);const{p,os}=pend[n];delete pend[n];if(!gl.getProgramParameter(p,gl.LINK_STATUS)){for(const o of os)if(!gl.getShaderParameter(o,gl.COMPILE_STATUS))console.error(n,gl.getShaderInfoLog(o));console.error(n,gl.getProgramInfoLog(p));}const u={};for(let i=0;i<gl.getProgramParameter(p,gl.ACTIVE_UNIFORMS);i++){const a=gl.getActiveUniform(p,i);u[a.name.replace('[0]','')]=gl.getUniformLocation(p,a.name);}return prog[n]={p,u};};
 // the picture in layers (see tools/kit/split.py); only where the undivided shader would take minutes to compile
 let LAY=null;const deep=D3&&!!gl.getExtension('EXT_color_buffer_float'),split=()=>deep,passes=()=>split()?many?[1,4,2,3]:[5,1,4,2,3]:[0];
 const worlds=(k,n,m)=>(split()?m?[1,4,2,3]:[5,1,4,2,3]:[0]).map(i=>[k+(i?'_'+i:''),VS,WORLD(n,m,i)]);
 const layer=(w,h,fs)=>{const f=gl.createFramebuffer();gl.bindFramebuffer(gl.FRAMEBUFFER,f);const t=fs.map((F,i)=>{const t=gl.createTexture();gl.activeTexture(gl.TEXTURE0);gl.bindTexture(gl.TEXTURE_2D,t);gl.texStorage2D(gl.TEXTURE_2D,1,F,w,h);const q=F===gl.RGBA16F?gl.LINEAR:gl.NEAREST;for(const k of[gl.TEXTURE_MIN_FILTER,gl.TEXTURE_MAG_FILTER])gl.texParameteri(gl.TEXTURE_2D,k,q);for(const k of[gl.TEXTURE_WRAP_S,gl.TEXTURE_WRAP_T])gl.texParameteri(gl.TEXTURE_2D,k,gl.CLAMP_TO_EDGE);gl.framebufferTexture2D(gl.FRAMEBUFFER,gl.COLOR_ATTACHMENT0+i,gl.TEXTURE_2D,t,0);return t;});gl.drawBuffers(t.map((_,i)=>gl.COLOR_ATTACHMENT0+i));gl.bindFramebuffer(gl.FRAMEBUFFER,null);return{f,t,w,h};};
 const layers=(W,H,n)=>{const k=[W,H,n,many].join();if(LAY&&LAY.k===k)return LAY;if(LAY)for(const o of Object.values(LAY))if(o&&o.f){gl.deleteFramebuffer(o.f);o.t.forEach(t=>gl.deleteTexture(t));}const a=gl.RGBA16F,b=gl.RGBA32F;return LAY={k,5:many?null:layer(W,H,[b,a]),1:layer(W,H,[a,b,a,a,a]),4:layer(192*n,192,[a]),2:layer(W,H,[a,gl.R32F])};};
 const drop=()=>{if(LAY)for(const o of Object.values(LAY))if(o&&o.f){gl.deleteFramebuffer(o.f);o.t.forEach(t=>gl.deleteTexture(t));}LAY=null;};
 // everything a scene needs, handed to the compiler together
 const kitFor=(k,n,m)=>[...worlds(k,n,m),['cube',VS,D3?slack(CUBE):CUBE],['shadow',SV,SF],['relight',VQ,RL],['mapl',VQ,ML],['motes',MV,MF]];
"""+s[b:]
    # loops with a count the compiler cannot see are kept as loops instead of being written out 27 times
    rep("const LIB=`#version 300 es","const slack=f=>f.replace('float hh(vec3 p)','uniform int U1,U5;float hh(vec3 p)').replace('for(int i=0;i<5;i++)','for(int i=0;i<U5;i++)').replace(/([xyz])<=1;/g,'$1<=U1;');\nconst LIB=`#version 300 es")
    rep("pr=mk('cube',VS,CUBE)","pr=mk('cube',VS,D3?slack(CUBE):CUBE)")
    rep("gl.uniform4fv(gl.getUniformLocation(pr.p,'FL[0]'),FL);","gl.uniform4fv(gl.getUniformLocation(pr.p,'FL[0]'),FL);gl.uniform1i(pr.u.U1??null,1);gl.uniform1i(pr.u.U5??null,5);")
    rep("CU=null;SKT=null;","CU=null;SKT=null;LAY=null;for(const k in pend)delete pend[k];gl.getExtension('EXT_color_buffer_float');gl.getExtension('KHR_parallel_shader_compile');")
    rep("await fetchFor(m);if(dead||gl.isContextLost())return;if(m==='inside'){","await fetchFor(m);await warm(m==='inside'?inFor():kitFor(pk,+pk.match(/\\d+/)[0],many));if(dead||gl.isContextLost())return;if(m==='inside'){")
    rep("mk(pk,VS,WORLD(+pk.match(/\\d+/)[0],many));","worlds(pk,+pk.match(/\\d+/)[0],many).forEach(x=>mk(...x));")
    rep(" async function go1(mode){"," const inFor=()=>[['in',VS,IN],['dust',PV,PF],['cube',VS,D3?slack(CUBE):CUBE]],shelfN=()=>opt.pile?Math.max(1,Math.min(10,(opt.shelf||Array(10)).length)):1;\n async function go1(mode){")
    rep("  await fetchFor(mode);if(dead)return;\n","  {const n=shelfN(),m=!!opt.pile;await Promise.all([fetchFor(mode),warm(mode==='inside'?inFor():kitFor('w'+n+m,n,m))]);}if(dead)return;if(mode==='inside')drop();\n")
    rep("mk(pk,VS,WORLD(n,many));mask.fill(0);","worlds(pk,n,many).forEach(x=>mk(...x));mask.fill(0);")

    # ---- painting
    rep("const pr=prog[pk],K=ENVK[st.mode];","const K=ENVK[st.mode];")
    rep("lensOut(dt);com(pr);const e=st.mode;","lensOut(dt);const e=st.mode,dress=(pr,dt,ps)=>{com(pr);")
    rep("bind(pr,{AMB:tex[e+'_amb']","(ps?bindU:bind)(pr,{AMB:tex[e+'_amb']")
    rep("o.seed||0]));cubes(pr,9);\n","o.seed||0]));if(!ps||pr.u.CA)cubes(pr,9);\n")
    rep("tiny(pr,md0,dt);quad(pr);motes(md0);","tiny(pr,md0,dt);};\n   paint(dress,W,H,dt);motes(md0);")
    rep(" const bind=(pr,m)=>{"," const bindU=(pr,m,i=0)=>{for(const k in m)if(pr.u[k]){gl.activeTexture(gl.TEXTURE0+i);gl.bindTexture(gl.TEXTURE_2D,m[k]);gl.uniform1i(pr.u[k],i++);}return i;};\n const bind=(pr,m)=>{")
    rep(" function frame(dt){",""" function paint(dress,W,H,dt){if(!split()){const pr=prog[pk];dress(pr,dt,0);quad(pr);return;}
  const G=layers(W,H,balls.length),g=G[1].t,x={WA:G[5]&&G[5].t[0],WB:G[5]&&G[5].t[1],GA:g[0],GB:g[1],GC:g[2],GD:g[3],GE:g[4],GF:G[2].t[0],GG:G[2].t[1],AT:G[4].t[0]};
  for(const i of passes()){const pr=prog[pk+'_'+i],o=G[i];dress(pr,dt,i);dt=0;let u=['AMB','SUN','Z','MAP','PANO','MASK','TR','F','NAME'].filter(k=>pr.u[k]).length;bindU(pr,x,u);if(pr.u.JOBS)gl.uniform1i(pr.u.JOBS,4);
   gl.bindFramebuffer(gl.FRAMEBUFFER,o?o.f:null);gl.viewport(0,0,o?o.w:W,o?o.h:H);quad(pr);}gl.activeTexture(gl.TEXTURE0);}
 // a phone draws about a million pixels; a big desktop window is held to twice that, so the ball stays fluid on built-in graphics
 const MAXPX=2.0e6;
 function frame(dt){""")
    rep("*(many?.72:.9)*scale,W=","*(many?.72:.9)*scale*Math.min(1,Math.sqrt(MAXPX/Math.max(1,w*h*(Math.min(devicePixelRatio||1,2)*(many?.72:.9))**2))),W=")
    # a machine that needs half a second a frame used to be taken for a sleeping tab and was never helped
    rep("if(!idle&&raw<.4){slow+=","if(raw>=.4&&raw<8)big++;else big=0;if(big>2&&scale>.5){scale=Math.max(.5,scale*.7);big=1;slow=0;}if(!idle&&raw<.4){slow+=raw>.09?4:0;slow+=")
    rep("let nap=false;function loop(t)","let big=0,nap=false;function loop(t)")
    return s
