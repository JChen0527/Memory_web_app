import sys; sys.path.insert(0,'/home/user/render'); from scan import *
w,h,spp=map(int,sys.argv[1:4]); s=reset(w,h,spp); R=random.Random(6); q=random.Random(3); WZ=-.42; PX,PY,PA,PB_=-3.1,6.6,3.0,1.9
def dune(x,y,per,seed,am):
    p=(y+.38*x+3.2*nz(x,y,.07,seed)+.6*nz(x,y,.3,seed+3))/per; f=p-math.floor(p); r=f/.72 if f<.72 else (1-f)/.28; r=r**1.25 if f<.72 else r**.9; return am*r*(.55+.9*(nz(math.floor(p)*7.7+x*.05,x*.09,1.,seed)+.5))
def gz(x,y):
    r=math.hypot(x,y-.4); k=sst(2.2,5.5,r); far=sst(5,24,y+abs(x)*.55); z=k*(.16*nz(x,y,.3,2)+.10*abs(x)*sst(6,2,y)*.7)+.02*nz(x,y,1.2,5)
    z+=dune(x,y-8.5,10.5,4.,3.1)*sst(8.,17,y+.18*abs(x))*(.55+.75*far) if y>4 else 0
    d=math.hypot((x-PX)/PA,(y-PY)/PB_); z=z*sst(.9,1.7,d)-.62*(1-sst(.55,1.25,d+.12*nz(x,y,.8,9))); return z
hold(20); S=scanmat('dense_sand',2.1,(1.50,.90,.60),1.05,1.22,1.,.034,1.,WZ,.42,extra=ripples(6.5,.80,(.45,1))); grid('ground',-14,14,-5.4,14,340,360,gz,S); grid('ground',-46,46,14,54,420,300,gz,S); [grid('ground',a,b,-5.4,14,120,120,gz,S) for a,b in((-46,-14),(14,46))]
dc=grid('dcast',-17,17,4.5,19,96,60,lambda x,y:gz(x,y)-.10,S); dc.visible_camera=False
WM=watermat((.018,.10,.10),(.05,.20,.16),None,.03,2.); o=obj('ground',mesh('pool',[(PX+PA*1.25*math.cos(i*.0982),PY+PB_*1.25*math.sin(i*.0982),WZ) for i in range(64)],[tuple(range(64))],WM))
# red buttes, wind-cut boulders
RK=scanmat('cliff_side',6.,(1.05,.94,.88),.92,1.30,1.02,.20,1.); gk=dict(tint=(1.10,.86,.70),sat=1.12,val=.95); L1=lambda x:'LOD1' in x; RB=sum([model(n_,L1,1.15,.28,**gk) for n_ in('namaqualand_boulder_02','namaqualand_boulder_03','namaqualand_boulder_04','boulder_01','namaqualand_boulder_05')],[]); sol=[]
for x,y,a in((2.75,3.5,.8),(3.5,4.7,1.25),(2.15,4.9,.45),(-2.6,2.6,.40),(3.2,.9,.42),(-3.4,.1,.5),(4.6,7.4,1.7),(-6.2,4.2,1.),(2.2,1.9,.17),(-2.1,-1.6,.15)): obj('rk',R.choice(RB),(x,y,gz(x,y)+.22*a),(R.uniform(-.15,.15),R.uniform(-.15,.15),R.random()*6),(a,a*.9,a)); sol.append([x,y,a*.9])
def butte(x,y,r,H,seed,sq=1.):
    n=150;m=90;v=[];f=[];z0=-1.
    for j in range(m+1):
        t=j/m; cliff=1.0+1.15*max(0,1-t/.34)**1.5; led=.05*math.sin(t*46+seed)+.03*math.sin(t*97); rr=r*(cliff-.10*t+led)*(1 if t<.96 else math.sqrt(max(0,1-((t-.96)/.04)**2))*.98+.0)
        for i in range(n): a=i/n*6.2832; c,s_=math.cos(a),math.sin(a); d=rr*(1+.30*mn.noise(Vector((c*1.2+seed,s_*1.2,0)))+.17*(ridged(a*2.2,t*.7,seed,4)-.5)*(1 if t>.2 else t*5)+.03*mn.noise(Vector((c*9,s_*9+seed,t*20)))); v.append((x+c*d*sq,y+s_*d,z0+H*t))
    for j in range(m): f+=[(j*n+i,j*n+(i+1)%n,(j+1)*n+(i+1)%n,(j+1)*n+i) for i in range(n)]
    obj('butte',mesh('butte',v,f,RK,True))
