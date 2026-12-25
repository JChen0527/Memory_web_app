import sys; sys.path.insert(0,'/home/user/render')
SRC=open('/home/user/render/e_forest.py').read(); SRC=SRC[:SRC.index('L=sun(')]; exec(SRC,globals()); from bits import *
FOR=[o for o in D.objects if not o.parent]; e_=D.objects.new('forest',None); link(e_); [setattr(o,'parent',e_) for o in FOR]; e_.location=(.2,9.3,-.10); s.cycles.max_bounces=8
q=random.Random(8); X=2.45; B=3.1; fl=lambda x,y: .03*mn.noise(Vector((x*1.4,y*1.4,8)))+.012*mn.noise(Vector((x*6,y*6,1)))
bk=lambda x,y: fl(x,y)+.95*max(0,(math.hypot(x/2.95,(y+2.7)/6.5)**6-.62))
grid('fl',-3.2,3.2,-9,4.6,150,260,lambda x,y: min(.55,bk(x,y)) if y<2.4 or abs(x)>1.35 else fl(x,y)-.05*(y-2.4),G0)
# inside of an ancient trunk: long fibres, folds, moss creeping up from the ground
k=N('heart'); g=k.n('ShaderNodeNewGeometry'); k.co=g.outputs['Position']; m=k.n('ShaderNodeMapping'); k.set(m.inputs[0],k.co); m.inputs['Scale'].default_value=(1,1,.13); a=k.noise(9,10,.72,.7,m.outputs[0]); b=k.noise(34,6,.75,.3,m.outputs[0]); c=k.noise(1.3,7,.65); ps=k.n('ShaderNodeSeparateXYZ'); k.set(ps.inputs[0],k.co)
hh=k.math('ADD',k.math('MULTIPLY',a,.8),k.math('MULTIPLY',b,.35)); col=k.mix(k.ramp(hh,[(.38,0),(.78,1)]),(.075,.040,.022),(.50,.30,.165)); col=k.mix(k.ramp(c,[(.45,0),(.70,.65)]),col,(.17,.11,.075)); mo=k.ramp(k.math('SUBTRACT',k.math('ADD',k.noise(2.4,9,.72),.10),k.math('MULTIPLY',ps.outputs[2],.075)),[(.45,0),(.55,.92)])
HM=k.surf(k.bsdf(Base_Color=k.mix(mo,col,k.mix(k.noise(40,5,.8),(.03,.055,.008),(.13,.18,.03))),Roughness=.93,Normal=k.bump(k.math('ADD',hh,k.math('MULTIPLY',k.math('MULTIPLY',mo,k.noise(70,4,.8)),.5)),1.,.10)))
def wallp(a,z):  # a: angle, 0 = the far end
    t=min(1,max(0,z)/7.6); r=(1-.80*t**3.2)*(1+.20*math.exp(-max(0,z)*2.2)); fo=.085*mn.noise(Vector((math.sin(a)*3.2,math.cos(a)*3.2,z*.16)))+.040*mn.noise(Vector((math.sin(a)*9,math.cos(a)*9,z*.3)))+.012*mn.noise(Vector((math.sin(a)*26,math.cos(a)*26,z*1.1))); r*=1+fo
    return (2.95*r*math.sin(a),-2.7+(6.45*r)*math.cos(a),z)
def opening(a,z): 
    x=math.sin(a)*2.95; j=.16*mn.noise(Vector((z*1.3,a*3,2)))+.05*mn.noise(Vector((z*5,a*9,2))); H=5.35; hw=(1.62+.12*math.sin(z*1.4))*math.sqrt(max(0,1-(max(0,z-1.2)/(H-1.2))**2.3)); return math.cos(a)>0 and abs(x-.10)<hw+j
na,nz=620,190; v=[wallp(i/na*2*math.pi,-.15+7.7*(j/nz)) for j in range(nz+1) for i in range(na)]; f=[]
for j in range(nz):
    for i in range(na):
        if not opening((i+.5)/na*2*math.pi,-.15+7.7*(j+.5)/nz): f.append((j*na+i,(j+1)*na+i,(j+1)*na+(i+1)%na,j*na+(i+1)%na))
o=obj('hollow',mesh('hollow',v,f,HM,True)); md=o.modifiers.new('s','SOLIDIFY'); md.thickness=.42; md.offset=-1
box(-4,4,-10,4,7.5,7.8,HM)
# roots running down the wall and over the floor, thin ones hanging from above
RT=barkmat(False,True,(.03,.018,.010),(.24,.14,.08))
def root(a,z0,r,out,seed):
    p=[]; 
    for t in range(16): u=t/15; z=z0*(1-u)**1.3; x,y,_=wallp(a+.10*math.sin(u*4+seed),z+.02); n=.93-.0*u; k_=max(0,(u-.62)/.38); x2=x*(n-out*k_*.30/2.9)+.05*math.sin(u*9+seed); y2=(y+2.7)*(n-out*k_*.05)-2.7; p.append((x2,y2,max(z,bk(x2,y2)+r*.35)))
    c_=tube(p,r,RT); 
    for i,sp in enumerate(c_.data.splines[0].points): sp.radius=.55+.75*i/15*(1.4-i/15)
