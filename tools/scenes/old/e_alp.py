import sys; sys.path.insert(0,'/home/user/render'); from bits2 import *
w,h,spp=map(int,sys.argv[1:4]); s=reset(w,h,spp); R=random.Random(14); q=random.Random(5)
path=lambda y: .55*math.sin(y*.22)+.10*max(0,y-3)*math.sin(y*.12+.4)
def gz(x,y):
    r=math.hypot(x,y-.4); k=sst(1.9,5,r); z=k*(.42*nz(x,y,.22,2)+.05*abs(x)*sst(9,2,y))+.035*nz(x,y,1.1,5)+.012*nz(x,y,4.,1); z+=.055*max(0,min(y,10.5)-4)*sst(4,8,y)*.6-.11*max(0,y-10.5)**1.6*.8; return z+.9*sst(4,11,x)*sst(3,12,y)
k=N('soil'); k.co=k.n('ShaderNodeNewGeometry').outputs['Position']; a=k.noise(1.1,9,.65); b=k.noise(16,8,.75); G0=k.surf(k.bsdf(Base_Color=k.mix(k.ramp(a,[(.30,0),(.52,1)]),k.ramp(b,[(.3,(.07,.045,.022)),(.7,(.20,.14,.075))]),k.ramp(b,[(.3,(.035,.065,.012)),(.7,(.12,.17,.035))])),Roughness=1.,Normal=k.bump(b,.9,.05)))
grid('ground',-24,24,-5.4,30,300,380,gz,G0,1.3)
# peaks with snow, and a sea of cloud in front of them
k=N('peak'); g=k.n('ShaderNodeNewGeometry'); k.co=g.outputs['Position']; sp=k.n('ShaderNodeSeparateXYZ'); k.set(sp.inputs[0],g.outputs['Normal']); ps=k.n('ShaderNodeSeparateXYZ'); k.set(ps.inputs[0],k.co); a=k.noise(.6,9,.7); b=k.noise(3.2,9,.75); sn=k.ramp(k.math('ADD',k.math('ADD',k.math('MULTIPLY',ps.outputs[2],.062),k.math('MULTIPLY',sp.outputs[2],.55)),k.math('MULTIPLY',k.math('SUBTRACT',b,.5),.9)),[(.66,0),(.74,1)]); PKM=k.surf(k.bsdf(Base_Color=k.mix(sn,k.mix(k.ramp(a,[(.35,0),(.65,1)]),(.085,.095,.12),(.23,.225,.23)),(.88,.91,.96)),Roughness=.9,Normal=k.bump(k.math('ADD',a,k.math('MULTIPLY',b,.6)),.9,.35)))
def peaks(x0,x1,y,dp,H,seed,f=.085,tops=(),nx=420):
    def fz(x,yy): 
        t=(yy-y)/dp; e=math.sin(math.pi*min(1,t*.95+.02))**.9; return -6+e*(H*.42+H*.62*(ridged(x*f,yy*f*1.1,seed,7)-.35)+sum(a*math.exp(-((x-c)/wd)**2) for c,wd,a in tops))
    grid('peak',x0,x1,y,y+dp,nx,90,fz,PKM)
