import sys; sys.path.insert(0,'/home/user/render'); from kit import *
w,h,spp=map(int,sys.argv[1:4]); s=reset(w,h,spp); R=random.Random(21); gz=lambda x,y:0.
F=SF=D.fonts.load('/home/user/render/font/LXGWWenKaiTC-Bold.ttf')
def tiles(name,c1,c2,grout,sz,ax='xy',rough=.35,brick=False,wear=.45,ratio=1.):
    k=N(name); g=k.n('ShaderNodeNewGeometry'); k.co=g.outputs['Position']; sp=k.n('ShaderNodeSeparateXYZ'); k.set(sp.inputs[0],k.co); cb=k.n('ShaderNodeCombineXYZ'); ix='xyz'.index(ax[0]); iy='xyz'.index(ax[1]); k.set(cb.inputs[0],sp.outputs[ix]); k.set(cb.inputs[1],sp.outputs[iy])
    b=k.n('ShaderNodeTexBrick'); b.offset=.5 if brick else 0.; k.set(b.inputs['Vector'],cb.outputs[0]); b.inputs['Color1'].default_value=(*c1,1); b.inputs['Color2'].default_value=(*c2,1); b.inputs['Mortar'].default_value=(*grout,1); b.inputs['Scale'].default_value=1.; b.inputs['Mortar Size'].default_value=sz*.035; b.inputs['Mortar Smooth'].default_value=.3; b.inputs['Brick Width'].default_value=sz*ratio; b.inputs['Row Height'].default_value=sz
    a=k.noise(1.3,10,.72); d=k.noise(7,9,.78); dirt=k.ramp(k.math('ADD',k.math('MULTIPLY',a,.6),k.math('MULTIPLY',d,.4)),[(.40,0),(.66,1)]); c=k.mix(k.math('MULTIPLY',dirt,wear),b.outputs['Color'],(.045,.036,.024))
    return k.surf(k.bsdf(Base_Color=c,Roughness=k.math('ADD',rough,k.math('MULTIPLY',dirt,.45)),Normal=k.bump(k.math('ADD',k.math('MULTIPLY',b.outputs['Fac'],-1.),k.math('MULTIPLY',d,.25)),.6,.012)))
floor=tiles('floor',(.15,.165,.145),(.30,.29,.235),(.022,.022,.014),.46,'xy',.16,False,.95); box(-6,4,-6,18,-.3,0,floor)
WT=tiles('wt',(.62,.66,.62),(.70,.73,.68),(.12,.11,.09),.17,'yz',.2,False,.5); WTx=tiles('wtx',(.62,.66,.62),(.72,.74,.70),(.12,.11,.09),.17,'xz',.2,False,.55); GT=tiles('gt',(.20,.33,.27),(.26,.38,.31),(.10,.09,.07),.17,'yz',.2,False,.5)
CON=flat('con',(.40,.38,.33),.9,0,None,.55,1.1); WH=flat('wh',(.66,.64,.55),.8,0,None,.45,.9); GRN=flat('grn',(.10,.24,.19),.55,0,None,.45,2.5); STL=flat('stl',(.40,.40,.37),.45,.55,None,.6,3.); RST=flat('rst',(.24,.10,.045),.85,.2,None,.6,4.); RED=flat('red',(.52,.025,.018),.38,0,None,.25,3.); BLU=flat('blu',(.03,.12,.30),.4,0,None,.3,3.); PVC=flat('pvc',(.52,.52,.46),.45,0,None,.4,2.); GOLD=flat('gold',(.75,.48,.10),.35,.6,None,.2); PAP=flat('pap',(.58,.035,.02),.75,0,None,.25,5.); INK=flat('ink',(.012,.010,.008),.6); WOOD=flat('wood',(.22,.11,.05),.65,0,None,.6,4.); TER=flat('ter',(.40,.155,.07),.85,0,None,.45,5.); DRK=flat('drk',(.03,.03,.028),.6); CRM=flat('crm',(.62,.52,.32),.6,0,None,.4,1.5)
W=2.75
# left: low tiled parapet with openness beyond
box(-W-.28,-W,-6,9.4,0,1.35,WT); box(-W-.34,-W+.05,-6,9.4,1.35,1.47,CON)
for y in(-1.6,3.4,8.6): box(-W-.30,-W+.02,y,y+.34,1.47,6.2,WH)
tube([(-W-.13,-6,2.15),(-W-.13,9.4,2.15)],.035,STL); tube([(-W-.13,-6,1.85),(-W-.13,9.4,1.85)],.022,STL)
# right: shophouse front
box(W,W+.5,-6,-1.55,0,6.2,GT); box(W,W+.5,1.55,2.35,0,6.2,WT); box(W,W+.5,-1.55,1.55,3.05,6.2,WH); box(W,W+.5,2.35,9.4,3.2,6.2,WH); box(W,W+.5,2.35,4.4,0,1.05,WT); box(W,W+.5,4.4,9.4,0,3.2,WT)
# rolling shutter
v=[];f=[];n=66
for j in range(n*4+1):
    z=.02+3.03*j/(n*4); x=W+.12-.035*abs(math.sin(j/4*math.pi))
    v+=[(x,-1.55,z),(x,1.55,z)]
    if j: a=2*j; f.append((a-2,a-1,a+1,a))
