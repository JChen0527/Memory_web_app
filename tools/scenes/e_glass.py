import sys; sys.path.insert(0,'/home/user/render'); from scan import *
w,h,spp=map(int,sys.argv[1:4]); s=reset(w,h,spp); R=random.Random(4); q=random.Random(29); X=2.45;B=3.1; s.cycles.max_bounces=9; sol=[]
gz=lambda x,y: .008*nz(x,y,2.,3)
k=N('flag'); g=k.n('ShaderNodeNewGeometry'); k.co=g.outputs['Position']; sp=k.n('ShaderNodeSeparateXYZ'); k.set(sp.inputs[0],k.co); vb=k.voro(1.45,'DISTANCE_TO_EDGE'); a=k.noise(1.4,9,.65); b=k.noise(15,8,.75); jo=k.ramp(vb,[(.02,1),(.075,0)]); c_=k.n('ShaderNodeTexVoronoi',feature='F1'); k.set(c_.inputs['Vector'],k.co); c_.inputs['Scale'].default_value=1.45; tn=k.n('ShaderNodeSeparateColor'); k.set(tn.inputs[0],c_.outputs['Color'])
FLM=k.surf(k.bsdf(Base_Color=k.mix(jo,grade(k,k.mix(k.math('MULTIPLY',tn.outputs[0],.9),_tex(k,'rock_face_03','diff',1.9),grade(k,_tex(k,'rock_face_03','diff',2.7,False,.4),(.72,.76,.82))),(1.18,1.26,1.36),.35,1.12),grade(k,_tex(k,'mossy_rock','diff',.8),(.72,.92,.42),1.25,.9)),Roughness=k.math('ADD',.45,k.math('MULTIPLY',b,.5)),Normal=k.bump(k.math('ADD',k.math('MULTIPLY',jo,-1.),k.math('ADD',k.math('MULTIPLY',b,.15),k.math('MULTIPLY',_tex(k,'rock_face_03','disp',1.9,True),.9))),1.,.03))); grid('fl',-3.,3.,-9.2,3.4,140,280,gz,FLM)
hold(16); WD=scanmat('old_wood_floor',1.1,(1.9,1.45,1.05),.9,1.5,1.,.012,1.); PT=scanmat('damaged_plaster',2.6,(1.12,1.18,1.12),.32,1.45,.7,.008,.7,rough=.5,macro=.5); IR=flat('iron',(.045,.06,.055),.5,.4,None,.4,5.); BRK=scanmat('rustic_stone_wall',1.5,(1.05,.98,.92),.75,1.05,1.,.05,1.)
# frame: low stone wall, white painted posts and glazing bars, pitched roof
zl,ze,zr=.95,4.7,7.1
for sd in(-1,1):
    x0,x1=sorted((sd*X,sd*(X+.26))); box(x0,x1,-9.2,B+.26,-.1,zl,BRK); box(sd*(X+.13)-.17,sd*(X+.13)+.17,-9.2,B+.3,zl,zl+.07,PT); xm=sd*(X+.13); box(xm-.09,xm+.09,-9.2,B+.26,ze,ze+.18,PT)
    for i in range(8): y=B+.13-1.76*i; box(xm-.075,xm+.075,y-.075,y+.075,zl,ze,PT); 
    for i in range(22): y=B+.13-.587*i; box(xm-.022,xm+.022,y-.022,y+.022,zl,ze,PT)
    for z in(2.2,3.45): box(xm-.022,xm+.022,-9.2,B+.2,z-.022,z+.022,PT)
    for i in range(22):
        y=B+.13-.587*i; r=.065 if i%3==0 else .026; v=[(xm,y-r,ze+.1),(xm,y+r,ze+.1),(0,y+r,zr),(0,y-r,zr),(xm,y-r,ze+.1-2.4*r),(xm,y+r,ze+.1-2.4*r),(0,y+r,zr-2.4*r),(0,y-r,zr-2.4*r)]; obj('bar',mesh('bar',v,[(0,1,2,3),(4,7,6,5),(0,4,5,1),(1,5,6,2),(2,6,7,3),(3,7,4,0)],PT))
    for t in(.33,.66): x=xm*(1-t); z=ze+.1+(zr-ze-.1)*t; box(x-.03,x+.03,-9.2,B+.2,z-.05,z,PT)