peaks(-46,46,41,15,13.,3.3,.075,((-7,6.5,9.5),(9.5,5,5.5),(24,8,6),(-26,8,5)))
CL=N('cloud'); CLM=CL.surf(CL.bsdf(Base_Color=(.66,.69,.75),Roughness=1.,Subsurface_Weight=.0)); cz=lambda x,y: -1.0+1.05*(ridged(x*.07,y*.10,2.2,3)-.5)+1.5*abs(nz(x,y,.33,4))+.65*abs(nz(x,y,.9,6))+.13*abs(nz(x,y,2.6,8)); grid('ground',-60,60,17,50,420,320,cz,CLM)
# flowers in drifts, grass, boulders, a few firs
ST=flat('stem',(.08,.13,.03)); G=leafmat('grass',(.06,.12,.018),(.24,.29,.055),.5); G2=leafmat('gold',(.30,.27,.08),(.50,.42,.15),.5); cl=[clump(R,30,.22,.16,.50,.0062,G,.9) for _ in range(6)]+[clump(R,24,.20,.25,.62,.0045,G2,1.1) for _ in range(2)]
P=[leafmat('p%d'%i,a,b,.5) for i,(a,b) in enumerate((((.26,.12,.60),(.46,.26,.78)),((.70,.22,.46),(.86,.46,.64)),((.86,.84,.80),(.94,.92,.88)),((.86,.56,.05),(.95,.74,.16)),((.16,.24,.70),(.30,.42,.84))))]; YC=flat('yc',(.80,.48,.04),.7)
LU=[lupin(R,ST,P[0],R.uniform(.55,.85)) for _ in range(4)]+[lupin(R,ST,P[1],R.uniform(.5,.75)) for _ in range(3)]; DA=[daisy(R,ST,P[2],YC,.36) for _ in range(4)]; YE=[daisy(R,ST,P[3],YC,.26) for _ in range(3)]; BL=[flower(R,ST,P[4],.30) for _ in range(3)]
wide=lambda x,y,m=1.05: abs(x-path(y))>m+.25*nz(x,y,.9,3) and math.hypot(x*1.1,y-.2)>1.15
scatter(q,cl,7600,(-10,10),(-4.9,19),gz,(.6,1.25),lambda x,y:abs(x)<3+.5*(y+6.3) and wide(x,y,.62),pw=1.25); scatter(q,cl,6500,(-3,3),(-4.6,12),gz,(.18,.44),lambda x,y:not wide(x,y,1.1) and nz(x,y,.7,61)>-.22); scatter(q,DA+YE,420,(-2.4,2.4),(-4.4,11),gz,(.4,.75),lambda x,y:not wide(x,y,1.1) and nz(x,y,.6,71)>.08)
scatter(q,LU,4200,(-10,10),(-3.6,19),gz,(.75,1.3),lambda x,y:abs(x)<3+.45*(y+6.3) and wide(x,y,1.15) and nz(x,y,.33,21)>-.04); scatter(q,DA,3000,(-9,9),(-4.6,16),gz,(.8,1.35),lambda x,y:abs(x)<3+.45*(y+6.3) and wide(x,y,.8) and nz(x,y,.45,33)>.0); scatter(q,YE,2000,(-9,9),(-4.6,17),gz,(.8,1.4),lambda x,y:wide(x,y,1.25) and nz(x,y,.5,45)>.12); scatter(q,BL,1500,(-9,9),(-4.6,14),gz,(.8,1.3),lambda x,y:wide(x,y,1.3) and nz(x,y,.55,57)>.13)
RM=rockmat((.10,.13,.04),(.12,.12,.125),(.42,.41,.40),.70); RB=[rockform(i+40,RM,6,.45,.75) for i in range(4)]; sol=[]
for x,y,a in((2.6,2.9,.62),(3.35,3.7,.95),(-2.9,1.6,.42),(-3.9,5.6,1.1),(4.6,8.4,1.5),(-1.9,8.4,.6),(2.15,-.9,.22),(-6.2,10.5,1.6)): obj('rk',R.choice(RB),(x,y,gz(x,y)+.16*a),(R.uniform(-.2,.2),R.uniform(-.2,.2),R.random()*6),(a,a*.9,a*.9)); sol.append([x,y,a*.9])
bark=barkmat(); nd=leafmat('needle',(.014,.040,.018),(.045,.085,.03),.3); sp_=sprays(nd)
def fir(x,y,H,z=None):
    z=gz(x,y) if z is None else z; c_=tube([(x,y,z-.2),(x,y,z+H*.5),(x,y,z+H*.96)],.05+.018*H,bark); [setattr(p,'radius',r_) for p,r_ in zip(c_.data.splines[0].points,(1,.6,.08))]; n=int(52*H)
    for i in range(n): t=(i/n)**.85; obj('b',q.choice(sp_),(x,y,z+H*(.08+.90*t)),(-.42-.2*q.random()+.5*t,0,i*2.4+q.uniform(-.2,.2)),(H*.27)*(1.06-t)*q.uniform(.85,1.15)+.09)
for x,y,H in((-4.9,8.4,4.6),(-6.4,10.2,5.8),(-7.7,8.2,5.2),(-4.2,11.,4.),(6.4,10.2,4.9),(7.9,11.2,5.8),(-8.8,11.5,6.),(4.6,11.,3.6)): fir(x,y,H)
pb=[rockmesh(i,flat('pb%d'%i,c,.85,0,None,.35,9.)) for i,c in enumerate(((.30,.28,.26),(.46,.43,.38),(.20,.18,.16)))]; scatter(q,pb,230,(-2.2,2.6),(-4.4,13),gz,(.008,.040),lambda x,y:not wide(x,y,1.05),.0,'lf',3.)
def back():
    b_=lambda x,y: gz(x,max(y,-5.4))+.055*max(0,-5.4-y)*.8+.6*nz(x,y,.12,9)*sst(-6,-14,y); background(b_,G0,46,-46,-5.4,24); peaks(-46,46,-56,14,15.,9.3,.075,((8,8,8),(-14,7,7))); 
    [grid('peak',a,a+14,-44,46,60,260,lambda x,y,a=a:-5+13*math.sin(math.pi*min(1,max(0,(x-a)/14)))*(.35+.65*ridged(x*.08,y*.08,a,6)),PKM) for a in(-60,46)]
    far=lambda x,y:math.hypot(x,y)>2.2; scatter(q,cl,9000,(-17,17),(-20,4),b_,(.8,1.7),far); scatter(q,LU,2600,(-16,16),(-18,2),b_,(.9,1.4),lambda x,y:far(x,y) and nz(x,y,.3,21)>.02); scatter(q,DA+YE+BL,2600,(-12,12),(-13,0),b_,(.9,1.5),lambda x,y:far(x,y) and nz(x,y,.45,33)>.0)
    for i in range(34): a=q.uniform(-1.9,1.9); r=q.uniform(11,28); x,y=math.sin(a)*r,-math.cos(a)*r; fir(x,y,q.uniform(4,7.5),b_(x,y))
    for i in range(9): x,y=q.uniform(-10,10),q.uniform(-13,-3.6); a=q.uniform(.4,1.4); obj('rk',q.choice(RB),(x,y,b_(x,y)+.15*a),(0,0,q.random()*6),a)
L=sun((-.44,-.66,-.55),27.,.010,(1.,.83,.60)); sky((.06,.19,.58),(.55,.70,.88),(.98,.97,.96),1.,.50,2.1,11.); f=fog((-60,60,-5.3,56,-4,18),.0022,(.90,.94,1.),.62)
bake_env('alp',w,h,spp,L,.85,gz,sol[:8],fogobj=f,modes=sys.argv[4],ex=-.05)
