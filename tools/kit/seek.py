# ===== name plate gets dirty and can be rubbed clean; what is left near the end glows, and an arrow points to spots hidden behind =====
def apply(s):
    def rep(a,b):
        nonlocal s
        assert a in s,a[:90]; s=s.replace(a,b,1)
    rep("uniform vec2 zc;","uniform vec2 zc;uniform float seek;float g_m;")
    rep("float m=MANY==0?textureLod(MASK,e0,0.).r:0.;","float m=MANY==0?textureLod(MASK,e0,0.).r:0.;g_m=m;")
    rep("float ru=smoothstep(.56,.80,wr+smoothstep(-.03,0.,sd)*.24);","float mp=MANY==0?textureLod(MASK,vec2(atan(l.y,l.x)*.15915494+.5,acos(clamp(l.z,-1.,1.))*.31830989),0.).r:0.;g_m=mp;float dy=max(K[i].y,K2[i].y)*(1.-smoothstep(.28,.72,mp+(wr-.5)*mp*(1.-mp)*2.5));float ru=smoothstep(.0,.24,wr+smoothstep(-.03,0.,sd)*.20-.92+dy*.52);float kn=K[i].y>=K2[i].y?K[i].x:K2[i].x;float gm=kn<.5?0.:smoothstep(.0,.35,dy*1.05-.62+vn(u*21.+3.)*.45+wr*.25-ink*.10);")
    rep("vec3(.21,.075,.028),ru);c=mix(c,","vec3(.21,.075,.028),ru);c*=mix(1.45,1.,smoothstep(0.,.5,dy));c=mix(c,kn<1.5?vec3(.055,.085,.020)*(.6+wr):vec3(.62,.68,.74)*(.75+.4*wr),gm*.86);iron*=1.-.9*gm;c=mix(c,")
    rep("s.a=max(s.a,.98);\n","s.a=max(s.a,.98);float lm=g_m;\n")
    rep("if(float(k)==pick)bc+=","if(MANY==0&&seek>0.){float un=1.-smoothstep(.40,.70,lm);float ln=.5+.5*sin(T*3.2-dot(p,vec3(2.,1.,5.)));float ed=un*(1.-un)*4.;bc=mix(bc,vec3(2.4,1.40,.40),seek*(un*(.06+.20*ln)+ed*.45));bc+=vec3(.9,.45,.10)*un*seek*(.05+.30*pow(ln,3.));}if(float(k)==pick)bc+=")
    rep("pulse:st.pulse}))","pulse:st.pulse,seek:st.cleaning&&!st.done?st.seek||0:0}))")
    rep("mask[i]=Math.max(0,mask[i]-a);","mask[i]=typeof a==='function'?a(mask[i]):Math.max(0,mask[i]-a);")
    rep("Uint8Array.from(mask,x=>x*255)","Uint8Array.from(mask,x=>Math.round(x*255))")
    rep(" const hold=dt=>{const b=balls[0],",''' let seekT=0;const look=()=>{ // where is the rest? front: enough of it faces the visitor; dir: otherwise which side of the ball hides it
  const p=progress(),b=balls[0],v=V.nor(V.sub(C.o,b.p));st.seekTo=b.age>.02||b.k2&&b.k2[1]>.02?ease(clamp((p-.62)/.14)):0;if(!st.seekTo){st.left=null;return;}let fr=0,al=0,x=0,y=0;
  for(let j=2;j<MH;j+=4){const th=(j+.5)/MH*Math.PI,sz=Math.sin(th),cz=Math.cos(th);for(let i=0;i<MW;i+=4){const u=1-clamp((mask[j*MW+i]-.25)/.45);if(u<.3)continue;const ph=((i+.5)/MW-.5)*6.28319,n=rotq(b.q,[sz*Math.cos(ph),sz*Math.sin(ph),cz]),f=V.dot(n,v),w=u*sz;al+=w;if(f>.42)fr+=w;const e=w*Math.exp(f*3);x+=e*V.dot(n,C.r);y+=e*V.dot(n,C.u);}}
  const l=Math.hypot(x,y)||1,front=al<1||fr>Math.min(6,al*.22),d=front?null:[x/l,y/l],key=front?'f':Math.abs(x)>Math.abs(y)?(x>0?'l':'r'):(y>0?'d':'u');if(!st.left||st.left.key!==key)on('left',key);st.left={key,d};};
 const hold=dt=>{const b=balls[0],''')
    rep("if(st.cleaning)hold(dt);","if(st.cleaning){hold(dt);if((seekT-=dt)<0){seekT=.25;look();}st.seek=(st.seek||0)+((st.seekTo||0)-(st.seek||0))*Math.min(1,dt*3);if(st.seek>.01&&!st.done)wake=T;}")
    rep("st.cleaning=!!v;","st.cleaning=!!v;st.left=null;st.seek=st.seekTo=0;")
    rep("ov.globalAlpha=1;}}","""if(st.cleaning&&!st.done&&st.left&&st.left.d&&balls[0]){const b=balls[0],[u,v,z]=proj(b.p),R=b.r/z/C.fov[1]*h*.5,cx=u*w,cy=v*h,dx=st.left.d[0],dy=-st.left.d[1];ov.strokeStyle='#ffd27a';ov.lineCap=ov.lineJoin='round';ov.shadowColor='rgba(40,20,0,.7)';ov.shadowBlur=6;ov.lineWidth=5;for(let i=0;i<3;i++){const f=still.matches?i/3:(T*.75+i/3)%1,q=R*(1.14-.44*f),x=cx+dx*q,y=cy+dy*q;ov.globalAlpha=Math.sin(f*Math.PI)*.95;ov.beginPath();ov.moveTo(x+dx*9-dy*13,y+dy*9+dx*13);ov.lineTo(x,y);ov.lineTo(x+dx*9+dy*13,y+dy*9-dx*13);ov.stroke();}ov.shadowBlur=0;}
 ov.globalAlpha=1;}}""")
    return s