SH=flat('shut',(.42,.47,.42),.5,.35,None,.6,1.6); obj('shutter',mesh('sh',v,f,SH)); box(W+.02,W+.2,-1.62,-1.5,0,3.1,RST); box(W+.02,W+.2,1.5,1.62,0,3.1,RST); box(W-.1,W+.1,-1.7,1.7,3.05,3.42,GRN)
# window with old iron flower grille
box(W+.3,W+.34,2.35,4.4,1.05,3.2,DRK)
for i in range(9): tube([(W+.02,2.38+i*.25,1.08),(W+.02,2.38+i*.25,3.18)],.016,GRN)
for z in(1.1,1.62,2.14,2.66,3.17): tube([(W+.02,2.36,z),(W+.02,4.39,z)],.018,GRN)
for i in range(4):
    for j in range(4):
        cy=2.63+i*.5;cz=1.36+j*.52
        tube([(W+.02,cy+.21*math.cos(a*.2618),cz+.21*math.sin(a*.2618)) for a in range(25)],.012,GRN)
        for q in range(4): tube([(W+.02,cy+.21*math.sin(t*math.pi/10)*math.cos(q*1.5708+.785+.45*math.cos(t*.314)),cz+.21*math.sin(t*math.pi/10)*math.sin(q*1.5708+.785+.45*math.cos(t*.314))) for t in range(11)],.009,GRN)
# back wall, door, fan
box(-W,W,9.4,9.8,0,6.2,WTx); box(-.95,.75,9.32,9.42,0,2.75,WH); box(-.8,.6,9.27,9.36,0,2.6,RST); box(-.7,.5,9.25,9.3,1.45,2.45,GRN); box(-.7,.5,9.25,9.3,.2,1.25,GRN)
box(-.75,.55,9.24,9.36,3.05,4.1,DRK)
for q in range(5): a=q*1.2566; obj('bl',mesh('bl',[(0,0,0),(.42,.02,.10),(.44,.06,-.12),(.05,.03,-.07)],[(0,1,2,3)],STL),(-.1,9.2,3.57),(0,a,0))
tube([(-.1+.47*math.cos(a*.2618),9.2,3.57+.47*math.sin(a*.2618)) for a in range(25)],.025,STL)
def text(t,loc,rot,size,mat,font=F,ex=.004,vert=False):
    c=D.curves.new('t','FONT'); c.body='\n'.join(t) if vert else t; c.font=font; c.size=size; c.extrude=ex; c.align_x='CENTER'; c.align_y='CENTER'; c.space_line=.92; c.materials.append(mat); return obj('t',c,loc,rot)
def couplet(t,x,y,z,ax,wd=.26,ht=1.35):
    if ax=='x': box(x-.012,x,y-wd/2,y+wd/2,z-ht/2,z+ht/2,PAP); text(t,(x-.02,y,z),(math.pi/2,0,-math.pi/2),ht/len(t)*.86,INK,vert=True)
    else: box(x-wd/2,x+wd/2,y-.012,y,z-ht/2,z+ht/2,PAP); text(t,(x,y-.02,z),(math.pi/2,0,0),ht/len(t)*.86,INK,vert=True)
