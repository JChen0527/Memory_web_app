# The panorama used inside the ball: same scenes, with the half behind the visitor built too, shot with a real shallow depth of field
import sys
tag,W0,SPP=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]); sys.argv=['x','624','1350',str(SPP),'none']
src=open(f'/home/user/render/e_{tag}.py').read(); i=src.index("L=sun("); SRC=src; tail=src[i:src.index("bake_env(")]; TAIL=tail; exec(src[:i],globals()); tail=TAIL
before=set(D.objects)
def noshadow():
    for o in set(D.objects)-before: o.visible_shadow=False
if tag in('forest','snow'):
    mat=G0 if tag=='forest' else S
    g2=lambda x,y: gz(x,y)*(1 if abs(x)<11 else 1)
    def patch(x0,x1,y0,y1,n,m): obj('gb',mesh('gb',[(x0+(x1-x0)*i/n,y0+(y1-y0)*j/m,gz(x0+(x1-x0)*i/n,y0+(y1-y0)*j/m)) for j in range(m+1) for i in range(n+1)],[(q:=j*(n+1)+i,q+1,q+n+2,q+n+1) for j in range(m) for i in range(n)],mat,True))
    patch(-30,30,-40,-5.4,300,200); patch(-30,-11,-5.4,20,90,120); patch(11,30,-5.4,20,90,120)
    q=random.Random(77); TB=[(-2.5,-3.9,.40,6.5),(2.9,-4.6,.42,6.5),(.35,-7.6,.36,6),(-5.2,-6.2,.36,6),(5.6,-7.4,.36,6),(-1.9,-10.5,.32,6),(3.0,-11.5,.32,6),(-7.6,-1.6,.40,6),(7.8,-1.9,.38,6),(-8.6,3.4,.36,6),(10.2,1.6,.36,6)]
    while len(TB)<58:
        a=q.uniform(-2.25,2.25); r=q.uniform(8.5,25); x=math.sin(a)*r; y=-math.cos(a)*r
        if y<6 and (abs(x)>9 or y<-8) and all(math.hypot(x-t[0],y-t[1])>1.7 for t in TB): TB.append((x,y,q.uniform(.27,.38),q.uniform(4.5,6.5)))
    for t in TB: pine(q,gz,bark,sp,*t)
    noshadow(); far=lambda x,y,m:all(math.hypot(x-t[0],y-t[1])>t[2]+m for t in TB)
    def sc(ms,n,r0,r1,s0,s1,zo=-.03):
        for _ in range(n):
            a=q.uniform(-2.3,2.3); r=r0+(r1-r0)*q.random()**1.5; x=math.sin(a)*r; y=-math.cos(a)*r
            if y<-1 and far(x,y,.05): obj('v2',q.choice(ms),(x,y,gz(x,y)+zo),(q.uniform(-.15,.15),q.uniform(-.15,.15),q.random()*6.28),q.uniform(s0,s1))
    for x,y,z in((-1.5,-3.3,.42),(1.35,-3.9,.6),(3.6,-2.9,.5),(-3.9,-3.4,.7),(.1,-6.2,.85),(-3.2,-8.,1.1),(4.6,-9.,1.2)): obj('rk',q.choice(rk),(x,y,gz(x,y)+z*.17),(q.random()*.5,q.random()*.5,q.random()*6),(z,z*.9,z*.72))
    if tag=='forest':
        sc(cl,4200,2.6,17,.6,1.25); sc(fe,240,2.9,15,.8,1.35); sc(bu,46,4.6,16,.8,1.6); sc(br,120,2.8,11,.6,1.2)
        for _ in range(2600): a=q.uniform(-1.8,1.8); r=1.8+12*q.random()**1.4; x=math.sin(a)*r; y=-math.cos(a)*r; obj('lf',q.choice(lf),(x,y,gz(x,y)+.005),(q.uniform(-.3,.3),q.uniform(-.3,.3),q.random()*6.28),q.uniform(.7,1.4))
        tube([(-3.4+i*.62,-5.3-.10*i,gz(-3.4+i*.62,-5.3-.10*i)+.25) for i in range(8)],.28,bark)
        for cx,cy in((-1.0,-2.6),(1.9,-3.0),(-2.7,-2.5)):
            for i in range(7): x=cx+q.gauss(0,.14);y=cy+q.gauss(0,.14);z=q.uniform(.7,1.5); lathe([(.018,0),(.014,.09),(.012,.12)],MS,16,(x,y,gz(x,y)),(0,0,0),z); lathe([(.012,.105),(.055,.10),(.060,.112),(.045,.140),(.0,.155)],MU,24,(x,y,gz(x,y)),(0,0,0),z)
    else:
        for x,y,z in((-1.4,-5.0,1.),(1.7,-6.1,1.25),(4.3,-4.6,.95),(-4.4,-5.2,1.15),(-.4,-9.2,1.5),(6.6,-4.2,1.2),(-6.7,-3.8,1.1)):
            for i in range(24): u=z*(.12+1.9*i/24); a=i*2.4; obj('b',q.choice(sp),(x,y,gz(x,y)+u),(-.45-.25*q.random(),0,a),z*(.62-.5*i/24))
        sc(stk,150,2.4,12,.6,1.15,-.05)
        P=[(-6.4+1.9*i,-7.4-.18*i) for i in range(8)]
        for i,(x,y) in enumerate(P):
            tube([(x,y,gz(x,y)-.2),(x+.03,y,gz(x,y)+1.05)],.085,WD)
            if i: a,b=P[i-1],P[i]; [tube([(a[0]-.1,a[1],gz(*a)+z),(b[0]+.1,b[1],gz(*b)+z+.05)],.05,WD) for z in(.42,.82)]
        # a small wooden cabin with a lit window
        cab=bpy.data.objects.new('cab',None); s.collection.objects.link(cab); b0=set(D.objects); z=gz(-2.2,-13.5)-.2
        box(-1.9,1.9,-1.4,1.4,0,2.3,WD); [box(-1.95,1.95,1.38,1.46,.08+i*.24,.26+i*.24,WD) for i in range(9)]
        obj('rf',mesh('rf',[(-2.4,-1.9,2.1),(2.4,-1.9,2.1),(2.4,0,3.5),(-2.4,0,3.5),(-2.4,1.9,2.1),(2.4,1.9,2.1),(-2.4,-1.9,2.4),(2.4,-1.9,2.4),(2.4,0,3.85),(-2.4,0,3.85),(-2.4,1.9,2.4),(2.4,1.9,2.4)],[(0,1,2,3),(3,2,5,4),(6,7,8,9),(9,8,11,10),(4,5,11,10),(0,3,9,6),(3,4,10,9),(1,2,8,7),(2,5,11,8)],SW))
        k=N('win'); e=k.n('ShaderNodeEmission'); e.inputs[0].default_value=(1,.52,.16,1); e.inputs[1].default_value=9; k.surf(e.outputs[0]); [box(a,a+.75,1.47,1.50,.95,1.7,k.m) for a in(-1.4,.55)]
        for o in set(D.objects)-b0: o.parent=cab
        cab.location=(-2.2,-13.5,z); cab.rotation_euler=(0,0,.22)
    def fogbox(): return fog((-30,30,-40,36,-2,15),.017 if tag=='forest' else .014,(1,.93,.80) if tag=='forest' else (1,.90,.74),.72)
