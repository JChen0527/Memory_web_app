import sys; sys.path.insert(0,'/home/user/render'); from kit import *
w,h,spp=map(int,sys.argv[1:4]); s=reset(w,h,spp); R=random.Random(12)
def gz(x,y): r=math.hypot(x,y-.4); k=min(1,max(0,(r-1.9)/2.2)); return k*(.55*mn.noise(Vector((x*.23,y*.23,2)))+.03*max(0,y-4)+.10*abs(x)**1.1*.5)+.05*mn.noise(Vector((x*1.3,y*1.3,5)))+.015*mn.noise(Vector((x*5,y*5,1)))
k=N('floor'); k.co=k.n('ShaderNodeNewGeometry').outputs['Position']; a=k.noise(.9,9,.65); b=k.noise(12,8,.75); mo=k.ramp(a,[(.47,0),(.56,1)]); soil=k.ramp(b,[(.3,(.018,.010,.006)),(.55,(.075,.042,.022)),(.75,(.17,.10,.05))]); ms=k.ramp(k.noise(30,6,.8),[(.3,(.02,.035,.006)),(.7,(.10,.14,.025))]); G0=k.surf(k.bsdf(Base_Color=k.mix(mo,soil,ms),Roughness=1.,Normal=k.bump(k.math('ADD',b,k.noise(60,5,.8)),.9,.05)))
nx,ny=260,420; v=[(-11+22*i/nx,(yy:=-5.4+40*(j/ny)**1.6),gz(-11+22*i/nx,yy)) for j in range(ny+1) for i in range(nx+1)]; obj('ground',mesh('g',v,[(q:=j*(nx+1)+i,q+1,q+nx+2,q+nx+1) for j in range(ny) for i in range(nx)],G0,True))
bark=barkmat(moss=True); nd=leafmat('needle',(.012,.026,.010),(.035,.06,.018),.3); sp=sprays(nd)
T=((-2.35,2.5,.42,7),(2.6,3.6,.40,6.5),(-4.6,5.5,.38,6),(4.9,7.2,.36,6),(1.0,9.5,.33,6),(-1.7,11.5,.31,6),(3.2,13.5,.30,5.5),(-3.6,15,.3,5.5),(-6.6,10,.34,5.5),(6.9,12,.32,5),(.3,18,.3,6),(-2.3,22,.3,5.5),(2.4,24,.3,5.5),(5.2,20,.3,5),(-5.6,21,.3,5),(-.7,29,.3,5),(8.2,24,.3,5),(-8.4,26,.3,5),(4,30,.3,5),(-4,31,.3,5))
for t in T: pine(R,gz,bark,sp,*t)
G=leafmat('grass',(.05,.085,.013),(.16,.19,.035),.5); FM=leafmat('fern',(.05,.10,.018),(.15,.20,.03),.5); ST=flat('stem',(.09,.055,.03)); DR=leafmat('dead',(.13,.055,.02),(.34,.17,.06),.35); YG=leafmat('sap',(.22,.26,.03),(.42,.38,.05),.6)
cl=[clump(R,30,.24,.12,.46,.007,G,.9) for _ in range(8)]; fe=[plant(R,FM,ST,'fern',R.uniform(.7,1.)) for _ in range(5)]; bu=[plant(R,YG,ST,'bush',R.uniform(1.,1.5)) for _ in range(4)]; br=[plant(R,FM,ST,'broad',.42) for _ in range(3)]
def free(x,y,m=.5): return all(math.hypot(x-t[0],y-t[1])>t[2]+m for t in T)
def scat(ms,n,ys,dens,sc,keep=0,seed=1,zo=-.03):
    R=random.Random(seed)
    for _ in range(n):
        x=R.uniform(-7,7); y=ys[0]+(ys[1]-ys[0])*R.random()**1.4
        if mn.noise(Vector((x*.55,y*.55,seed)))<dens or math.hypot(x*.9,y-.3)<keep or (keep>2 and y<-1 and abs(x)<1.5) or not free(x,y,.05): continue
        obj('v',R.choice(ms),(x,y,gz(x,y)+zo),(R.uniform(-.15,.15),R.uniform(-.15,.15),R.random()*6.28),R.uniform(*sc))
scat(cl,3800,(-4.8,16),-.02,(.55,1.15),0,1); scat(cl,900,(-4.6,3),-.3,(.35,.6),0,9)
scat(fe,300,(-4.6,16),.02,(.7,1.2),2.5,2); scat(bu,60,(3.,20),.05,(.8,1.6),3,3); scat(br,170,(-4.5,10),.0,(.5,1.1),2.1,4)
lf=[]
for q in range(5): v_,f_=leafblade(R.uniform(.09,.15),.035,R.uniform(-1.,1.6),R.uniform(-.4,.5),4,Vector((0,0,.012)),0,R.uniform(-.1,.35)); lf.append(mesh('lf',v_,f_,DR))
for i in range(5200):
    x=R.uniform(-6,6);y=-4.8+17*R.random()**1.6; obj('lf',R.choice(lf),(x,y,gz(x,y)+.005),(R.uniform(-.3,.3),R.uniform(-.3,.3),R.random()*6.28),R.uniform(.6,1.3))
RM=rockmat((.05,.08,.014)); rk=[rockmesh(q,RM) for q in range(4)]; sol=[]
for x,y,q in((-1.95,.75,.34),(2.25,1.35,.55),(3.2,.2,.42),(-3.3,-.6,.5),(1.7,5.6,.7),(-3.2,7.5,1.1),(2.9,9.,1.3),(-1.35,3.7,.28),(5.2,3.4,.9),(-5.2,2.6,.8)): obj('rk',R.choice(rk),(x,y,gz(x,y)+q*.18),(R.random(),R.random(),R.random()*6),(q,q*.9,q*.72)); sol.append([x,y,q*.95])
for i in range(90): x=R.uniform(-4,4);y=R.uniform(-4.5,6);q=R.uniform(.02,.07); obj('rk',R.choice(rk),(x,y,gz(x,y)),(R.random()*6,R.random()*6,0),q)
# fallen log across the back
lg=[]; 
for i in range(9): lg.append((-1.2+i*.62,6.9-.16*i,gz(-1.2+i*.62,6.9-.16*i)+.24+.02*math.sin(i)))
tube(lg,.27,bark)
MU=flat('cap',(.46,.16,.05),.35); MS=flat('mst',(.78,.70,.58),.5)
for cx,cy in((-1.75,1.35),(1.62,1.9),(-2.5,.1)):
    for i in range(6): x=cx+R.gauss(0,.13);y=cy+R.gauss(0,.13);q=R.uniform(.5,1.2); lathe([(.018,0),(.014,.09),(.012,.12)],MS,16,(x,y,gz(x,y)),(0,0,0),q); lathe([(.012,.105),(.055,.10),(.060,.112),(.045,.140),(.0,.155)],MU,24,(x,y,gz(x,y)),(0,0,0),q)
L=sun((-.50,-.62,-.60),40.,.012,(1.,.74,.44)); world((.30,.42,.52),(.75,.80,.70),.7); f=fog((-14,14,-5.3,36,-1,14.5),.017,(1,.93,.80),.72)
bake_env('forest',w,h,spp,L,.6,gz,[[t[0],t[1],t[2]*1.45] for t in T[:5]]+sol[:6],fogobj=f,modes=sys.argv[4],ex=.0,fstop=2.2)
