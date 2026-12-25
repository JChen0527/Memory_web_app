import sys; sys.path.insert(0,'/home/user/render')
SRC=open('/home/user/render/e_snow.py').read(); SRC=SRC[:SRC.index('L=sun(')]; exec(SRC,globals()); from bits import *; load(globals())
FOR=[o for o in D.objects if not o.parent]; e_=D.objects.new('snowy',None); link(e_); [setattr(o,'parent',e_) for o in FOR]; e_.location=(.3,9.2,-.35); s.cycles.max_bounces=9
q=random.Random(3); X=2.45;B=3.1; sol=[]; gz=lambda x,y:0.
def wood(name,c1,c2,ax,sc=1.,ro=.6):  # planks and logs with the grain along ax
    k=N(name); g=k.n('ShaderNodeNewGeometry'); m=k.n('ShaderNodeMapping'); k.set(m.inputs[0],g.outputs['Position']); m.inputs['Scale'].default_value=tuple(.09 if a==ax else 1. for a in 'xyz'); a=k.noise(11*sc,10,.7,1.1,m.outputs[0]); b=k.noise(48*sc,6,.75,.2,m.outputs[0]); inf=k.n('ShaderNodeObjectInfo'); hh=k.math('ADD',k.math('MULTIPLY',a,.75),k.math('MULTIPLY',b,.35)); c=k.mix(k.ramp(hh,[(.38,0),(.75,1)]),c1,c2); c=k.mix(k.math('MULTIPLY',inf.outputs['Random'],.45),c,(.06,.032,.016)); return k.surf(k.bsdf(Base_Color=c,Roughness=ro,Normal=k.bump(hh,.6,.02)))
LGx=wood('lgx',(.11,.055,.025),(.36,.20,.095),'x'); LGy=wood('lgy',(.11,.055,.025),(.36,.20,.095),'y'); PLy=wood('ply',(.13,.07,.035),(.31,.175,.09),'y',1.,.48); PLz=wood('plz',(.12,.06,.03),(.36,.20,.10),'z'); CH=flat('chink',(.42,.38,.30),.95,0,None,.3,6.)
for i in range(24): x=-X-.35+i*.235; box(x,x+.229,-8.8,B+.3,-.08,q.uniform(-.004,.004),PLy)
box(-X-.4,X+.4,-8.8,B+.3,-.3,-.06,DRK)
def log(p,d,L_,r,m): c_=tube([Vector(p)+Vector(d)*L_*t/8+Vector((0,0,.012*math.sin(t*1.7+p[2]*9))) for t in range(9)],r,m,16); c_.data.bevel_resolution=10
WX0,WX1,WZ0,WZ1=-.55,1.75,1.55,4.25; Y0,Y1,Z0,Z1=-1.9,1.2,1.25,4.4
for i in range(17):
    z=.19+i*.37; hit=WZ0-.15<z<WZ1+.10
    if hit: log((-X-.4,B+.14,z),(1,0,0),WX0+X+.4,.20,LGx); log((WX1,B+.14,z),(1,0,0),X+.4-WX1,.20,LGx)
    else: log((-X-.4,B+.14,z),(1,0,0),2*X+.8,.20,LGx)
    log((-X-.14,-8.9,z),(0,1,0),B+9.4,.20,LGy); hit=Z0-.12<z<Z1+.12
    if hit: log((X+.14,-8.9,z),(0,1,0),Y0+8.9,.20,LGy); log((X+.14,Y1,z),(0,1,0),B+.5-Y1,.20,LGy)
    else: log((X+.14,-8.9,z),(0,1,0),B+9.4,.20,LGy)