couplet('出入平安',W,1.95,2.15,'x',.34,1.7); couplet('歲歲平安',-1.12,9.32,1.7,'y',.3,1.5); couplet('年年有餘',.93,9.32,1.7,'y',.3,1.5)
# hanging shop sign
box(1.55,2.62,4.30,4.44,3.35,4.95,RED); text('柑仔店',(2.08,4.28,4.15),(math.pi/2,0,0),.52,CRM,SF,.006,True); tube([(W,4.37,4.7),(1.55,4.37,4.98)],.02,RST)
box(W-.03,W+.02,-3.6,-2.2,2.0,2.7,CRM); text('冰果室',(W-.05,-2.9,2.35),(math.pi/2,0,-math.pi/2),.42,RED,SF)
# ceiling: half open corrugated awning on rusty beams, pipes and cables
v=[];f=[];n=150
for i in range(n+1): x=-1.1+4.*i/n; z=5.55+.05*math.sin(i*1.05)+.10*(x+1); v+=[(x,1.6,z),(x,9.4,z+.05)]; f+= [(2*i-2,2*i-1,2*i+1,2*i)] if i else []
AW=flat('aw',(.16,.33,.36),.6,.2,None,.65,1.2); obj('aw',mesh('aw',v,f,AW))
for y in(1.7,4.2,6.8,9.2): box(-W-.2,W+.3,y,y+.12,5.28,5.42,RST)
box(-W-.3,W+.5,1.35,1.62,5.2,6.4,WH)
for x,z,r in((1.7,5.05,.10),(2.0,5.0,.07),(2.25,5.12,.06),(-.3,5.1,.06)): tube([(x,-6,z),(x,9.4,z)],r,PVC)
for y,r in((1.28,.09),(1.05,.06),(-1.95,.10),(-2.25,.055)): tube([(W-.09-r*.2,y,0),(W-.09-r*.2,y,5.05),(W-.6,y,5.1)],r,PVC); [tube([(W-.02,y-r*1.25,z),(W-.24,y-r*1.25,z),(W-.24,y+r*1.25,z),(W-.02,y+r*1.25,z)],.012,RST) for z in(1.,2.6,4.2)]
for i in range(15):
    a=Vector((R.uniform(-2.7,2.6),R.uniform(-3,2),R.uniform(4.3,5.2)));b=Vector((R.uniform(-2.7,2.6),R.uniform(6,9.3),R.uniform(4.2,5.2))); tube([a.lerp(b,t/14)-Vector((0,0,R.uniform(.2,.5) if 0 else .42*math.sin(math.pi*t/14))) for t in range(15)],R.uniform(.008,.016),INK)
# lanterns
k=N('lan'); k.co=k.n('ShaderNodeNewGeometry').outputs['Position']; b_=k.bsdf(Base_Color=k.mix(k.ramp(k.noise(3,7,.7),[(.4,0),(.7,.8)]),(.62,.022,.012),(.40,.05,.03)),Roughness=.6,Subsurface_Weight=.3); tr=k.n('ShaderNodeBsdfTranslucent'); tr.inputs[0].default_value=(.8,.05,.02,1); x_=k.n('ShaderNodeMixShader'); x_.inputs[0].default_value=.4; k.t.links.new(b_.outputs[0],x_.inputs[1]); k.t.links.new(tr.outputs[0],x_.inputs[2]); LAN=k.surf(x_)
for x,y,z,q in((-.55,3.1,4.15,.56),(.55,4.9,4.3,.52),(-.95,6.6,4.25,.46)):
    n=56;m=22;v=[];f=[]
    for j in range(m+1):
        a=.30+(math.pi-.60)*j/m
        for i in range(n): r=q*math.sin(a)*(1+.045*abs(math.sin(i*math.pi/4))); v.append((r*math.cos(i/n*6.2832),r*math.sin(i/n*6.2832),q*.80*math.cos(a)))
    for j in range(m): f+=[(j*n+i,j*n+(i+1)%n,(j+1)*n+(i+1)%n,(j+1)*n+i) for i in range(n)]
    obj('lan',mesh('lan',v,f,LAN,True),(x,y,z),(R.uniform(-.06,.06),R.uniform(-.06,.06),0)); 
    for sgn in(-1,1): lathe([(.0,.0),(.34*q,.0),(.34*q,.09),(0,.09)],GOLD,32,(x,y,z+sgn*q*.77-.045))
    tube([(x,y,z+q*.8),(x,y,5.3)],.008,INK)
    for i in range(30): a=R.random()*6.28; tube([(x+.05*math.cos(a),y+.05*math.sin(a),z-q*.8),(x+.07*math.cos(a),y+.07*math.sin(a),z-q*.8-R.uniform(.28,.36))],.004,GOLD,4)
