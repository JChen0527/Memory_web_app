# small things that move in the first three scenes: leaves and snow in the air, swinging lanterns and sign, a turning fan
def apply(s):
    def rep(a,b):
        nonlocal s
        assert s.count(a)==1,(s.count(a),a[:90]); s=s.replace(a,b)
    rep("uniform float seek,","uniform vec4 HG[4],HX[4],FN;uniform float FA,seek,")
    # hanging things: shear the plate sideways around their hook, fading out just past the edge, so nothing has to be cut out of the picture
    rep(" float wat=0.,wash=0.;",""" float glow_=0.;for(int i=0;i<4;i++){if(HG[i].z<=0.)continue;vec2 d=(q-HG[i].xy)/HG[i].zw;d.x=abs(d.x);float w=(1.-smoothstep(1.02,1.45,HX[i].w>.5?max(d.x,abs(d.y)):length(d)))*step(abs(zat(q)-HX[i].z),1.1);g.x-=HX[i].x*w*clamp((d.y+1.25)/1.25,0.,1.9);
   if(HX[i].y>0.){vec2 e=(g-HG[i].xy)/HG[i].zw;float l=dot(e,e);glow_=max(glow_,HX[i].y*smoothstep(1.,.86,l)*(1.-.45*l)*step(abs(zat(g)-HX[i].z),.9));}}
 if(FN.z>0.){vec2 d=(q-FN.xy)/FN.zw;float l=length(d);if(l<1.){float a=FA*smoothstep(1.,.97,l),cs=cos(a),sn=sin(a);g=FN.xy+mat2(cs,sn,-sn,cs)*d*FN.zw;}}
 float wat=0.,wash=0.;""")
    rep("float bm=beam(gp);vec3 c;","if(glow_>0.)A=A*(1.+1.6*glow_)+vec3(.95,.115,.018)*glow_;for(int i=0;i<4;i++)if(HX[i].y>0.&&HG[i].z>0.){vec3 lp=co+(cf+cr*(HG[i].x*2.-1.)*fov.x-cu*(HG[i].y*2.-1.)*fov.y)*HX[i].z;vec3 v=lp-gp;A+=(A+.012)*vec3(1.,.34,.12)*HX[i].y*2.2/(1.+dot(v,v)*.55);}float bm=beam(gp);vec3 c;")
    # leaves and flakes: one small quad each, placed in the room, hidden behind trunks and balls
    rep(" let SUNV=[0,0,1],",r""" const AV=`#version 300 es
precision highp float;precision highp sampler2D;uniform sampler2D MAP,Z;uniform vec3 co,cr,cu,cf,sc,ac;uniform vec2 fov,R;uniform vec4 S[10],BU;uniform float T,pa,ly,snowy,many,wd;out vec2 k;out vec4 col;flat out float sd;float h(float n){return fract(sin(n*91.345)*47453.5453);}
void main(){float i=float(gl_VertexID/6),a=h(i+3.),b=h(i+41.7),c=h(i+87.1),e=h(i+19.3);int vi=gl_VertexID%6;vec2 q0=vec2(vi==1||vi==2||vi==4?1.:-1.,vi==2||vi==4||vi==5?1.:-1.);bool bu=i>=many;float op=1.;vec3 p;float sp=mix(.38,.62,e),age;
 if(snowy>.5){sp=mix(.42,.85,e);if(bu){age=T-BU.z;p=BU.xyw+vec3((a-.5)*2.2,(b-.5)*2.,(c-.5)*1.4);p.z-=age*(.5+1.5*e)+.5*age*age*.5;op=step(0.,age)*smoothstep(4.,2.4,age);}else{float t=fract(c+T*sp/5.6);p=vec3(mix(-3.6,3.6,a),mix(-3.4,7.,b),5.4-5.6*t);op=smoothstep(0.,.05,t);}p.x+=.22*sin(T*.7+e*40.)+.10*sin(T*1.7+a*30.)+wd*(5.4-p.z)*.25;p.y+=.15*cos(T*.6+c*30.);op*=smoothstep(0.,.10,p.z);}
 else{float per=bu?1.:mix(15.,26.,a),t=bu?0.:fract(T/per+b);if(bu){age=T-BU.z-c*.9;p=BU.xyw+vec3((a-.5)*1.8,(b-.5)*1.4,(e-.5)*.7);}else{age=t*per-c*4.;p=vec3(mix(-2.4,2.4,h(i+floor(T/per+b)*7.)),mix(-1.8,4.6,h(i*3.+floor(T/per+b)*5.)),4.7);}
  float fall=max(0.,p.z-.05)/sp,ta=clamp(age,0.,fall),ln=smoothstep(fall,fall-.35,age);op=step(0.,age)*smoothstep(0.,.5,age)*smoothstep(fall+2.6,fall+1.,age);p.z-=ta*sp;float sw=sin(ta*1.9+e*6.3);p.x+=.34*sw+wd*ta*.12;p.y+=.18*cos(ta*1.4+a*6.3);p.z=max(.05,p.z+.07*abs(sw)*ln);q0.y*=mix(.30,.30+.55*abs(sin(ta*1.9+e*6.3+.8)),ln);float r=ta*1.1*(e>.5?1.:-1.)+a*6.3;q0=mat2(cos(r),sin(r),-sin(r),cos(r))*q0;}
 vec3 v=p-co;float z=dot(v,cf);vec2 q=vec2(dot(v,cr)/z/fov.x,-dot(v,cu)/z/fov.y)*.5+.5;vec2 s=texelFetch(Z,ivec2(clamp(q,.001,.999)*vec2(textureSize(Z,0))),0).rg;float zz=(s.x*65280.+s.y*255.)/65535.;zz=zz*zz*60.;float on=step(z,zz+.16)*step(1.6,z)*step(.004,op);
 for(int j=0;j<10;j++){if(S[j].w<=0.)continue;vec3 w=S[j].xyz-co,d=normalize(v);float t=dot(w,d);if(t<length(v)&&dot(w,w)-t*t<S[j].w*S[j].w)on=0.;}
 vec2 n=vec2(q.x*2.-1.,1.-q.y*2.);float sa=R.x/R.y,sc_=1.;if(sa>pa){sc_=sa/pa;n.y=(n.y+2.*ly)*sc_;}else n.x*=pa/sa;float sz=(snowy>.5?mix(.022,.060,e*e*e):mix(.085,.125,a))/z/fov.y*sc_;vec2 o=q0*sz*vec2(R.y/R.x,1.);
 k=vec2(vi==1||vi==2||vi==4?1.:-1.,vi==2||vi==4||vi==5?1.:-1.);sd=a;gl_Position=on>0.?vec4(n+o,0.,1.):vec4(9.);
 vec3 m=texture(MAP,vec2((p.x+4.)/8.,(p.y+4.)/12.)).rgb;float l=p.z<1.?mix(m.r,m.g,smoothstep(.35,1.,p.z)):mix(m.g,m.b,smoothstep(1.,2.,p.z));vec3 bc=snowy>.5?vec3(.86,.92,1.):mix(mix(vec3(.62,.36,.06),vec3(.80,.55,.12),b),vec3(.44,.48,.08),step(.75,c));col=vec4(bc*(ac*(snowy>.5?1.05:.80)+sc*l*(snowy>.5?1.3:2.6)),op);}`;
 const AF=`#version 300 es
precision mediump float;in vec2 k;in vec4 col;flat in float sd;uniform highp float snowy;out vec4 O;void main(){float a;vec3 c=col.rgb;if(snowy>.5)a=smoothstep(1.,.25,length(k))*.9;else{float w=.52*(1.-k.x*k.x)*(1.+.25*k.x);a=smoothstep(w,w-.10,abs(k.y));c*=mix(.72,1.08,smoothstep(.0,.09,abs(k.y)))*(k.y>0.?1.:.84);}a*=col.a;c=pow(clamp(c/(1.+c*.35),0.,1.),vec3(1./2.2));O=vec4(c,a);}`;
 // state of the small things; everything is driven by T so it stands still when the picture does
 const AIR={bu:[0,0,-99,0],fa:0,fv:.9,sw:[0,0,0,0],vs:[0,0,0,0],lamp:null,wd:0,n:0},LN=[[-.55,3.1,4.15,.56],[.55,4.9,4.3,.52],[-.95,6.6,4.25,.46]],SG=[2.085,4.30,4.15,.535,.80],FC=[-.1,9.2,3.57,.44];
 const lampOn=ni=>AIR.lamp==null?ni:AIR.lamp;
 const hung=()=>{const o=[];for(const[x,y,z,r]of LN){const c=proj([x,y,z]),e=proj([x+r,y,z]),t=proj([x,y,z+r*.8]);o.push([c[0],c[1],Math.abs(e[0]-c[0])*1.05,Math.abs(t[1]-c[1])*1.05,c[2],0]);}const c=proj(SG),e=proj([SG[0]+SG[3],SG[1],SG[2]]),t=proj([SG[0],SG[1],SG[2]+SG[4]]);o.push([c[0],c[1],Math.abs(e[0]-c[0]),Math.abs(t[1]-c[1]),c[2],1]);return o;};
 const tiny=(pr,md,dt)=>{const on=st.mode==='city',mv=!still.matches,hg=new Float32Array(16),hx=new Float32Array(16),fn=[0,0,0,0];if(on){const ni=lampOn(md.ni);AIR.glow=(AIR.glow??ni)+(ni-(AIR.glow??ni))*Math.min(1,dt*5);
   hung().forEach((h,i)=>{if(mv){const f=.55*Math.sin(T*.55+i)+.45*Math.sin(T*.23+i*2.1),w=(.35+.65*Math.max(0,f))*Math.sin(T*(i===3?1.5:1.15)+i*1.7)*(i===3?.35:1);AIR.vs[i]+=(-AIR.sw[i]*9-AIR.vs[i]*.55)*dt;AIR.sw[i]+=AIR.vs[i]*dt;const a=(w*.10+AIR.sw[i])*h[2];hx[i*4]=clamp(a,-h[2]*.42,h[2]*.42);}hg.set(h.slice(0,4),i*4);hx[i*4+1]=i<3?AIR.glow:0;hx[i*4+2]=h[4];hx[i*4+3]=h[5];});
   if(mv){AIR.fv+=(.9-AIR.fv)*Math.min(1,dt*.45);AIR.fa=(AIR.fa+AIR.fv*dt)%6.28318;}const c=proj(FC),e=proj([FC[0]+FC[3],FC[1],FC[2]]),t=proj([FC[0],FC[1],FC[2]+FC[3]]);fn[0]=c[0];fn[1]=c[1];fn[2]=Math.abs(e[0]-c[0]);fn[3]=Math.abs(t[1]-c[1]);}
  gl.uniform4fv(pr.u.HG,hg);gl.uniform4fv(pr.u.HX,hx);gl.uniform4fv(pr.u.FN,fn);gl.uniform1f(pr.u.FA,AIR.fa);};
 const air=()=>{const e=st.mode;if(still.matches||e!=='forest'&&e!=='snow')return;const sn=e==='snow',pr=mk('air',AV,AF);gl.useProgram(pr.p);bind(pr,{MAP:SB.map.t,Z:tex[e+'_z']});const gust=.5+.5*Math.sin(T*.045+1.2),n=sn?Math.round(70+250*sm(.35,1,gust)):17,x=T-AIR.bu[2]<6?(sn?110:12):0;for(const[k,v]of Object.entries({T,pa:PA,ly:LY,snowy:sn?1:0,many:n,wd:sn?.10+.28*Math.sin(T*.11):.25}))gl.uniform1f(pr.u[k],v);gl.uniform2f(pr.u.R,cv.width,cv.height);for(const[k,v]of[['co',C.o],['cr',C.r],['cu',C.u],['cf',C.f],['sc',LT.s],['ac',LT.a]])gl.uniform3fv(pr.u[k],v);gl.uniform2fv(pr.u.fov,C.fov);gl.uniform4fv(pr.u.BU,AIR.bu);const a=new Float32Array(40);balls.slice(0,10).forEach((o,i)=>a.set([...o.p,o.r],i*4));gl.uniform4fv(pr.u.S,a);gl.enable(gl.BLEND);gl.blendFunc(gl.SRC_ALPHA,gl.ONE_MINUS_SRC_ALPHA);gl.drawArrays(gl.TRIANGLES,0,(n+x)*6);gl.disable(gl.BLEND);};
 // a tap on the background: lantern, fan, or the trees. never while rubbing
 const poke=(x,y)=>{if(many||st.cleaning||still.matches)return null;const[qx,qy]=toQ(x,y),in_=(h,m)=>Math.hypot((qx-h[0])/Math.max(h[2],m),(qy-h[1])/Math.max(h[3],m*.46))<1.1;if(st.mode==='city'){const H=hung();for(let i=0;i<3;i++)if(in_(H[i],.06)){AIR.lamp=lampOn(mood().ni)>.5?0:1;AIR.vs[i]+=1.1*(qx>H[i][0]?-1:1);return'lamp';}if(Math.abs(qx-H[3][0])<H[3][2]&&Math.abs(qy-H[3][1])<H[3][3]){AIR.vs[3]+=.7;return'sign';}const c=proj(FC),e=proj([FC[0]+FC[3],FC[1],FC[2]]);if(in_([c[0],c[1],Math.abs(e[0]-c[0]),Math.abs(e[0]-c[0])*.46],.07)){AIR.fv=Math.min(15,AIR.fv+9);return'fan';}return null;}
  if((st.mode==='forest'||st.mode==='snow')&&qy<.46){if(T-AIR.bu[2]<(st.mode==='snow'?2.2:3.5))return null;const r=ray(x,y),t=(3.2-C.o[1])/r[1],h=C.o[2]+r[2]*t;AIR.bu=[clamp(C.o[0]+r[0]*t,-2.6,2.6),3.2,T,clamp(Math.max(h,3.4),2.6,5.2)];return st.mode==='snow'?'snowfall':'leaves';}return null;};
 let SUNV=[0,0,1],""")
    rep("quad(pr);motes(md0);}","tiny(pr,md0,dt);quad(pr);motes(md0);air();}")
    rep("else if(tap&&many){sel=-1;on('pick',-1);}","else if(tap&&many){sel=-1;on('pick',-1);}else if(tap){const k=poke(P.x,P.y);if(k){wake=T;on('poke',k);}}")
    # dry leaves fly up behind a ball that rolls fast enough
    rep("leaf:['#4f7f22',","dry:['#b98a3a','#8a5a22','#c9a24a','#6b4a22'],leaf:['#4f7f22',")
    rep("  if(!quiet)rest=e<.10?rest+dt:0;}","  if(!quiet&&st.mode==='forest')for(const b of balls){const v=Math.hypot(b.v[0],b.v[1]);if(!b.air&&v>.7&&Math.random()<dt*7*Math.min(2,v))debris([b.p[0]-b.v[0]*.12,b.p[1]-b.r*.3,turf(b.p[0],b.p[1])+.08],1,[-b.v[0]*.25,0,1.3+v*.35],'dry');}\n  if(!quiet)rest=e<.10?rest+dt:0;}")
    return s