box(-X-.3,-X-.12,-8.9,B+.3,0,6.6,CH); box(X+.12,X+.3,-8.9,Y0,0,6.6,CH); box(X+.12,X+.3,Y1,B+.3,0,6.6,CH); box(X+.12,X+.3,Y0,Y1,0,Z0,CH); box(X+.12,X+.3,Y0,Y1,Z1,6.6,CH)
box(-X-.3,WX0,B+.12,B+.3,0,6.6,CH); box(WX1,X+.3,B+.12,B+.3,0,6.6,CH); box(WX0,WX1,B+.12,B+.3,0,WZ0,CH); box(WX0,WX1,B+.12,B+.3,WZ1,6.6,CH); box(-X-.4,X+.4,-9.2,-8.8,0,7,CH)
for i in range(30): box(-X-.4,X+.4,-9.+i*.42,-8.59+i*.42,6.35,6.42,LGx)
for y in(-4.6,-1.4,1.5): log((-X-.2,y,6.05),(1,0,0),2*X+.4,.17,LGx)
box(-3.4,3.4,-9.3,3.6,6.42,6.6,SW)
# windows: frames, crossbars, snow piled on the outside sill
for x in(WX0-.08,WX1-.02,(WX0+WX1)/2-.03): box(x,x+.10,B-.10,B+.16,WZ0-.06,WZ1+.10,PLz)
for z in(WZ0-.10,WZ1,2.92): box(WX0-.10,WX1+.10,B-.10,B+.16,z,z+.10 if z!=2.92 else z+.05,LGx)
for y in(Y0-.08,Y1-.02,(Y0+Y1)/2-.03): box(X-.10,X+.16,y,y+.10,Z0-.06,Z1+.1,PLz)
for z in(Z0-.10,Z1,2.85): box(X-.10,X+.16,Y0-.1,Y1+.1,z,z+.10 if z!=2.85 else z+.05,LGy)
snowsill=lambda x0,x1,y0,y1,z: grid('sl',x0,x1,y0,y1,40,40,lambda x,y: z+.10*math.sin(math.pi*min(1,max(0,(x-x0)/(x1-x0))))**.4*math.sin(math.pi*min(1,max(0,(y-y0)/(y1-y0))))**.4+.03*mn.noise(Vector((x*4,y*4,1))),SW)
snowsill(WX0-.1,WX1+.1,B+.10,B+.55,WZ0-.02); snowsill(X+.10,X+.55,Y0-.1,Y1+.1,Z0-.02)
CT=leafmat('ct',(.33,.045,.035),(.33,.045,.035),.3)
def curtain(x0,x1,y,z0,z1): 
    n=60; v=[(x0+(x1-x0)*i/n,y+.05*math.sin(i*.75),z) for i in range(n+1) for z in(z0,z1)]; obj('cur',mesh('cur',v,[(2*i,2*i+2,2*i+3,2*i+1) for i in range(n)],CT,True))
curtain(WX0-.30,WX0+.12,B-.20,WZ0-.25,WZ1+.22); curtain(WX1-.10,WX1+.32,B-.20,WZ0-.25,WZ1+.22); tube([(WX0-.4,B-.20,WZ1+.24),(WX1+.4,B-.20,WZ1+.24)],.02,STL)
# cast-iron stove with a fire, pipe, stone base, firewood
IR=flat('ir',(.035,.034,.036),.45,.7,None,.3,5.); STN=rockmat((.30,.29,.27),(.10,.10,.10),(.30,.29,.27),.6); sx,sy=-1.72,2.35
[box(sx-.62+i*.42,sx-.22+i*.42,sy-.62+j*.42,sy-.22+j*.42,0,.07+.01*((i+j)%2),STN) for i in range(3) for j in range(3)]
for a in(-1,1):
    for b in(-1,1): box(sx+a*.36-.04,sx+a*.36+.04,sy+b*.30-.04,sy+b*.30+.04,.07,.30,IR)