# meters, mailbox, AC
box(W-.16,W,1.72,2.12,3.3,3.85,GRN) ; box(W-.17,W-.15,1.80,2.04,3.42,3.72,CRM); box(W-.2,W,2.5,3.0,.35,.8,RED)
box(W-.75,W-.02,5.2,6.3,3.35,4.1,PVC); lathe([(.0,0),(.28,0),(.30,.03),(.0,.05)],DRK,32,(W-.76,5.55,3.72),(0,-math.pi/2,0))
box(W-.6,W-.1,5.1,5.16,3.2,3.35,RST); box(W-.6,W-.1,6.3,6.36,3.2,3.35,RST)
# potted plants, both sides
LM=leafmat('lf1',(.035,.095,.014),(.10,.20,.03),.45); LM2=leafmat('lf2',(.13,.20,.02),(.27,.31,.04),.5); LM3=leafmat('lf3',(.02,.06,.02),(.05,.11,.03),.35); ST=flat('st',(.10,.09,.03)); FL=leafmat('fl',(.55,.03,.10),(.72,.10,.20),.4)
PL=[plant(R,LM,ST,'broad',1.15),plant(R,LM2,ST,'broad',.9),plant(R,LM3,ST,'sword',1.),plant(R,LM,ST,'fern',.9),plant(R,LM2,ST,'bush',1.25),plant(R,LM3,ST,'bush',1.5),plant(R,LM,ST,'sword',.8)]; bou=plant(R,FL,ST,'bush',1.05)
sol=[]
def pot(x,y,q,mat,pl,ps,z=0,solid=True):
    lathe([(0,0),(.20,0),(.27,.36),(.30,.36),(.30,.43),(.26,.43),(.25,.37),(0,.36)],mat,48,(x,y,z),(0,0,0),q); obj('p',pl,(x,y,z+.36*q),(0,0,R.random()*6),ps); 
    if solid and z==0: sol.append([x,y,.30*q])
for x,y,q,m,p,ps in((-2.38,.9,1.15,TER,0,1.05),(-2.42,1.85,1.3,TER,5,1.1),(-2.3,2.8,1.5,GRN,0,1.35),(-2.45,3.9,1.2,TER,4,1.3),(-2.35,5.0,1.5,DRK,5,1.5),(-2.4,6.2,1.3,TER,0,1.4),(-2.2,7.6,1.4,TER,1,1.4),(-2.4,-.6,1.0,BLU,2,1.0),(2.42,2.9,1.2,TER,1,1.15),(2.38,3.75,1.4,GRN,3,1.2),(2.3,4.75,1.5,TER,0,1.25),(2.35,5.9,1.2,CRM,4,1.35),(2.2,7.1,1.5,TER,5,1.5),(2.45,8.3,1.3,TER,0,1.3),(-2.45,-2.2,1.1,TER,3,1.05),(1.35,8.6,1.2,TER,2,1.2),(-1.6,8.7,1.2,GRN,6,1.3)): pot(x,y,q,m,PL[p],ps)
for y,p in((-3.,4),(.2,1),(1.4,6),(2.3,4),(4.4,1),(5.6,3),(7.,4)): 
    lathe([(0,0),(.11,0),(.15,.2),(.13,.2),(0,.18)],TER,32,(-W-.13,y,1.47)); obj('p',bou if p==4 else PL[p],(-W-.13,y,1.62),(0,0,R.random()*6),.55)
