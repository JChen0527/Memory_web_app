import sys; sys.path.insert(0,'/home/user/render'); from kit import *; import time
w,h,spp=map(int,sys.argv[1:4]); kinds=sys.argv[4].split(','); tag=sys.argv[5]
s=reset(w,h,spp,-.75,'AgX - High Contrast'); R=random.Random(8)
def path(y): return -.62*abs(y)**1.25*.55 if y<0 else 0
def base(x,y): return .55*mn.noise(Vector((x*.16,y*.16,2)))*min(1,math.hypot(x,y)/3)+.10*mn.noise(Vector((x*.7,y*.7,5)))+.018*mn.noise(Vector((x*3.5,y*3.5,1)))+(.035*max(0,y-6))
def gz(x,y):
    z=base(x,y); d=abs(x-path(y))*(.86 if y<-.5 else 1) if y<0 else math.hypot(x,y)
    if y<1.4:
        W_=.62; z-= .30*max(0,1-(d/W_)**2)**.8; z+=.13*math.exp(-((d-W_-.12)/.13)**2)*(1+.6*mn.noise(Vector((x*5,y*5,3)))); 
        if d<W_: z+=.02*mn.noise(Vector((x*9,y*9,7)))
    return z
def grid(x0,x1,y0,y1,nx,ny):
    v=[(x0+(x1-x0)*i/nx,(yy:=y0+(y1-y0)*(j/ny)**1.7),gz(x0+(x1-x0)*i/nx,yy)) for j in range(ny+1) for i in range(nx+1)]
    return v,[(a:=j*(nx+1)+i,a+1,a+nx+2,a+nx+1) for j in range(ny) for i in range(nx)]
def snowmat():
    k=N('snow'); k.co=k.n('ShaderNodeNewGeometry').outputs['Position']; n=k.noise(28,8,.75); g=k.noise(170,3,.7)
    return k.surf(k.bsdf(Base_Color=(.87,.90,.94),Roughness=k.ramp(g,[(.5,.7),(.72,.22)]),Subsurface_Weight=.6,Subsurface_Radius=(.10,.16,.24),Subsurface_Scale=.35,Normal=k.bump(k.math('ADD',k.math('MULTIPLY',n,.6),k.math('MULTIPLY',g,.5)),.45,.03)))
S=snowmat(); v,f=grid(-9,9,-5.2,34,420,520); obj('snow',mesh('snow',v,f,S,True))
# crumbs thrown up by the rolling ball
cr=[]
for q in range(5):
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=2,radius=1); o=bpy.context.object
    for vv in o.data.vertices: vv.co*=1+.45*mn.noise(vv.co*1.6+Vector((q*3,0,0)))
    o.data.materials.append(S); bpy.ops.object.shade_smooth(); o.location=(0,-60,-9); cr.append(o.data)
for i in range(1500):
    y=R.uniform(-4.4,.9); d=(.62+abs(R.gauss(.12,.2)))*R.choice((-1,1)); x=(path(y)+d*1.15) if y<0 else d*1.2
    r=R.random()**3*.036+.005; obj('c',R.choice(cr),(x,y,gz(x,y)+r*.3),(R.random()*6,R.random()*6,0),r)
# pines
k=N('bark'); k.co=k.n('ShaderNodeNewGeometry').outputs['Position']; m=k.n('ShaderNodeMapping'); k.set(m.inputs[0],k.co); m.inputs['Scale'].default_value=(1,1,.22); vb=k.voro(7,'DISTANCE_TO_EDGE',m.outputs[0]); nb=k.noise(5,8,.7,1,m.outputs[0]); hh=k.math('ADD',k.ramp(vb,[(0,0),(.22,1)]),k.math('MULTIPLY',nb,.7))
bc=k.mix(k.ramp(hh,[(.3,0),(1.,1)]),(.018,.010,.007),(.155,.085,.05)); sep=k.n('ShaderNodeSeparateXYZ'); k.set(sep.inputs[0],k.n('ShaderNodeNewGeometry').outputs['Normal'])
fr=k.ramp(k.math('ADD',k.math('MULTIPLY',sep.outputs[0],.35),k.noise(4,8,.75)),[(.66,0),(.74,1)]); bark=k.surf(k.bsdf(Base_Color=k.mix(fr,bc,(.8,.85,.9)),Roughness=.95,Normal=k.bump(hh,1.,.09)))
nd=leafmat('needle',(.012,.026,.014),(.03,.05,.022),.25)
def trunk(x,y,r,H=15):
    n=28;m=44; z0=gz(x,y)-.3; vs=[];fs=[]; lx,ly=R.uniform(-.03,.03),R.uniform(-.03,.03)
    for j in range(m+1):
        z=H*j/m; rr=r*(1-.45*j/m)*(1+.9*math.exp(-z*1.9)) 
        for i in range(n):
            a=i/n*6.283; q=rr*(1+.10*mn.noise(Vector((math.cos(a)*1.6+x,math.sin(a)*1.6,z*.8)))+.18*math.exp(-z*1.6)*math.sin(a*4+x)); vs.append((x+lx*z+math.cos(a)*q,y+ly*z+math.sin(a)*q,z0+z))
    for j in range(m):
        for i in range(n): a=j*n+i;b=j*n+(i+1)%n; fs.append((a,b,b+n,a+n))
    obj('trunk',mesh('t',vs,fs,bark,True)); return lx,ly,z0