box(-.07,.07,-9.2,B+.26,zr-.16,zr+.04,PT); box(-X-.26,X+.26,B,B+.26,-.1,zl,BRK); box(-X-.3,X+.3,B-.04,B+.3,zl,zl+.07,PT); box(-X-.2,X+.2,B+.06,B+.20,ze,ze+.18,PT)
gh=lambda x: ze+.1+(zr-ze-.1)*(1-abs(x)/(X+.13))
for i in range(11): x=-X-.13+(2*X+.26)*i/10; r=.06 if i in(0,3,7,10) else .024; box(x-r,x+r,B+.13-r,B+.13+r,zl,gh(x),PT)
for z in(2.2,3.45): box(-X-.1,X+.1,B+.10,B+.16,z-.024,z+.024,PT)
box(-X-.3,X+.3,-9.5,-9.2,-.1,7.2,PT)
# benches with pots
CP=[model('planter_pot_clay',None,None,tint=t_,sat=s_,val=v_)[0] for t_,s_,v_ in(((1,1,1),1.,1.),((1.05,1.,.95),.85,1.25),((1.,1.05,1.05),.25,1.35),((.72,.95,1.),.35,.75))]; CZ=max(v.co.z for v in CP[0].vertices); TER=[0,1,2,3]; ST=flat('st',(.10,.13,.035)); LM=[real_leaf('l%d'%i,tuple(v_*.62 for v_ in a),tuple(v_*.62 for v_ in b),t*.85) for i,(a,b,t) in enumerate((((.035,.10,.018),(.11,.22,.035),.45),((.13,.22,.03),(.30,.36,.06),.5),((.03,.085,.04),(.08,.17,.07),.35),((.16,.22,.17),(.32,.38,.30),.3)))]
fe_=leafmodel('fern_02',q=1.05); ca_=leafmodel('calathea_orbifolia_01',q=1.7); pw_=leafmodel('periwinkle_plant',lambda x:'LOD1' in x and x[17:19] in('01','02','03'),q=2.5); ne_=leafmodel('nettle_plant',lambda x:'LOD1' in x and 'tall' in x,q=1.5); PL=[ca_[0],fe_[1],plant(R,LM[2],ST,'sword',.8),pw_[0],ne_[0],fe_[2],ca_[2]]
PM=[leafmat('p%d'%i,a,b,.5) for i,(a,b) in enumerate((((.26,.12,.60),(.46,.26,.78)),((.70,.22,.46),(.86,.46,.64)),((.86,.84,.80),(.94,.92,.88)),((.86,.50,.05),(.95,.72,.16))))]; YC=flat('yc',(.80,.48,.04),.7); FL=[lupin(R,ST,PM[0],.7),lupin(R,ST,PM[1],.65),daisy(R,ST,PM[2],YC,.42),daisy(R,ST,PM[3],YC,.38),flower(R,ST,PM[1],.5)]
SOI=flat('soi',(.055,.035,.022),1.,0,None,.5,30.)
def pot(x,y,z,s_,m,p,ps,fl=None):
    obj('l',CP[m],(x,y,z),(0,0,R.random()*6),s_*.285/CZ); lathe([(0,.235),(.135,.235)],SOI,24,(x,y,z),(0,0,0),s_); obj('p',p,(x,y,z+.24*s_),(0,0,R.random()*6),ps)
    if fl: [obj('p',fl,(x+q.gauss(0,.05),y+q.gauss(0,.05),z+.24*s_),(0,0,R.random()*6),ps*q.uniform(.8,1.1)) for _ in range(3)]
def bench(x0,x1,y0,y1,z):
    n=int(max(1,round((x1-x0)/.14))); [box(x0+(x1-x0)*i/n+.006,x0+(x1-x0)*(i+1)/n-.006,y0,y1,z-.04,z,WD) for i in range(n)]
    for x in(x0+.06,x1-.06):
        for y in(y0+.08,(y0+y1)/2,y1-.08): box(x-.035,x+.035,y-.035,y+.035,0,z-.04,WD)
    box(x0+.02,x1-.02,y0+.05,y1-.05,.26,.30,WD)
bench(-X,-X+.55,-2.6,B-.02,.92); bench(X-.55,X,-2.6,B-.02,.92); bench(-X+.56,X-.56,B-.55,B-.02,.92)
i=0
for sd in(-1,1):
    for j in range(9): y=-2.3+j*.62; pot(sd*(X-.26)+q.uniform(-.06,.06),y,.92,q.uniform(.75,1.12),TER[(i*3)%4],PL[(i*5+j)%7],q.uniform(.55,.85),FL[(i+j)%5] if (i+j)%2 else None); i+=1
    for j in range(7): y=-2.2+j*.75; pot(sd*(X-.27),y,.30,.85,TER[(j+1)%4],PL[(j*3+1)%7],.38)
for j in range(6): pot(-1.55+j*.62,B-.30,.92,q.uniform(.8,1.15),TER[(j*3+1)%4],PL[(j*2+3)%7],q.uniform(.6,.9),FL[j%5] if j!=2 else None)
for x,y,s_,p,ps in((-1.55,2.2,1.7,2,1.35),(1.55,2.25,1.8,0,1.25)): pot(x,y,0,s_,TER[1 if x<0 else 2],PL[p],ps); sol.append([x,y,.3])
sol+=[[sd*(X-.28),y,.4] for sd in(-1,1) for y in(-1.8,-.8,.2,1.2)]
# hanging baskets, climbing vine along the roof, watering can, string lights
RP=flat('rope',(.42,.32,.19),.9,0,None,.3,20.); VN=real_leaf('ivy',(.030,.072,.016),(.095,.15,.032),.4); v_,f_=leafblade(.11,.045,.8,.25,4); iv=mesh('v',v_,f_,VN)
def strand(p,n_,sp_=.06): 
    for _ in range(n_): t=q.uniform(0,len(p)-1.001); a=int(t); c=Vector(p[a]).lerp(Vector(p[a+1]),t-a); obj('iv',iv,c+Vector((q.gauss(0,sp_),q.gauss(0,sp_),q.gauss(0,sp_))),(q.uniform(-.6,.6),q.uniform(-.2,1.1),q.random()*6.28),q.uniform(.6,1.35))