for a,z,r,ou in((.62,4.6,.10,1.4),(.80,3.2,.07,1.),(-.62,4.2,.11,1.5),(-.90,3.,.07,1.2),(1.1,3.7,.09,.8),(-1.15,4.1,.10,.9),(1.4,2.6,.08,.7),(-1.42,2.4,.07,.6),(.70,1.8,.05,2.),(-.74,1.7,.05,1.8)): root(a,z,r,ou,a*7)
for i in range(46): x=q.uniform(-2.3,2.3);y=q.uniform(-1.5,3.2);L_=q.uniform(.3,1.5); tube([(x+.05*math.sin(t*1.1+i),y+.05*math.cos(t*.9+i),6.9-(6.9-5.6+L_)*t/9) for t in range(10)],q.uniform(.004,.013),RT,5)
# shelf fungi, ferns, moss, leaves, mushrooms
FG=N('fg'); FG.co=FG.n('ShaderNodeTexCoord').outputs['Object']; ln=FG.n('ShaderNodeVectorMath',operation='LENGTH'); FG.set(ln.inputs[0],FG.co); FGM=FG.surf(FG.bsdf(Base_Color=FG.ramp(FG.math('ADD',ln.outputs['Value'],FG.math('MULTIPLY',FG.noise(9,5),.12)),[(.35,(.20,.09,.035)),(.62,(.46,.22,.07)),(.80,(.24,.10,.04)),(.96,(.80,.66,.44))]),Roughness=.6))
def fungus(a,z,r): x,y,_=wallp(a,z); group(lambda:lathe([(0,-.18),(.5,-.12),(.95,-.02),(1.,.03),(.93,.09),(.5,.17),(0,.24)],FGM,48),(x*.955,(y+2.7)*.965-2.7,z),q.random()*6,r)
for a,z in((.66,1.9),(-.70,2.6),(1.02,2.9),(-1.05,1.6)):
    for i in range(6): fungus(a+q.gauss(0,.035),z+i*.17+q.gauss(0,.03),q.uniform(.12,.25))
MS_=[clump(q,34,.10,.03,.11,.005,leafmat('mo%d'%i,(.05,.09,.012),(.15,.21,.035),.4),.7) for i in range(3)]
sol=[]
for i in range(3600):
    a=q.uniform(-1.9,1.9); rr=1-abs(q.gauss(0,.11)); x=2.72*rr*math.sin(a); y=-2.7+6.0*rr*math.cos(a)
    if mn.noise(Vector((x*1.1,y*1.1,4)))<-.05 or (abs(x)<1.3 and y>2.3): continue
    obj('mo',q.choice(MS_),(x,y,min(.55,bk(x,y))-.01),(0,0,q.random()*6),q.uniform(.7,1.6))
for x,y,z_ in((-2.35,1.9,.75),(2.4,1.75,.8),(-2.55,.5,.6),(2.55,.1,.55),(1.75,3.0,.8),(-1.65,3.15,.75),(2.5,-1.6,.5),(-2.5,-1.9,.55),(-2.0,4.2,1.1),(2.1,4.5,1.1),(.9,5.6,.9),(-.8,6.1,.9)): obj('fe',q.choice(fe),(x,y,(min(.5,bk(x,y)) if y<3.4 else -.1)),(0,0,q.random()*6),z_)
for i in range(1500):
    x=q.uniform(-2.7,2.7);y=-6+9.4*q.random()**.8; 
    if abs(x)<1.5 and q.random()<.45: continue
    obj('lf',q.choice(lf),(x,y,min(.55,bk(x,y))+.012),(q.uniform(-.3,.3),q.uniform(-.3,.3),q.random()*6.28),q.uniform(.7,1.4))
for cx,cy in((-2.02,2.45),(2.15,1.0),(-2.25,-.55)):
    for i in range(8): x=cx+q.gauss(0,.13);y=cy+q.gauss(0,.13);z=q.uniform(.8,1.8); lathe([(.018,0),(.014,.09),(.012,.12)],MS,16,(x,y,bk(x,y)),(0,0,0),z); lathe([(.012,.105),(.055,.10),(.060,.112),(.045,.140),(.0,.155)],MU,24,(x,y,bk(x,y)),(0,0,0),z)
sol=[[-2.0,2.45,.2],[2.15,1.0,.18]]
bpy.context.view_layer.update()
def gz(x,y): return min(.5,bk(x,y)) if y<2.4 else fl(x,y)
L=sun((-.26,-.62,-.62),44.,.012,(1.,.76,.46)); world((.34,.48,.52),(.78,.84,.70),1.); f=fog((-14,14,-8.5,36,-1,14.5),.012,(1,.93,.80),.72)
fill((0,-6.5,5.4),(0,1.8,1.2),(4.,2.),560,(.92,.97,.80)); fill((.1,3.6,3.2),(0,-2.5,.6),(2.8,4.),240,(.95,1.,.80))
bake_env('hollow',w,h,spp,L,2.6,gz,sol,cam=((0,-7.2,4.4),(0,.1,1.0)),fogobj=f,modes=sys.argv[4],ex=.35,extra=dict(box=[-X,X,-2.3,B]))
