import sys; sys.path.insert(0,'/home/user/render'); from kit import *; from bits import *
w,h,spp=map(int,sys.argv[1:4]); s=reset(w,h,spp); R=random.Random(5); W=2.75; load(globals()); s.cycles.max_bounces=9; X=2.45;B=3.1; sol=[]; gz=lambda x,y:0.
src=open('/home/user/render/e_city.py').read(); exec(src[src.index('def tiles('):src.index('floor=tiles')],globals())
FL_=tiles('flb',(.34,.13,.075),(.42,.19,.11),(.13,.10,.075),.42,'xy',.38,False,.75); box(-X-.4,X+.4,-8.8,B+.4,-.3,0,FL_)
WP=flat('wp',(.60,.56,.44),.85,0,None,.45,.9); PL_=flat('plank',(.25,.13,.06),.6,0,None,.55,3.); PL2=flat('plank2',(.17,.085,.04),.65,0,None,.5,4.); JD=flat('jd',(.075,.21,.165),.55,0,None,.55,3.)
box(-X-.3,-X,-8.8,B+.3,0,7,WP); box(-X-.3,X+.3,B,B+.3,0,7,WP); box(-X-.3,X+.3,-9.1,-8.8,0,7,WP)
[box(-X-.3,X+.3,-8.8+i*.42,-8.41+i*.42,6.1,6.2,PL2) for i in range(29)]; [box(-X,X,y,y+.16,5.85,6.1,PL_) for y in(-5,-2.2,.6,2.9)]
# right side: the shop front, folding wooden doors half open to the alley
box(X,X+.3,-8.8,-2.6,0,7,WP); box(X,X+.3,2.0,B+.3,0,7,WP); box(X,X+.3,-2.6,2.0,3.9,7,WP); box(X-.06,X+.34,-2.72,-2.58,0,3.95,JD); box(X-.06,X+.34,1.96,2.10,0,3.95,JD); box(X-.06,X+.34,-2.7,2.1,3.85,4.0,JD)
def leaf(y0,y1,x=X+.05):
    for a,b,c_,d_ in((y0,y0+.07,0,3.85),(y1-.07,y1,0,3.85),(y0,y1,0,.10),(y0,y1,1.15,1.25),(y0,y1,3.76,3.85),(y0,y1,2.45,2.51)): box(x,x+.07,a,b,c_,d_,JD)
    box(x+.02,x+.05,y0+.07,y1-.07,.10,1.15,JD); ym=(y0+y1)/2; box(x+.01,x+.05,ym-.02,ym+.02,1.25,3.76,JD)
leaf(1.2,1.96); leaf(.42,1.18); leaf(-2.58,-1.82)
# alley seen through the door
box(X+.3,9,-9,8,-.35,-.02,FL_); AL=flat('al',(.66,.62,.50),.85,0,None,.4,.8); box(7,7.4,-9,9,0,5.,AL)
# goods -----------------------------------------------------------
def candy(name,cs,sc=15.):
    k=N(name); k.co=k.n('ShaderNodeTexCoord').outputs['Object']; v_=k.n('ShaderNodeTexVoronoi',feature='F1'); k.set(v_.inputs['Vector'],k.co); v_.inputs['Scale'].default_value=sc; sp_=k.n('ShaderNodeSeparateColor'); k.set(sp_.inputs[0],v_.outputs['Color']); n=len(cs); r_=k.n('ShaderNodeValToRGB'); r_.color_ramp.interpolation='CONSTANT'; e=r_.color_ramp.elements
    while len(e)<n: e.new(.5)
    for i,(q_,c) in enumerate(zip(e,cs)): q_.position=i/n; q_.color=(*c,1)
    k.set(r_.inputs[0],sp_.outputs[0]); d=v_.outputs['Distance']; return k.surf(k.bsdf(Base_Color=k.mix(k.ramp(d,[(.42,0),(.80,.7)]),r_.outputs[0],(.02,.012,.008)),Roughness=.22,Coat_Weight=.8,Coat_Roughness=.04,Normal=k.bump(k.math('MULTIPLY',d,-1.),.9,.03)))
