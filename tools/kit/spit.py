# ===== taking a ball out: the hole opens and gives it back =====
def apply(s):
    def rep(a,b,n=1):
        nonlocal s
        assert a in s,a[:80]; s=s.replace(a,b,n)
    rep(" const swAt=",""" // the same journey run backwards: scene without the ball, scene with it, and the pieces come together on the way out
 function spit(){const b=balls[0];if(!b||many||still.matches||st.mode==='inside'||SW)return Promise.resolve();mk('hole',VS,HOLE);drag=null;const W=cv.width,H=cv.height,[u,v,z]=proj(b.p),at=b.p;frame(0);const A=grab('a');b.p=[0,0,-99];frame(0);const B=grab('b');b.p=at;parts=[];return new Promise(ok=>{SW={s:0,rev:1,A,B,b0:[(u*2-1)*W/H,1-v*2],R0:b.r/z/C.fov[1],bits:[],ok,hc:[0,.10]};wake=T;});}
 const swAt=""")
    rep("S.s+=dt;const s=S.s,b=swAt(S,s);","S.s+=dt;const q0=S.s,s=S.rev?2.9*(1-ease(clamp((q0-.35)/1.65))):q0,b=swAt(S,s);")
    rep("g:ease(clamp(s/1.25))","g:S.rev?ease(clamp(q0/.55))*(1-ease(clamp((q0-1.45)/.75))):ease(clamp(s/1.25))")
    rep("tm:s,fl}","tm:q0,fl}")
    rep("if(s>=4.6){","if(S.rev?q0>=2.25:s>=4.6){")
    rep("const down=e=>{if(!ready||SW)return;","const down=e=>{if(SW&&SW.rev)SW.s=Math.max(SW.s,1.9);if(!ready||SW)return;")
    rep("finish,swallow,","finish,swallow,spit,")
    return s
