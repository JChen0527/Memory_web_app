import sys; sys.path.insert(0,'/home/user/render')
src=open('/home/user/render/e_city.py').read().split('# left: low tiled')[0].split("floor=tiles")[0]; exec(src); s.cycles.max_bounces=9
CON=flat('con',(.40,.38,.33),.9,0,None,.55,1.1); WH=flat('wh',(.66,.64,.55),.8,0,None,.45,.9); GRN=flat('grn',(.10,.24,.19),.55,0,None,.45,2.5); STL=flat('stl',(.40,.40,.37),.45,.55,None,.6,3.); RST=flat('rst',(.24,.10,.045),.85,.2,None,.6,4.); RED=flat('red',(.52,.025,.018),.38,0,None,.25,3.); BLU=flat('blu',(.03,.12,.30),.4,0,None,.3,3.); PVC=flat('pvc',(.52,.52,.46),.45,0,None,.4,2.); GOLD=flat('gold',(.75,.48,.10),.35,.6,None,.2); PAP=flat('pap',(.58,.035,.02),.75,0,None,.25,5.); INK=flat('ink',(.012,.010,.008),.6); WOOD=flat('wood',(.22,.11,.05),.65,0,None,.6,4.); TER=flat('ter',(.40,.155,.07),.85,0,None,.45,5.); DRK=flat('drk',(.03,.03,.028),.6); CRM=flat('crm',(.62,.52,.32),.6,0,None,.4,1.5)
def text(t,loc,rot,size,mat,font=F,ex=.004,vert=False):
    c=D.curves.new('t','FONT'); c.body='\n'.join(t) if vert else t; c.font=font; c.size=size; c.extrude=ex; c.align_x='CENTER'; c.align_y='CENTER'; c.space_line=.92; c.materials.append(mat); return obj('t',c,loc,rot)
X=2.45;B=3.1
# terrazzo floor with brass strips
k=N('terr'); k.co=k.n('ShaderNodeNewGeometry').outputs['Position']; c=(.46,.43,.36)
for sc,cc,t in((16,(.10,.10,.09),.33),(23,(.50,.24,.15),.30),(19,(.72,.70,.64),.36),(31,(.20,.28,.22),.27)):
    v_=k.n('ShaderNodeTexVoronoi',feature='F1'); k.set(v_.inputs['Vector'],k.co); v_.inputs['Scale'].default_value=sc; sp_=k.n('ShaderNodeSeparateColor'); k.set(sp_.inputs[0],v_.outputs['Color']); m_=k.math('MULTIPLY',k.ramp(v_.outputs['Distance'],[(t,1),(t+.04,0)]),k.ramp(sp_.outputs[0],[(.52,0),(.54,1)])); c=k.mix(m_,c,cc)
wr=k.noise(1.2,8,.7); FLR=k.surf(k.bsdf(Base_Color=k.mix(k.ramp(wr,[(.45,0),(.7,.5)]),c,(.10,.075,.045)),Roughness=k.ramp(wr,[(.35,.14),(.7,.42)]))); box(-X-.4,X+.4,-8.6,B+.4,-.3,0,FLR)
for x in(-1.65,-.02,1.6): box(x,x+.02,-8.6,B,0,.002,GOLD)
for y in(-3.4,-1.6,.2,2.): box(-X,X,y,y+.02,0,.002,GOLD)
UP=flat('up',(.66,.60,.44),.85,0,None,.32,.8); LO=flat('lo',(.13,.31,.25),.45,0,None,.30,1.2); LINE=flat('line',(.45,.10,.05),.5)
def wall(x0,x1,y0,y1):
    box(x0,x1,y0,y1,0,1.3,LO); box(x0,x1,y0,y1,1.34,7,UP); box(x0-.004,x1+.004,y0-.004,y1+.004,1.3,1.34,LINE)
wall(-X-.3,-X,-8.6,B+.3); wall(-X-.3,X+.3,B,B+.3); box(-X-.4,X+.4,-8.6,B+.4,6.2,6.5,UP); box(-X-.4,X+.4,-8.9,-8.6,0,7,UP)
# right wall with a window and iron flower grille
Y0,Y1,Z0,Z1=-1.7,1.5,1.05,4.6; box(X,X+.3,-8.6,Y0,1.34,7,UP); box(X,X+.3,Y1,B+.3,1.34,7,UP); box(X,X+.3,Y0,Y1,Z1,7,UP); box(X,X+.3,-8.6,B+.3,0,Z0,LO); box(X,X+.3,-8.6,Y0,Z0,1.3,LO); box(X,X+.3,Y1,B+.3,Z0,1.3,LO); box(X-.12,X+.34,Y0-.05,Y1+.05,Z0-.02,Z0+.06,WOOD)
for y in(Y0,-.12,Y1-.09): box(X+.02,X+.12,y,y+.09,Z0,Z1,WOOD)
for z in(Z0+.05,3.3,Z1-.08): box(X+.02,X+.12,Y0,Y1,z,z+.08,WOOD)
gx=X+.24
for i in range(9): y=Y0+(Y1-Y0)*i/8; tube([(gx,y,Z0),(gx,y,Z1)],.018,GRN)
for j in range(7): z=Z0+(Z1-Z0)*j/6; tube([(gx,Y0,z),(gx,Y1,z)],.018,GRN)
for i in range(4):
    for j in range(3):
        cy=Y0+.4+i*.8;cz=Z0+.59+j*1.183
        for q in range(8): a0=q*.7854; tube([(gx,cy+.36*math.sin(t*math.pi/12)*math.cos(a0+.38*math.cos(t*math.pi/12)),cz+.36*math.sin(t*math.pi/12)*math.sin(a0+.38*math.cos(t*math.pi/12))) for t in range(13)],.013,GRN)
        tube([(gx,cy+.09*math.cos(a*.5236),cz+.09*math.sin(a*.5236)) for a in range(13)],.013,GRN)