for x,y,q,m,p,ps in((-1.95,-2.35,1.25,TER,1,1.1),(-2.35,-3.4,1.3,GRN,5,1.2),(1.98,-2.5,1.2,TER,3,1.1),(2.3,-1.2,1.05,TER,2,.95),(-1.75,2.35,.9,TER,3,.85),(1.7,3.35,.85,BLU,6,.8)): pot(x,y,q,m,PL[p],ps)
CB=flat('card',(.36,.235,.12),.85,0,None,.35,2.5); o_=box(-.35,.35,-.28,.28,0,.42,CB); o_.location=(-1.75,-.35,0); o_.rotation_euler=(0,0,.35); sol.append([-1.75,-.35,.42]); o_=box(-.27,.27,-.22,.22,0,.32,CB); o_.location=(-1.72,-.32,.42); o_.rotation_euler=(0,0,.05)
tube([(1.9+.5*math.sin(t*.55)-.02*t,-3.4+t*.21,.035+.012*(t%3)) for t in range(19)],.03,flat('hose',(.05,.22,.09),.35)); box(-.45,.45,3.0,3.32,0,.008,RST); [box(-.42+i*.11,-.36+i*.11,3.03,3.29,.006,.012,DRK) for i in range(8)]
# weeds in the cracks, moss-ish tufts
G=leafmat('grass',(.05,.09,.015),(.15,.19,.035),.5); cl=[clump(R,18,.10,.08,.3,.006,G,.9) for _ in range(5)]
for i in range(330):
    sd=R.choice((-1,1)); y=R.uniform(-4.5,9); obj('w',R.choice(cl),((sd*(W-abs(R.gauss(0,.07))) if i%3 else (round(R.uniform(-2.4,2.4)/.46)*.46)),y,0),(0,0,R.random()*6),R.uniform(.4,1.))
DR=leafmat('dead',(.20,.09,.02),(.42,.26,.07),.3); v_,f_=leafblade(.15,.035,1.1,.4,4,Vector((0,0,.01)),0,.15); lm=mesh('lf',v_,f_,DR)
for i in range(420): x=R.uniform(-2.6,2.6);y=R.uniform(-4.5,9); obj('lf',lm,(x,y,.004),(R.uniform(-.2,.2),R.uniform(-.2,.2),R.random()*6),R.uniform(.5,1.2)) if abs(x)>1.1 or R.random()<.35 else None
# red plastic stools and drink crates
def stool(x,y,rz,q=1.,mat=RED):
    o=[]; Rm=Matrix.Rotation(rz,3,'Z'); v=[];f=[]
    def bx(a,b): 
        i=len(v); v.extend(a); v.extend(b); f.extend([(i,i+1,i+2,i+3),(i+4,i+5,i+6,i+7)]+[(i+j,i+(j+1)%4,i+4+(j+1)%4,i+4+j) for j in range(4)])
    sq=lambda a,z:[(-a,-a,z),(a,-a,z),(a,a,z),(-a,a,z)]
    bx(sq(.27,.80),sq(.25,.86)); 
    for sx,sy in((1,1),(1,-1),(-1,1),(-1,-1)): bx([(sx*.34+dx,sy*.34+dy,0) for dx,dy in((-.045,-.045),(.045,-.045),(.045,.045),(-.045,.045))],[(sx*.22+dx,sy*.22+dy,.82) for dx,dy in((-.045,-.045),(.045,-.045),(.045,.045),(-.045,.045))])
    for z,a in((.28,.31),(.55,.27)):
        for q_ in range(4): c_,s_=math.cos(q_*1.5708),math.sin(q_*1.5708); p=lambda u,w,zz:(c_*u-s_*w,s_*u+c_*w,zz); bx([p(a,-a,z),p(a+.02,-a,z),p(a+.02,a,z),p(a,a,z)],[p(a-.01,-a,z+.07),p(a+.01,-a,z+.07),p(a+.01,a,z+.07),p(a-.01,a,z+.07)])
    obj('stool',mesh('stool',v,f,mat),(x,y,0),(0,0,rz),q); sol.append([x,y,.36*q])
