import sys; sys.path.insert(0,'/home/user/render'); from kit import *; from bits import *
w,h,spp=map(int,sys.argv[1:4]); s=reset(w,h,spp); R=random.Random(12); load(globals()); sol=[]
SEA=-.30
def gz(x,y): r=math.hypot(x,y-.4); k=min(1,max(0,(r-1.7)/2.)); return k*(.16*mn.noise(Vector((x*.5,y*.5,2)))+.045*max(0,abs(x)-2.2)**1.3)*(1 if y<3 else max(.15,1-(y-3)*.4))+.012*mn.noise(Vector((x*2.1,y*2.1,5)))-.105*max(0,y-3.0)+(.10*max(0,-3.2-y))
# sand, darker and shiny where the water has just been
k=N('sand'); k.co=k.n('ShaderNodeNewGeometry').outputs['Position']; sp_=k.n('ShaderNodeSeparateXYZ'); k.set(sp_.inputs[0],k.co); a=k.noise(1.2,8,.65); b=k.noise(85,5,.8); c=k.noise(9,7,.7)
wet=k.ramp(k.math('ADD',k.math('MULTIPLY',sp_.outputs[2],-1.),k.math('MULTIPLY',a,.10)),[(.13,0),(.20,1)]); dry=k.mix(k.math('MULTIPLY',b,.8),k.mix(a,(.40,.29,.17),(.52,.40,.25)),(.62,.50,.34)); col=k.mix(k.ramp(b,[(.70,0),(.80,.6)]),dry,(.10,.08,.06))
SAND=k.surf(k.bsdf(Base_Color=k.mix(wet,col,(.105,.075,.048)),Roughness=k.math('SUBTRACT',.95,k.math('MULTIPLY',wet,.78)),Normal=k.bump(k.math('ADD',k.math('MULTIPLY',c,.7),k.math('MULTIPLY',b,.25)),.55,.03)))
grid('sand',-13,13,-5.4,12,300,300,gz,SAND)
# sea: rolling swell, breaking near the beach
shore=lambda x:5.75+.42*math.sin(x*.55+.6)+.22*mn.noise(Vector((x*.9,3,0)))
def wz(x,y):
    d=y-shore(x); z=SEA+.02+.035*mn.noise(Vector((x*.7,y*1.1,7)))
    for y0,am in((2.3,.13),(5.4,.26),(9.6,.24),(14.5,.22),(20,.25)): u=(d-y0-.5*mn.noise(Vector((x*.25,y0,1)))); z+=am*(.55+.9*(mn.noise(Vector((x*.35,y0*3,4)))+.35))*(math.exp(-(u/.42)**2) if u<0 else math.exp(-(u/1.25)**2))
    return z+.08*min(1,max(0,d/12))*mn.noise(Vector((x*.4,y*.55,1)))
def foam(x,y):
    d=y-shore(x); n=mn.noise(Vector((x*2.6,y*2.6,2)))+.6*mn.noise(Vector((x*7,y*7,5))); f=0
    f=max(f,1.25-abs(d-.10)*4.2+n*.9 if d>-.2 else 0, .62-abs(d-1.1)*.9+n*1.5)
    for y0 in(2.3,5.4,9.6,14.5): u=d-y0-.5*mn.noise(Vector((x*.25,y0,1))); g_=mn.noise(Vector((x*.35,y0*3,4)))+.28; f=max(f,(1.15-abs(u+.42)*1.5)*min(1,max(0,g_*2.4))+n*.75 if g_>0 else 0)
    return min(1,max(0,f))
