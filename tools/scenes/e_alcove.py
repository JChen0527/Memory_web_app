import sys; sys.path.insert(0,'/home/user/render'); from scan import *; import bits
w,h,spp=map(int,sys.argv[1:4]); s=reset(w,h,spp); R=random.Random(4); q=random.Random(19); X=2.45;B=3.1; s.cycles.max_bounces=9; sol=[]
gz=lambda x,y: .012*nz(x,y,2.,3)
k=N('slab'); g=k.n('ShaderNodeNewGeometry'); k.co=g.outputs['Position']; vb=k.voro(1.15,'DISTANCE_TO_EDGE'); a=k.noise(1.1,9,.65); b=k.noise(14,8,.75); jo=k.ramp(vb,[(.0,1),(.045,0)]); dr=k.ramp(k.math('ADD',a,k.math('MULTIPLY',jo,.25)),[(.52,0),(.72,.9)]); hold(16); k.co=g.outputs['Position']; mk_=k.ramp(k.noise(.9,4,.5),[(.4,0),(.6,1)]); _sc=grade(k,_two(k,'slate_floor_02','diff',1.8,False,mk_,(1,1,1)),(1.5,1.32,1.16),.80,1.55); _sh=_two(k,'slate_floor_02','disp',1.8,True,mk_,(1,1,1)); FLM=k.surf(k.bsdf(Base_Color=k.mix(dr,_sc,(.52,.31,.165)),Roughness=k.mix(dr,_two(k,'slate_floor_02','rough',1.8,True,mk_,(1,1,1)),(.95,.95,.95)),Normal=k.bump(_sh,1.,.05)))
grid('fl',-3.2,3.2,-9.2,3.6,160,300,gz,FLM)
RK=scanmat('clay_plaster',2.2,(1.85,1.30,1.02),.95,1.45,1.,.02,1.,over=('sandstone_cracks',1.7,(.92,.72,.62),.30,'noise'),extra=lambda k,sp:k.math('MULTIPLY',k.noise(3.2,8,.62),1.1),macro=.6)
rough=lambda u,v,q_: .045*nz(u,v,.9,q_)+.016*nz(u,v,4.,q_)+.007*nz(u,v,13.,q_)
def arch(u,v,u0,v0,hw,hh): # signed distance to an arched niche: bottom v0, half width hw, height hh
    c=v0+hh-hw; d=math.hypot(u-u0,v-c)-hw if v>c else max(abs(u-u0)-hw,v0-v); return d
def wall(P,u0,u1,v0,v1,nu,nv,N_,depth,cut=None): # carved height field: P maps (u,v,inward) to space
    v=[];keep=[]
    for j in range(nv+1):
        for i in range(nu+1):
            u=u0+(u1-u0)*i/nu; z=v0+(v1-v0)*j/nv; d=min([arch(u,z,*n) for n in N_] or [9]); de=rough(u,z,3.)+depth*sst(.012,-.022,d)*(1+.05*nz(u,z,3.,2))-.035*sst(.14,.03,d)*sst(-.01,.03,d); v.append(P(u,z,de)); keep.append(cut is None or cut(u,z)>0)
    f=[]
    for j in range(nv):
        for i in range(nu):
            a=j*(nu+1)+i; ix=(a,a+1,a+nu+2,a+nu+1)
            if all(keep[t] for t in ix): f.append(ix)
    return obj('wall',mesh('wall',v,f,RK,True))
