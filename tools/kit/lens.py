# ===== lenses: a wide screen gets its own framing instead of a crop of the tall one =====
# outside: the frame follows the ball up and down, and the ball rolls back until it fits; inside: a longer lens with the cards in a row
def apply(s):
    def rep(a,b,n=1):
        nonlocal s
        assert a in s,a[:80]; s=s.replace(a,b) if n==0 else s.replace(a,b,n)
    rep("if(sa>pa)q.y*=pa/sa;else q.x*=sa/pa;q+=.5;","if(sa>pa)q.y=q.y*pa/sa+ly;else q.x*=sa/pa;q+=.5;")
    rep("uniform sampler2D AMB,SUN,PANO,Z,MAP,MASK,TR,F,NAME;","uniform float ly;uniform sampler2D AMB,SUN,PANO,Z,MAP,MASK,TR,F,NAME;")
    rep("if(sa>pa)n.y*=sa/pa;else n.x*=pa/sa;gl_Position","if(sa>pa)n.y=(n.y+2.*ly)*sa/pa;else n.x*=pa/sa;gl_Position")
    rep("uniform float T,pa;out vec4 col;","uniform float T,pa,ly;out vec4 col;")
    rep("gl.uniform1f(pr.u.pa,PA);","gl.uniform1f(pr.u.pa,PA);gl.uniform1f(pr.u.ly,LY);")
    rep("{pick:sel,pa:PA,","{pick:sel,pa:PA,ly:LY,")
    rep(" const toQ="," let LY=0,LS=0,roll=null,sa0=0;\n const toQ=")
    rep("if(sa>PA)y*=PA/sa;else x*=sa/PA;return","if(sa>PA)y=y*PA/sa+LY;else x*=sa/PA;return")
    rep("if(sa>PA)y/=PA/sa;","if(sa>PA)y=(y-LY)*sa/PA;")
    # the hole works on the screen, so the ball's place and size go through the same frame
    rep("[u,v,z]=proj(b.p),R0=b.r/z/C.fov[1]*1.0;","[u,v,z]=onScreen(b.p),R0=b.r/z/C.fov[1]*Math.max(1,W/H/PA);")
    rep("[u,v,z]=proj(b.p),at=b.p;frame(0);","[u,v,z]=onScreen(b.p),at=b.p;frame(0);")
    rep("R0:b.r/z/C.fov[1],","R0:b.r/z/C.fov[1]*Math.max(1,W/H/PA),")
    rep(" function swallow(i)",""" const onScreen=p=>{const q=proj(p),f=fromQ(q[0],q[1]);return[f[0]/cv.clientWidth,f[1]/cv.clientHeight,q[2]];};
 // how far back the ball has to stand to take up about two thirds of the height of a wide frame
 const standoff=y0=>{const sa=cv.clientWidth/cv.clientHeight,b=balls[0];if(many||!b||sa<1.05)return null;y0=y0??b.p[1];const z=b.r*sa/PA/(.68*C.fov[1]),p=y=>proj([b.p[0],y,ground(b.p[0],y)+b.r])[2];if(p(y0)>=z*.94)return null;let y=y0;const far=(E.box?E.box[3]-b.r:4.4)-.1;while(y<far&&p(y)<z)y+=.05;return y-y0>.15?y:null;};
 function lensOut(dt){const w=cv.clientWidth,h=cv.clientHeight,sa=w/h,b=balls[0];
  if(many||sa<=PA){LY=0;}else if(b&&!P.on){const half=PA/sa/2,q=st.cleaning?proj(b.p)[1]:proj([b.p[0],b.p[1],Math.min(b.p[2],ground(b.p[0],b.p[1])+b.r)])[1],m=.5-half,t=clamp(q-.5-half*.04,-m,m);LY=dt&&!still.matches&&Math.abs(t-LY)>1e-4?(wake=Math.max(wake,T-3),LY+(t-LY)*(1-Math.exp(-dt*4))):t;}
  if(!many&&b&&!st.cleaning&&st.zoom===0&&Math.abs(sa-sa0)>.02){if(sa0){const y=standoff(b.home??b.p[1]);if(y!=null){b.home=b.home??b.p[1];roll={y,t:3,q:[...b.q]};}else if(b.home!=null){roll={y:b.home,t:3,q:[...b.q]};b.home=null;}}sa0=sa;}
  if(drag&&b)b.home=null;if(roll&&b){if(drag||st.cleaning||(roll.t-=dt)<0||Math.abs(roll.y-b.p[1])<.06)roll=null;else if(dt){rest=0;wake=T;b.q=[...roll.q];b.w=[0,0,0];b.v[0]*=.8;b.v[1]+=(clamp((roll.y-b.p[1])*2.2,-3.4,3.4)-b.v[1])*Math.min(1,dt*7);}}}
 function swallow(i)""")
    rep("com(pr);const e=st.mode;bind(pr,{AMB","lensOut(dt);com(pr);const e=st.mode;bind(pr,{AMB")
    rep("make();try{await document.fonts.load('700 60px \"Noto Serif TC\"',balls","make();roll=null;LY=0;sa0=0;{const y=standoff();if(y!=null){const b=balls[0];b.home=b.p[1];b.p[2]+=ground(b.p[0],y)-ground(b.p[0],b.p[1]);b.p[1]=y;}sa0=cv.clientWidth/cv.clientHeight;lensOut(0);}try{await document.fonts.load('700 60px \"Noto Serif TC\"',balls")
    # inside
    rep("s=[(P.x*2-1)*cv.clientWidth/cv.clientHeight*.62,(1-P.y*2)*.62]","s=[(P.x*2-1)*cv.clientWidth/cv.clientHeight*FV(),(1-P.y*2)*FV()]")
    rep(" function camIn(){"," const FV=()=>.62-.25*ease(LS);\n function camIn(){")
    rep("pr.u.fv,.62)","pr.u.fv,FV())",0) if s.count("pr.u.fv,.62)") else None
    rep("d.u.fv,.62)","d.u.fv,FV())") if "d.u.fv,.62)" in s else None
    rep("   const c=camIn(),cen=","   {const t=w/h>1.05?1:0;if(still.matches)LS=t;else if(Math.abs(t-LS)>.002){LS+=(t-LS)*Math.min(1,dt*2.6);wake=T;}}const fv=FV(),aw=w/h,ls=ease(LS);\n   const c=camIn(),cen=")
    rep("home=[0,1,2,3,4,5].map(i=>HM[i]||[0,0,-99,.01]);","nn=MD.length,rw=[.52,.47,.43,.38,.34,.30][nn-1],stp=rw*2.12,fit=Math.min(1,aw*fv*2.5*.94/(stp*(nn-1)/2+rw)),home=[0,1,2,3,4,5].map(i=>{const a=HM[i]||[0,0,-99,.01];if(i>=nn||!ls)return a;const b=[(i-(nn-1)/2)*stp*fit,-.42,-.16,rw*fit];return a.map((x,k)=>x+(b[k]-x)*ls);});")
    rep("Math.min(1.12,(cv.clientWidth/cv.clientHeight*.62*2.35*.93)*Math.hypot(...((MD[i]||MD[0]).asp))/((MD[i]||MD[0]).asp[0]*.86))","Math.min(1.12+.33*ls,(aw*fv*2.35*.93)*Math.hypot(...((MD[i]||MD[0]).asp))/((MD[i]||MD[0]).asp[0]*.86),(fv*2.35*.74)*Math.hypot(...((MD[i]||MD[0]).asp))/((MD[i]||MD[0]).asp[1]*.86))")
    rep("I.born=still.matches?1:0;","I.born=still.matches?1:0;LS=0;")
    return s
