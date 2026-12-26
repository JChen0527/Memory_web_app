import sys; sys.path.insert(0,'/home/user/render'); from scan import *
w,h,spp=map(int,sys.argv[1:4]); s=reset(w,h,spp); R=random.Random(4); q=random.Random(9); WZ=-.30
shore=lambda x: 6.1+.55*math.sin(x*.33+.6)+.25*math.sin(x*.9)
def gz(x,y):
    k=sst(1.8,4.,math.hypot(x,y-.4)); u=y-shore(x)+2.6; side=.42*sst(2.2,6.,abs(x))*sst(5.5,1.,y)
    return k*(.20*nz(x,y,.35,2)+side)+.028*nz(x,y,1.1,5)-(.115*max(0,u)**1.0 if u>0 else 0)
hold(20); S=scanmat('coast_sand_01',2.3,(1.95,1.78,1.52),.75,1.45,1.,.030,1.,WZ,.36,extra=ripples(6.,.55,(.35,1))); grid('ground',-11,11,-5.4,11,300,360,gz,S)
WM=watermat((.012,.105,.165),(.10,.42,.43),((6.7,.9,1.),(9.6,.75,.95),(14.5,.8,.8),(22,.7,.55))); o=grid('ground',-70,70,5.,58,240,240,lambda x,y:WZ+.05*math.sin(y*.9+.7*math.sin(x*.12))*sst(9,14,y),WM,1.7)
gk=dict(tint=(.92,.98,1.06),sat=.42,val=.82,wetz=WZ+.12); L1=lambda x:'LOD1' in x or 'LOD0' in x and 'LOD1' not in x and False; RB=sum([model(n_,L1,1.15,.30,**gk) for n_ in('namaqualand_boulder_03','namaqualand_boulder_04','boulder_01','namaqualand_boulder_05')],[])+model('rock_moss_set_01',lambda x:x[-1] in '46',1.15,.25,tint=(.95,1.,1.05),sat=.5,val=.8,wetz=WZ+.12); sol=[]
for x,y,a,z in((-2.75,3.4,.85,.1),(-3.7,4.6,1.35,.2),(-2.35,5.4,.55,.0),(2.9,4.5,.95,.05),(3.9,5.7,1.5,.2),(2.3,6.1,.5,-.1),(3.0,1.7,.42,.05),(-3.1,.7,.5,.08),(-5.4,8.5,1.7,-.1),(1.7,8.9,.8,-.2),(-1.9,10.4,.7,-.25),(6.2,10.,2.2,.1)): obj('rk',R.choice(RB),(x,y,gz(x,y)*(.4 if y>5 else 1)+z*a),(R.uniform(-.2,.2),R.uniform(-.2,.2),R.random()*6),(a,a*.9,a*.95)); sol.append([x,y,a*.9])
# sea stacks and a natural arch
ST_=scanmat('cliff_side',5.2,(.86,.95,1.05),.34,1.25,1.05,.16,1.,WZ+.5,.38,over=('coast_land_rocks_01',2.5,(.75,1.,.55),.30,'up'))
def grassy(m): # turf on whatever faces up, high enough above the spray
    t=m.node_tree; n=t.nodes.new; lk=t.links.new; b=next(x for x in t.nodes if x.type=='BSDF_PRINCIPLED'); old=b.inputs['Base Color'].links[0].from_socket; g=n('ShaderNodeNewGeometry'); a=n('ShaderNodeSeparateXYZ'); lk(g.outputs['Normal'],a.inputs[0]); no=n('ShaderNodeTexNoise'); no.inputs['Scale'].default_value=1.6; no.inputs['Detail'].default_value=8; lk(g.outputs['Position'],no.inputs['Vector']); ad=n('ShaderNodeMath'); lk(a.outputs[2],ad.inputs[0]); mu=n('ShaderNodeMath'); mu.operation='MULTIPLY'; mu.inputs[1].default_value=.7; lk(no.outputs['Fac'],mu.inputs[0]); lk(mu.outputs[0],ad.inputs[1]); r=n('ShaderNodeValToRGB'); lk(ad.outputs[0],r.inputs[0]); r.color_ramp.elements[0].position=.80; r.color_ramp.elements[1].position=.92; gr=n('ShaderNodeMix'); gr.data_type='RGBA'; lk(no.outputs['Fac'],gr.inputs[0]); gr.inputs[6].default_value=(.05,.085,.018,1); gr.inputs[7].default_value=(.20,.25,.06,1); mx=n('ShaderNodeMix'); mx.data_type='RGBA'; lk(r.outputs[0],mx.inputs[0]); lk(old,mx.inputs[6]); lk(gr.outputs[2],mx.inputs[7]); lk(mx.outputs[2],b.inputs['Base Color']); return m
