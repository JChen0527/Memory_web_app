# ===== hold a ball, then slide: down = nearer, up = farther; any scene can store a pile of balls =====
def apply(s):
    def rep(a,b,n=1):
        nonlocal s
        assert a in s,a[:90]; s=s.replace(a,b) if n==0 else s.replace(a,b,n)
    rep("T-holdT>.28)lift();","T-holdT>.32)slide();")
    rep(" const lift=()=>{",""" const reach=b=>E.box?[E.box[2]+b.r+.05,E.box[3]-b.r-.05]:[-2.5,4.6];
 const slide=()=>{if(st.cleaning)return;const b=drag.b;drag.on=drag.far=true;drag.t=[...b.p];on('hold',b.i);};
 const lift=()=>{""")
    rep("    if(drag.on){const r=ray(...p)","""    if(drag.far){const[a,z]=reach(drag.b),t=drag.t,w=proj(t)[2];t[1]=clamp(t[1]-dy*9,a,z);t[0]=clamp(t[0]+dx*2*C.fov[0]*w*1,-2.2,2.2);t[2]=ground(t[0],t[1])+drag.b.r+.10;rest=0;}
    else if(drag.on){const r=ray(...p)""")
    # let go after a hold: it stays where it was put
    rep("if(drag){const b=drag.b;if(drag.on){","if(drag){const b=drag.b;if(drag.far){b.v=[0,0,0];b.w=[0,0,0];on('put',b.i);}else if(drag.on){")
    rep("B=E.box||[-1.75,1.75,-.7,5.2]","B=E.box||[-1.75,1.75,-2.6,5.2]")
    # piles
    rep("many=mode==='room';const n=many?Math.max(1,","many=!!opt.pile;const n=many?Math.max(1,")
    rep("  if(many)balls=Array","  if(many){balls=Array");rep(".filter(b=>!b.hide);",".filter(b=>!b.hide);if(!balls.length)balls=[{i:0,ghost:1,p:[0,3,.1],v:[0,0,0],w:[0,0,0],r:.001,q:[0,0,0,1],k:0,age:0,air:0,name:''}];}")
    rep("const pickB=(x,y)=>{const d=ray(x,y);let best=1e9,r=null;for(const b of balls){","const pickB=(x,y)=>{const d=ray(x,y);let best=1e9,r=null;for(const b of balls){if(b.ghost)continue;")
    rep("function land(b,j){","function land(b,j){if(b.ghost)return;")
    rep(" const api={"," const api={at:p=>proj(p),")
    rep("room:{soft:0,snow:0,wet:.9,ex:1.1}};","room:{soft:0,snow:0,wet:.9,ex:1.1},hollow:{soft:0,snow:0,wet:0,ex:1.05},shop:{soft:0,snow:0,wet:.5,ex:1.},cabin:{soft:0,snow:0,wet:.45,ex:1.},gray:{soft:0,snow:0,wet:.3,ex:1.}};")
    rep("city:.42,room:.34}","city:.42,room:.34,hollow:1.2,shop:.4,cabin:.42,gray:.42}");rep("city:1.5,room:1.42}","city:1.5,room:1.42,hollow:1.22,shop:1.42,cabin:1.36,gray:1.36}")
    rep("raw<(st.mode==='room'&&rest>1","raw<(many&&rest>1")
    rep("(st.mode==='room'?.72:.9)","(many?.72:.9)")
    return s
