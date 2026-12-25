# ===== one trip through the hole: taken from the room, held open while the scene loads, given back there =====
def apply(s):
    def rep(a,b,n=1):
        nonlocal s
        assert a in s,a[:80]; s=s.replace(a,b,n)
    rep(" function swallow(i){"," function swallow(i,far0){")
    rep("SW={s:0,A,B,b0,R0,bits,ok,hc:[0,.10]};","SW={s:0,A,B,b0,R0,bits,ok,hc:[0,.10],warp:far0?1:0,tm:0,back:()=>balls.forEach((o,j)=>{if(at[j])o.p=at[j];})};")
    rep(" function spit(){const b=balls[0];"," function spit(){const was=SW&&SW.held?SW:null;if(was){SW=null;if(many)was.back();ov&&ov.clearRect(0,0,opt.overlay.width,opt.overlay.height);}const b=balls[0];")
    rep("SW={s:0,rev:1,","SW={s:0,rev:1,join:was?1:0,tm:was?was.tm:0,")
    rep("S.s+=dt;const q0=S.s,","S.s+=S.held?0:dt*(S.warp?1.9:1);S.tm+=dt;const q0=S.s,")
    rep("g:S.rev?ease(clamp(q0/.55))*","g:S.rev?(S.join?1:ease(clamp(q0/.55)))*")
    rep("fl=clamp((s-3.85)/.75);","fl=S.join?(q0<.8?Math.max(.02,q0/.8):0):S.rev||S.warp?0:clamp((s-3.85)/.75);")
    rep("tm:q0,fl}","tm:S.rev||S.warp?S.tm:q0,fl}")
    rep("if(S.rev?q0>=2.25:s>=4.6){","if(S.warp){if(!S.held&&s>=3){S.held=1;S.s=3;S.ok();}}else if(S.rev?q0>=2.25:s>=4.6){")
    rep("if(SW&&SW.rev)SW.s=Math.max(SW.s,1.9);","if(SW&&SW.rev)SW.s=Math.max(SW.s,1.9);if(SW&&SW.warp&&!SW.held)SW.s=Math.max(SW.s,2.8);")
    return s
