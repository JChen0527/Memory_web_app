import sys; sys.path.insert(0,'/home/user/render'); from kit import *; import time
w,h,spp=map(int,sys.argv[1:4]); modes=sys.argv[4].split(','); tag=sys.argv[5]
s=reset(w,h,spp,0); R=random.Random(3); s.view_settings.look='None'; s.view_settings.view_transform='Standard'; s.cycles.sample_clamp_indirect=0
P=plaster((.74,.71,.63)); X=2.15; B=2.3
box(-X-.5,-X,-7,B+.5,-.5,9,P); box(-X-.5,X+.5,B,B+.5,-.5,9,P); box(-X-1,X+1,-7,B+.5,8,8.5,P)
for a in((X,X+.4,-7,-1.7,-.5,9),(X,X+.4,.7,B+.5,-.5,9),(X,X+.4,-1.7,.7,-.5,.8),(X,X+.4,-1.7,.7,6.2,9),(X,X+.4,-.56,-.44,.8,6.2)): box(*a,P)
k=N('floor'); k.co=k.n('ShaderNodeNewGeometry').outputs['Position']; n=k.noise(1.4,9,.65); n2=k.noise(14,8,.7); fl=k.surf(k.bsdf(Base_Color=k.mix(k.ramp(n,[(.35,0),(.65,1)]),(.40,.37,.31),(.60,.56,.48)),Roughness=k.ramp(n,[(.35,.28),(.6,.75)]),Normal=k.bump(k.math('ADD',n2,n),.15,.02))); box(-X-.5,X+.5,-7,B+.5,-.4,0,fl)
G=leafmat('grass',(.045,.085,.012),(.15,.19,.035),.5); PM=leafmat('petal',(.75,.77,.68),(.9,.9,.84),.4)
cl=[clump(R,34,.12,.14,.5,.007,G,.8) for _ in range(6)]; fw=[flower(R,G,PM,R.uniform(.45,.7)) for _ in range(4)]
for i in range(230):
    if R.random()<.55: x,y=R.uniform(-X,X),B-abs(R.gauss(0,.11))
    else: x,y=-X+abs(R.gauss(0,.09)),R.uniform(-1.5,B)
    if mn.noise(Vector((x*1.2,y*1.2,2)))<-.12: continue
    obj('g',R.choice(cl if R.random()<.88 else fw),(x,y,-.02),(R.uniform(-.1,.3),R.uniform(-.1,.2),R.random()*6),R.uniform(.5,1.05))
L=sun((-.70,.32,-.64),11.,.018,(1.,.80,.52)); wd=world((.42,.60,.85),(.85,.93,.95),2.4)
bg=wd.node_tree.nodes['Background']
CAM=((0,-7.6,4.3),(0,.1,1.05),math.radians(35)); c=camera(*CAM)
for m in modes:
    L.hide_render=(m=='amb'); bg.inputs[1].default_value=0 if m=='sun' else 2.4
    s.view_settings.exposure=-1. if m!='pano' else -2.
    if m=='pano': c.data.type='PANO'; c.data.panorama_type='EQUIRECTANGULAR'; c.location=(0,.2,1.1); c.rotation_euler=(math.pi/2,0,0); s.render.resolution_x=1024; s.render.resolution_y=512
    t=time.time(); render(f'/home/user/render/{tag}_{m}.png'); print('RENDER',m,round(time.time()-t),'s')