box(sx-.46,sx+.46,sy-.38,sy+.38,.28,1.12,IR); box(sx-.52,sx+.52,sy-.44,sy+.44,1.12,1.19,IR); box(sx-.52,sx+.52,sy-.44,sy+.44,.24,.30,IR); box(sx-.34,sx+.34,sy-.41,sy-.38,.38,1.02,IR)
k=N('fire'); k.co=k.n('ShaderNodeNewGeometry').outputs['Position']; m=k.n('ShaderNodeMapping'); k.set(m.inputs[0],k.co); m.inputs['Scale'].default_value=(1.8,1,.8); ps=k.n('ShaderNodeSeparateXYZ'); k.set(ps.inputs[0],k.co); n_=k.math('SUBTRACT',k.noise(5.5,5,.6,1.2,m.outputs[0]),k.math('MULTIPLY',k.math('SUBTRACT',ps.outputs[2],.45),.62)); e=k.n('ShaderNodeEmission'); k.set(e.inputs[0],k.ramp(n_,[(.22,(.06,.006,.001)),(.38,(.9,.12,.01)),(.50,(1.,.42,.06)),(.62,(1.,.80,.35))])); e.inputs[1].default_value=2.6; FI=k.surf(e.outputs[0]); box(sx-.25,sx+.25,sy-.420,sy-.412,.46,.94,FI)
[tube([(sx-.25+i*.10,sy-.43,.46),(sx-.25+i*.10,sy-.43,.94)],.008,IR) for i in range(6)]; lathe([(.10,0),(.10,5.4)],IR,32,(sx,sy+.1,1.19)); [lathe([(.10,0),(.115,.0),(.115,.05),(.10,.05)],IR,32,(sx,sy+.1,z)) for z in(1.2,2.4,3.6)]
lathe([(0,0),(.17,0),(.19,.06),(.17,.20),(.08,.27),(.07,.29),(0,.31)],flat('ket',(.10,.25,.36),.3,0,None,.3),40,(sx+.22,sy-.15,1.19)); tube([(sx+.22+.17*math.cos(a*.3142),sy-.15,1.37+.21*math.sin(a*.3142)) for a in range(11)],.011,IR); tube([(sx+.38,sy-.15,1.27),(sx+.50,sy-.15,1.37),(sx+.55,sy-.15,1.42)],.022,flat('ke2',(.10,.25,.36),.3))
sol+=[[sx-.25,sy+.1,.55],[sx+.25,sy+.1,.55]]
ENDS=flat('ends',(.52,.35,.18),.85,0,None,.5,12.)
def billet(x,y,z,r,L_=.62): log((x,y,z),(0,1,0),L_,r,bark); lathe([(0,0),(r*.93,0)],ENDS,20,(x,y-.004,z),(math.pi/2,0,0))
for j in range(6):
    for i in range(6 if j%2==0 else 5): billet(1.42+i*.185+(j%2)*.09,B-.72,.10+j*.158,q.uniform(.078,.092)) 