grassy(ST_); GT_=leafmat('top',(.05,.10,.02),(.13,.18,.04),.3)
def stack(x,y,r,H,seed):
    n=90;m=70;v=[];f=[]
    for j in range(m+1):
        t=j/m; rr=r*(1.18-.42*t+.22*math.exp(-t*9)-.18*math.exp(-((t-.10)/.05)**2))*(1 if t<.93 else math.sqrt(max(0,1-((t-.93)/.07)**2)))
        for i in range(n): a=i/n*6.2832; c,s_=math.cos(a),math.sin(a); d=rr*(1+.34*mn.noise(Vector((c*1.1+seed,s_*1.1,t*1.6)))+.16*mn.noise(Vector((c*3+seed,s_*3,t*6)))+.06*mn.noise(Vector((c*9,s_*9+seed,t*22)))); v.append((x+c*d,y+s_*d,WZ-.3+H*t*(1+.12*mn.noise(Vector((c+seed,s_,0))))))
    for j in range(m): f+=[(j*n+i,j*n+(i+1)%n,(j+1)*n+(i+1)%n,(j+1)*n+i) for i in range(n)]
    obj('stack',mesh('stack',v,f,ST_,True)); 
STM=flat('stem',(.10,.09,.04)); BU=[plant(R,GT_,STM,'bush',.9) for _ in range(3)]
tw=lambda x,y,r,H,s_,**k: tower('stack',x,y,r,H,s_,ST_,'cliff_side',z0=WZ-.4,foot=.35,taper=.22,tile=5.2,crag=.42,top=.90,**k); tw(-8.6,30,3.2,9.,3.3); tw(-13.5,37,4.,6.8,8.1,sq=1.3); tw(-4.1,38,1.35,4.6,5.2); tw(12.5,41,3.5,7.6,12.4); tw(17.5,38,3.2,4.9,2.2,sq=1.3)
# leaning palms, beach grass, drift wood
PB=scanmat('palm_tree_bark',.75,(.78,.68,.58),.8,.85,1.1,.03); PL=real_leaf('frond',(.022,.060,.012),(.085,.125,.026),.34)
palm(R,-3.35,2.1,gz(-3.35,2.1),5.4,(1.7,.5),PB,PL,STM,1.05); palm(R,-4.6,4.4,.2,6.4,(1.2,1.4),PB,PL,STM,1.1); palm(R,4.7,3.6,.2,5.7,(-.9,1.6),PB,PL,STM,1.)
G=real_leaf('grass',(.09,.12,.035),(.34,.31,.14),.4); cl=[clump(R,38,.17,.22,.72,.0042,G,1.1) for _ in range(8)]
scatter(q,cl,520,(-7,7),(-4.8,3.6),gz,(.6,1.25),lambda x,y:abs(x)>1.9+.35*nz(x,y,.9,3) and nz(x,y,.55,7)>-.12)
VN=leafmat('vine',(.05,.13,.03),(.12,.22,.05),.4); PK=leafmat('pk',(.62,.16,.42),(.78,.34,.58),.5); sm_=[plant(R,VN,STM,'broad',.24) for _ in range(3)]; fl=[flower(R,STM,PK,.18) for _ in range(3)]
scatter(q,sm_,230,(-5,5),(-3.5,4.2),gz,(.6,1.2),lambda x,y:abs(x)>1.55 and nz(x,y,.8,17)>.12); scatter(q,fl,70,(-5,5),(-3.5,4.),gz,(.8,1.4),lambda x,y:abs(x)>1.6 and nz(x,y,.8,17)>.14)
DL=model('dead_tree_trunk',None,None,sat=.35,val=2.1)[0]; obj('tube',DL,(2.9,2.15,gz(2.9,2.15)+.02),(0,.03,-.62),1.); lg=0 and [(1.75+.30*t,2.75-.22*t+.10*math.sin(t*.8),gz(1.75+.30*t,2.75-.22*t)+.13+.02*math.sin(t*1.7)) for t in range(9)]; 0
# shells, star fish, pebbles
SH=[flat('sh%d'%i,c,.35,0,None,.25,30.) for i,c in enumerate(((.86,.78,.66),(.80,.52,.42),(.70,.60,.52),(.90,.86,.80)))]
def spiral(m,s_):
    v=[];f=[];n=14;T_=70
    for j in range(T_+1):
        t=j/T_; a=t*4*6.2832; r=.055*(1-t)**1.1+.001; cx,cy,cz=math.cos(a)*r*.75,math.sin(a)*r*.75,.13*t
        for i in range(n): b=i/n*6.2832; rr=r*.62; v.append(((cx+math.cos(a)*math.cos(b)*rr)*s_,(cy+math.sin(a)*math.cos(b)*rr)*s_,(cz+math.sin(b)*rr)*s_))
    for j in range(T_): f+=[(j*n+i,j*n+(i+1)%n,(j+1)*n+(i+1)%n,(j+1)*n+i) for i in range(n)]
    return mesh('lf',v,f,m,True)