nx,ny=420,420; v=[(-46+92*(i/nx),(yy:=4.6+56*(j/ny)**2.1),wz(-46+92*i/nx,yy)) for j in range(ny+1) for i in range(nx+1)]
v=[((x*(.16+.84*min(1,(y-4.6)/40)) if 1 else x),y,0) for x,y,_ in v]; v=[(x,y,wz(x,y)) for x,y,_ in v]; me=mesh('sea',v,[(q:=j*(nx+1)+i,q+1,q+nx+2,q+nx+1) for j in range(ny) for i in range(nx)],None,True)
at=me.attributes.new('foam','FLOAT','POINT'); at.data.foreach_set('value',[foam(x,y) for x,y,_ in v]); dp=me.attributes.new('deep','FLOAT','POINT'); dp.data.foreach_set('value',[min(1,max(0,(y-shore(x))/13)) for x,y,_ in v])
k=N('water'); k.co=k.n('ShaderNodeNewGeometry').outputs['Position']; A1=k.n('ShaderNodeAttribute',attribute_name='foam'); A2=k.n('ShaderNodeAttribute',attribute_name='deep'); m=k.n('ShaderNodeMapping'); k.set(m.inputs[0],k.co); m.inputs['Scale'].default_value=(.6,1.5,1); r1=k.noise(3.,9,.62,.4,m.outputs[0]); fn=k.noise(13,9,.75); f_=k.ramp(k.math('ADD',k.math('MULTIPLY',A1.outputs['Fac'],.75),k.math('MULTIPLY',k.math('SUBTRACT',fn,.5),1.1)),[(.34,0),(.52,1)])
wc=k.ramp(A2.outputs['Fac'],[(0,(.17,.155,.10)),(.10,(.085,.17,.145)),(.35,(.022,.115,.125)),(1,(.010,.055,.085))]); WB=k.bsdf(Base_Color=wc,Roughness=.10,IOR=1.33,Normal=k.bump(r1,.55,.16)); WF=k.bsdf(Base_Color=(.86,.88,.88),Roughness=.8,Normal=k.bump(fn,.6,.05)); x=k.n('ShaderNodeMixShader'); k.set(x.inputs[0],f_); k.t.links.new(WB.outputs[0],x.inputs[1]); k.t.links.new(WF.outputs[0],x.inputs[2]); me.materials.append(k.surf(x)); obj('sea',me)
# far headland with a small lighthouse, and a breakwater of concrete tetrapods
HL=rockmat((.045,.085,.035),(.05,.06,.055),(.15,.15,.12),.38); HF=flat('hf',(.13,.20,.23),1.,0,None,.25,.2)
ridge(-34,-3.4,47,6.2,3.,HL,10,-.4,.09); ridge(-40,30,57,4.6,9.,HF,3,-.4,.06)
for q in(0,):
    W1=flat('lh',(.80,.78,.72),.6,0,None,.18,1.); group(lambda:(lathe([(0,0),(.55,0),(.42,2.6),(.60,2.62),(.60,2.8),(.34,2.8),(.34,3.3),(.42,3.32),(0,3.75)],W1,40),lathe([(.43,2.62),(.61,2.62),(.61,2.81),(.43,2.81)],RED,40),lathe([(.43,3.3),(.20,3.62),(0,3.8)],RED,40)),(6.1,35,1.1),0,1.35)
CN=flat('tet',(.40,.385,.35),.95,0,None,.55,1.3); ds=[Vector(p).normalized() for p in((0,0,1),(.94,0,-.33),(-.47,.82,-.33),(-.47,-.82,-.33))]; tv=[];tf=[]
for d_ in ds:
    u=d_.orthogonal().normalized(); t_=d_.cross(u); b=len(tv)
    for (ln,rr) in((0,.40),(.95,.27),(1.02,.22),(1.02,0)): tv+=[tuple(d_*ln+(u*math.cos(a*.3927)+t_*math.sin(a*.3927))*rr) for a in range(16)]
    tf+=[(b+j*16+i,b+j*16+(i+1)%16,b+(j+1)*16+(i+1)%16,b+(j+1)*16+i) for j in range(3) for i in range(16)]
TM=mesh('tet',tv,tf,CN); RQ=random.Random(4)
for i in range(120):
    t=(i/120); y=11.5+23*t; x=4.0+1.9*t+RQ.gauss(0,.65); obj('tet',TM,(x,y,RQ.uniform(-.35,.75)),(RQ.random()*6,RQ.random()*6,RQ.random()*6),RQ.uniform(.62,.82))