sol+=[[1.6,B-.2,.55],[2.2,B-.2,.55]]
# shelf, lantern, mugs, scarf, skis, rug, boots
box(-X+.02,-X+.30,-1.6,1.1,2.35,2.41,PLy); 
ENW=flat('enw',(.74,.73,.68),.25,0,None,.12)
for y,c in((-1.3,RED),(-1.0,ENW),(-.7,BLU)): lathe([(0,0),(.085,0),(.09,.02),(.09,.17),(.084,.17),(.08,.03),(0,.03)],c,32,(-X+.17,y,2.41)); tube([(-X+.17,y-.09-.05*math.sin(a*.3142),2.44+.10*a/10) for a in range(11)],.010,c)
for i,c in enumerate((RED,GRN,CRM,BLU,WOOD,GRN)): box(-X+.06,-X+.26,-.35+i*.075,-.29+i*.075,2.41,2.70+.03*(i%3),c)
BU=N('bulb'); e=BU.n('ShaderNodeEmission'); e.inputs[0].default_value=(1,.58,.22,1); e.inputs[1].default_value=6; BUM=BU.surf(e.outputs[0])
def lantern(x,y,z): lathe([(0,0),(.12,0),(.12,.05),(.08,.07)],RED,32,(x,y,z)); blob((x,y,z+.15),(.028,.028,.055),BUM); lathe([(.075,.07),(.10,.15),(.075,.26)],GLL,32,(x,y,z)); lathe([(.085,.26),(.09,.29),(.05,.35),(0,.36)],RED,32,(x,y,z)); [tube([(x+a*.10,y,z+.04),(x+a*.13,y,z+.16),(x+a*.09,y,z+.30)],.008,RED) for a in(-1,1)]; tube([(x+.10*math.cos(a*.3142),y,z+.32+.13*math.sin(a*.3142)) for a in range(11)],.006,IR)
kk=N('gll'); GLL=clearglass('lang'); lantern(-X+.17,.75,2.41); lantern(2.0,B-.45,1.03)
for i,a in enumerate((.10,.17)): p=[(-2.32+.02*t-(.0),.0,0) for t in range(2)]; tube([(-X+.12,1.35+i*.13+.04*i,.02),(-X+.05,1.35+i*.13,3.5),(-X+.13,1.35+i*.13,3.75)],.045,flat('ski',(.46,.12,.06),.35,0,None,.3,4.))
k=N('rug'); k.co=k.n('ShaderNodeNewGeometry').outputs['Position']; sp_=k.n('ShaderNodeSeparateXYZ'); k.set(sp_.inputs[0],k.co); fr=k.math('FRACT',k.math('MULTIPLY',k.math('ADD',sp_.outputs[1],3.),.62)); zg=k.math('ADD',fr,k.math('MULTIPLY',k.math('ABSOLUTE',k.math('SUBTRACT',k.math('FRACT',k.math('MULTIPLY',sp_.outputs[0],2.6)),.5)),.16)); r_=k.n('ShaderNodeValToRGB'); r_.color_ramp.interpolation='CONSTANT'; el=r_.color_ramp.elements
for i in range(5): el.new(.5)
for q_,(p,c) in zip(el,((0,(.30,.035,.025)),(.36,(.62,.54,.40)),(.44,(.05,.10,.16)),(.62,(.62,.54,.40)),(.70,(.30,.035,.025)),(.92,(.05,.10,.16)),(1.,(.30,.035,.025)))): q_.position=p; q_.color=(*c,1)
k.set(r_.inputs[0],zg); fz=k.noise(120,4,.8); RUG=k.surf(k.bsdf(Base_Color=k.mix(k.math('MULTIPLY',fz,.5),r_.outputs[0],(.03,.02,.015)),Roughness=1.,Normal=k.bump(fz,.7,.02))); box(-1.55,1.45,-2.0,1.45,0,.028,RUG)
FR=leafmat('frg',(.62,.54,.40),(.62,.54,.40),.2); [tube([(-1.52+i*.05,y,.02),(-1.52+i*.05+q.gauss(0,.01),y+d*q.uniform(.08,.13),.012)],.006,FR,4) for i in range(60) for y,d in((-2.0,-1),(1.45,1))]
SO=flat('so',(.13,.065,.03),.5,0,None,.4,5.)
for x in(-.62,-.34): lathe([(0,0),(.095,0),(.10,.06),(.085,.12),(.082,.36),(.10,.40),(.09,.40),(.07,.34),(0,.30)],SO,28,(x,B-.35,0)); blob((x,B-.50,.07),(.085,.17,.08),SO)
sol.append([-.48,B-.3,.25])
L=sun((-.66,-.05,-.50),34.,.010,(1.,.78,.48)); world((.30,.46,.74),(.88,.86,.82),1.)
fill((0,-6.5,5.6),(0,1.5,1.),(4.5,2.),205,(1,.90,.76)); fill((.6,2.9,2.9),(0,-2,.4),(2.2,2.6),90,(.80,.90,1.)); fill((2.3,-.3,2.8),(-2,.4,.8),(2.8,2.8),80,(.84,.92,1.)); fill((-1.7,1.5,.8),(-.6,-1.5,.1),(.5,.5),22,(1,.45,.14))
bake_env('cabin',w,h,spp,L,3.8,gz,sol,cam=((0,-7.2,4.4),(0,.1,1.0)),modes=sys.argv[4],ex=.45,extra=dict(box=[-X,X,-2.3,B]))