def fan(m,s_):
    v=[(0,0,0)];n=36; f=[]
    for k_ in range(1,7):
        for i in range(n+1): a=math.radians(20+140*i/n); r=k_/6*(1+.03*math.cos(i*math.pi/1.5)); v.append((math.cos(a)*r*.08*s_,math.sin(a)*r*.09*s_,(.028*math.sin(r*2.6)+.004*math.cos(i*math.pi/1.5)*r)*s_))
    f+=[(0,1+i,2+i) for i in range(n)]
    for k_ in range(5): f+=[(1+k_*(n+1)+i,1+(k_+1)*(n+1)+i,2+(k_+1)*(n+1)+i,2+k_*(n+1)+i) for i in range(n)]
    return mesh('lf',v,f,m,True)
def star(m):
    v=[(0,0,.035)];n=60
    for k_ in(.35,.7,1.): 
        for i in range(n): a=i/n*6.2832; r=(.05+.10*abs(math.cos(a*2.5))**2.2)*k_; v.append((r*math.cos(a),r*math.sin(a),.035*(1-k_**2)))
    return mesh('lf',v,[(0,1+i,1+(i+1)%n) for i in range(n)]+[(1+k_*n+i,1+(k_+1)*n+i,1+(k_+1)*n+(i+1)%n,1+k_*n+(i+1)%n) for k_ in(0,1) for i in range(n)],m,True)
shl=[spiral(SH[0],1.3),spiral(SH[1],1.),fan(SH[1],1.),fan(SH[3],1.2),fan(SH[2],.9)]; sf=star(flat('star',(.74,.24,.07),.8,0,None,.35,40.))
LS=model('lambis_shell')[0]; [obj('lf',LS,(x,y,gz(x,y)+.004),(0,0,a),1.5) for x,y,a in((1.15,-1.75,.8),(-1.75,.2,2.4))]; WR=leafmat('wrack',(.035,.028,.012),(.10,.075,.03),.2); wr=[clump(R,26,.10,.05,.16,.006,WR,2.2) for _ in range(5)]; scatter(q,wr,210,(-5,5),(3.0,4.7),gz,(.6,1.3),lambda x,y:abs(y-3.75-.25*math.sin(x*1.3)-.2*nz(x,y,.9,4))<.16,0.,'lf',.5); scatter(q,shl,85,(-3.6,3.6),(-3.8,5.6),gz,(.4,.85),lambda x,y:math.hypot(x,y-.2)>1.1,.008,'lf',.7,.8)
for x,y in((-1.45,1.0),(1.35,-.75),(-1.15,-1.7),(2.0,3.6)): obj('lf',sf,(x,y,gz(x,y)+.006),(0,0,q.random()*6),q.uniform(1.,1.5))
pb=sum([model(n_,lambda x:'LOD2' in x,1.,.4,sat=.6,val=v_) for n_,v_ in(('stone_01',1.),('rock_07',.9),('namaqualand_boulder_05',1.5))],[])
scatter(q,pb,260,(-4,4),(-4,6.2),gz,(.006,.030),lambda x,y:nz(x,y,.7,31)>.02 or y>4,.0,'lf',3.)
def back():
    background(gz,S); D2=[(-6,-9),(5,-8),(-11,-6),(10,-11),(-3,-14),(3,-16),(-9,-17),(12,-3),(-13,2),(15,4),(-17,-12),(0,-21),(8,-20)]
    for x,y in D2: palm(q,x,y,gz(x,y),q.uniform(4.5,7),(q.uniform(-1.5,1.5),q.uniform(-1,1.5)),PB,PL,STM,q.uniform(.95,1.2))
    scatter(q,cl,3000,(-18,18),(-24,-4),gz,(.8,1.7),lambda x,y:nz(x,y,.3,7)>-.1); scatter(q,BU,500,(-24,24),(-34,-11),gz,(1.6,3.6)); scatter(q,shl+pb,60,(-3,3),(-4.4,-2),gz,(.3,.8),zo=.01)
    for i in range(16): x,y=q.uniform(-14,14),q.uniform(-13,-4); a=q.uniform(.5,1.5); obj('rk',q.choice(RB),(x,y,gz(x,y)+.1),(0,0,q.random()*6),(a,a,a*.8))
L=sun((-.50,-.62,-.56),26.,.010,(1.,.84,.62)); sky((.06,.22,.62),(.50,.72,.88),(.97,.96,.94),1.,.52,2.,3.); f=fog((-70,70,-5.3,58,-1,16),.0020,(.86,.94,1),.6)
bake_env('reef',w,h,spp,L,.95,gz,sol[:8],fogobj=f,modes=sys.argv[4],ex=-.1)