box(5.2,9.,12,36,-.4,.95,CN)
# old painted sampan pulled up on the sand
def hull():
    n=30;prof=[]; vs=[];fs=[];mi=[]
    for i in range(n+1):
        t=i/n; bw=.62*math.sin(math.pi*min(1,.18+t*.80))**.55*(1 if t<.8 else 1-((t-.8)/.2)**2*.80); sh=.52+.42*max(0,(t-.45)/.55)**2+.12*max(0,(.25-t)/.25)**2; kz=.0+.30*max(0,(t-.7)/.3)**2; X=-1.7+3.5*t
        sec=[(0,kz),(bw*.55,kz+.02),(bw*.82,kz+.16),(bw*.95,sh-.17),(bw*.965,sh-.12),(bw,sh),(bw+.035,sh),(bw+.035,sh+.05),(bw-.06,sh+.05),(bw-.08,sh-.02),(bw*.74,kz+.20),(0,kz+.17)]
        for sg in(1,-1): vs+=[(X,sg*a,b) for a,b in sec]
    m=12; mats=[3,0,0,1,2,2,2,2,3,3,3]
    for i in range(n):
        for sgn in(0,1):
            for j in range(m-1): a=i*2*m+sgn*m+j; q=(a,a+1,a+1+2*m,a+2*m); fs.append(q if sgn==0 else q[::-1]); mi.append(mats[j])
    for i in(0,n): fs.append([i*2*m+j for j in range(8)]+[i*2*m+m+j for j in range(7,-1,-1)]); mi.append(0)
    me=mesh('hull',vs,fs)
    for q in(flat('hb',(.055,.20,.34),.5,0,None,.55,3.),flat('hr',(.50,.05,.03),.5,0,None,.45,4.),flat('hw',(.70,.66,.56),.55,0,None,.35,3.),flat('hi',(.26,.17,.09),.8,0,None,.5,4.)): me.materials.append(q)
    me.polygons.foreach_set('material_index',mi); obj('hull',me)
    for X in(-.95,.05,.85): box(X-.10,X+.10,-.60,.60,.40,.44,WOOD)
    tube([(-1.5,.2,.62),(1.5,-.45,.66)],.022,WOOD); box(1.35,1.95,-.50,-.40,.60,.63,WOOD)
    text('滿福',(1.02,-.638,.66),(math.pi/2,0,.0),.20,CRM,SF,.003)
group(hull,(-2.55,3.75,gz(-2.5,3.7)-.03),.62,1.12,(.13,-.02)); sol+=[[-3.1,3.3,.7],[-2.35,3.95,.66],[-1.65,4.55,.5]]
# floats, net, rope, driftwood
OR=flat('or',(.78,.20,.03),.45,0,None,.35,5.); GL_=N('gl'); GLS=GL_.surf(GL_.bsdf(Base_Color=(.35,.75,.60),Roughness=.05,Transmission_Weight=1.,IOR=1.45))
for x,y,q,m_ in((-1.72,2.75,.17,OR),(-1.98,2.42,.15,OR),(-2.32,2.62,.16,OR),(-2.05,2.80,.14,GLS),(2.05,2.95,.17,GLS),(2.36,3.15,.13,GLS)): blob((x,y,gz(x,y)+q*.85),(q,q,q),m_); sol.append([x,y,q])
RP=flat('rope',(.42,.31,.16),.9,0,None,.4,8.); tube([(-1.72+.55*math.sin(t*.42)-.05*t,2.75-t*.09,gz(-1.72+.55*math.sin(t*.42)-.05*t,2.75-t*.09)+.02) for t in range(26)],.018,RP)
NT=flat('net',(.07,.24,.20),.8,0,None,.3,6.); 
for a in range(26): tube([(-2.7+a*.045+.03*math.sin(t*1.7+a),1.75+t*.075,gz(-2.7+a*.045,1.75+t*.075)+.05+.13*math.exp(-((a-13)/8)**2-((t-6)/4)**2)+.02*math.sin(t*2+a*1.3)) for t in range(13)],.004,NT,4)
for a in range(13): tube([(-2.7+t*.045,1.75+a*.075+.02*math.sin(t*1.5),gz(-2.7+t*.045,1.75+a*.075)+.05+.13*math.exp(-((t-13)/8)**2-((a-6)/4)**2)) for t in range(26)],.004,NT,4)
DW=barkmat(False,False,(.13,.10,.075),(.46,.38,.29)); 
def drift(x,y,L,a,r):
    p=[(x+math.cos(a)*L*t/10+.05*math.sin(t*1.1),y+math.sin(a)*L*t/10,gz(x+math.cos(a)*L*t/10,y+math.sin(a)*L*t/10)+r*.7+.02*math.sin(t*.8)) for t in range(11)]; tube(p,r,DW); q=p[6]; tube([q,(q[0]+.10,q[1]+.12,q[2]+.22),(q[0]+.13,q[1]+.30,q[2]+.36)],r*.45,DW)
