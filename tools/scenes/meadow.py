import sys; sys.path.insert(0,'/home/user/render'); from kit import *; import kit,time
w,h,spp=map(int,sys.argv[1:4]); kinds=sys.argv[4].split(','); tag=sys.argv[5]
s=reset(w,h,spp,.55); R=random.Random(4)
P=plaster()
W=3.9; H=9.5
box(-W-.6,-W,-14,3.2,-1,H,P); box(-W-2.2,-W-1.4,3,12,-1,H,P); box(-W-.6,-W,10,30,-1,H,P)      # left
for y0,y1 in((-14,-.75),(3.0,7.6),(10.6,14.6),(17.4,30)): box(W,W+.9,y0,y1,-1,H,P)
box(-8,W+.9,-14,30,H,H+.6,P); box(-W-1,-1.15,24,24.6,-1,H,P); box(1.5,W+1,24,24.6,-1,H,P)
box(-W,W,13.4,13.9,7.2,H,P)
def gz(x,y): return .38*mn.noise(Vector((x*.32,y*.32,1)))+.10*mn.noise(Vector((x*1.1,y*1.1,4)))-.0
g=80; vs=[];fs=[]
for j in range(g*3+1):
    for i in range(g+1):
        x=(i/g-.5)*22; y=j/(g*3)*46-14; r=math.hypot(x,y); vs.append((x,y,gz(x,y)*min(1,r/2.2)-.05))
for j in range(g*3):
    for i in range(g): a=j*(g+1)+i; fs.append((a,a+1,a+g+2,a+g+1))
k=N('soil'); n=k.noise(6,8); soil=k.surf(k.bsdf(Base_Color=k.ramp(n,[(.3,(.02,.022,.008)),(.7,(.075,.07,.03))]),Roughness=1.)); obj('ground',mesh('g',vs,fs,soil,True))
G=leafmat('grass',(.045,.085,.012),(.15,.19,.035),.5); G2=leafmat('dry',(.25,.23,.08),(.38,.33,.13),.45); PM=leafmat('petal',(.75,.77,.68),(.9,.9,.84),.4)
cl=[clump(R,42,.3,.35,.85,.011,G,.75) for _ in range(10)]; dry=[clump(R,9,.22,.6,1.05,.007,G2,.9) for _ in range(5)]; fl=[flower(R,G,PM,R.uniform(.7,1.05)) for _ in range(6)]
def place(meshes,n,ys,sc,seed,thr=None):
    R=random.Random(seed); c=0
    while c<n:
        x=R.uniform(-W-.2,W+.5); y=R.uniform(*ys); r=math.hypot(x,y); c+=1
        if r<.62: continue
        if y>5 and mn.noise(Vector((x*.35+3,y*.22,7)))<-.12: continue
        if thr and mn.noise(Vector((x*.6,y*.6,9)))<thr: continue
        if y<-4.3 or (y<-3 and abs(x)>2.2): continue
        q=R.uniform(*sc); t=max(0,1-(r-.6)/.75); rot=Matrix.Rotation(R.random()*6.28,3,'Z')
        if t>0: ax=Vector((-y,x,0)).normalized(); rot=Matrix.Rotation(.75*t,3,ax)@rot; q*=1-.35*t
        o=obj('i',R.choice(meshes),(x,y,gz(x,y)*min(1,r/2.2)-.06)); o.rotation_euler=rot.to_euler(); o.scale=(q,q,q*R.uniform(.8,1.15))
place(cl,6000,(-5.0,6),(.65,1.1),1); place(cl,4200,(5,24),(.9,1.5),2); place(dry,1100,(-4.,12),(.7,1.1),3,.0); place(fl,950,(-4.2,11),(.75,1.25),5,-.02)
sun((-.72,-.30,-.62),15.,.012,(1.,.84,.58)); world((.42,.60,.85),(.85,.93,.95),1.0)
fog((-9,9,-8,30,-1,9.4),.011,(1,.96,.86),.45)
camera((-.15,-6.3,2.35),(0,0,1.75),math.radians(34.5),.06,6.0) if False else camera((-.15,-6.3,2.35),(0,0,1.72),math.radians(35),1.1,5.5)
core(.93)
if kinds==['pano']:
    c=D.objects['cam']; c.data.type='PANO'; c.data.panorama_type='EQUIRECTANGULAR'; c.data.dof.use_dof=False; c.location=(0,0,.95); c.rotation_euler=(math.pi/2,0,0)
    for n in('core','coreL'): D.objects.remove(D.objects[n])
    render(f'/home/user/render/{tag}_pano.png'); print('RENDER pano'); sys.exit()
for kd in kinds:
    if 'ball' in D.objects: D.objects.remove(D.objects['ball'])
    b,k=ball(kd,.62,.93); b.rotation_euler=(.4,.2,1.1)
    t=time.time(); render(f'/home/user/render/{tag}_{kd}.png'); print('RENDER',kd,round(time.time()-t),'s')