NB=[(x,z,.40,1.02) for z in(1.05,2.55,4.05) for x in(-1.72,-.57,.57,1.72)]; NB=[(x,z,.40,1.02 if z<4 else .95) for x,z,_,_ in NB]
wall(lambda u,z,d:(u,B+d,z),-X-.3,X+.3,-.2,7.2,560,760,NB,.62)
NL=[(y,z,.42,1.05) for z in(1.05,2.55) for y in(-1.55,-.35,.85,2.05)]; wall(lambda u,z,d:(-X-d,u,z),-9.2,B+.3,-.2,7.2,900,560,NL,.55)
DO=(-.55,-.3,1.35,4.35); o=wall(lambda u,z,d:(X+d,u,z),-9.2,B+.3,-.2,7.2,700,460,[],0,lambda u,z:arch(u,z,*DO)); md=o.modifiers.new('s','SOLIDIFY'); md.thickness=.75; md.offset=1
wall(lambda u,z,d:(u,-9.2-d,z),-X-.3,X+.3,-.2,7.2,40,40,[],0)
# roof: palm beams with reed mat and a round light well
BM=scanmat('palm_bark',.6,(.95,.72,.50),1.,1.1,1.,.05); [tube([(-X-.3,y+.02*math.sin(i),6.25+.03*math.sin(i*2)),(0,y,6.28),(X+.3,y+.03*math.cos(i),6.25)],.12,BM) for i,y in enumerate((-8,-6.6,-5.2,-3.8,-2.4,-1.0,.55,1.95,3.0))]
RT=flat('reedmat',(.42,.29,.15),.9,0,None,.5,14.); RW=lambda x,y: math.hypot(x+.15,y+.25)<.78
n=110; v=[(-2.9+5.8*i/n,-9.3+12.8*j/(2*n),6.38+.02*math.sin(i*1.9)) for j in range(2*n+1) for i in range(n+1)]; o=obj('roof',mesh('roof',v,[(t:=j*(n+1)+i,t+1,t+n+2,t+n+1) for j in range(2*n) for i in range(n) if not RW(-2.9+5.8*(i+.5)/n,-9.3+12.8*(j+.5)/(2*n))],RT,True)); md=o.modifiers.new('s','SOLIDIFY'); md.thickness=.14; md.offset=1
# clay jars, bowls, brass lamps, books, dried plants in the niches
CY=[scanmat('clay_plaster',.55,tuple(v_*4.2 for v_ in c),.45,1.1,1.,.006,.6,rough=.62,macro=.5) for i,c in enumerate(((.50,.22,.10),(.66,.44,.26),(.30,.12,.07),(.72,.62,.48),(.10,.24,.27)))]; BRS=flat('brs',(.62,.40,.13),.3,.85,None,.35,9.); STM=flat('stem',(.24,.17,.07)); DRY=real_leaf('dry',(.30,.21,.09),(.50,.37,.19),.3); SG=leafmat('succ',(.16,.26,.13),(.34,.42,.24),.3)
pr=[[(0,0),(.11,0),(.19,.12),(.20,.24),(.13,.38),(.075,.44),(.10,.50),(.085,.50),(.06,.44),(0,.40)],[(0,0),(.09,0),(.17,.08),(.17,.20),(.10,.28),(.12,.31),(.10,.31),(0,.24)],[(0,0),(.07,0),(.13,.18),(.14,.34),(.055,.52),(.05,.64),(.075,.68),(.055,.68),(0,.60)],[(0,0),(.08,.0),(.20,.09),(.24,.16),(.225,.16),(.10,.05),(0,.04)]]
def ring(x,y,z,c,r,h_): lathe([(r*1.004,h_),(r*1.004,h_+.02)],c,40,(x,y,z))
VS={'a':model('brass_vase_01'),'b':model('brass_vase_03'),'c':model('ceramic_vase_01',None,None,tint=(.60,.42,.28),val=1.),'d':model('ceramic_vase_02',None,None,tint=(.82,.68,.50),val=1.),'e':model('ceramic_vase_04',None,None,tint=(.13,.30,.33),val=1.),'f':model('antique_ceramic_vase_01',None,None,tint=(1.,.95,.86))}
PK_={0:'d',1:'c',2:'e',3:'f'}; _jn=[0]
def jarc(x,y,z,k_,c,s_=1.):
    _jn[0]+=1
    if k_==3 or s_>1.4: return lathe(pr[k_],c,64,(x,y,z),(0,0,0),s_)
    key='abcdef'[(_jn[0]*5+k_)%6]; m_=VS[key][0]; hz=max(v.co.z for v in m_.vertices); obj('l',m_,(x,y,z),(0,0,_jn[0]*1.3),s_*{0:.62,1:.52,2:.72}[k_]/hz*(1.0 if k_ else 1.05))