drift(1.15,3.55,1.9,.18,.075); drift(-1.9,-1.9,1.1,2.4,.04); sol+=[[2.0,3.6,.16]]
RM=rockmat((.055,.085,.03),(.035,.034,.032),(.17,.155,.13),.72); rk=[rockmesh(q,RM) for q in range(4)]
for x,y,q in((2.75,1.25,.55),(3.5,2.5,.75),(2.45,.35,.24),(-3.4,.3,.6),(3.4,6.4,.7),(-4.2,8.4,.9),(-3.2,9.4,.55),(2.2,8.9,.45),(4.1,8.2,1.)): obj('rk',R.choice(rk),(x,y,max(SEA-.05,gz(x,y))+q*.12),(R.random(),R.random(),R.random()*6),(q,q*.9,q*.66)); sol.append([x,y,q*.9]) if y<5 else None
# beach morning glory, screw pine, dune grass
MG=leafmat('mg',(.045,.13,.025),(.13,.24,.04),.4); ST2=flat('st2',(.22,.10,.05)); PK=leafmat('pk',(.50,.12,.42),(.66,.22,.55),.45)
def vine(x0,y0,a,L):
    p=[];x,y=x0,y0
    for i in range(int(L/.09)):
        a+=R.gauss(0,.16); x+=.09*math.cos(a); y+=.09*math.sin(a); p.append((x,y,gz(x,y)+.018)); 
        if math.hypot(x,y-.2)<1.30: break
        for sd in(-1,1):
            if R.random()<.72: vv,ff=leafblade(R.uniform(.10,.17),R.uniform(.045,.07),.5,.32,5,Vector((x,y,gz(x,y)+.03)),a+sd*R.uniform(.8,1.7),R.uniform(.25,.95)); obj('l',mesh('l',vv,ff,MG,True))
        if R.random()<.07: z=gz(x,y)+.10; obj('f',mesh('f',[(0,0,-.07)]+[(.062*math.cos(j*.6283),.062*math.sin(j*.6283),.012*(j%2)) for j in range(10)],[(0,j+1,(j+1)%10+1) for j in range(10)],PK,True),(x,y,z),(R.uniform(-.5,.2),R.uniform(-.4,.4),0))
    if len(p)>2: tube(p,.007,ST2,5)
for q in range(17): vine(2.9+R.random()*.6,-2.6+q*.20,math.pi+R.uniform(-.6,.6),R.uniform(1.2,2.3))
for q in range(13): vine(-3.1-R.random()*.6,-2.9+q*.24,R.uniform(-.6,.6),R.uniform(.9,1.9))
SW_=plant(R,leafmat('sw',(.03,.10,.03),(.09,.18,.05),.35),ST2,'sword',1.25)
for x,y,q in((3.35,.9,1.),(3.75,1.7,1.25),(3.9,3.2,1.35),(-3.7,1.5,1.05),(4.4,4.6,1.4)): obj('sw',SW_,(x,y,gz(x,y)-.05),(0,0,R.random()*6),q)
GD=leafmat('dg',(.20,.24,.06),(.42,.38,.15),.5); dg=[clump(R,20,.12,.25,.75,.006,GD,1.) for _ in range(5)]
def dune(n,f):
    for i in range(n): x,y=f(); obj('dg',R.choice(dg),(x,y,gz(x,y)-.03),(0,0,R.random()*6),R.uniform(.5,1.15))
