# ===== rolling through grass: the ball feels a smoothed ground, and low tufts bend instead of stopping it. Stones, trunks and walls still do =====
def apply(s):
    def rep(a,b,n=1):
        nonlocal s
        assert a in s,a[:80]; s=s.replace(a,b,n)
    a=s.index(" function phys(dt,quiet)"); b=s.index(" /* inside state */",a); p=s[a:b].replace("ground(","turf(")
    s=s[:a]+r''' const TF={};const turf=(x,y)=>{if(!TF[st.mode]||TF[st.mode].e!==E){let h=E.h;if(Math.max(...h.flat())>.001)for(let n=0;n<4;n++)h=h.map((r,j)=>r.map((_,i)=>{let s=0,w=0;for(let a=-1;a<2;a++)for(let b=-1;b<2;b++){const k=(2-Math.abs(a))*(2-Math.abs(b)),q=h[clamp(j+a,0,h.length-1)][clamp(i+b,0,r.length-1)];s+=k*q;w+=k;}return s/w;}));TF[st.mode]={e:E,h};}
  const h=TF[st.mode].h,a=clamp((x+4)/8,0,.999)*40,b=clamp((y+4)/12,0,.999)*40,i=a|0,j=b|0,u=a-i,v=b-j,B=t=>[(1-t)**3/6,(3*t**3-6*t*t+4)/6,(-3*t**3+3*t*t+3*t+1)/6,t**3/6],U=B(u),V2=B(v);let s=0;for(let m=0;m<4;m++)for(let n=0;n<4;n++)s+=V2[m]*U[n]*h[clamp(j+m-1,0,h.length-1)][clamp(i+n-1,0,h[0].length-1)];return s;};
'''+p+s[b:]
    rep("rr={forest:1.5,snow:1.9,city:.42,room:.34,hollow:1.2,","rr={forest:.72,snow:1.35,city:.42,room:.34,hollow:.62,")
    rep("if(!(m[2]>.85&&p[2]-b.r<turf(p[0],p[1])+.10))con(b,m,Math.min(.25,(b.r-d)*.85));","const low=st.mode==='forest'||st.mode==='hollow',ct=p[2]-m[2]*d-turf(p[0],p[1]);if(!(m[2]>.85&&p[2]-b.r<turf(p[0],p[1])+.10)&&!(low&&m[2]>.30&&ct<.34*b.r/.55))con(b,m,Math.min(.25,(b.r-d)*.85));")
    return s