stool(1.75,2.15,.35); stool(-1.45,5.6,.9,1.,BLU)
def crate(x,y,z,rz,mat):
    v=[];f=[]
    def b(x0,x1,y0,y1,z0,z1): i=len(v); v.extend([(a,b_,c) for a in(x0,x1) for b_ in(y0,y1) for c in(z0,z1)]); f.extend([tuple(i+q for q in t) for t in((0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3))])
    b(-.42,.42,-.30,.30,0,.03)
    for zz in(.0,.17,.34): b(-.42,.42,-.31,-.28,zz,zz+.10); b(-.42,.42,.28,.31,zz,zz+.10); b(-.43,-.40,-.3,.3,zz,zz+.10); b(.40,.43,-.3,.3,zz,zz+.10)
    for i in range(8): u=-.42+i*.12; b(u,u+.03,-.305,-.285,0,.44); b(u,u+.03,.285,.305,0,.44)
    obj('crate',mesh('crate',v,f,mat),(x,y,z),(0,0,rz))
crate(2.15,.55,0,1.45,RED); crate(2.18,.5,.45,1.62,flat('yel',(.62,.36,.03),.4,0,None,.3,3.)); sol.append([2.15,.55,.5]); k=N('bot'); BOT=k.surf(k.bsdf(Base_Color=(.10,.32,.12),Roughness=.03,Transmission_Weight=.95,IOR=1.45)); 
for i in range(6): lathe([(0,0),(.055,0),(.055,.30),(.02,.42),(.022,.50),(0,.50)],BOT,20,(1.95+(i%3)*.17,.35+(i//3)*.25,.92-.42))
box(-2.6,-1.75,-3.3,-2.75,0,.5,WOOD); sol.append([-2.2,-3.,.45])
# broom, gas bottle
lathe([(0,0),(.27,.02),(.28,.12),(.28,.85),(.22,1.02),(.08,1.08),(.08,1.2),(0,1.2)],flat('gas',(.36,.40,.38),.5,.3,None,.5,3.),40,(2.4,6.55,0)); 
# neighbours beyond the parapet
for x,y,W_,H_,m in((-9.5,-2,3.5,6,WH),(-10.5,4.5,4.,8.5,CON),(-9.,11.,3.6,7,GRN),(-13,17,5,11,WH)):
    box(x-W_,x,y-3,y+3,-3,H_,m)
    for a in range(4):
        for c in range(3): box(x-.02,x+.06,y-2.5+a*1.35,y-1.6+a*1.35,.8+c*2.,2.+c*2.,DRK); box(x+.05,x+.5,y-2.6+a*1.35,y-1.5+a*1.35,2.1+c*2,2.15+c*2,AW)
# laundry on a bamboo pole outside
tube([(-3.6,2.2,3.75),(-3.6,7.4,3.75)],.03,flat('bam',(.40,.30,.12)))
for i,c in enumerate(((.62,.60,.54),(.12,.22,.36),(.55,.20,.16),(.62,.60,.54),(.34,.42,.30))):
    v=[];f=[]; y0=2.4+i*.98
    for a in range(9):
        for b in range(11): v.append((-3.6+.06*math.sin(a*1.3+i)*b/10,y0+a*.095,3.75-b*.115))
    for a in range(8):
        for b in range(10): q=a*11+b; f.append((q,q+1,q+12,q+11))
    obj('cl',mesh('cl',v,f,leafmat('cl%d'%i,c,c,.4),True))
L=sun((.60,-.20,-.62),21.,.012,(1.,.83,.58)); world((.30,.50,.85),(.85,.90,.92),1.); f=fog((-7,4,-5.3,18,-1,9),.008,(1,.95,.86),.5)
bake_env('city',w,h,spp,L,1.,gz,sol,fogobj=f,modes=sys.argv[4],ex=.15,fstop=2.6)
