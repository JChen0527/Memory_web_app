import sys; sys.path.insert(0,'/home/user/render'); from kit import *
w,h,spp=map(int,sys.argv[1:4]); s=reset(w,h,spp); R=random.Random(12)
def gz(x,y): r=math.hypot(x,y-.4); k=min(1,max(0,(r-1.9)/2.2)); return -.0+k*(.62*mn.noise(Vector((x*.23,y*.23,2)))+.03*max(0,y-4)+.10*abs(x)**1.1*.5)+.045*mn.noise(Vector((x*1.1,y*1.1,5)))+.015*mn.noise(Vector((x*5,y*5,1)))

def snowmat():
    k=N('snow'); k.co=k.n('ShaderNodeNewGeometry').outputs['Position']; n=k.noise(28,8,.75); g=k.noise(170,3,.7)
    return k.surf(k.bsdf(Base_Color=(.86,.89,.93),Roughness=k.ramp(g,[(.5,.7),(.72,.22)]),Subsurface_Weight=.6,Subsurface_Radius=(.10,.16,.24),Subsurface_Scale=.35,Normal=k.bump(k.math('ADD',k.math('MULTIPLY',n,.6),k.math('MULTIPLY',g,.5)),.45,.03)))
S=snowmat(); nx,ny=340,520; v=[(-11+22*i/nx,(yy:=-5.4+40*(j/ny)**1.6),gz(-11+22*i/nx,yy)) for j in range(ny+1) for i in range(nx+1)]; obj('snow',mesh('g',v,[(q:=j*(nx+1)+i,q+1,q+nx+2,q+nx+1) for j in range(ny) for i in range(nx)],S,True))
bark=barkmat(snowy=True); nd=leafmat('needle',(.012,.026,.014),(.03,.05,.022),.25); SW=flat('sw',(.88,.91,.95),.8,0,None,.04); sp=sprays(nd,SW)
T=((-2.45,2.7,.42,6.5),(2.75,4.2,.38,6),(-4.6,6.,.36,5.5),(5.,7.6,.35,5.5),(1.3,10.5,.31,5.5),(-1.6,12.5,.29,6),(3.4,14.5,.29,5),(-3.7,15.5,.3,5),(-6.6,10.5,.34,5),(7,13,.32,5),(.15,20,.27,5.5),(-2.4,22,.27,5),(2.2,25,.28,5),(5.2,21,.3,5),(-5.6,21,.3,5),(-.9,29,.28,5),(8.2,25,.3,5),(-8.4,27,.3,5))
for t in T: pine(R,gz,bark,sp,*t)
for x,y,q in((-1.75,6.2,.95),(3.6,2.4,.8),(-3.9,3.6,1.),(2.1,7.6,1.2),(-3.1,.4,.62)):   # snow-laden saplings
    for i in range(24): z=q*(.12+1.9*i/24); a=i*2.4; obj('b',R.choice(sp),(x,y,gz(x,y)+z),(-.45-.25*R.random(),0,a),q*(.62-.5*i/24))
RM=rockmat((.86,.90,.95),(.03,.032,.036),(.15,.15,.16),.46); rk=[rockmesh(q,RM) for q in range(4)]; sol=[]
for x,y,q in((-1.95,1.0,.32),(2.2,1.55,.52),(3.3,.1,.4),(-3.5,-.9,.5),(1.75,5.8,.65),(-3.0,8,1.),(3.0,9.5,1.2)): obj('rk',R.choice(rk),(x,y,gz(x,y)+q*.16),(R.random()*.4,R.random()*.4,R.random()*6),(q,q*.9,q*.7)); sol.append([x,y,q*.95])
GD=leafmat('st',(.30,.18,.07),(.46,.31,.14),.45); stk=[clump(R,9,.12,.35,.85,.006,GD,.8) for _ in range(5)]
for i in range(230):
    x=R.uniform(-4,4);y=R.uniform(-4.6,9)
    if math.hypot(x,y-.2)<1.7 or mn.noise(Vector((x*.7,y*.7,3)))<.10: continue
    obj('s',R.choice(stk),(x,y,gz(x,y)-.05),(0,0,R.random()*6),R.uniform(.55,1.1))
RB=flat('berry',(.55,.02,.015),.3); 
for cx,cy in((-1.55,2.1),(1.75,2.7)):
    for i in range(9):
        a=R.random()*6.28; p=[(cx,cy,gz(cx,cy))]; 
        for j in range(5): p.append((p[-1][0]+.07*math.cos(a)+R.gauss(0,.02),p[-1][1]+.07*math.sin(a)+R.gauss(0,.02),p[-1][2]+.15))
        tube(p,.007,bark,5); [lathe([(0,-.026),(.018,-.018),(.026,0),(.018,.018),(0,.026)],RB,10,tuple(Vector(q)+Vector((R.gauss(0,.03),R.gauss(0,.03),0)))) for q in p[2:]]
# old split-rail fence disappearing into the woods
WD=barkmat(True,False,(.03,.022,.016),(.20,.14,.09)); P=[(-3.4+1.75*i,8.6+.25*i) for i in range(5)]
for i,(x,y) in enumerate(P):
    tube([(x,y,gz(x,y)-.2),(x+.03,y,gz(x,y)+1.05)],.085,WD)
    if i: a,b=P[i-1],P[i]; [tube([(a[0]-.1,a[1],gz(*a)+z),(b[0]+.1,b[1],gz(*b)+z+.05)],.05,WD) for z in(.42,.82)]
L=sun((-.46,-.66,-.52),23.,.010,(1.,.76,.46)); world((.26,.42,.72),(.90,.84,.74),1.); f=fog((-14,14,-5.3,36,-1,14.5),.014,(1,.90,.74),.74)
bake_env('snow',w,h,spp,L,.42,gz,[[t[0],t[1],t[2]*1.4] for t in T[:5]]+sol[:5],fogobj=f,modes=sys.argv[4],ex=-.1,fstop=2.4)