bush=plant(R,DRY,STM,'bush',.8); sw=plant(R,SG,STM,'sword',.55); 
def lamp_(x,y,z,s_=1.):
    group(lampg,(x,y,z),.6,s_*2.6)
def lampg():
    with D.libraries.load(PHD+'m/brass_diya_lantern/brass_diya_lantern.blend') as (a,b): b.objects=[n_ for n_ in a.objects if 'chain' not in n_ and 'connection' not in n_]
    for x_ in b.objects:
        if x_ and x_.type=='MESH': link(x_); x_.location.z-=min(v.co.z for v in x_.data.vertices)*x_.scale.z+x_.location.z
def lamp_old(x,y,z,s_=1.): 
    lathe([(0,0),(.13,0),(.14,.03),(.09,.06),(.05,.06)],BRS,32,(x,y,z),(0,0,0),s_); lathe([(.115,.34),(.13,.36),(.06,.46),(.02,.50),(.02,.54),(0,.55)],BRS,32,(x,y,z),(0,0,0),s_); [tube([(x+.11*s_*math.cos(a*.7854),y+.11*s_*math.sin(a*.7854),z+.05*s_),(x+.125*s_*math.cos(a*.7854+.4),y+.125*s_*math.sin(a*.7854+.4),z+.2*s_),(x+.11*s_*math.cos(a*.7854+.8),y+.11*s_*math.sin(a*.7854+.8),z+.35*s_)],.007*s_,BRS) for a in range(8)]; blob((x,y,z+.14*s_),(.04*s_,.04*s_,.07*s_),flat('wax',(.90,.78,.55),.6))
BK=[flat('bk%d'%i,c,.7,0,None,.3,6.) for i,c in enumerate(((.36,.08,.05),(.10,.17,.24),(.46,.31,.12),(.14,.20,.12),(.55,.46,.32)))]
def books(x,y,z,n_):
    u=x-.26
    for i in range(n_): t=q.uniform(.045,.075); hh=q.uniform(.30,.42); box(u,u+t,y-.12,y+.12,z,z+hh,q.choice(BK)); u+=t+.004
for i,(x,z,_,_) in enumerate(NB):
    y=B+.33; j=(i*7+3)%6
    if j==0: jarc(x-.08,y,z,0,CY[0],1.25); jarc(x+.22,y-.1,z,1,CY[3],.8)
    elif j==1: books(x,y,z,7)
    elif j==2: lamp_(x,y-.05,z,1.25)
    elif j==3: jarc(x,y,z,2,CY[4],1.05); jarc(x+.24,y-.08,z,3,CY[1],.7)
    elif j==4: jarc(x,y,z,1,CY[1],1.15); obj('p',bush,(x,y,z+.28),(0,0,1.),.62)
    else: jarc(x-.16,y,z,1,CY[2],1.1); jarc(x+.18,y,z,0,CY[3],.95)
for i,(y,z,_,_) in enumerate(NL):
    x=-X-.30; [lambda:jarc(x,y,z,0,CY[1],1.2),lambda:lamp_(x,y,z,1.2),lambda:(jarc(x,y-.14,z,1,CY[4],1.),jarc(x,y+.16,z,1,CY[0],.9)),lambda:(jarc(x,y,z,1,CY[2],1.1),obj('p',sw,(x,y,z+.28),(0,0,0),.75))][(i*3+1)%4]()