# back wall: cabinet, calendar, clock, thermos, enamel, books, radio
box(-2.35,-.55,B-.62,B,0,1.55,WOOD); 
for i in range(3): box(-2.29+i*.59,-1.78+i*.59,B-.65,B-.6,.12,1.42,flat('dw',(.26,.135,.06),.45,0,None,.4,5.)); lathe([(0,0),(.03,0),(.03,.03),(0,.04)],GOLD,16,(-2.04+i*.59,B-.65,.8),(math.pi/2,0,0))
box(-2.42,-.48,B-.70,B,1.55,1.62,WOOD); sol=[[-2.,B-.1,.5],[-1.4,B-.1,.5],[-.8,B-.1,.5]]
box(-2.2,-1.45,B-.5,B-.18,1.62,2.05,flat('rad',(.30,.14,.07),.35,0,None,.3)); box(-2.15,-1.80,B-.52,B-.5,1.68,1.99,CRM); lathe([(0,0),(.055,0),(.055,.03),(0,.03)],GOLD,24,(-1.6,B-.5,1.9),(math.pi/2,0,0)); tube([(-1.5,B-.3,2.05),(-1.25,B-.25,2.75)],.006,STL)
lathe([(0,0),(.15,0),(.16,.05),(.16,.42),(.10,.55),(.08,.62),(.09,.66),(0,.68)],RED,48,(-1.1,B-.35,1.62)); lathe([(0,0),(.09,0),(.10,.16),(.105,.17),(.09,.16),(0,.02)],flat('en',(.72,.72,.68),.25),32,(-.75,B-.4,1.62))
box(.35,1.15,B-.03,B,2.35,3.55,flat('cal',(.72,.70,.62),.8,0,None,.15)); box(.35,1.15,B-.035,B-.028,3.12,3.55,RED); text('福',(.75,B-.05,3.33),(math.pi/2,0,0),.34,GOLD,SF); text('25',(.75,B-.05,2.80),(math.pi/2,0,0),.46,RED,SF); text('宜 歸家 會友',(.75,B-.05,2.47),(math.pi/2,0,0),.10,INK)
lathe([(0,0),(.36,0),(.40,.03),(.40,.10),(.36,.10),(.355,.05),(0,.05)],WOOD,64,(-1.4,B,4.0),(math.pi/2,0,0)); lathe([(0,0),(.34,0),(.34,.055),(0,.055)],flat('dial',(.74,.72,.64),.3),48,(-1.4,B-.0,4.0),(math.pi/2,0,0))
for a,l,wd in((.9,.2,.016),(3.5,.28,.011)): box(0,0.001,0,.001,0,.001,INK); tube([(-1.4,B-.07,4.0),(-1.4+l*math.sin(a),B-.07,4.0+l*math.cos(a))],wd,INK)
for i in range(12): a=i*.5236; tube([(-1.4+.28*math.sin(a),B-.06,4+.28*math.cos(a)),(-1.4+.315*math.sin(a),B-.06,4+.315*math.cos(a))],.006,INK)
LM=leafmat('lf1',(.035,.095,.014),(.10,.20,.03),.45); LM3=leafmat('lf3',(.02,.06,.02),(.05,.11,.03),.35); ST=flat('st',(.10,.09,.03))
def pot(x,y,q,mat,pl,ps,z=0):
    lathe([(0,0),(.20,0),(.27,.36),(.30,.36),(.30,.43),(.26,.43),(.25,.37),(0,.36)],mat,48,(x,y,z),(0,0,0),q); obj('p',pl,(x,y,z+.36*q),(0,0,R.random()*6),ps)
pot(1.95,B-.45,1.35,TER,plant(R,LM,ST,'broad',1.2),1.15); sol.append([1.95,B-.45,.42]); pot(X+.02,-1.2,.45,TER,plant(R,LM3,ST,'bush',.8),.7,Z0+.06); pot(X+.02,1.0,.4,BLU,plant(R,LM,ST,'sword',.7),.6,Z0+.06)
# folding wooden screen/door edge, slippers, woven mat
k=N('mat'); k.co=k.n('ShaderNodeNewGeometry').outputs['Position']; wv=k.n('ShaderNodeTexChecker'); k.set(wv.inputs['Vector'],k.co); wv.inputs['Scale'].default_value=26; wv.inputs['Color1'].default_value=(.46,.33,.15,1); wv.inputs['Color2'].default_value=(.30,.20,.085,1); MT=k.surf(k.bsdf(Base_Color=k.mix(k.ramp(k.noise(3,6),[(.4,0),(.7,.4)]),wv.outputs[0],(.16,.10,.05)),Roughness=.8,Normal=k.bump(wv.outputs[1],.5,.01))); box(-1.9,1.5,-1.9,1.5,0,.016,MT)
box(-1.93,-1.86,-1.93,1.53,0,.022,GRN); box(1.46,1.53,-1.93,1.53,0,.022,GRN)
L=sun((-.74,.20,-.58),30.,.010,(1.,.80,.50)); world((.42,.60,.88),(.9,.94,.95),1.); 
bake_env('room',w,h,spp,L,5.,gz,sol,cam=((0,-7.2,4.4),(0,.1,1.0)),modes=sys.argv[4],ex=.55,extra=dict(box=[-X,X,-2.3,B]))