for x,y,z in((-1.45,1.6,4.0),(1.5,.9,4.2),(-1.6,-.9,4.3),(1.35,2.5,3.7)):
    lathe([(0,-.20),(.12,-.17),(.21,-.05),(.23,.04),(.21,.04),(0,.0)],RP,36,(x,y,z)); [tube([(x+.22*math.cos(a),y+.22*math.sin(a),z+.04),(x,y,z+.85),(x,y,gh(x)-.1)],.006,RP) for a in(0,2.09,4.19)]; obj('p',PL[1],(x,y,z),(0,0,R.random()*6),.75)
    for i in range(11): a=i*.571; L_=q.uniform(.3,1.0); p=[(x+(.2+.10*math.sin(t*.6))*math.cos(a),y+(.2+.10*math.sin(t*.6))*math.sin(a),z+.03-L_*t/6) for t in range(7)]; tube(p,.005,ST,4).name='v'; strand(p,int(22*L_),.03)
for sd,i0 in((-1,0),(1,3),(-1,5)):
    y0=B-.2-i0*.587*1.0; p=[(sd*(X-.02),y0,.95+t*.42) for t in range(9)]+[(sd*(X-.02)*(1-t/9),y0-.12*t,ze+.02+(zr-ze-.25)*t/9) for t in range(1,9)]; tube(p,.02,WD); strand(p,520,.11)
p=[(x,B-.05,ze-.05+.05*math.sin(x*3)) for x in[-X+i*.35 for i in range(15)]]; tube(p,.016,WD); strand(p,520,.13)
BLB=N('blb'); e=BLB.n('ShaderNodeEmission'); e.inputs[0].default_value=(1,.70,.36,1); e.inputs[1].default_value=1.6; BLM=BLB.surf(e.outputs[0])
for y0,y1 in((2.6,.2),(.2,-2.4)): p=[(-X+2*X*t/20,y0+(y1-y0)*t/20,4.75-.55*math.sin(math.pi*t/20)) for t in range(21)]; tube(p,.007,IR); [blob((a,b_,c-.05),(.030,.030,.042),BLM,12) for a,b_,c in p[1:-1:2]]
CAN=flat('can',(.20,.34,.31),.45,.4,None,.4,5.); lathe([(0,0),(.15,0),(.15,.27),(.13,.30),(0,.30)],CAN,36,(1.75,-1.75,0)); tube([(1.62,-1.78,.07),(1.40,-1.85,.22),(1.30,-1.88,.40)],.022,CAN); tube([(1.75+.16*math.cos(t*.35-.4),-1.75,.20+.20*math.sin(t*.35-.4)) for t in range(10)],.012,CAN); sol.append([1.75,-1.75,.16])
# outside: the meadow, firs and peaks
src=open('/home/user/render/e_alp.py').read(); exec(src[src.index('def mistmat('):src.index('# flowers in drifts')],globals()); G=real_leaf('grass',(.040,.075,.014),(.17,.19,.045),.42); cl=[clump(R,40,.22,.16,.50,.0042,G,.95) for _ in range(6)]; GR=flat('gr',(.07,.10,.028),.95,0,None,.4,2.)
out_=lambda x,y: -.12+.25*nz(x,y,.2,2)-.09*max(0,y-12)**1.55*.7; grid('ground',-30,30,B+.3,26,120,120,out_,GR); [grid('ground',a,b,-14,B+.3,60,80,out_,GR) for a,b in((-30,-X-.28),(X+.28,30))]
scatter(q,cl,2600,(-9,9),(3.7,15),out_,(.8,1.4)); scatter(q,FL,900,(-8,8),(3.7,14),out_,(.9,1.4),lambda x,y:nz(x,y,.4,3)>-.05); scatter(q,cl,900,(-9,-2.9),(-4,3.6),out_,(.9,1.5)); scatter(q,cl,900,(2.9,9),(-4,3.6),out_,(.9,1.5))
exec(src[src.index('FT=leafmodel('):src.index('for x,y,H in((-4.9')],globals()); [fir(x,y,H,out_(x,y)) for x,y,H in((-5.6,10,5.),(-7.6,12,6.),(6.,11.,5.2),(8.4,9.5,6.),(-7.5,2.5,6),(8,1.5,6.5))]
L=sun((-.46,-.52,-.66),30.,.010,(1.,.86,.64)); sky((.06,.19,.58),(.55,.70,.88),(.98,.97,.96),1.,.50,2.1,11.)
fill((0,-6.5,5.6),(0,1.5,1.2),(4.5,2.),110,(.98,1.,.94))
bake_env('glass',w,h,spp,L,1.05,gz,sol,cam=((0,-7.2,4.4),(0,.1,1.0)),modes=sys.argv[4],ex=.0,extra=dict(box=[-X+.58,X-.58,-2.3,B-.6]))