# floor: big jars in the corners, rug, sand blown in through the door
for x,y,k_,c,s_ in((-2.05,2.68,0,CY[0],1.75),(-1.5,2.8,1,CY[3],1.5),(2.08,2.7,2,CY[2],1.65),(1.62,2.85,1,CY[1],1.25),(-2.2,-3.1,0,CY[1],1.8)): jarc(x,y,0,k_,c,s_); sol.append([x,y,.2*s_])
obj('p',bush,(2.08,2.7,1.05),(0,0,0),1.25)
k=N('rug'); k.co=k.n('ShaderNodeNewGeometry').outputs['Position']; sp_=k.n('ShaderNodeSeparateXYZ'); k.set(sp_.inputs[0],k.co); dm=k.math('ADD',k.math('ABSOLUTE',k.math('SUBTRACT',k.math('FRACT',k.math('MULTIPLY',sp_.outputs[0],1.25)),.5)),k.math('ABSOLUTE',k.math('SUBTRACT',k.math('FRACT',k.math('MULTIPLY',sp_.outputs[1],.9)),.5))); r_=k.n('ShaderNodeValToRGB'); r_.color_ramp.interpolation='CONSTANT'; el=r_.color_ramp.elements; [el.new(.5) for _ in range(4)]
for q_,(p,c) in zip(el,((0,(.70,.52,.30)),(.14,(.42,.075,.045)),(.36,(.06,.15,.18)),(.46,(.70,.52,.30)),(.54,(.42,.075,.045)),(.80,(.50,.20,.06)))): q_.position=p; q_.color=(*c,1)
k.set(r_.inputs[0],dm); fz=_tex(k,'poly_wool_herringbone','disp',.42,True); wn=k.noise(1.4,7,.65); rc=k.mix(k.math('MULTIPLY',wn,.55),r_.outputs[0],(.34,.22,.14)); RUG=k.surf(k.bsdf(Base_Color=k.mix(k.ramp(fz,[(.35,.72),(.62,0)]),rc,(.045,.022,.014)),Roughness=1.,Normal=k.bump(fz,1.,.012))); box(-1.45,1.15,-2.1,1.5,.004,.034,RUG); FR=leafmat('frg',(.70,.58,.40),(.70,.58,.40),.2); [tube([(-1.42+i*.052,y,.03),(-1.42+i*.052+q.gauss(0,.01),y+d*q.uniform(.08,.13),.02)],.006,FR,4) for i in range(50) for y,d in((-2.1,-1),(1.5,1))]
S=scanmat('dense_sand',2.1,(1.50,.90,.60),1.05,1.22,1.,.03,1.,extra=ripples(6.5,.6,(.45,1))); grid('fl',1.2,3.4,-2.4,1.6,90,120,lambda x,y:-.06+.17*sst(1.35,2.7,x+.25*nz(x,y,1.3,4))*sst(-2.3,-1.2,y)*sst(1.5,.5,y),S)
# outside the door: dunes, a butte and a palm
grid('ground',3.0,46,-24,30,260,260,lambda x,y:-.05+sst(5,16,x)*(1.5*abs(math.sin((x+.4*y+2*nz(x,y,.1,2))*.32))+.3*nz(x,y,.3,1)),S); PB=scanmat('palm_bark',.5,(.95,.72,.50),1.,1.2,1.,.05); PL=real_leaf('date',(.035,.062,.026),(.12,.145,.062),.30); palm(R,7.2,1.9,0,4.0,(.4,.2),PB,PL,STM,1.,24,True); palm(R,8.6,-.6,0,5.0,(.3,.2),PB,PL,STM,1.,24,True)
L=sun((-.72,.14,-.55),32.,.010,(1.,.80,.52)); sky((.07,.20,.55),(.72,.70,.66),(.98,.93,.86),1.,.36,1.5,6.)
fill((0,-6.5,5.6),(0,1.5,1.2),(4.5,2.),230,(1,.90,.78)); fill((-.15,-.2,6.1),(0,.4,0),(1.6,1.6),110,(.90,.95,1.)); fill((2.3,-.5,2.4),(-2,.6,1.2),(2.2,3.2),90,(1.,.90,.78))
bake_env('alcove',w,h,spp,L,4.2,gz,sol,cam=((0,-7.2,4.4),(0,.1,1.0)),modes=sys.argv[4],ex=.45,extra=dict(box=[-X,X,-2.3,B-.65]))
