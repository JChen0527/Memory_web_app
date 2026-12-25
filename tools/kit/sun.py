# ===== a sun that really moves: shadows come from the scene models, light is worked out again whenever the hour changes =====
SUNJS=r'''
 /* sun */
 const SKY={forest:{dap:.8,sw:46,lo:17,hi:58,r:.055,fog:.75,out:1,fly:1,occ:1},city:{sw:52,lo:20,hi:60,r:.03,fog:.8,out:1,lamp:[1.1,.6,3.3,10]},snow:{dap:.65,sw:46,lo:15,hi:50,r:.05,fog:.8,out:1},room:{sw:26,lo:21,hi:46,r:.02,fog:0,lamp:[.2,.2,3.7,17]},hollow:{sw:40,lo:26,hi:62,r:.05,fog:.8,fly:1,occ:1},shop:{sw:26,lo:21,hi:46,r:.02,fog:0,lamp:[0,-.2,3.4,15]},cabin:{sw:28,lo:20,hi:46,r:.025,fog:0,lamp:[-1.2,1.0,1.2,8]},gray:{sw:26,lo:22,hi:48,r:.025,fog:0,lamp:[0,0,3.8,9]}};
 const sm=(a,b,x)=>{x=clamp((x-a)/(b-a));return x*x*(3-2*x);};
 const sunAt=(k,h)=>{const s=SKY[k],b=E.sun,az0=Math.atan2(b[1],b[0]),day=h>=5.4&&h<19.2,u=day?(h-5.4)/13.8:((h+4.8)%24)/10.2,el=(s.lo+(s.hi-s.lo)*Math.sin(Math.PI*u)**1.5*(day?1:.8))*Math.PI/180,az=az0-(u-.36)*2*s.sw*Math.PI/180;return[Math.cos(az)*Math.cos(el),Math.sin(az)*Math.cos(el),Math.sin(el)];};
 const CAST={},SB={};
 const loadCast=async(k,u)=>{if(CAST[k])return;const r=await fetch(u);if(!r.ok)throw new Error(u);const a=await new Response(r.body.pipeThrough(new DecompressionStream('deflate'))).arrayBuffer(),d=new DataView(a),P=[];let o=4;if(dead)return;for(let i=d.getUint32(0,true);i--;){const nv=d.getUint32(o,true),ni=d.getUint32(o+4,true),nn=d.getUint32(o+8,true),lo=[0,1,2,3].map(k=>d.getFloat32(o+12+k*4,true));o+=28;const ix=new Int32Array(a.slice(o,o+ni*4));o+=ni*4;for(let j=1;j<ni;j++)ix[j]+=ix[j-1];const inst=new Float32Array(a.slice(o,o+nn*48));o+=nn*48;const q=new Uint16Array(a.slice(o,o+nv*6)),v=new Uint16Array(nv*4);o+=nv*6;o+=-o&3;for(let c=0;c<3;c++){let s=0;for(let j=0;j<nv;j++){s=(s+q[c*nv+j])&65535;v[j*4+c]=s;}}
   const mb=(t,x)=>{const b=gl.createBuffer();gl.bindBuffer(t,b);gl.bufferData(t,x,gl.STATIC_DRAW);return b;};P.push({v:mb(gl.ARRAY_BUFFER,v),i:mb(gl.ELEMENT_ARRAY_BUFFER,new Uint32Array(ix.buffer)),m:mb(gl.ARRAY_BUFFER,inst),ni,nn,lo});}CAST[k]=P;};
 const target=(w,h,depth)=>{const t=gl.createTexture(),f=gl.createFramebuffer();gl.bindTexture(gl.TEXTURE_2D,t);const F=depth?gl.LINEAR:gl.LINEAR;if(depth){gl.texStorage2D(gl.TEXTURE_2D,1,gl.DEPTH_COMPONENT24,w,h);gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_COMPARE_MODE,gl.COMPARE_REF_TO_TEXTURE);gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_COMPARE_FUNC,gl.LEQUAL);}else gl.texStorage2D(gl.TEXTURE_2D,1,gl.RGBA8,w,h);for(const k of[gl.TEXTURE_MIN_FILTER,gl.TEXTURE_MAG_FILTER])gl.texParameteri(gl.TEXTURE_2D,k,F);for(const k of[gl.TEXTURE_WRAP_S,gl.TEXTURE_WRAP_T])gl.texParameteri(gl.TEXTURE_2D,k,gl.CLAMP_TO_EDGE);gl.bindFramebuffer(gl.FRAMEBUFFER,f);gl.framebufferTexture2D(gl.FRAMEBUFFER,depth?gl.DEPTH_ATTACHMENT:gl.COLOR_ATTACHMENT0,gl.TEXTURE_2D,t,0);if(depth){gl.drawBuffers([gl.NONE]);gl.readBuffer(gl.NONE);}gl.bindFramebuffer(gl.FRAMEBUFFER,null);return{t,f,w,h};};
 const SV=`#version 300 es
in vec3 a;in vec4 m0;in vec4 m1;in vec4 m2;uniform vec4 lo,b;uniform vec3 r,u,l;void main(){vec4 p=vec4(a*lo.w+lo.xyz,1.);vec3 w=vec3(dot(m0,p),dot(m1,p),dot(m2,p))-b.xyz;gl_Position=vec4(dot(w,r)/b.w,dot(w,u)/b.w,max(-.999,-dot(w,l)/34.),1.);}`,SF=`#version 300 es
precision lowp float;void main(){}`;
 const SH=`uniform highp sampler2DShadow S0,S1;uniform vec4 b0,b1;uniform vec3 lr,lu,L;uniform float dap;
float hn(vec2 p){p=fract(p*vec2(123.34,456.21));p+=dot(p,p+45.32);return fract(p.x*p.y);}float nz(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(hn(i),hn(i+vec2(1,0)),f.x),mix(hn(i+vec2(0,1)),hn(i+vec2(1,1)),f.x),f.y);}
float leaf(vec3 p){if(dap<=0.)return 1.;vec2 q=vec2(dot(p,lr),dot(p,lu));float a=nz(q*.75+3.)*.62+nz(q*2.3)*.26+nz(q*5.7)*.12;return mix(1.,smoothstep(.40,.56,a),dap);}
float tap(vec3 p){vec3 w=p-b0.xyz;vec2 q=vec2(dot(w,lr),dot(w,lu))/b0.w;if(max(abs(q.x),abs(q.y))<.985)return texture(S0,vec3(q*.5+.5,.5-dot(w,L)/68.));w=p-b1.xyz;q=vec2(dot(w,lr),dot(w,lu))/b1.w;if(max(abs(q.x),abs(q.y))>.99)return .6;return texture(S1,vec3(q*.5+.5,.5-dot(w,L)/68.));}
float hs(vec2 p){return fract(52.9829189*fract(dot(p,vec2(.06711056,.00583715))));}
float vis(vec3 p,float r,int n){float a=hs(gl_FragCoord.xy)*6.283,s=0.;for(int i=0;i<n;i++){float f=sqrt((float(i)+.5)/float(n))*r,t=a+float(i)*2.39996;s+=tap(p+(lr*cos(t)+lu*sin(t))*f);}return s/float(n)*leaf(p);}
`;
 const VQ=`#version 300 es
in vec2 p;out vec2 uv;void main(){uv=p*.5+.5;gl_Position=vec4(p,0.,1.);}`;
 // the plate again, lit from where the sun is now. alpha: how freely this pixel may sway (leaf tips yes, soil and tiles never)
 const RL=`#version 300 es
precision highp float;precision highp int;in vec2 uv;out vec4 O;uniform sampler2D ALB,NRM,AMB,IND,Z,GH;uniform vec3 co,cr,cu,cf,E,sc;uniform vec2 fov;uniform vec4 lamp,cfg,box;
${SH}vec3 lin(vec3 c){return pow(c,vec3(2.2));}
void main(){vec2 q=vec2(uv.x,uv.y);vec3 rd=cf+cr*(q.x*2.-1.)*fov.x-cu*(q.y*2.-1.)*fov.y;vec2 z2=texelFetch(Z,ivec2(q*vec2(textureSize(Z,0))),0).rg;float z=(z2.x*65280.+z2.y*255.)/65535.;z=z*z*60.;vec3 p=co+rd*z,al=lin(texture(ALB,q).rgb),nr=texture(NRM,q).rgb*2.-1.;float nl=length(nr);vec3 n=nr/max(nl,.01);
 if(cfg.z>.9)al=mix(vec3(dot(al,vec3(.32,.58,.10))),al,mix(1.,.70,smoothstep(1.02,1.3,al.r/(al.g+.004))));float gh=texture(GH,vec2((p.x+4.)/8.,(p.y+4.)/12.)*40./41.+.5/41.).r,hi=p.z-gh;vec3 am=lin(texture(AMB,q).rgb)*2.;float lf=smoothstep(.96,1.06,al.g/(al.r+.004))*smoothstep(1.25,1.7,al.g/(al.b+.004));float veg=lf*smoothstep(.02,.09,hi);
 float d=dot(n,L),df=max(0.,d);df=mix(df,.22+.62*abs(d),veg);float oc=smoothstep(.0,.55,dot(am,vec3(1.))/(dot(al,vec3(1.))+.02));df*=mix(1.,.45+.55*oc,cfg.z);
 float r=cfg.x*(1.+smoothstep(9.,20.,z)*2.);vec3 q0=p+n*sign(d)*(.018+.0012*z)+L*.022;float v=nl<.4?0.:df<.001?0.:vis(q0,r,14);float fg=cfg.y,T=exp(-z*fg);
 vec3 c=al*E*df*v*T;c+=lin(texture(IND,q).rgb)*4.*cfg.w;
 // light hanging in the air: morning and evening beams
 float hz=box.x,ds=min(z,box.y),s=0.;const int M=26;float j=hs(gl_FragCoord.xy+17.);vec3 u=normalize(rd);float le=length(rd);for(int i=0;i<M;i++){float t=(float(i)+j)/float(M)*ds;s+=tap(co+rd*t)*exp(-t*fg*.6);}float g=.45,ph=(1.-g*g)/pow(1.+g*g-2.*g*dot(u,L),1.5)*.25;c+=E*s/float(M)*ds*hz*ph;
 c*=sc;vec3 w=lamp.xyz-p;float l2=dot(w,w);c+=al*vec3(1.,.62,.28)*lamp.w*max(0.,dot(n,w/sqrt(l2))*.85+.15)*step(.4,nl)/(1.+l2)*mix(.35,1.,oc);
 float sway=max(veg*smoothstep(.03,.30,hi),smoothstep(1.5,2.5,al.r/(al.g+.01))*smoothstep(2.,2.2,p.z));
 O=vec4(pow(clamp(c*.25,0.,1.),vec3(1./2.2))+(hs(gl_FragCoord.yx)-.5)/255.,sway);}`;
 const ML=`#version 300 es
precision highp float;precision highp int;in vec2 uv;out vec4 O;
${SH}void main(){vec2 g=vec2(uv.x*8.-4.,uv.y*12.-4.);O=vec4(vis(vec3(g,.35),.05,8),vis(vec3(g,1.),.05,8),vis(vec3(g,2.),.05,8),1.);}`;
 // dust that only shows where a beam passes, fireflies after dark
 const MV=`#version 300 es
precision highp float;uniform sampler2D MAP,Z;uniform vec3 co,cr,cu,cf,sc;uniform vec2 fov,R;uniform vec4 fx,S[10],box;uniform float T,pa;out vec4 col;float h(float n){return fract(sin(n*91.345)*47453.5453);}
void main(){float i=float(gl_VertexID),a=h(i),b=h(i+31.7),c=h(i+77.1),e=h(i+9.3);bool fly=i>=float(${120});vec3 p;
 if(fly){p=vec3(mix(-2.4,2.4,a)+.5*sin(T*.31+e*40.)+.18*sin(T*.9+a*30.),mix(-1.8,4.6,b)+.5*cos(T*.27+c*50.),.35+1.7*c*c+.25*sin(T*.45+b*60.));}
 else{p=vec3(mix(box.x,box.y,fract(a+T*.006*(b-.3)))+.15*sin(T*.3+e*30.),mix(box.z,box.w,b)+.12*cos(T*.26+a*50.),.15+2.7*fract(c-T*.008*(.4+e))+.06*sin(T*.5+a*20.));}
 vec3 v=p-co;float z=dot(v,cf);vec2 q=vec2(dot(v,cr)/z/fov.x,-dot(v,cu)/z/fov.y)*.5+.5;vec2 s=texelFetch(Z,ivec2(clamp(q,.001,.999)*vec2(textureSize(Z,0))),0).rg;float zz=(s.x*65280.+s.y*255.)/65535.;zz=zz*zz*60.;float on=step(z,zz)*step(.5,z);
 for(int k=0;k<10;k++){if(S[k].w<=0.)continue;vec3 w=S[k].xyz-co,d=normalize(v);float t=dot(w,d);if(t<length(v)&&dot(w,w)-t*t<S[k].w*S[k].w)on=0.;}
 vec2 n=vec2(q.x*2.-1.,1.-q.y*2.);float sa=R.x/R.y;if(sa>pa)n.y*=sa/pa;else n.x*=pa/sa;gl_Position=on>0.?vec4(n,0.,1.):vec4(9.);
 if(fly){float bl=pow(max(0.,sin(T*(.5+.6*e)+a*40.)),1.6);gl_PointSize=clamp(R.y*.13/z,5.,60.);col=vec4(vec3(.72,1.,.22)*bl*fx.y*1.5,1.);}
 else{vec3 m=texture(MAP,vec2((p.x+4.)/8.,(p.y+4.)/12.)).rgb;float l=p.z<1.?mix(m.r,m.g,smoothstep(.35,1.,p.z)):mix(m.g,m.b,smoothstep(1.,2.,p.z));gl_PointSize=clamp(R.y*(.008+.010*e)/z,1.5,9.);col=vec4(sc*vec3(1.,.82,.52)*(.06+.94*l)*(.35+.65*sin(T*(.8+e)+a*60.)*sin(T*(.8+e)+a*60.))*fx.x,0.);}}`;
 const MF=`#version 300 es
precision mediump float;in vec4 col;out vec4 O;void main(){float l=length(gl_PointCoord-.5)*2.;float a=col.a>.5?exp(-l*l*5.)*.55+exp(-l*l*70.)*1.6:smoothstep(1.,.2,l);O=vec4(col.rgb*a*smoothstep(1.,.8,l),0.);}`;
 let SUNV=[0,0,1],skyKey='',skyT=-9;
 const mood=()=>{const h=LT.h??9,s=SKY[st.mode],mo=sm(4.8,6,h)*(1-sm(8.4,10.2,h)),du=sm(15.8,17.2,h)*(1-sm(18.7,19.4,h)),ni=1-sm(4.9,6,h)*(1-sm(18.4,19.5,h)),no=sm(9.5,11,h)*(1-sm(14.5,16,h));return{mo,du,ni,no,s};};
 function relight(){const e=st.mode,cs=CAST[e],m=mood();SUNV=sunAt(e,LT.h??9);const key=e+SUNV.map(x=>x.toFixed(4))+LT.s.map(x=>x.toFixed(3))+m.ni.toFixed(2);if(key===skyKey)return;if(skyKey.startsWith(e)&&T-skyT<.1){wake=T;return;}skyKey=key;skyT=T;const n=matchMedia("(pointer:coarse)").matches?1536:2048;
  if(!SB.a){SB.a=target(n,n,1);SB.b=target(1024,1024,1);SB.map=target(128,192);}const z=ZS[e];if(!SB.plate||SB.plate.w!==z[0]||SB.plate.h!==z[1])SB.plate=target(z[0],z[1]);
  const l=SUNV,r=V.nor(V.cross([0,0,1],l)),u=V.cross(l,r),b0=E.box?[0,.8,1.4,5.6]:[0,1.4,.9,6.4],b1=[0,7,3,21];
  const sp=mk('shadow',SV,SF);gl.useProgram(sp.p);gl.enable(gl.DEPTH_TEST);gl.enable(gl.POLYGON_OFFSET_FILL);gl.polygonOffset(1.5,2);gl.uniform3fv(sp.u.r,r);gl.uniform3fv(sp.u.u,u);gl.uniform3fv(sp.u.l,l);const at=['a','m0','m1','m2'].map(k=>gl.getAttribLocation(sp.p,k));at.forEach(i=>gl.enableVertexAttribArray(i));
  for(const[t,b]of[[SB.a,b0],[SB.b,b1]]){gl.bindFramebuffer(gl.FRAMEBUFFER,t.f);gl.viewport(0,0,t.w,t.h);gl.clear(gl.DEPTH_BUFFER_BIT);gl.uniform4fv(sp.u.b,b);for(const c of cs){gl.uniform4fv(sp.u.lo,c.lo);gl.bindBuffer(gl.ARRAY_BUFFER,c.v);gl.vertexAttribPointer(at[0],3,gl.UNSIGNED_SHORT,false,8,0);gl.vertexAttribDivisor(at[0],0);gl.bindBuffer(gl.ARRAY_BUFFER,c.m);for(let i=0;i<3;i++){gl.vertexAttribPointer(at[i+1],4,gl.FLOAT,false,48,i*16);gl.vertexAttribDivisor(at[i+1],1);}gl.bindBuffer(gl.ELEMENT_ARRAY_BUFFER,c.i);gl.drawElementsInstanced(gl.TRIANGLES,c.ni,gl.UNSIGNED_INT,0,c.nn);}}
  at.forEach(i=>{gl.vertexAttribDivisor(i,0);gl.disableVertexAttribArray(i);});gl.disable(gl.DEPTH_TEST);gl.disable(gl.POLYGON_OFFSET_FILL);
  const S=m.s,go=(pr,t,x)=>{gl.useProgram(pr.p);gl.bindFramebuffer(gl.FRAMEBUFFER,t.f);gl.viewport(0,0,t.w,t.h);bind(pr,{S0:SB.a.t,S1:SB.b.t,...x});gl.uniform4fv(pr.u.b0,b0);gl.uniform4fv(pr.u.b1,b1);gl.uniform3fv(pr.u.lr,r);gl.uniform3fv(pr.u.lu,u);gl.uniform3fv(pr.u.L,l);gl.uniform1f(pr.u.dap,(S.dap||0)*sm(.30,.62,l[2]));};
  const pr=mk('relight',VQ,RL);go(pr,SB.plate,{ALB:tex[e+'_alb'],NRM:tex[e+'_nrm'],AMB:tex[e+'_amb'],IND:tex[e+'_ind'],Z:tex[e+'_z'],GH:tex[e+'_gh']});for(const[k,v]of[['co',C.o],['cr',C.r],['cu',C.u],['cf',C.f],['E',E.E],['sc',LT.s]])gl.uniform3fv(pr.u[k],k==='E'?v.map((x,i)=>x+([.80,.76,.69][i]*v[0]-x)*.75*m.no):v);gl.uniform2fv(pr.u.fov,C.fov);gl.uniform4f(pr.u.lamp,...lampNow(m));gl.uniform4f(pr.u.cfg,S.r,S.fog?E.fog*S.fog:0,S.occ?1:.4,S.fog?.8:1);const beamy=.35+.9*m.mo+.55*m.du+.3*m.ni;gl.uniform4f(pr.u.box,(S.fog?E.fog*.55+.006:.012)*beamy,S.fog?20:9,0,0);quad(pr);
  const q2=mk('mapl',VQ,ML);go(q2,SB.map,{});quad(q2);gl.bindFramebuffer(gl.FRAMEBUFFER,null);}
 const lampNow=m=>{const p=m.s.lamp;return p?[p[0],p[1],p[2],p[3]*m.ni]:[0,0,3,0];};
 const motes=m=>{if(still.matches)return;const pr=mk('motes',MV,MF),e=st.mode;gl.useProgram(pr.p);bind(pr,{MAP:SB.map.t,Z:tex[e+'_z']});gl.uniform1f(pr.u.T,T);gl.uniform1f(pr.u.pa,PA);gl.uniform2f(pr.u.R,cv.width,cv.height);for(const[k,v]of[['co',C.o],['cr',C.r],['cu',C.u],['cf',C.f],['sc',LT.s]])gl.uniform3fv(pr.u[k],v);gl.uniform2fv(pr.u.fov,C.fov);const B=E.box||[-2.6,2.6,-3,4.5];gl.uniform4f(pr.u.box,...B);gl.uniform4f(pr.u.fx,(e==='snow'?.12:.30)+.45*m.mo+.5*m.du,m.s.fly?m.ni:0,0,0);const a=new Float32Array(40);balls.slice(0,10).forEach((o,i)=>a.set([...o.p,o.r],i*4));gl.uniform4fv(pr.u.S,a);gl.enable(gl.BLEND);gl.blendFunc(gl.ONE,gl.ONE);gl.drawArrays(gl.POINTS,0,m.s.fly&&m.ni>.02?164:120);gl.disable(gl.BLEND);};
'''
def apply(s):
    def rep(a,b,n=1):
        nonlocal s
        assert a in s,a[:90]; s=s.replace(a,b) if n==0 else s.replace(a,b,n)
    rep(" async function go(mode){",SUNJS+" async function go(mode){")
    rep("[...['amb','sun','z','map'].map(x=>env+'_'+x),env+'_pano']","['amb','alb','nrm','ind','z','pano'].map(x=>env+'_'+x)")
    rep("await Promise.all([loadSd(env,im[env+'_sdf']),","await Promise.all([mode==='inside'?0:loadCast(env,im[env+'_cast']),loadSd(env,im[env+'_sdf']),")
    rep("tex[k]=mkTex(b,{mip:","if(/_z$/.test(k))ZS[env]=[b.width,b.height];tex[k]=mkTex(b,{mip:")
    rep(" const CAST={},SB={};"," const CAST={},SB={},ZS={};")
    rep("many=!!opt.pile;sel=-1;","many=!!opt.pile;sel=-1;skyKey='';if(!tex[mode+'_gh']){const t=tex[mode+'_gh']=gl.createTexture();gl.bindTexture(gl.TEXTURE_2D,t);gl.texImage2D(gl.TEXTURE_2D,0,gl.R16F,41,41,0,gl.RED,gl.FLOAT,new Float32Array(E.h.flat()));for(const k of[gl.TEXTURE_MIN_FILTER,gl.TEXTURE_MAG_FILTER])gl.texParameteri(gl.TEXTURE_2D,k,gl.LINEAR);for(const k of[gl.TEXTURE_WRAP_S,gl.TEXTURE_WRAP_T])gl.texParameteri(gl.TEXTURE_2D,k,gl.CLAMP_TO_EDGE);}")
    rep("com(pr);const e=st.mode;bind(pr,{","relight();gl.viewport(0,0,W,H);const md0=mood(),cl=md0.s.out?1-.34*md0.no*sm(.35,.8,.5+.3*Math.sin(T*.11)+.25*Math.sin(T*.23+2)):1;com(pr);const e=st.mode;bind(pr,{")
    rep("SUN:tex[e+'_sun']","SUN:SB.plate.t"); rep("MAP:tex[e+'_map']","MAP:SB.map.t")
    rep("gl.uniform3fv(pr.u.sc,LT.s);gl.uniform3fv(pr.u.ac,LT.a);","gl.uniform3fv(pr.u.sc,LT.s.map(x=>x*cl));gl.uniform1f(pr.u.cl,cl);gl.uniform4f(pr.u.lamp,...lampNow(md0));gl.uniform1f(pr.u.mist,md0.s.out?md0.mo*.85+md0.ni*.35:0);gl.uniform1f(pr.u.dusk,md0.s.lamp&&!md0.s.out?md0.ni:0);gl.uniform4f(pr.u.bx,...(E.box||[0,0,0,0]));gl.uniform3fv(pr.u.ac,LT.a);")
    rep("gl.uniform3fv(pr.u.L,E.sun)","gl.uniform3fv(pr.u.L,SUNV)")
    rep("if(pr.u[k])gl.uniform1f(pr.u[k],v);quad(pr);}","if(pr.u[k])gl.uniform1f(pr.u[k],v);quad(pr);motes(md0);}")
    # shader
    rep("uniform vec3 sc,ac,pc;uniform vec3 co,cr","uniform vec3 sc,ac,pc;uniform float cl,mist,dusk;uniform vec4 bx;uniform vec4 lamp;uniform vec3 co,cr")
    rep("lin(texture(SUN,q).rgb)*4.*sc*mix(vec3(1.),sha(p,-1),beam(p))","lin(texture(SUN,q).rgb)*4.*cl*mix(vec3(1.),sha(p,-1),beam(p))")
    rep("B=lin(texture(SUN,g).rgb)*4.*sc;","B=lin(texture(SUN,g).rgb)*4.*cl;")
    # after dark the world outside the window is dark as well
    rep("A=lin(texture(AMB,g).rgb)*2.*ac,","A=lin(texture(AMB,g).rgb)*2.*ac*(1.-dusk*mix(.35,.93,max(step(bx.w+.45,gp.y),step(max(bx.y,-bx.x)+.55,abs(gp.x))))),")
    rep("clamp(k1+gn,0.,1.9)","clamp(k1+gn,.42,1.7)")
    # only things that stand up from the ground may sway; soil and tiles stay put
    rep("vec2 w=vec2(sin(T*1.2","am*=texture(SUN,q).a;vec2 w=vec2(sin(T*1.2")
    rep("if(snow<.5&&soft>0.)A*=1.+grass*.5,B*=1.+grass*.9;","if(snow<.5&&soft>0.){grass*=texture(SUN,q).a;A*=1.+grass*.5,B*=1.+grass*.9;}")
    # a low sun throws the ball's shadow up the wall too
    rep("bm*low*(1.-.30*veg))","bm*max(low,smoothstep(3.4,2.4,gp.z)*step(length(gp-S[0].xyz),9.))*(1.-.30*veg))")
    # lamp on the balls, mist in front of what is far
    rep("vec3 r=reflect(rd,m);float fr=pow(","{vec3 w=lamp.xyz-p;float l2=dot(w,w);c+=al*vec3(1.,.62,.28)*lamp.w*1.5*max(0.,dot(m,w/sqrt(l2))*.8+.2)/(1.+l2)*o;}vec3 r=reflect(rd,m);float fr=pow(")
    rep(" c+=vec3(1.,.6,.25)*pulse*.10"," if(mist>0.){float d=cv>0.?t:ze;vec3 w=co+rd*d;float f=mist*(1.-exp(-max(0.,d-4.5)*.075))*exp(-max(0.,w.z)*.42)*(.45+.9*vn(vec2(w.x*.55-T*.07,w.y*.35+T*.03))*vn(vec2(w.x*.2+T*.04,w.z*1.4+w.y*.2)+4.));c=mix(c,(ac*.34+sc*.26)*vec3(.95,.98,1.),clamp(f,0.,.62));}\n c+=vec3(1.,.6,.25)*pulse*.10")
    # a heavy glass ball does not bounce like rubber
    rep("{forest:1.22,snow:1.08,city:1.5,room:1.42,hollow:1.22,shop:1.42,cabin:1.36,gray:1.36}[st.mode]||1.3","{forest:1.05,snow:1.,city:1.2,room:1.2,hollow:1.08,shop:1.2,cabin:1.16,gray:1.18}[st.mode]||1.15")
    rep("(vn<-.9?el:1)","(vn<-.9?(o?1.3:el):1)")
    rep("get picked(){return sel;},","get picked(){return sel;},get sun(){return SUNV;},")
    # noise over a memory: one even veil over the whole picture, as thick as the share not yet cleaned; the back stays clear
    i=s.index("// dirt = the share not yet cleaned."); j=s.index("vec4 pic(int i,vec2 u)",i)
    s=s[:i]+"""// dirt = the share not yet cleaned: the same veil everywhere, never in bands
float cover(vec2 u,float s){float g=(vn(u*7.+vec2(s*3.,T*.10))-.5)*.10+(h1(floor(u*vec2(260.,340.))+floor(T*12.))-.5)*.10;return clamp(pow(dirt,.62)+g*smoothstep(0.,.15,dirt)*(1.2-dirt),0.,1.);}
"""+s[j:]
    rep("float x=u.x+wav(u.y,k)*1.5,y=u.y*2.2;","float x=u.x+wav(u.y,k)*1.5,y=u.y*2.2;",1)
    rep("d=.30*sqrt(dirt);d=mix(d,1.,k);","d=k;")
    rep("vec3 b0=pic(k+3,uv2).rgb;","vec3 b0=pic0(k+3,uv2,lk).rgb;")
    return s
