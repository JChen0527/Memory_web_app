# ===== cleaning: what is counted as clean is what looks clean =====
def apply(s):
    def rep(a,b,n=1):
        nonlocal s
        assert a in s,a[:80]; s=s.replace(a,b) if n==0 else s.replace(a,b,n)
    # picture and count share one ruler: mask .25 = untouched, .70 = nothing left
    rep("float rm=smoothstep(.28,.72,m+(b.r-.5)*m*(1.-m)*3.);","float mt=clamp((m-.25)/.45,0.,1.),rm=smoothstep(0.,1.,mt+(b.r-.5)*mt*(1.-mt)*2.6);")
    rep("(1.-smoothstep(.28,.72,mp+(wr-.5)*mp*(1.-mp)*2.5))","(1.-wiped(mp,wr))")
    rep("float iron; // set by skin()","float wiped(float m,float n){float t=clamp((m-.25)/.45,0.,1.);return smoothstep(0.,1.,t+(n-.5)*t*(1.-t)*2.5);}\nfloat iron; // set by skin()")
    # done only when no spot is left that can be seen: 98.5% of the ball and no patch more than a fifth covered
    rep(" const progress=()=>",""" const clear=()=>{if(progress()<.985)return false;for(let j=0;j<MH;j+=8)for(let i=0;i<MW;i+=8){let a=0;for(let y=0;y<8;y+=2)for(let x=0;x<8;x+=2)a+=1-clamp((mask[(j+y)*MW+i+x]-.25)/.45);if(a/16*Math.sin((j+4)/MH*Math.PI)>.2)return false;}return true;};
 const progress=()=>""")
    rep("if(!many&&!st.done&&balls[0].age>.05&&progress()>.93)finish();","if(!many&&!st.done&&balls[0].age>.05&&clear())finish();")
    rep("st.done=!!a&&progress()>.93;","st.done=!!a&&clear();")
    assert '>.93' not in s
    # the count follows the finger; the last glowing bits come off a little easier
    rep("(.022+.015*(1-clamp(h.b.age)))","(.022+.015*(1-clamp(h.b.age)))*(1+.8*(st.seek||0))")
    rep("on('rub',Math.min(1,Math.hypot(dx,dy)*30));","on('rub',Math.min(1,Math.hypot(dx,dy)*30));if(!st.done&&Math.abs(T-tellT)>.15){tellT=T;if(balls[0].age>.05&&clear())finish();else on('clean',progress());}")
    rep(" function finish(){"," let tellT=0;function finish(){")
    rep("mask[i]=Math.min(1,mask[i]+dt*.8);","mask[i]=Math.min(1,mask[i]+dt*2.5);")
    rep("get picked(){return sel;},","get picked(){return sel;},unpick(){sel=-1;wake=T;},")
    return s