else:
    q=random.Random(5); Y0,Y1=-6.,-22.
    box(-7,6,-34,-6,-.3,0,floor)
    # the other end of the alley: houses on both sides, a red gate, a facade closing the view
    box(-W-.5,-W,-13,-6,0,6.6,WT); box(-W-.5,-W,-22,-13,0,5.2,GT); box(W,W+.5,-14,-6,0,6.6,WT); box(W,W+.5,-22,-14,0,7.4,WH)
    def doorL(x,sg,y,m,wd=.62):  # panelled iron gate
        box(min(x,x+sg*.06),max(x,x+sg*.06),y-wd-.08,y+wd+.08,0,2.5,CON); [box(min(x+sg*.05,x+sg*.12),max(x+sg*.05,x+sg*.12),y+a,y+a+wd-.04,.05,2.38,m) for a in(-wd,.04)]
        for a in(-wd+.08,.12): [box(min(x+sg*.12,x+sg*.15),max(x+sg*.12,x+sg*.15),y+a,y+a+wd-.2,z,z+.6,m) for z in(.2,.95,1.65)]
    def grille(x,sg,y,z,w=1.5,h=1.2,m=GRN):
        box(min(x,x+sg*.02),max(x,x+sg*.02),y-w/2,y+w/2,z,z+h,DRK); X=x+sg*.16
        for i in range(9): tube([(X,y-w/2+w*i/8,z),(X,y-w/2+w*i/8,z+h)],.013,m)
        for i in range(4): tube([(X,y-w/2,z+h*i/3),(X,y+w/2,z+h*i/3)],.016,m)
        box(min(x,x+sg*.5),max(x,x+sg*.5),y-w/2-.15,y+w/2+.15,z+h+.12,z+h+.17,AWB)
    AWB=flat('awb',(.16,.33,.36),.6,.2,None,.65,1.2)
    doorL(-W,1,-8.2,RED); grille(-W,1,-10.6,1.1); grille(-W,1,-8.2,3.4); grille(-W,1,-11.,3.5,1.7); doorL(-W,1,-15.,GRN); grille(-W,1,-17.6,1.1)
    grille(W,-1,-8.,1.1,1.7); doorL(W,-1,-10.8,RED); grille(W,-1,-8.4,3.5); grille(W,-1,-11.6,3.5); doorL(W,-1,-16.5,BLU); grille(W,-1,-14.6,1.2)
    couplet('平安喜樂',-W+.06,-7.25,1.6,'x',.3,1.5) if 0 else None
    for x,y in((-W+.013,-7.3),(-W+.013,-9.1)): box(x-.012,x,y-.15,y+.15,.9,2.3,PAP)
    for x,y in((W-.001,-9.9),(W-.001,-11.7)): box(x-.012,x,y-.15,y+.15,.9,2.3,PAP)
    box(-7,6,-22.4,-22,0,8,WTx); box(-1.,1.,-22,-21.9,0,2.7,RST); box(-.88,.88,-21.92,-21.85,0,2.55,RED)
    for x in(-2.1,2.1): box(x-.6,x+.6,-22,-21.95,1.1,2.4,DRK); box(x-.8,x+.8,-22,-21.4,2.55,2.62,AWB)
    for x in(-1.7,0,1.7): box(x-.55,x+.55,-22,-21.95,3.9,5.2,DRK); box(x-.7,x+.7,-22,-21.4,5.35,5.42,AWB)
    # warm lamp light in a few windows
    k=N('lamp'); e=k.n('ShaderNodeEmission'); e.inputs[0].default_value=(1,.60,.24,1); e.inputs[1].default_value=3; k.surf(e.outputs[0]); LP=k.m
    box(-W+.021,-W+.03,-11.2,-10.0,1.2,2.2,LP); box(W-.03,W-.021,-8.7,-7.3,1.2,2.2,LP); box(-2.6,-1.6,-21.94,-21.93,1.2,2.3,LP); box(1.25,2.2,-21.94,-21.93,4.,5.1,LP)
    # sign boards sticking out, air conditioners, pipes, power pole with cables
    for x0,x1,y,z0,z1,m,t in((-W,-1.7,-7.1,3.0,4.5,RED,'冰菓'),(1.65,W,-9.4,3.1,4.7,CRM,'雜貨'),(-W,-1.75,-13.2,3.2,4.6,BLU,'理髮')): box(x0,x1,y-.07,y+.07,z0,z1,m); text(t,((x0+x1)/2,y+.085,(z0+z1)/2),(math.pi/2,0,math.pi),.52,CRM if m!=CRM else RED,SF,.006,True)
    for x0,x1,y,z in((-W,-W+.65,-9.6,2.75),(W-.65,W,-12.8,2.9),(-W,-W+.6,-12.2,2.8)): box(x0,x1,y-.45,y+.45,z,z+.65,PVC)
    for x,y in((-W+.12,-6.35),(-W+.12,-12.8),(W-.12,-7.0),(W-.12,-13.7)): tube([(x,y,0),(x,y,6.4)],.07,PVC)
    tube([(2.25,-13.2,0),(2.25,-13.2,8.5)],.15,CON); box(1.5,3.,-13.28,-13.12,7.2,7.35,CON)
    for i in range(12):
        a=Vector((q.uniform(-2.6,2.6),q.uniform(-5,-7),q.uniform(4.6,5.6)));b=Vector((q.uniform(-2.6,2.6),q.uniform(-14,-21),q.uniform(4.6,6.8))); tube([a.lerp(b,t/14)-Vector((0,0,.5*math.sin(math.pi*t/14))) for t in range(15)],q.uniform(.01,.018),INK)
    # red lanterns on a line across the alley
    for y in(-7.6,-11.4,-16.):
        tube([(-W+5.5*t/14,y,5.0-.35*math.sin(math.pi*t/14)) for t in range(15)],.012,INK)
        for x in(-1.5,0,1.5):
            z=4.33-.0*x; n=40;m=14;v=[];f=[]
            for j in range(m+1):
                a=.30+(math.pi-.60)*j/m
                for i in range(n): r=.34*math.sin(a)*(1+.045*abs(math.sin(i*math.pi/4))); v.append((r*math.cos(i/n*6.2832),r*math.sin(i/n*6.2832),.30*math.cos(a)))
            for j in range(m): f+=[(j*n+i,j*n+(i+1)%n,(j+1)*n+(i+1)%n,(j+1)*n+i) for i in range(n)]
            obj('lan',mesh('lan',v,f,LAN,True),(x,y,z)); [lathe([(0,0),(.12,0),(.12,.05),(0,.05)],GOLD,24,(x,y,z+c-.02)) for c in(.28,-.30)]
    # corrugated awnings, laundry and taller blocks so the sky is broken up
    for x0,x1,y0,y1,z in((-W,.2,-9.8,-5.2,4.75),(.9,W+.1,-15,-10.5,5.2)):
        v=[];f=[];n=90
        for i in range(n+1): x=x0+(x1-x0)*i/n; zz=z+.05*math.sin(i*1.05)-.08*(x-x0); v+=[(x,y0,zz),(x,y1,zz+.05)]; f+=[(2*i-2,2*i-1,2*i+1,2*i)] if i else []
        obj('aw2',mesh('aw2',v,f,AWB)); [box(x0,x1,y,y+.09,z-.32,z-.2,RST) for y in(y0+.1,(y0+y1)/2,y1-.2)]
    tube([(-W,-4.6,3.9),(W,-4.9,3.9)],.025,PVC)
    for i,c_ in enumerate(((.62,.60,.54),(.55,.20,.16),(.12,.22,.36),(.62,.60,.54))):
        v=[(-.2+i*.72+a*.075,-4.72+.05*math.sin(a*1.3+i)*b/8,3.88-b*.115) for a in range(8) for b in range(9)]; obj('cl2',mesh('cl2',v,[(a*9+b,a*9+b+1,a*9+b+10,a*9+b+9) for a in range(7) for b in range(8)],leafmat('cq%d'%i,c_,c_,.4),True))
    for x,y,wd,hh,m in((-6.5,-9,2.8,9.5,CON),(-6.8,-16,3.,12,WH),(5.6,-10,2.6,10,WH),(5.8,-17,2.8,13,GT),(-2.5,-27,4.5,12.5,CON),(3.5,-29,4,15,WH)):
        box(x-wd,x+wd,y-3,y+3,0,hh,m)
        for a in range(3):
            for b in range(3): zz=hh-1.9-b*1.7; box(x-wd*.7+a*wd*.62,x-wd*.7+a*wd*.62+.9,y+2.98,y+3.04,zz,zz+1.1,DRK); X=x+wd if x<0 else x-wd; box(X-.04,X+.04,y-2.2+a*1.7,y-1.2+a*1.7,zz,zz+1.1,DRK)
    # pots, stools, crates, an old scooter
    for x,y,a,m,p,b in((-2.3,-4.6,1.35,TER,0,1.3),(-1.9,-5.5,1.15,GRN,5,1.2),(2.3,-3.9,1.3,TER,4,1.3),(2.2,-5.2,1.45,TER,1,1.4),(-2.3,-6.8,1.4,TER,1,1.3),(2.25,-6.5,1.3,BLU,0,1.3),(-2.35,-9.3,1.4,DRK,5,1.4),(2.3,-9.6,1.4,TER,5,1.4),(-2.3,-12.3,1.5,TER,0,1.4),(2.2,-12.2,1.4,TER,3,1.3),(-2.2,-16.3,1.5,TER,4,1.5),(2.2,-18,1.5,TER,0,1.5),(-1.4,-21.2,1.3,TER,5,1.3),(1.5,-21.2,1.3,TER,1,1.3)): pot(x,y,a,m,PL[p],b)
    stool(1.35,-4.0,.5); stool(.75,-4.7,1.1,1.,BLU); crate(-1.3,-4.3,0,.4,RED)
    sx,sy=-1.45,-8.6
    def wheel(y): tube([(sx,y+.23*math.cos(a*.2618),.27+.23*math.sin(a*.2618)) for a in range(25)],.055,DRK); lathe([(0,-.03),(.12,-.03),(.12,.03),(0,.03)],STL,24,(sx,y,.27),(0,math.pi/2,0))
    wheel(sy-.62); wheel(sy+.62); SCO=flat('sco',(.10,.30,.30),.3,.1,None,.25,3.)
    def blob(c,r,m): 
        n=28;v=[(c[0]+r[0]*math.sin(a*math.pi/14)*math.cos(b/n*6.2832),c[1]+r[1]*math.sin(a*math.pi/14)*math.sin(b/n*6.2832),c[2]+r[2]*math.cos(a*math.pi/14)) for a in range(15) for b in range(n)]; obj('bb',mesh('bb',v,[(a*n+b,a*n+(b+1)%n,(a+1)*n+(b+1)%n,(a+1)*n+b) for a in range(14) for b in range(n)],m,True))
    blob((sx,sy-.45,.58),(.20,.48,.26),SCO); blob((sx,sy-.38,.84),(.17,.44,.10),DRK); blob((sx,sy+.50,.66),(.21,.12,.40),SCO); blob((sx,sy+.64,.46),(.10,.24,.10),SCO); box(sx-.16,sx+.16,sy-.2,sy+.5,.26,.34,SCO)
    tube([(sx,sy+.62,.4),(sx,sy+.42,1.12)],.035,STL); tube([(sx-.32,sy+.36,1.16),(sx,sy+.42,1.12),(sx+.32,sy+.36,1.16)],.022,DRK); blob((sx,sy+.50,1.10),(.12,.10,.10),SCO); blob((sx,sy+.59,1.10),(.075,.03,.075),CRM)
    for a in(-.3,.3): tube([(sx+a,sy+.4,1.16),(sx+a*1.25,sy+.42,1.42)],.008,STL); blob((sx+a*1.25,sy+.42,1.46),(.06,.02,.045),STL)
    for i in range(260): sd=q.choice((-1,1)); obj('w',q.choice(cl),(sd*(W-abs(q.gauss(0,.07))),q.uniform(-21,-4.5),0),(0,0,q.random()*6),q.uniform(.5,1.1))
    for i in range(260): obj('lf',lm,(q.uniform(-2.6,2.6),q.uniform(-20,-1.5),.004),(q.uniform(-.2,.2),q.uniform(-.2,.2),q.random()*6),q.uniform(.6,1.3))
    noshadow()
    def fogbox(): return fog((-7,6,-34,18,-1,9),.008,(1,.95,.86),.5)
exec(tail[:tail.index("f=fog(")],globals()); fogbox()
ex,amb={'forest':(.0,.6),'snow':(-.1,.42),'city':(.15,1.)}[tag]
s.view_settings.view_transform='Standard'; s.view_settings.look='None'; s.cycles.sample_clamp_indirect=4; s.world.node_tree.nodes['Background'].inputs[1].default_value=amb; s.view_settings.exposure=ex-2
c=camera((0,0,.95),(0,1,.95),1.); c.data.type='PANO'; c.data.panorama_type='EQUIRECTANGULAR'; c.rotation_euler=(math.pi/2,0,0); c.data.lens=50; c.data.dof.use_dof=True; c.data.dof.focus_distance=2.2; c.data.dof.aperture_fstop=50e-3/2/.027
s.render.resolution_x=W0; s.render.resolution_y=W0//2
import time; t=time.time(); render(f'/home/user/render/env/{tag}_panoin{"" if W0>=2048 else "_t"}.png'); print('RENDER',tag,round(time.time()-t),'s',flush=True)
