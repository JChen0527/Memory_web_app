import sys; sys.path.insert(0,'/home/user/render'); from scan import *
w,h,spp=map(int,sys.argv[1:4]); s=reset(w,h,spp); R=random.Random(4); q=random.Random(9); WZ=-.17; X=2.45;B=3.1; s.cycles.max_bounces=9
fl=lambda x,y: .022*nz(x,y,1.3,8)+.008*nz(x,y,5.,1)
def gz(x,y): e=max(sst(2.35,3.1,abs(x)),sst(2.9,4.1,y)); return fl(x,y)*(1-e)-.62*e
hold(16); S=scanmat('coast_sand_01',2.3,(1.80,1.62,1.34),.75,1.40,1.,.03,1.,WZ,.40,extra=ripples(6.,.40,(.35,1))); grid('fl',-5,5,-9.5,9,240,360,gz,S)
WM=watermat((.010,.11,.15),(.06,.36,.36),None,.04,3.); grid('ground',-60,60,-9.5,58,60,260,lambda x,y:WZ+.03*math.sin(y*1.1+.7*math.sin(x*.4))*sst(9,14,y),WM,1.6)
RK=scanmat('rock_face_03',2.9,(.92,.98,1.04),.55,1.05,1.05,.13,1.,WZ+.30,.36,over=('coast_land_rocks_01',1.6,(1.,1.05,.8),.24,'noise')); CD_=scanpix('rock_face_03')
def wallp(a,z): # a: angle, 0 = towards the sea
    t=max(0,z)/7.4; r=(1.04-.24*t**2.6)*(1+.12*math.exp(-max(0,z)*1.6)); c,s_=math.sin(a),math.cos(a); led=.045*math.sin(z*4.2+1.6*mn.noise(Vector((c*2,s_*2,3))))+.022*math.sin(z*11+2*mn.noise(Vector((c*3,s_*3,5))))
    r*=1+.17*mn.noise(Vector((c*1.9,s_*1.9,z*.42)))+.09*abs(mn.noise(Vector((c*4.5,s_*4.5,z*1.1))))+.03*mn.noise(Vector((c*13,s_*13,z*3.4)))+led*.35-.075*(float(samp(CD_,np.array(a*1.45),np.array(z/2.9)))-.5)-.05*(float(samp(CD_,np.array(a*.73+.3),np.array(z/5.8+.2)))-.5); return (3.35*r*c,-2.4+6.5*r*s_,z)
def hole(a,z): 
    x=math.sin(a)*3.35; j=.22*mn.noise(Vector((z*.9,a*3,2)))+.07*mn.noise(Vector((z*4,a*9,2))); H=4.5; return math.cos(a)>0 and abs(x-.15)<j+1.95*math.sqrt(max(0,1-(max(0,z-.8)/(H-.8))**2.2)) and z<H
na,nz_=1100,360; v=[wallp(i/na*2*math.pi,-.7+8.1*(j/nz_)) for j in range(nz_+1) for i in range(na)]; f=[(j*na+i,(j+1)*na+i,(j+1)*na+(i+1)%na,j*na+(i+1)%na) for j in range(nz_) for i in range(na) if -.7+8.1*(j+.5)/nz_<6.7 and not hole((i+.5)/na*2*math.pi,-.7+8.1*(j+.5)/nz_)]
o=obj('cave',mesh('cave',v,f,RK,True)); md=o.modifiers.new('s','SOLIDIFY'); md.thickness=.7; md.offset=-1
# roof with a ragged opening the sun falls through
n=300; ro=lambda x,y: 6.9+.35*(float(samp(CD_,np.array(x/2.9),np.array(y/2.9)))-.5)+.38*nz(x,y,.7,3)+.16*abs(nz(x,y,2.1,5))+.05*nz(x,y,6.,5)-.16*max(0,2.6-math.hypot(x-.3,(y-.75)*.9)); op=lambda x,y: math.hypot((x-.30)/1.75,(y-.75)/1.40)<1+.35*nz(x,y,1.2,9)+.12*nz(x,y,4.,9)
v=[(-4.5+9*i/n,-10+15*j/n,ro(-4.5+9*i/n,-10+15*j/n)) for j in range(n+1) for i in range(n+1)]; o=obj('cave',mesh('roof',v,[(k:=j*(n+1)+i,k+1,k+n+2,k+n+1) for j in range(n) for i in range(n) if not op(-4.5+9*(i+.5)/n,-10+15*(j+.5)/n)],RK,True)); md=o.modifiers.new('s','SOLIDIFY'); md.thickness=.75; md.offset=1
RB=sum([model(n_,lambda x:'LOD1' in x,1.15,.28,tint=(.95,.98,1.02),sat=.45,val=.85,wetz=WZ+.22) for n_ in('namaqualand_boulder_03','namaqualand_boulder_04','boulder_01','namaqualand_boulder_05')],[]); sol=[]
for x,y,a in((-2.75,2.7,.62),(2.85,2.4,.70),(-2.95,.5,.5),(2.95,-.5,.5),(-1.9,3.75,.42),(2.0,4.1,.5),(.55,5.6,.38),(-2.9,-1.7,.45)): obj('rk',R.choice(RB),(x,y,-.12+.12*a),(0,0,R.random()*6),(a,a*.9,a*.9)); sol.append([x,y,a*.8])
# hanging greens round the opening, ferns on ledges, shells, a lantern on the rock
STM=flat('stem',(.10,.09,.04)); VN=real_leaf('vine',(.028,.065,.014),(.10,.15,.032),.4); v_,f_=leafblade(.085,.028,.9,.3,4); lfm=mesh('v',v_,f_,VN)
for i in range(64):
    a=q.random()*6.283; x=.35+1.86*math.cos(a)*q.uniform(.98,1.1); y=.75+1.45*math.sin(a)*q.uniform(.98,1.1); L_=q.uniform(.35,2.1); z=ro(x,y)+.1; p=[(x+.05*math.sin(t*1.3+i),y+.05*math.cos(t*1.1+i),z-L_*t/9) for t in range(10)]; tube(p,.006,STM,5).name='v'
    for j in range(int(26*L_)): t=q.uniform(0,9); k_=min(8,int(t)); c=Vector(p[k_]).lerp(Vector(p[k_+1]),t-k_); obj('v',lfm,c,(q.uniform(-.4,.4),q.uniform(.2,1.),q.random()*6.28),q.uniform(.7,1.5))