spray=[]
for q in range(4):  # a bough: twigs with needles
    vs=[];fs=[];RR=random.Random(q)
    for b in range(15):
        t=b/15; side=(-1 if b%2 else 1); base_=Vector((0,t*1.7,-.35*t*t)); d=Vector((side*(1-t*.6),.65,-.15-.2*RR.random())).normalized(); L=.75*(1-t*.6)
        for n_ in range(46):
            u=n_/46; p=base_+d*L*u; nn=Vector((RR.gauss(0,1),RR.gauss(0,1)+.5,RR.gauss(0,.8))).normalized()*.13; o_=nn.orthogonal().normalized()*.0045; i=len(vs); vs+=[p-o_,p+o_,p+nn]; fs.append((i,i+1,i+2))
    spray.append(mesh('sp',vs,fs,nd))
def pine(x,y,r,crown,H=15):
    lx,ly,z0=trunk(x,y,r,H)
    for i in range(int(26*(H-crown)/9)):
        z=R.uniform(crown,H); a=R.random()*6.283; o=obj('b',R.choice(spray),(x+lx*z,y+ly*z,z0+z),(R.uniform(-.35,.05),R.uniform(-.3,.3),a),R.uniform(.9,1.7)*(1.15-.5*(z-crown)/(H-crown)))
    for i in range(7):  # dead twigs
        z=R.uniform(1.8,crown); a=R.random()*6.283; L=R.uniform(.4,1.3); p=Vector((x+lx*z,y+ly*z,z0+z)); d=Vector((math.cos(a),math.sin(a),R.uniform(-.25,.2))); q=p+d*L; e=Vector((0,0,.016)); g_=d.cross(e); obj('tw',mesh('tw',[p-e,p+g_,p+e,q],[(0,1,3),(1,2,3),(2,0,3)],bark))
for x,y,r,c in((-2.05,2.6,.40,6.5),(2.75,4.4,.36,6.),(-4.2,6.,.33,5.5),(1.5,10.5,.30,5.5),(-1.6,12.5,.27,6),(4.6,9.5,.34,5),(3.0,15,.28,5),(-3.7,15.5,.3,5),(-6.3,11,.33,5),(.15,20,.27,5.5),(6.6,15,.3,5),(-2.4,22,.27,5),(2.2,25,.28,5),(4.9,22,.3,5),(-5.4,21,.3,5),(-.9,29,.28,5),(8,25,.3,5),(-8,27,.3,5)): pine(x,y,r,c)
for i in range(26): x=R.choice((-1,1))*R.uniform(2.5,16); pine(x,R.uniform(26,33),.27,4)
# half-buried rocks and dry stalks
stalk=[clump(R,7,.12,.35,.8,.006,leafmat('st',(.30,.2,.09),(.42,.30,.15),.4),.8) for _ in range(4)]
for i in range(110):
    x,y=R.uniform(-3.5,3.5),R.uniform(-3.2,9)
    if abs(x-path(y))<1.15 or mn.noise(Vector((x*.8,y*.8,3)))<.05: continue
    obj('s',R.choice(stalk),(x,y,gz(x,y)-.05),(0,0,R.random()*6),R.uniform(.6,1.1))
sun((-.42,-.74,-.50),26.,.010,(1.,.74,.42)); world((.30,.45,.72),(.95,.84,.70),.42)
fog((-14,14,-4.5,36,-1,15),.016,(1,.88,.70),.74)
core(.80)
camera((.1,-6.2,2.2),(0,0,1.62),math.radians(35),1.2,5.4)
for kd in kinds:
    if 'ball' in D.objects: D.objects.remove(D.objects['ball'])
    b,k=ball(kd,.60,.80); b.rotation_euler=(0,0,.6)
    t=time.time(); render(f'/home/user/render/{tag}_{kd}.png'); print('RENDER',kd,round(time.time()-t),'s')