r_,y_,g_,o_,p_,wt,br_=(.62,.04,.03),(.80,.55,.06),(.10,.42,.12),(.80,.26,.03),(.78,.28,.38),(.78,.72,.60),(.20,.08,.03)
CD=[candy('c0',(r_,y_,g_,o_,wt)),candy('c1',(p_,wt,p_),18),candy('c2',(o_,y_),13),candy('c3',(br_,(.32,.15,.05)),20),candy('c4',(g_,(.35,.55,.12),wt),16),candy('c5',(r_,(.45,.02,.02)),22),candy('c6',((.75,.62,.36),(.62,.45,.20)),24),candy('c7',((.10,.25,.55),wt,r_),17)]
k=N('glass'); GS=k.bsdf(Base_Color=(.90,.97,.93),Roughness=.02,Transmission_Weight=1.,IOR=1.12); GLJ=clearglass('jarg')
def jar(x,y,z,q,c,lid):
    lathe([(0,.02),(.125,.02),(.13,.05),(.13,R.uniform(.17,.29)),(.11,.31) if 0 else (.10,.30),(0,.315)],c,28,(x,y,z),(0,0,R.random()*6),q); lathe([(0,0),(.14,0),(.152,.03),(.152,.33),(.115,.40),(.115,.43)],GLJ,32,(x,y,z),(0,0,0),q); lathe([(0,.43),(.128,.43),(.128,.50),(.11,.515),(0,.52)],lid,32,(x,y,z),(0,0,0),q)
def tin(x,y,z,q,c): lathe([(0,0),(.10,0),(.10,.26),(.095,.27),(0,.27)],c,28,(x,y,z),(0,0,0),q); lathe([(.1015,.06),(.1015,.19)],CRM,28,(x,y,z),(0,0,0),q)
def bottle(x,y,z,q,c,cap): lathe([(0,0),(.062,0),(.066,.02),(.066,.24),(.026,.36),(.024,.44),(0,.44)],c,24,(x,y,z),(0,0,0),q); lathe([(0,.44),(.032,.43),(.032,.465),(0,.47)],cap,16,(x,y,z),(0,0,0),q)
BG=flat('bg',(.05,.16,.05),.08,0,None,.1); BR=flat('bbr',(.10,.030,.008),.08,0,None,.1); BY=flat('by',(.66,.30,.03),.10,0,None,.1); LW=flat('lw',(.72,.70,.62),.4)
def packs(x,y,z,c,n):
    for i in range(n): box(x-.15,x+.15,y-.12,y+.12,z+i*.115,z+i*.115+.108,c)
def row(x0,x1,y,z,q,sd):
    q_=random.Random(sd); x=x0+.17
    while x<x1-.12:
        t=q_.random(); 
        if t<.46: jar(x,y+q_.uniform(-.03,.03),z,q*q_.uniform(.92,1.08),q_.choice(CD),q_.choice((RED,RED,CRM,GRN))); x+=.345*q
        elif t<.62: tin(x-.03,y,z,q*1.15,q_.choice((RED,BLU,GRN,GOLD))); tin(x-.03,y,z+.27*q*1.15,q*1.15,q_.choice((RED,BLU,GRN,GOLD))); x+=.27*q
        elif t<.80: [bottle(x-.05+i*.15,y+q_.uniform(-.03,.03),z,q*1.15,(b_:=q_.choice((BG,BR,BY))) if i==0 else b_,q_.choice((RED,GOLD))) for i in range(3)]; x+=.50*q
        else: packs(x+.02,y,z,q_.choice((RED,BLU,JD,CRM,flat('pk',(.66,.30,.05),.6))),q_.choice((2,3,4))); x+=.38*q
# back shelves
for i,z in enumerate((.42,1.20,1.98,2.76,3.54,4.30)):
    box(-X,X,B-.62+.02*i,B,z-.05,z,PL_); 
    if z<4.2: row(-X+.05,X-.35,B-.36,z,1.08,i*7+3)
