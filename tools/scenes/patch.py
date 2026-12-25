s=open('kit.py').read()
# glass body instead of gold
a=s.index("    gb=k.bsdf(Base_Color=k.mix(k.ramp(dents"); b=s.index("    H=k.math('MULTIPLY',dents,.0)")
s=s[:a]+"""    g=k.bsdf(Base_Color=(1.,.985,.95),Metallic=0.,Roughness=k.ramp(scr,[(.45,.0),(.9,.05)]),IOR=1.46,Transmission_Weight=1.,Normal=k.bump(dents,.06,.1))
    lp=k.n('ShaderNodeLightPath'); tr=k.n('ShaderNodeBsdfTransparent'); tr.inputs[0].default_value=(1,.93,.78,1); gb=k.n('ShaderNodeMixShader'); k.set(gb.inputs[0],k.math('MULTIPLY',lp.outputs['Is Shadow Ray'],.85)); k.t.links.new(g.outputs[0],gb.inputs[1]); k.t.links.new(tr.outputs[0],gb.inputs[2])
"""+s[b:]
s=s.replace("if kind=='gold'","if kind=='glass'")
s=s.replace("def sun(dirv","""def core(z=.95,seed=3,power=14):
    'golden memory suspended in the glass'
    R=random.Random(seed); k=N('ember'); e=k.n('ShaderNodeEmission'); e.inputs[0].default_value=(1,.55,.16,1); e.inputs[1].default_value=power; k.surf(e.outputs[0]); em=k.m
    k=N('leaf'); g=k.bsdf(Base_Color=(1.,.62,.2),Metallic=1.,Roughness=.22); k.set(g.inputs['Emission Color'],(1,.5,.12,1)); g.inputs['Emission Strength'].default_value=.35; k.surf(g); gm=k.m
    V=[];F=[];M=[]
    def flake(p,q,m,n=5):
        nrm=Vector((R.gauss(0,1),R.gauss(0,1),R.gauss(0,1))).normalized(); u=nrm.orthogonal().normalized(); w=nrm.cross(u); i=len(V)
        for j in range(n):
            a=j/n*6.283; r=q*R.uniform(.6,1.2); V.append(p+u*math.cos(a)*r+w*math.sin(a)*r+nrm*R.uniform(-.25,.25)*q)
        F.append(tuple(range(i,i+n))); M.append(m)
    tilt=Euler((.5,.35,0)).to_matrix()
    for i in range(1500):
        arm=R.choice((0,1,2)); t=R.random()**.7; a=arm*2.094+t*4.6; r=.05+.56*t; sp=.03+.07*t
        p=tilt@Vector((math.cos(a)*r+R.gauss(0,sp),math.sin(a)*r+R.gauss(0,sp),R.gauss(0,.05)+.16*math.sin(a*1.5)*t)); p.z+=z
        flake(p,R.uniform(.004,.011) if i%4 else R.uniform(.014,.034),0 if i%4 else 1)
    for i in range(260):
        p=Vector((R.gauss(0,1),R.gauss(0,1),R.gauss(0,1))).normalized()*R.random()**.5*.09; p.z+=z; flake(p,R.uniform(.012,.03),0)
    m=mesh('core',V,F); m.materials.append(em); m.materials.append(gm); m.polygons.foreach_set('material_index',M); o=obj('core',m)
    l=D.lights.new('coreL','POINT'); l.energy=power*3.2; l.color=(1,.6,.25); l.shadow_soft_size=.2; obj('coreL',l,(0,0,z)); return o
def sun(dirv""")
s=s.replace("c.transmission_bounces=6","c.transmission_bounces=9").replace("c.max_bounces=8","c.max_bounces=11")
open('kit.py','w').write(s)
m=open('meadow.py').read()
m=m.replace("s=reset(w,h,spp,.35)","s=reset(w,h,spp,.55)").replace("(-14,-1.2),(4.1,8.4),(11.2,15.),(17.8,30)","(-14,-.75),(3.0,7.6),(10.6,14.6),(17.4,30)")
m=m.replace("place(cl,5200,(-3.2,6)","place(cl,6000,(-5.0,6)").replace("if y<-3.2: continue","if y<-4.3 or (y<-3 and abs(x)>2.2): continue").replace("place(dry,650,(-3.2","place(dry,1100,(-4.")
m=m.replace("place(fl,420,(-3.2,9),(.7,1.15),5,.08)","place(fl,950,(-4.2,11),(.75,1.25),5,-.02)").replace("9.,.012,(1.,.86,.62)","15.,.012,(1.,.84,.58)").replace("1.5)\nfog","1.0)\nfog").replace(".012,(1,.97,.88)",".011,(1,.96,.86)")
m=m.replace("for kd in kinds:","core(.93)\nfor kd in kinds:")
open('meadow.py','w').write(m)
