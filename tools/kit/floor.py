# ===== the floor in front: in the collection rooms balls may roll up to the edge of the controls, and stay inside the picture on both sides =====
def apply(s):
    def rep(a,b,n=1):
        nonlocal s
        assert a in s,a[:80]; s=s.replace(a,b,n)
    rep(" function phys(dt,quiet){const B=E.box||[-1.75,1.75,-2.6,5.2],",r''' let edgeAt={};const nearY=()=>{const w=cv.clientWidth,h=cv.clientHeight,f=opt.floor??92;if(edgeAt.e===E&&edgeAt.w===w&&edgeAt.h===h&&edgeAt.f===f)return edgeAt.y;let y=E.box[2];while(y>-3.7){const q=proj([0,y+.12,.05]);if(fromQ(q[0],q[1])[1]>h-f)break;y-=.05;}edgeAt={e:E,w,h,f,y};return y;};let edgeNow=0,edgeEnv=null;const edgeY=dt=>{const y=nearY();if(edgeEnv!==E||y<edgeNow){edgeEnv=E;edgeNow=y;}else edgeNow=Math.min(y,edgeNow+dt*1.5);if(y-edgeNow>.001)rest=0;return edgeNow;};
 const sideX=(y,r)=>{const z=proj([0,y,r])[2],sa=cv.clientWidth/cv.clientHeight;return z*C.fov[0]*Math.min(1,sa/PA)-r*.8;};
 function phys(dt,quiet){const B=E.box?(many?[E.box[0],E.box[1],edgeY(dt),E.box[3]]:E.box):[-1.75,1.75,-2.6,5.2],''')
    rep("const bx=E.box?B[1]-b.r:","const bx=E.box?(many?Math.min(B[1]-b.r,sideX(b.p[1],b.r)):B[1]-b.r):")
    rep("const reach=b=>E.box?[E.box[2]+b.r+.05,","const reach=b=>E.box?[(many?nearY():E.box[2])+b.r+.05,")
    rep('const api={','const api={floor(v){if(opt.floor===v)return;opt.floor=v;rest=0;wake=T;},')
    return s