for x in(-X,-.82,.80,X-.08): box(x,x+.08,B-.62,B,0,4.32,PL2)
box(-X,X,B-.58,B-.54,0,.38,PL2); row(-X+.1,X-.4,B-.32,4.30,1.05,91)
k_=box(-1.15,1.15,B-.70,B-.64,4.62,5.38,RED); text('柑仔店',(0,B-.72,4.99),(math.pi/2,0,0),.60,flat('sg',(.92,.66,.16),.5,0,None,.1),SF,.02)
sol+=[[x,B-.15,.62] for x in(-2.1,-1.25,-.4,.45,1.3,2.1)]
# left wall: glass counter cabinet and hanging things
box(-X,-X+.42,-1.9,1.9,0,1.0,PL_); box(-X-.02,-X+.47,-1.95,1.95,1.0,1.06,PL2); [box(-X+.42,-X+.43,-1.85+i*.94,-1.02+i*.94,.12,.90,PL2) for i in range(4)]
q_=random.Random(9)
for i in range(10): jar(-X+.22,-1.72+i*.36,1.06,q_.uniform(.98,1.15),CD[(i*3)%8],RED if i%3 else GRN)
for z in(2.05,2.85): box(-X,-X+.30,-1.9,1.9,z-.05,z,PL_); [tin(-X+.16,-1.7+i*.25,z,1.1,(RED,GOLD,BLU,GRN)[(i*5+int(z))%4]) if i%4 else bottle(-X+.16,-1.7+i*.25,z,1.2,(BG,BR,BY)[i%3],RED) for i in range(14)]
# lottery-pull boards, paper kites, brushes, calendar on strings
for i,(y,c) in enumerate(((2.35,RED),(2.62,GOLD))): box(-X,-X+.02,y-.12,y+.12,1.5+.0*i,2.5,c)
for x,y,c in((-1.75,1.2,CD[1]),(-1.45,1.25,CD[2]),(1.55,1.75,CD[0]),(1.85,1.7,CD[4])):
    tube([(x,y,6.0),(x,y,4.6)],.006,INK); [box(x-.13,x+.13,y-.015,y+.015,4.6-j*.27-.25,4.6-j*.27,c) for j in range(4)]
# green enamel lamp with a warm bulb
EM=N('bulb'); e=EM.n('ShaderNodeEmission'); e.inputs[0].default_value=(1,.62,.28,1); e.inputs[1].default_value=3; EMM=EM.surf(e.outputs[0])
for x,y in((0,.8),): tube([(x,y,6.1),(x,y,4.62)],.012,INK); lathe([(.05,.18),(.07,.13),(.33,.0),(.35,-.01),(.32,-.0),(.06,.11)],JD,48,(x,y,4.45),(0,0,0),1.15); blob((x,y,4.47),(.065,.065,.085),EMM)
# door side: stool, crates of bottles, broom, scale
stool(1.98,1.82,.25,.85); crate(-2.02,-2.35 if 0 else 2.0,0,.1,RED); crate(-2.02,2.0,.45,.16,flat('ye',(.70,.38,.03),.45)); sol.append([-2.0,2.0,.5]); [bottle(-2.30+(i%4)*.19,1.88+(i//4)*.2,.52,1.1,(BG,BR,BY)[i%3],RED) for i in range(8)]
sol+=[[-X+.1,y,.45] for y in(-1.6,-.9,-.2,.5,1.2)]
RI=flat('sack',(.55,.44,.27),.95,0,None,.35,6.); 
lathe([(0,0),(.27,.0),(.33,.12),(.33,.34),(.27,.46),(.29,.50),(.26,.48),(.24,.42),(0,.44)],RI,40,(2.05,2.35 if 0 else -1.95,0),(0,0,0),1.) if 0 else None
PR=plant(R,LM,ST,'broad',1.); pot_=lambda x,y,q:(lathe([(0,0),(.20,0),(.27,.36),(.30,.36),(.30,.43),(.26,.43),(.25,.37),(0,.36)],TER,48,(x,y,0),(0,0,0),q),obj('p',PR,(x,y,.36*q),(0,0,1.),q)); pot_(3.3,2.3,1.4); pot_(3.35,-2.9,1.4)
L=sun((-.74,.16,-.56),30.,.010,(1.,.80,.50)); world((.42,.60,.88),(.9,.94,.95),1.)
fill((0,-6.5,5.6),(0,1.5,1.2),(4.5,2.),200,(1,.93,.82)); fill((0,.2,5.7),(0,.6,0),(3.5,3.5),85,(1,.84,.62)); fill((2.3,-.4,2.4),(-2,.6,1.2),(2.2,2.6),70,(.86,.94,1.))
bake_env('shop',w,h,spp,L,5.,gz,sol,cam=((0,-7.2,4.4),(0,.1,1.0)),modes=sys.argv[4],ex=.55,extra=dict(box=[-X+.42,X,-2.3,B-.6]))