fe=[plant(R,VN,STM,'fern',.75) for _ in range(3)]
for a,z in((.78,2.1),(-.80,2.8),(1.05,3.4),(-1.12,1.7),(.74,4.2),(-.70,4.3),(1.3,2.),(-1.35,3.1)): x,y,_=wallp(a,z); obj('v',q.choice(fe),(x*.95,(y+2.4)*.95-2.4,z),(0,0,q.random()*6),q.uniform(.7,1.1))
SH=[flat('sh%d'%i,c,.35,0,None,.25,30.) for i,c in enumerate(((.86,.78,.66),(.80,.52,.42),(.90,.86,.80)))]; src=open('/home/user/render/e_reef.py').read(); exec(src[src.index('def spiral('):src.index('shl=[')],globals()); shl=[spiral(SH[0],1.3),spiral(SH[1],1.),fan(SH[1],1.),fan(SH[2],1.2)]; sf=star(flat('star',(.74,.24,.07),.8,0,None,.35,40.))
scatter(q,shl,46,(-2.4,2.4),(-4.5,3.),gz,(.5,1.),lambda x,y:abs(x)>1.5 or y>2.2,.006,'lf',.7); [obj('lf',sf,(x,y,gz(x,y)+.006),(0,0,q.random()*6),1.3) for x,y in((-1.9,1.75),(2.1,.9))]
pb=sum([model(n_,lambda x:'LOD2' in x,1.,.4,sat=.6,val=v_) for n_,v_ in(('stone_01',1.),('rock_07',.9),('namaqualand_boulder_05',1.4))],[]); scatter(q,pb,300,(-2.9,2.9),(-5,3.6),gz,(.01,.05),lambda x,y:abs(x)>1.9 or y>2.5,.0,'lf',3.)
RP=flat('rope',(.42,.32,.19),.9,0,None,.3,20.); BRS=flat('brs',(.50,.34,.12),.35,.8,None,.35,9.)
WL=model('wooden_lantern_01')
def lantern(x,y,z,q_=1.):
    for i_,(m_,dz) in enumerate(zip(WL,(0,0,0))): pass
    group(lambda: lant0(),(x,y,z),.5,q_*.9)
def lant0():
    with D.libraries.load(PHD+'m/wooden_lantern_01/wooden_lantern_01.blend') as (a,b): b.objects=[n_ for n_ in a.objects]
    for x_ in b.objects:
        if x_ and x_.type=='MESH': link(x_)
    blob((0,0,.16),(.03,.03,.06),flat('wax',(.90,.80,.60),.6))
def lantern_old(x,y,z,q_=1.): 
    lathe([(0,0),(.12,0),(.13,.03),(.10,.05)],BRS,28,(x,y,z),(0,0,0),q_); lathe([(.10,.27),(.13,.29),(.06,.37),(.03,.40),(0,.40)],BRS,28,(x,y,z),(0,0,0),q_); [tube([(x+.105*q_*math.cos(a),y+.105*q_*math.sin(a),z+.04*q_),(x+.105*q_*math.cos(a),y+.105*q_*math.sin(a),z+.29*q_)],.007*q_,BRS) for a in(.4,1.97,3.54,5.11)]; tube([(x+.07*q_*math.cos(t*.314),y,z+.40*q_+.09*q_*math.sin(t*.314)) for t in range(11)],.007*q_,BRS); blob((x,y,z+.12*q_),(.035*q_,.035*q_,.06*q_),flat('wax',(.90,.80,.60),.6))
lantern(-2.45,1.75,.42,1.25); obj('rk',RB[1],(-2.55,1.8,.10),(0,0,1.),(.40,.36,.34)); sol.append([-2.5,1.8,.35])
exec(src[src.index('ST_=scanmat'):src.index('STM=flat')],globals()); tw=lambda x,y,r,H,s_: tower('stack',x,y,r,H,s_,ST_,'cliff_side',z0=WZ-.4,foot=.35,taper=.22,tile=5.2,crag=.42,top=.90); tw(-3.2,33,2.5,7.8,3.3); tw(6.8,42,3.3,6.3,12.4)
L=sun((-.16,-.20,-.95),40.,.012,(1.,.88,.68)); sky((.06,.22,.62),(.50,.72,.88),(.97,.96,.94),1.,.52,2.,3.); f=fog((-14,14,-9.5,30,-1,12),.0060,(.90,.97,1.),.6)
fill((0,-6.5,5.4),(0,1.8,1.),(4.,2.),620,(.80,.95,1.)); fill((.2,4.4,2.6),(0,-2.5,.6),(3.,3.6),380,(.72,.94,1.)); fill((.3,.7,6.),(0,.2,0),(2.4,2.2),150,(.92,.97,1.))
bake_env('grotto',w,h,spp,L,1.25,gz,sol,cam=((0,-7.2,4.4),(0,.1,1.0)),fogobj=f,modes=sys.argv[4],ex=.0,extra=dict(box=[-X,X,-2.3,B-.3]))