def butte(x,y,r,H,seed,sq=1.): tower('butte',x,y,r,H,seed+.3,RK,'cliff_side',sq,foot=1.25,taper=.12,tile=6.,crag=.34,top=.955,amp=.30)
butte(12.5,40,4.1,12.5,3,1.25); butte(4.6,49,1.9,10.,8); butte(-17,46,4.5,8.8,5,1.4); butte(22,46,4,8,11)
# the pool: date palms, reeds, small green things
STM=flat('stem',(.16,.12,.05)); PB=scanmat('palm_bark',.5,(.95,.72,.50),1.,1.2,1.,.05); PL=real_leaf('date',(.035,.062,.026),(.12,.145,.062),.30)
for x,y,H,l,a in((-4.9,7.9,5.6,(.5,.3),1.15),(-5.7,6.4,4.2,(-.6,.2),1.),(-3.3,9.3,4.8,(.7,.4),1.05),(-2.0,9.0,3.2,(.5,.2),.9),(-6.9,9.2,6.2,(-.3,.5),1.15)): palm(R,x,y,gz(x,y),H,l,PB,PL,STM,a,26,True)
RE=real_leaf('reed',(.06,.095,.025),(.27,.26,.10),.4); re=[clump(R,46,.22,.55,1.45,.0062,RE,.5) for _ in range(6)]; dd=lambda x,y: math.hypot((x-PX)/PA,(y-PY)/PB_)
scatter(q,re,170,(-7.4,1.2),(4.2,9.4),gz,(.5,1.),lambda x,y:.92<dd(x,y)<1.28 and nz(x,y,.9,3)>-.18)
SG=real_leaf('scrub',(.20,.17,.08),(.44,.36,.19),.35); sg=[clump(R,46,.13,.12,.42,.0032,SG,1.4) for _ in range(6)]; bu=leafmodel('wild_rooibos_bush',lambda x:'LOD' not in x and 'geo' not in x.lower(),(1.5,1.25,.8),.8,1.9)
scatter(q,sg,250,(-8,8),(-4.6,13),gz,(.6,1.3),lambda x,y:abs(x)>1.8 and dd(x,y)>1.2 and nz(x,y,.6,13)>.12); scatter(q,bu,40,(-9,9),(-3,15),gz,(.7,1.4),lambda x,y:abs(x)>2.2 and dd(x,y)>1.3 and nz(x,y,.5,23)>.1)
PK=leafmat('pk',(.70,.20,.12),(.85,.42,.16),.5); fl=[flower(R,STM,PK,.30) for _ in range(3)]; scatter(q,fl,60,(-6.5,1),(3.8,9.6),gz,(.7,1.2),lambda x,y:1.0<dd(x,y)<1.7)
pb=sum([model(n_,lambda x:'LOD2' in x,1.,.4,tint=(1.1,.85,.7),val=v_) for n_,v_ in(('stone_01',1.),('rock_07',.9),('namaqualand_boulder_05',1.2))],[]); scatter(q,pb,300,(-5,5),(-4.4,9),gz,(.006,.034),lambda x,y:nz(x,y,.6,31)>.02,.0,'lf',3.)
def back():
    background(gz,S,46,-46,-5.4,46,-5.3); [butte(x,y,r,H,sd,1.2) for x,y,r,H,sd in((-14,-34,4.4,11,31),(16,-30,4,9,33),(3,-42,3.4,12.,37),(-30,-20,4,8,39),(33,-8,4,8.5,41))]
    scatter(q,sg,900,(-20,20),(-22,-4),gz,(.8,1.5),lambda x,y:nz(x,y,.5,13)>.0); scatter(q,bu,120,(-16,16),(-20,-4),gz,(.8,1.7)); scatter(q,pb,500,(-8,8),(-10,-1.5),gz,(.01,.07),name='lf',tilt=3.)
    for i in range(18): x,y=q.uniform(-14,14),q.uniform(-16,-3.6); a=q.uniform(.3,1.5); obj('rk',q.choice(RB),(x,y,gz(x,y)+.2*a),(0,0,q.random()*6),a)
_g=gz
def gz(x,y): 
    return _g(x,y)
def back_g(x,y): return _g(x,y)+(dune(x,-y,9.,14.,2.6)*sst(7,18,-y) if y<-5.4 else 0)
_b=back
def back(): globals().update(gz=back_g); _b()
L=sun((-.62,-.50,-.46),27.,.010,(1.,.78,.50)); sky((.07,.20,.55),(.72,.70,.66),(.98,.93,.86),1.,.36,1.5,6.); f=fog((-60,60,-5.3,56,-2,16),.0024,(1,.88,.72),.65)
bake_env('dune',w,h,spp,L,.62,gz,sol[:8],fogobj=f,modes=sys.argv[4],ex=-.05)