dune(170,lambda:((sd:=R.choice((-1,1)))*(2.3+abs(R.gauss(0,.8))),R.uniform(-4.6,4.2)))
# shells and pebbles
SH_=[flat('s%d'%i,c,.45,0,None,.2,20.) for i,c in enumerate(((.75,.62,.48),(.80,.74,.66),(.55,.30,.20)))]
for i in range(150): x=R.uniform(-3,3);y=R.uniform(-4.4,5.2); q=R.uniform(.012,.035); blob((x,y,gz(x,y)+q*.3),(q*1.25,q,q*.5),R.choice(SH_),10,(R.uniform(-.4,.4),R.uniform(-.4,.4),R.random()*6))
def behind():
    grid('sb',-34,34,-30,-5.4,200,120,lambda x,y:gz(x,y)+.10*max(0,-6-y)+1.1*max(0,mn.noise(Vector((x*.16,y*.2,3)))+.2)*min(1,max(0,(-6-y)/5)),SAND); [grid('sb2',a,b,-5.4,12,60,120,lambda x,y:gz(x,y),SAND) for a,b in((-34,-13),(13,34))]
    g2=lambda x,y:gz(x,y)+(.10*max(0,-6-y)+1.1*max(0,mn.noise(Vector((x*.16,y*.2,3)))+.2)*min(1,max(0,(-6-y)/5)) if y<-5.4 else 0); q=random.Random(6)
    for i in range(900): a=q.uniform(-1.9,1.9);r=3.2+14*q.random()**1.4;x=math.sin(a)*r;y=-math.cos(a)*r; obj('dg',q.choice(dg),(x,y,g2(x,y)-.03),(0,0,q.random()*6),q.uniform(.7,1.4))
    for i in range(46): a=q.uniform(-1.8,1.8);r=6.5+9*q.random();x=math.sin(a)*r;y=-math.cos(a)*r; obj('sw',SW_,(x,y,g2(x,y)-.1),(0,0,q.random()*6),q.uniform(1.2,2.4))
    bk=barkmat()
    for i in range(16): a=-1.7+3.4*i/15+q.gauss(0,.05);r=q.uniform(15,21);x=math.sin(a)*r;y=-math.cos(a)*r; tree(x,y,g2(x,y),q.uniform(3.5,5.5),q)
def tree(x,y,z,H,q):  # casuarina windbreak
    tube([(x+.10*math.sin(t*.7)+t*.05,y,z+H*t/8) for t in range(9)],.10,DW)
    for i in range(70): u=q.uniform(.3,1.05); obj('dg',NE[q.randrange(4)],(x+u*.4+q.gauss(0,.55*(1.2-u)),y+q.gauss(0,.55*(1.2-u)),z+H*u),(q.uniform(-.8,.8),q.uniform(-.8,.8),q.random()*6),q.uniform(.9,1.6))
NM=leafmat('ne',(.03,.06,.025),(.08,.12,.04),.3); NE=[clump(R,60,.10,.3,.8,.005,NM,1.4) for _ in range(4)]
AMB,EX=.80,.0
L=sun((.42,-.66,-.40),17.,.012,(1.,.72,.42)); sky((.16,.33,.62),(.92,.72,.50),(1.,.86,.70),1.,.50,2.0,3.); f=fog((-46,46,-5.3,60,-1,14),.0035,(1,.92,.82),.7)
bake_env('sea',w,h,spp,L,AMB,gz,sol,fogobj=f,modes=sys.argv[4],ex=EX,fstop=3.2)
