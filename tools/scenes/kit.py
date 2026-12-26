import bpy, numpy as np, math, sys, random
from mathutils import Vector, Matrix, Euler, noise as mn
D=bpy.data; C=bpy.context
def reset(w,h,spp,exposure=0,look='AgX - Medium High Contrast'):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    s=bpy.context.scene; r=s.render; r.engine='CYCLES'; c=s.cycles; c.device='CPU'; c.samples=spp; c.use_adaptive_sampling=True; c.adaptive_threshold=.03
    c.use_denoising=True; c.denoiser='OPENIMAGEDENOISE'; c.max_bounces=11; c.diffuse_bounces=4; c.glossy_bounces=5; c.transmission_bounces=9; c.volume_bounces=0; c.transparent_max_bounces=8
    c.sample_clamp_indirect=6; c.caustics_reflective=False; c.caustics_refractive=False
    r.resolution_x=w; r.resolution_y=h; r.resolution_percentage=100; r.image_settings.file_format='PNG'; r.use_persistent_data=True
    s.view_settings.view_transform='AgX'; s.view_settings.look=look; s.view_settings.exposure=exposure
    return s
def link(o): bpy.context.scene.collection.objects.link(o); return o
def mesh(name,v,f,mat=None,smooth=False,uv=None):
    m=D.meshes.new(name); m.from_pydata(v,[],f); m.update()
    if smooth: m.polygons.foreach_set('use_smooth',[True]*len(m.polygons))
    if mat: m.materials.append(mat)
    return m
def obj(name,m,loc=(0,0,0),rot=(0,0,0),sc=(1,1,1)):
    o=D.objects.new(name,m); o.location=loc; o.rotation_euler=rot; o.scale=sc if hasattr(sc,'__len__') else (sc,)*3; return link(o)
def box(x0,x1,y0,y1,z0,z1,mat):
    v=[(x,y,z) for x in(x0,x1) for y in(y0,y1) for z in(z0,z1)]
    return obj('box',mesh('box',v,[(0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3)],mat))
class N:
    """tiny node helper"""
    def __init__(s,name,disp=False):
        s.m=D.materials.new(name); s.m.use_nodes=True; s.t=s.m.node_tree; s.t.nodes.clear(); s.out=s.t.nodes.new('ShaderNodeOutputMaterial'); 
        s.co=s.n('ShaderNodeTexCoord').outputs['Object']
    def n(s,t,**k):
        x=s.t.nodes.new(t)
        for a,b in k.items():
            if a.startswith('i_'): s.set(x.inputs[a[2:].replace('_',' ')],b)
            else: setattr(x,a,b)
        return x
    def set(s,i,v):
        if isinstance(v,bpy.types.NodeSocket): s.t.links.new(v,i)
        else: i.default_value=v
    def noise(s,scale,detail=6,rough=.6,dist=0,co=None):
        x=s.n('ShaderNodeTexNoise'); s.set(x.inputs['Vector'],co or s.co); x.inputs['Scale'].default_value=scale; x.inputs['Detail'].default_value=detail; x.inputs['Roughness'].default_value=rough; x.inputs['Distortion'].default_value=dist; return x.outputs['Fac']
    def voro(s,scale,feature='F1',co=None):
        x=s.n('ShaderNodeTexVoronoi',feature=feature); s.set(x.inputs['Vector'],co or s.co); x.inputs['Scale'].default_value=scale; return x.outputs['Distance']
    def ramp(s,f,stops):
        x=s.n('ShaderNodeValToRGB'); s.set(x.inputs[0],f); e=x.color_ramp.elements
        while len(e)<len(stops): e.new(.5)
        for q,(p,c) in zip(e,stops): q.position=p; q.color=(*c,1) if hasattr(c,'__len__') else (c,c,c,1)
        return x.outputs[0]
    def math(s,op,a,b=0,clamp=False):
        x=s.n('ShaderNodeMath',operation=op,use_clamp=clamp); s.set(x.inputs[0],a); s.set(x.inputs[1],b); return x.outputs[0]
    def mix(s,f,a,b):
        x=s.n('ShaderNodeMix',data_type='RGBA'); s.set(x.inputs[0],f); 
        for i,v in((6,a),(7,b)): s.set(x.inputs[i],(*v,1) if isinstance(v,tuple) and len(v)==3 else v)
        return x.outputs[2]
    def bsdf(s,**k):
        x=s.n('ShaderNodeBsdfPrincipled')
        for a,b in k.items(): s.set(x.inputs[a.replace('_',' ')],(*b,1) if isinstance(b,tuple) and len(b)==3 and 'Radius' not in a else b)
        return x
    def bump(s,h,st=.5,dist=.05):
        x=s.n('ShaderNodeBump'); x.inputs['Strength'].default_value=st; x.inputs['Distance'].default_value=dist; s.set(x.inputs['Height'],h); return x.outputs[0]
    def surf(s,b): s.t.links.new(b if isinstance(b,bpy.types.NodeSocket) else b.outputs[0],s.out.inputs[0]); return s.m
def plaster(col=(.72,.70,.62)):
    k=N('plaster'); m=k.n('ShaderNodeMapping'); k.set(m.inputs[0],k.n('ShaderNodeNewGeometry').outputs['Position']); m.inputs['Scale'].default_value=(1,1,.22); p=m.outputs[0]
    a=k.noise(1.1,8,.65,.4,p); b=k.noise(9,8,.7,.6,p)
    c=k.mix(k.ramp(a,[(.3,0),(.7,1)]),tuple(x*.78 for x in col),col)
    return k.surf(k.bsdf(Base_Color=c,Roughness=.9,Normal=k.bump(k.math('ADD',k.math('MULTIPLY',a,.6),k.math('MULTIPLY',b,.35)),.35,.05)))
def leafmat(name,c1,c2,tr=.5):
    k=N(name); inf=k.n('ShaderNodeObjectInfo'); c=k.mix(inf.outputs['Random'],c1,c2)
    p=k.bsdf(Base_Color=c,Roughness=.45); t=k.n('ShaderNodeBsdfTranslucent'); k.set(t.inputs[0],k.mix(.5,c,(.55,.7,.12)))
    x=k.n('ShaderNodeMixShader'); x.inputs[0].default_value=tr; k.t.links.new(p.outputs[0],x.inputs[1]); k.t.links.new(t.outputs[0],x.inputs[2]); return k.surf(x)
def clump(R,n,rad,hmin,hmax,w=.012,mat=None,lean=.5):
    v=[];f=[]
    for _ in range(n):
        a=R.random()*6.283; r=rad*math.sqrt(R.random()); x,y=r*math.cos(a),r*math.sin(a); h=R.uniform(hmin,hmax); d=R.random()*6.283; L=h*R.uniform(.15,1)*lean; b=len(v); px,py=-math.sin(d),math.cos(d); ww=w*R.uniform(.7,1.3)
        for i in range(5):
            t=i/4; q=ww*(1-t**1.6)+.0006; cx=x+math.cos(d)*L*t*t; cy=y+math.sin(d)*L*t*t; z=h*(t-.18*t*t*L/h)
            v+=[(cx-px*q,cy-py*q,z),(cx+px*q,cy+py*q,z)]
            if i: f.append((b+2*i-2,b+2*i-1,b+2*i+1,b+2*i))
    return mesh('clump',v,f,mat,True)
def flower(R,mat_s,mat_p,h=.8):
    v=[];f=[];fm=[]
    def quad(a,b,c,d,m): 
        i=len(v); v.extend([a,b,c,d]); f.append((i,i+1,i+2,i+3)); fm.append(m)
    for s in range(3):
        a=R.random()*6.28; L=R.uniform(.05,.25); H=h*R.uniform(.7,1.1); pts=[Vector((math.cos(a)*L*t*t,math.sin(a)*L*t*t,H*t)) for t in(0,.3,.6,.85,1)]
        for p,q in zip(pts,pts[1:]): quad(p-Vector((.004,0,0)),p+Vector((.004,0,0)),q+Vector((.003,0,0)),q-Vector((.003,0,0)),0)
        for b in range(7):
            t=R.uniform(.55,1); p0=Vector((math.cos(a)*L*t*t,math.sin(a)*L*t*t,H*t)); e=p0+Vector((R.uniform(-.12,.12),R.uniform(-.12,.12),R.uniform(.03,.12))); quad(p0,p0+Vector((.003,0,0)),e+Vector((.002,0,0)),e,0)
            n=Vector((R.uniform(-.6,.6),R.uniform(-.6,.6),1)).normalized(); u=n.orthogonal().normalized(); w=n.cross(u); s_=R.uniform(.018,.034)
            for k in range(5):
                g=k*1.2566; d=u*math.cos(g)+w*math.sin(g); o=u*-math.sin(g)+w*math.cos(g); quad(e,e+d*s_*.6+o*s_*.35,e+d*s_*1.1+n*s_*.25,e+d*s_*.6-o*s_*.35,1)
    m=mesh('fl',v,f); m.materials.append(mat_s); m.materials.append(mat_p); m.polygons.foreach_set('material_index',fm); return m
def ball(kind,age=.55,z=.95,seg=512,seed=0.):
    """kind: gold | moss | rust | frost"""
    k=N('ball_'+kind); mp=k.n('ShaderNodeMapping'); k.set(mp.inputs[0],k.co); mp.inputs['Location'].default_value=(seed,seed*.7,seed*1.3); k.co=mp.outputs[0]
    scr=k.noise(38,5,.7); dents=k.noise(2.6,3,.5)
    g=k.bsdf(Base_Color=(1.,.985,.95),Metallic=0.,Roughness=k.ramp(scr,[(.45,.0),(.9,.05)]),IOR=1.46,Transmission_Weight=1.,Normal=k.bump(dents,.06,.1))
    lp=k.n('ShaderNodeLightPath'); tr=k.n('ShaderNodeBsdfTransparent'); tr.inputs[0].default_value=(1,.93,.78,1); gb=k.n('ShaderNodeMixShader'); k.set(gb.inputs[0],k.math('MULTIPLY',lp.outputs['Is Shadow Ray'],.85)); k.t.links.new(g.outputs[0],gb.inputs[1]); k.t.links.new(tr.outputs[0],gb.inputs[2])
    H=k.math('MULTIPLY',dents,.0)
    if kind=='glass': k.surf(gb)
    else:
        f=k.noise(1.7,9,.62,.7); th=.72-age*.46
        if kind=='frost':
            sep=k.n('ShaderNodeSeparateXYZ'); k.set(sep.inputs[0],k.n('ShaderNodeNewGeometry').outputs['Normal']); f=k.math('ADD',f,k.math('MULTIPLY',sep.outputs[2],.13))
        mask=k.ramp(f,[(th-.012,0),(th+.03,1)]); deep=k.ramp(f,[(th,0),(min(.98,th+.22),1)])
        n1=k.noise(9,10,.7); n2=k.noise(34,8,.75); v=k.voro(13)
        if kind=='rust':
            c=k.ramp(k.math('ADD',k.math('MULTIPLY',n1,.6),k.math('MULTIPLY',n2,.4)),[(.3,(.045,.016,.009)),(.46,(.17,.05,.018)),(.58,(.36,.125,.035)),(.72,(.60,.29,.10))]); ro=.95; h=k.math('ADD',k.math('MULTIPLY',n1,.7),k.math('MULTIPLY',n2,.35)); amp=.055
            top=k.bsdf(Base_Color=c,Roughness=ro,Normal=k.bump(h,.9,.05))
        elif kind=='moss':
            fz=k.voro(46); c=k.ramp(k.math('ADD',k.math('MULTIPLY',n1,.55),k.math('MULTIPLY',fz,.5)),[(.25,(.016,.03,.006)),(.45,(.06,.105,.014)),(.62,(.17,.22,.035)),(.78,(.32,.31,.07))]); h=k.math('SUBTRACT',k.math('MULTIPLY',n1,1.1),k.math('MULTIPLY',fz,.5)); amp=.10
            top=k.bsdf(Base_Color=c,Roughness=1.,Sheen_Weight=.6,Sheen_Tint=(.5,.7,.2),Normal=k.bump(k.math('ADD',h,k.noise(120,4,.8)),1.,.03))
        else:
            cr=k.voro(16,'DISTANCE_TO_EDGE'); c=k.ramp(n1,[(.3,(.62,.76,.86)),(.6,(.93,.96,.99))]); h=k.math('ADD',k.math('MULTIPLY',n1,.7),k.math('MULTIPLY',k.ramp(cr,[(0,1),(.12,0)]),.35)); amp=.075
            top=k.bsdf(Base_Color=c,Roughness=k.ramp(n2,[(.4,.25),(.6,.75)]),Subsurface_Weight=.35,Subsurface_Radius=(.1,.16,.2),Subsurface_Scale=.4,Normal=k.bump(k.math('ADD',h,k.math('MULTIPLY',n2,.6)),.8,.04))
        x=k.n('ShaderNodeMixShader'); k.set(x.inputs[0],mask); k.t.links.new(gb.outputs[0],x.inputs[1]); k.t.links.new(top.outputs[0],x.inputs[2]); k.surf(x)
        H=k.math('MULTIPLY',k.math('MULTIPLY',mask,k.math('ADD',.35,k.math('MULTIPLY',deep,.65))),k.math('MULTIPLY',h,amp))
        d=k.n('ShaderNodeDisplacement'); d.inputs['Midlevel'].default_value=0; d.inputs['Scale'].default_value=1; k.set(d.inputs['Height'],H); k.t.links.new(d.outputs[0],k.out.inputs[2]); k.m.displacement_method='BOTH'
        k.parts=dict(mask=mask,c=c,H=H)
    bpy.ops.mesh.primitive_uv_sphere_add(segments=seg,ring_count=seg//2,radius=1,location=(0,0,z)); o=bpy.context.object; o.data.materials.append(k.m); bpy.ops.object.shade_smooth(); o.name='ball'; o.pass_index=1; return o,k
def core(z=.95,seed=3,power=5):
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
    for i in range(3400):
        arm=R.choice((0,1,2)); t=R.random()**.7; a=arm*2.094+t*4.6; r=.05+.56*t; sp=.03+.07*t
        p=tilt@Vector((math.cos(a)*r+R.gauss(0,sp),math.sin(a)*r+R.gauss(0,sp),R.gauss(0,.05)+.16*math.sin(a*1.5)*t)); p.z+=z
        flake(p,R.uniform(.0025,.0065) if i%6 else R.uniform(.010,.024),0 if i%6 else 1)
    for i in range(160):
        p=Vector((R.gauss(0,1),R.gauss(0,1),R.gauss(0,1))).normalized()*R.random()**.8*.05; p.z+=z; flake(p,R.uniform(.004,.012),0)
    m=mesh('core',V,F); m.materials.append(em); m.materials.append(gm); m.polygons.foreach_set('material_index',M); o=obj('core',m)
    l=D.lights.new('coreL','POINT'); l.energy=power*5; l.color=(1,.6,.25); l.shadow_soft_size=.2; q=obj('coreL',l,(0,0,z)); q.visible_camera=q.visible_transmission=q.visible_glossy=False; return o
def sun(dirv,strength,ang,col): 
    l=D.lights.new('sun','SUN'); l.energy=strength; l.angle=ang; l.color=col; o=obj('sun',l); o.rotation_euler=Vector(dirv).to_track_quat('-Z','Y').to_euler(); return o
def world(top,hor,st=1.):
    w=D.worlds.new('w'); bpy.context.scene.world=w; w.use_nodes=True; t=w.node_tree; bg=t.nodes['Background']; co=t.nodes.new('ShaderNodeTexCoord'); s=t.nodes.new('ShaderNodeSeparateXYZ'); r=t.nodes.new('ShaderNodeValToRGB'); t.links.new(co.outputs['Generated'],s.inputs[0]); t.links.new(s.outputs[2],r.inputs[0]); e=r.color_ramp.elements; e[0].color=(*hor,1); e[0].position=0; e[1].color=(*top,1); e[1].position=.6; t.links.new(r.outputs[0],bg.inputs[0]); bg.inputs[1].default_value=st; return w
def camera(loc,look,hfov,fstop=None,focus=None):
    c=D.cameras.new('cam'); o=obj('cam',c,loc); o.rotation_euler=(Vector(look)-Vector(loc)).to_track_quat('-Z','Y').to_euler(); c.sensor_fit='HORIZONTAL'; c.angle=hfov; c.clip_end=500
    if fstop: c.dof.use_dof=True; c.dof.aperture_fstop=fstop; c.dof.focus_distance=focus
    bpy.context.scene.camera=o; return o
def fog(b,dens,col=(1,1,1),aniso=.5):
    k=N('fog'); v=k.n('ShaderNodeVolumeScatter'); v.inputs['Color'].default_value=(*col,1); v.inputs['Density'].default_value=dens; v.inputs['Anisotropy'].default_value=aniso; k.t.links.new(v.outputs[0],k.out.inputs[1]); o=box(*b,k.m); return o
def render(path): bpy.context.scene.render.filepath=path; bpy.ops.render.render(write_still=True)
# ---------- vegetation and ground pieces ----------
def rockmesh(q,mat,amp=.55):
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=5,radius=1); o=bpy.context.object
    for v in o.data.vertices: c=v.co*1.; v.co*=1+amp*mn.noise(c*1.1+Vector((q*7,0,0)))+.16*mn.noise(c*3.2+Vector((q,0,0)))+.05*mn.noise(c*9)
    o.data.materials.append(mat); bpy.ops.object.shade_smooth(); m=o.data; D.objects.remove(o); return m
def rockmat(top,dark=(.06,.055,.05),light=(.24,.22,.19),lim=.55):
    k=N('rock'); g=k.n('ShaderNodeNewGeometry'); k.co=g.outputs['Position']; a=k.noise(3,10,.7); b=k.noise(24,8,.75); sep=k.n('ShaderNodeSeparateXYZ'); k.set(sep.inputs[0],g.outputs['Normal'])
    up=k.ramp(k.math('ADD',k.math('MULTIPLY',sep.outputs[2],.5),k.math('MULTIPLY',a,.55)),[(lim,0),(lim+.10,1)]); return k.surf(k.bsdf(Base_Color=k.mix(up,k.mix(k.ramp(a,[(.3,0),(.7,1)]),dark,light),top),Roughness=.92,Normal=k.bump(k.math('ADD',a,k.math('MULTIPLY',b,.4)),.9,.08)))
def barkmat(snowy=False,moss=False,c1=(.018,.010,.007),c2=(.17,.095,.055)):
    k=N('bark'); g=k.n('ShaderNodeNewGeometry'); k.co=g.outputs['Position']; m=k.n('ShaderNodeMapping'); k.set(m.inputs[0],k.co); m.inputs['Scale'].default_value=(1,1,.2); w=k.noise(2.2,4,.6,0,m.outputs[0]); mv=k.n('ShaderNodeVectorMath',operation='ADD'); k.set(mv.inputs[0],m.outputs[0]); cs=k.n('ShaderNodeCombineXYZ'); k.set(cs.inputs[0],k.math('MULTIPLY',w,.35)); k.set(cs.inputs[1],k.math('MULTIPLY',w,.25)); k.set(mv.inputs[1],cs.outputs[0])
    vb=k.voro(8,'DISTANCE_TO_EDGE',mv.outputs[0]); nb=k.noise(7,9,.75,1.5,m.outputs[0]); hh=k.math('ADD',k.math('MULTIPLY',k.ramp(vb,[(0,0),(.28,1)]),.75),k.math('MULTIPLY',nb,.8)); c=k.mix(k.ramp(hh,[(.35,0),(1.,1)]),c1,c2); sep=k.n('ShaderNodeSeparateXYZ'); k.set(sep.inputs[0],g.outputs['Normal']); ps=k.n('ShaderNodeSeparateXYZ'); k.set(ps.inputs[0],k.co)
    if snowy: c=k.mix(k.ramp(k.math('ADD',k.math('MULTIPLY',sep.outputs[0],.35),k.noise(4,8,.75)),[(.66,0),(.74,1)]),c,(.8,.85,.9))
    if moss: c=k.mix(k.ramp(k.math('SUBTRACT',k.math('ADD',k.noise(2.6,8,.7),k.math('MULTIPLY',sep.outputs[0],-.12)),k.math('MULTIPLY',ps.outputs[2],.055)),[(.44,0),(.56,.9)]),c,(.05,.085,.014))
    return k.surf(k.bsdf(Base_Color=c,Roughness=.95,Normal=k.bump(hh,1.,.09)))
def trunk(R,gz,bark,x,y,r,H=15):
    n=40;m=60; z0=gz(x,y)-.3; vs=[];fs=[]; lx,ly=R.uniform(-.03,.03),R.uniform(-.03,.03)
    for j in range(m+1):
        t=j/m; z=H*t**1.5; rr=r*(1-.42*z/H)*(1+.95*math.exp(-z*1.7))
        for i in range(n):
            a=i/n*6.283; q=rr*(1+.09*mn.noise(Vector((math.cos(a)*1.6+x,math.sin(a)*1.6,z*.8)))+.26*math.exp(-z*1.5)*math.sin(a*4+x)+.05*mn.noise(Vector((math.cos(a)*5+x,math.sin(a)*5,z*1.5)))); vs.append((x+lx*z+math.cos(a)*q,y+ly*z+math.sin(a)*q,z0+z))
    for j in range(m):
        for i in range(n): a=j*n+i;b=j*n+(i+1)%n; fs.append((a,b,b+n,a+n))
    obj('trunk',mesh('t',vs,fs,bark,True)); return lx,ly,z0
def sprays(nd,snow=None):
    out=[]
    for q in range(4):
        vs=[];fs=[];mi=[];RR=random.Random(q)
        for b in range(15):
            t=b/15; side=(-1 if b%2 else 1); base_=Vector((0,t*1.7,-.35*t*t)); d=Vector((side*(1-t*.6),.65,-.15-.2*RR.random())).normalized(); L=.75*(1-t*.6)
            for n_ in range(46):
                u=n_/46; p=base_+d*L*u; nn=Vector((RR.gauss(0,1),RR.gauss(0,1)+.5,RR.gauss(0,.8))).normalized()*.13; o_=nn.orthogonal().normalized()*.0045; i=len(vs); vs+=[p-o_,p+o_,p+nn]; fs.append((i,i+1,i+2)); mi.append(0)
            if snow:
                for u in(.2,.45,.7,.9):
                    p=base_+d*L*u+Vector((0,0,.03)); s=.10*(1.2-u); i=len(vs); vs+=[p+Vector((s*math.cos(a),s*math.sin(a),0)) for a in(0,1.05,2.1,3.14,4.2,5.2)]+[p+Vector((0,0,s*.55))]; fs+=[(i+j,i+(j+1)%6,i+6) for j in range(6)]; mi+=[1]*6
        m=mesh('sp',vs,fs,nd); 
        if snow: m.materials.append(snow); m.polygons.foreach_set('material_index',mi)
        out.append(m)
    return out
def pine(R,gz,bark,spray,x,y,r,crown,H=15):
    lx,ly,z0=trunk(R,gz,bark,x,y,r,H)
    for i in range(int(30*(H-crown)/9)):
        z=R.uniform(crown,H); a=R.random()*6.283; obj('b',R.choice(spray),(x+lx*z,y+ly*z,z0+z),(R.uniform(-.35,.05),R.uniform(-.3,.3),a),R.uniform(.9,1.7)*(1.15-.5*(z-crown)/(H-crown)))
    for i in range(9):
        z=R.uniform(1.6,crown); a=R.random()*6.283; L=R.uniform(.4,1.4); p=Vector((x+lx*z,y+ly*z,z0+z)); d=Vector((math.cos(a),math.sin(a),R.uniform(-.25,.2))); q=p+d*L; e=Vector((0,0,.018)); g_=d.cross(e); obj('tw',mesh('tw',[p-e,p+g_,p+e,q],[(0,1,3),(1,2,3),(2,0,3)],bark))
def leafblade(L,W,curl,fold,n=8,base=Vector((0,0,0)),yaw=0,pit=.8):
    vs=[];fs=[];p=Vector(base);a=pit;st=L/n
    for i in range(n+1):
        t=i/n; w=W*(math.sin(math.pi*min(1,t*.92+.06))**.8)*(1-.25*t); d=Vector((math.cos(yaw)*math.cos(a),math.sin(yaw)*math.cos(a),math.sin(a))); s=Vector((-math.sin(yaw),math.cos(yaw),0)); up=s.cross(d)
        vs+=[p-s*w-up*w*fold,p.copy(),p+s*w-up*w*fold]; p=p+d*st; a-=curl/n
        if i: b=(i-1)*3; fs+=[(b,b+1,b+4,b+3),(b+1,b+2,b+5,b+4)]
    return vs,fs
def plant(R,mat,stem,kind='broad',s=1.):
    vs=[];fs=[];mi=[]
    def add(v,f,m): 
        b=len(vs); vs.extend(v); fs.extend(tuple(i+b for i in q) for q in f); mi.extend([m]*len(f))
    n={'broad':22,'fern':13,'sword':16,'bush':90}[kind]
    for i in range(n):
        ya=i*2.4+R.uniform(-.3,.3)
        if kind=='broad': 
            h=R.uniform(.15,.95)*s; b=Vector((math.cos(ya)*.10,math.sin(ya)*.10,h)); add([Vector((-.012,0,0)),Vector((.012,0,0)),b+Vector((.008,0,0)),b-Vector((.008,0,0))],[(0,1,2,3)],1); add(*leafblade(R.uniform(.35,.6)*s,R.uniform(.09,.15)*s,R.uniform(1.2,2.1),.35,8,b,ya,R.uniform(.5,1.1)),0)
        elif kind=='sword': add(*leafblade(R.uniform(.7,1.2)*s,.035*s,R.uniform(.2,1.),.5,8,Vector((math.cos(ya)*.05,math.sin(ya)*.05,0)),ya,R.uniform(1.0,1.5)),0)
        elif kind=='bush':
            b=Vector((R.gauss(0,.24),R.gauss(0,.24),abs(R.gauss(.5,.24))+.1))*s; add(*leafblade(R.uniform(.09,.17)*s,.035*s,.8,.3,4,b,R.random()*6.28,R.uniform(-.3,.9)),0)
        else:
            L=R.uniform(.7,1.15)*s; pit=R.uniform(.75,1.2); p=Vector((0,0,0)); a=pit; m=20
            for j in range(m):
                t=j/m; d=Vector((math.cos(ya)*math.cos(a),math.sin(ya)*math.cos(a),math.sin(a))); q=p+d*L/m; sd=Vector((-math.sin(ya),math.cos(ya),0)); add([p-sd*.004,p+sd*.004,q+sd*.003,q-sd*.003],[(0,1,2,3)],1); w=.27*s*math.sin(math.pi*min(1,t*.85+.13))
                for k in(-1,1): add(*leafblade(w,.02*s,.5,.2,3,q,ya+k*1.25,a*.25),0)
                p=q; a-=1.7/m
    m=mesh('pl',vs,fs,mat); m.materials.append(stem); m.polygons.foreach_set('material_index',mi); return m
def lathe(pr,mat,n=96,loc=(0,0,0),rot=(0,0,0),sc=1):
    v=[(r*math.cos(i/n*6.2832),r*math.sin(i/n*6.2832),z) for r,z in pr for i in range(n)]; f=[(j*n+i,j*n+(i+1)%n,(j+1)*n+(i+1)%n,(j+1)*n+i) for j in range(len(pr)-1) for i in range(n)]; return obj('l',mesh('l',v,f,mat,True),loc,rot,sc)
def tube(pts,r,mat,n=12):
    c=D.curves.new('c','CURVE'); c.dimensions='3D'; c.bevel_depth=r; c.bevel_resolution=4; sp=c.splines.new('POLY'); sp.points.add(len(pts)-1)
    for q,p in zip(sp.points,pts): q.co=(*p,1)
    c.materials.append(mat); return obj('tube',c)
def flat(name,col,rough=.6,metal=0.,bump=None,grime=.35,scale=2.):
    k=N(name); k.co=k.n('ShaderNodeNewGeometry').outputs['Position']; a=k.noise(scale,9,.7); b=k.noise(scale*9,7,.75); c=k.mix(k.ramp(a,[(.35,0),(.72,1)]),tuple(x*(1-grime) for x in col),col); return k.surf(k.bsdf(Base_Color=c,Roughness=k.math('ADD',rough*.7,k.math('MULTIPLY',b,rough*.6)),Metallic=metal,Normal=k.bump(k.math('ADD',a,k.math('MULTIPLY',b,.5)),.25,.02)))
# ---------- bake one environment: sun layer, sky layer, panorama, depth, sun visibility, ground height ----------
FILL=[]
def fill(loc,look,size,watt,col=(1,1,1)): # soft light that only belongs to the sky layer
    l=D.lights.new('fill','AREA'); l.shape='RECTANGLE'; l.size,l.size_y=size; l.energy=watt; l.color=col; o=obj('fill',l,loc); o.rotation_euler=(Vector(look)-Vector(loc)).to_track_quat('-Z','Y').to_euler(); o.visible_camera=False; o.visible_glossy=False; FILL.append(o); return o
def clearglass(name,tint=(.96,.98,.96)): # lets light straight through, keeps the reflections
    k=N(name); f=k.n('ShaderNodeFresnel'); f.inputs[0].default_value=1.45; t=k.n('ShaderNodeBsdfTransparent'); t.inputs[0].default_value=(*tint,1); g=k.n('ShaderNodeBsdfGlossy'); g.inputs['Roughness'].default_value=.03; x=k.n('ShaderNodeMixShader'); k.set(x.inputs[0],f.outputs[0]); k.t.links.new(t.outputs[0],x.inputs[1]); k.t.links.new(g.outputs[0],x.inputs[2]); return k.surf(x)
SOFT={'iv','dcast','s','w','p','snow','v','lf','ground','b','tw','mo','fe','fl','mp','fog','l_','leaf','grass','snowf'}
def sdf(tag,fogobj,skip=()): # distance from any point to the nearest hard thing, so balls can not pass through walls, trunks or shelves
    import zlib,collections; from mathutils.bvhtree import BVHTree; from scipy import ndimage as nd
    dg=bpy.context.evaluated_depsgraph_get(); V=[];F=[];n=0; cnt=collections.Counter(); X0,Y0,Z0,C=-3.2,-3.2,-.4,.1; nx,ny,nz=65,91,46
    for it in dg.object_instances:
        o=it.object; nm=o.name.split('.')[0]
        if o.type not in('MESH','CURVE','FONT') or nm in SOFT or nm in skip or (fogobj and o.original==fogobj): cnt['-'+nm]+=1; continue
        M=np.array(it.matrix_world); me=o.to_mesh(); v=np.empty(len(me.vertices)*3,'f'); me.vertices.foreach_get('co',v); v=v.reshape(-1,3)@M[:3,:3].T+M[:3,3]
        if not len(v) or v[:,0].min()>X0+nx*C+1.2 or v[:,0].max()<X0-1.2 or v[:,1].min()>Y0+ny*C+1.2 or v[:,1].max()<Y0-1.2 or v[:,2].min()>Z0+nz*C+1.2: o.to_mesh_clear(); continue
        dm=sorted((v.max(0)-v.min(0)).tolist(),reverse=True) # only big things stop a ball: trunks, boulders, logs, walls, crates, shelves
        if not(dm[1]>=.45 or (dm[0]>=.9 and dm[1]>=.28)): cnt['small-'+nm]+=1; o.to_mesh_clear(); continue
        me.calc_loop_triangles(); f=np.empty(len(me.loop_triangles)*3,'i'); me.loop_triangles.foreach_get('vertices',f); V.append(v); F.append(f.reshape(-1,3)+n); n+=len(v); cnt[nm]+=1; o.to_mesh_clear()
    print('RENDER sdf',tag,dict(cnt),flush=True); D_=np.full((nz,ny,nx),1.3,'f')
    if V:
        T=BVHTree.FromPolygons(np.concatenate(V).tolist(),np.concatenate(F).tolist())
        for k in range(nz):
            for j in range(ny):
                for i in range(nx):
                    r=T.find_nearest((X0+i*C,Y0+j*C,Z0+k*C),1.3)
                    if r[0] is not None: D_[k,j,i]=r[3]
    lab,_=nd.label(D_>.065); c=lab[int((1.4-Z0)/C),int((.2-Y0)/C),int((0-X0)/C)]; free=lab==c; near=nd.binary_dilation(free,np.ones((3,3,3))) # what the middle of the room can not reach is inside of something
    ins=nd.distance_transform_edt(~free)*C; S=np.where(free,D_,np.where(near&(D_<.065),0,-ins)); q=np.clip(np.round((S+.5)/1.8*255),0,255).astype('uint8'); q[1:]=q[1:]-q[:-1]
    b=zlib.compress(q.tobytes(),9); open(out_dir()+tag+'_sdf.bin','wb').write(b); print('RENDER sdf',tag,'tris',sum(map(len,F)),'solid %.2f'%(1-free.mean()),len(b)//1024,'KB',flush=True)
NOCAST={'peak','v','lf','mo','ground','fl','mp','snow','snowy','fog'}
def casters(tag,fogobj): # what throws shadows: big things welded together and thinned out, repeated leaves kept once with a list of places
    import zlib,struct,collections; dg=bpy.context.evaluated_depsgraph_get(); W=[];WF=[];n=0; I=collections.defaultdict(list); M={}; seen=collections.Counter(o.data.name for o in bpy.context.scene.objects if o.type=='MESH' and o.data)
    CC=np.array([0,3.,1.5])
    for it in dg.object_instances:
        o=it.object; nm=o.name.split('.')[0]
        if o.type not in('MESH','CURVE','FONT') or nm in NOCAST or (fogobj and o.original==fogobj) or not o.visible_shadow: continue
        ms=[q.material for q in o.material_slots if q.material]
        if ms and all(any(x.type=='BSDF_TRANSPARENT' for x in q.node_tree.nodes) or any(x.type=='BSDF_PRINCIPLED' and x.inputs['Transmission Weight'].default_value>.5 for x in q.node_tree.nodes) for q in ms): seen['glass:'+nm]+=1; continue
        T=np.array(it.matrix_world); rep=o.type=='MESH' and seen[o.original.data.name]>5
        if rep and o.original.data.name in M: 
            if np.linalg.norm(T[:3,3]-CC)<19: I[o.original.data.name].append(T[:3,:4])
            continue
        me=o.to_mesh(); v=np.empty(len(me.vertices)*3,'f'); me.vertices.foreach_get('co',v); v=v.reshape(-1,3); me.calc_loop_triangles(); f=np.empty(len(me.loop_triangles)*3,'i'); me.loop_triangles.foreach_get('vertices',f); f=f.reshape(-1,3); o.to_mesh_clear()
        if not len(f): continue
        if rep:
            if len(f)>2500: # round things like stones do not need every facet
                g=float((v.max(0)-v.min(0)).max())/18; u,inv=np.unique(np.round(v/g).astype('i8'),axis=0,return_inverse=True); inv=inv.reshape(-1); c=np.zeros((len(u),3)); np.add.at(c,inv,v); v=c/np.bincount(inv)[:,None]; f=inv[f]; f=f[(f[:,0]!=f[:,1])&(f[:,1]!=f[:,2])&(f[:,0]!=f[:,2])]; f=np.unique(np.sort(f,1),axis=0)
            M[o.original.data.name]=(v,f,nm)
        if rep:
            if np.linalg.norm(T[:3,3]-CC)<19: I[o.original.data.name].append(T[:3,:4])
            continue
        v=v@T[:3,:3].T+T[:3,3]; d=np.linalg.norm(v-CC,axis=1)
        if d.min()>19 and np.linalg.norm(v.max(0)-v.min(0))<19: continue
        ext=float(np.linalg.norm(v.max(0)-v.min(0))); g=min(.045,max(.006,ext*.02))*float(__import__('os').environ.get('CASTG','1')); q=np.round(v/g).astype('i8'); u,inv=np.unique(q,axis=0,return_inverse=True); inv=inv.reshape(-1)
        if len(u)<len(v)*.8: c=np.zeros((len(u),3)); np.add.at(c,inv,v); c/=np.bincount(inv)[:,None]; v,f=c,inv[f]; f=f[(f[:,0]!=f[:,1])&(f[:,1]!=f[:,2])&(f[:,0]!=f[:,2])]; f=np.unique(np.sort(f,1),axis=0)
        W.append(v); WF.append(f+n); n+=len(v)
    parts=[]
    if W: parts.append((np.concatenate(W),np.concatenate(WF),[np.eye(4)[:3,:4]],'world'))
    for k,(v,f,nm) in M.items():
        if I[k]: parts.append((v,f,I[k],nm))
    b=struct.pack('<I',len(parts)); drawn=0
    for v,f,inst,nm in parts:
        lo,hi=v.min(0),v.max(0); sc=float((hi-lo).max())/65000 or 1e-6; q=np.clip(np.round((v-lo)/sc),0,65535).astype('<u2'); f=f[np.argsort(f[:,0])]; ix=f.reshape(-1).astype('<i4'); dl=np.diff(ix,prepend=0).astype('<i4'); dv=q.copy(); dv[1:]=q[1:]-q[:-1]
        b+=struct.pack('<III4f',len(q),len(ix),len(inst),*lo,sc)+dl.tobytes()+np.asarray(inst,'<f4').tobytes()+dv.T.tobytes(); b+=b'\0'*(-len(b)%4); drawn+=len(f)*len(inst)
    z=zlib.compress(b,9); open(out_dir()+tag+'_cast.bin','wb').write(z); print('RENDER cast',tag,[(nm,len(f),len(i)) for v,f,i,nm in parts],'drawn',drawn,len(z)//1024,'KB',{k:c for k,c in seen.items() if k.startswith('glass')},flush=True)
def live(tag,w,h,spp,L,ex,fogobj): # surface colour, surface direction, and the sunlight that already bounced: the rest is lit live
    import OpenEXR,json; from PIL import Image; s=bpy.context.scene; bg=s.world.node_tree.nodes['Background']; cy=s.cycles; vl=bpy.context.view_layer
    import layers; mist=[o_ for o_ in s.objects if o_.name.split('.')[0]=='fog' and o_.data and len(o_.data.polygons)==1]
    for o_ in s.objects: o_.pass_index=1 if layers.of(o_)=='plants' else 0
    vl.use_pass_object_index=True
    for a in('use_pass_diffuse_color','use_pass_transmission_color','use_pass_normal'): setattr(vl,a,True)
    if fogobj: fogobj.hide_render=True
    [setattr(q,'hide_render',True) for q in FILL]; L.hide_render=False; bg.inputs[1].default_value=0; o=(cy.max_bounces,cy.samples,s.render.image_settings.file_format); cy.max_bounces=0; cy.samples=spp; s.view_settings.exposure=0
    im=s.render.image_settings; im.file_format='OPEN_EXR_MULTILAYER'; im.color_depth='16'; s.render.resolution_x=w; s.render.resolution_y=h; p=out_dir()+tag+'_live.exr'; render(p); im.file_format='PNG'; im.color_depth='8'
    ch=OpenEXR.File(p,separate_channels=True).channels(); g=lambda n,c='RGB': np.stack([next(v.pixels for k,v in ch.items() if k.endswith(n+'.'+x)) for x in c],-1).astype('f'); enc=lambda x: np.where(x<=.0031308,12.92*x,1.055*np.clip(x,1e-9,None)**(1/2.4)-.055); lin=lambda x: np.where(x<=.04045,x/12.92,((x+.055)/1.055)**2.4); sv=lambda a,n: Image.fromarray((np.clip(a,0,1)*255+.5).astype('uint8')).save(out_dir()+tag+'_'+n+'.png')
    alb=g('DiffCol')+g('TransCol'); nor=g('Normal','XYZ');
    ix=g('IndexOB','X')[...,:1]; gn=nor*.40+np.array([0,0,.75],'f'); gn/=np.linalg.norm(gn,axis=-1,keepdims=True)+1e-6; nor=np.where((ix>.5)&(np.abs(nor).sum(-1,keepdims=True)>.1),gn,nor) # blades and petals: lit like the meadow they stand in, not one by one
    d=np.clip(g('Combined'),0,None)*2**ex; sv(enc(np.clip(alb,0,1)),'alb'); sv(nor*.5+.5,'nrm')
    B=lin(np.asarray(Image.open(out_dir()+tag+'_sun.png').convert('RGB')).astype('f')/255)*4; print(B.shape,d.shape)
    if B.shape==d.shape:
        dz=OpenEXR.File(out_dir()+tag+'_z.exr').channels(); T=1.
        if fogobj:
            zz=(dz.get('RGB') or dz.get('RGBA')).pixels[:,:,0] if('RGB' in dz or 'RGBA' in dz) else dz['R'].pixels; dn=fogobj.data.materials[0].node_tree.nodes; dn=next(x for x in dn if x.type=='VOLUME_SCATTER').inputs['Density'].default_value; T=np.exp(-np.where(zz<=0,60,zz)*dn)[...,None]
        from scipy import ndimage as nd
        r=np.clip(B-d*T,0,None); r=np.stack([nd.gaussian_filter(nd.median_filter(r[...,i],5),2.2) for i in range(3)],-1); sv(enc(r/4),'ind'); sv(enc(d/4),'dir')
    if mist: # cloud made of see-through slices: note where it is, so its light can be kept as baked
        mt=mist[0].data.materials[0].node_tree; x_=next(x for x in mt.nodes if x.type=='MIX_SHADER'); e_=mt.nodes.new('ShaderNodeEmission'); mt.links.new(e_.outputs[0],x_.inputs[2]); L.hide_render=True; im.file_format='PNG'; sv_=s.view_settings.view_transform; s.view_settings.view_transform='Raw'; render(out_dir()+tag+'_mist.png'); s.view_settings.view_transform=sv_; L.hide_render=False
    e=json.load(open(out_dir()+tag+'_env.json')); e['E']=[round(L.data.energy*c*2**ex/math.pi,4) for c in L.data.color]; e['fog']=round(float(dn) if fogobj else .004,4); json.dump(e,open(out_dir()+tag+'_env.json','w')); os_rm(p); print('RENDER live',tag,e['E'],flush=True); cy.max_bounces,cy.samples,im.file_format=o
def os_rm(p):
    import os; os.remove(p)
def out_dir(): return '/home/user/render/'+('pv/' if __import__('os').environ.get('PVD') else 'env/')
def bake_env(tag,w,h,spp,L,amb,gz,solids,cam=((0,-6.3,2.7),(0,0,1.25)),fogobj=None,modes='sun,amb,pano,depth,map',ex=0,fstop=None,extra=None):
    import json,time,OpenEXR
    import layers; layers.sort(tag)
    s=bpy.context.scene; s.view_settings.view_transform='Standard'; s.view_settings.look='None'; s.cycles.sample_clamp_indirect=4; bg=s.world.node_tree.nodes['Background']; c=camera(*cam,math.radians(35)) if not fstop else camera(*cam,math.radians(35),fstop,6.6); mo=modes.split(','); out=out_dir()+tag+'_'
    d=Vector((0,0,-1)); d.rotate(L.rotation_euler); sd=-d
    if 'sdf' in mo: sdf(tag,fogobj)
    if 'cast' in mo: casters(tag,fogobj)
    if 'live' in mo: live(tag,w,h,spp,L,ex,fogobj)
    if 'map' in mo:
        dg=bpy.context.evaluated_depsgraph_get(); n=96; A=np.zeros((n,n,3),'uint8'); R=random.Random(1); t=time.time(); 
        if fogobj: fogobj.hide_viewport=True; bpy.context.view_layer.update(); dg=bpy.context.evaluated_depsgraph_get()
        from PIL import Image
        k_=N('mapw'); k_t=k_.n('ShaderNodeBsdfDiffuse'); k_t.inputs[0].default_value=(1,1,1,1); wm=k_.surf(k_t); keep=[(o_,o_.visible_camera) for o_ in s.objects if o_.type in('MESH','CURVE','FONT')]
        for o_,_ in keep: o_.visible_camera=False
        if fogobj: fogobj.hide_render=True
        cd=bpy.data.cameras.new('top'); cd.type='ORTHO'; cd.ortho_scale=12; tc=bpy.data.objects.new('top',cd); s.collection.objects.link(tc); tc.location=(0,2,60); cd.clip_end=200; old=(s.camera,s.render.resolution_x,s.render.resolution_y,s.cycles.samples,s.cycles.use_denoising,L.data.energy,s.view_settings.exposure,s.cycles.max_bounces,bg.inputs[1].default_value,bg.inputs[1].is_linked and bg.inputs[1].links[0].from_socket)
        s.camera=tc; s.render.resolution_x=64; s.render.resolution_y=96; s.cycles.samples=48; s.cycles.use_denoising=False; s.cycles.max_bounces=0; s.view_settings.exposure=0; L.data.energy=math.pi/max(.1,sd.z)*.9; bgm=bg.mute; wt=s.world.node_tree; lk=[(l.from_socket,l.to_socket) for l in wt.links if l.to_node.type=='OUTPUT_WORLD']; [wt.links.remove(l) for l in list(wt.links) if l.to_node.type=='OUTPUT_WORLD']
        G=[]
        for q,z in enumerate((.35,1.,2.)):
            vv=[(-4.2+8.4*i/40,-4.2+12.4*j/60,gz(-4.2+8.4*i/40,-4.2+12.4*j/60)+z) for j in range(61) for i in range(41)]; po=obj('mp',mesh('mp',vv,[(j*41+i,j*41+i+1,j*41+i+42,j*41+i+41) for j in range(60) for i in range(40)],wm)); po.visible_shadow=False
            s.render.filepath=out+'m_.png'; bpy.ops.render.render(write_still=True); G.append(np.asarray(Image.open(out+'m_.png').convert('L').resize((96,96),Image.BILINEAR))[::-1]); bpy.data.objects.remove(po)
        import os; os.remove(out+'m_.png')
        for x_,y_ in lk: wt.links.new(x_,y_)
        s.camera,s.render.resolution_x,s.render.resolution_y,s.cycles.samples,s.cycles.use_denoising,L.data.energy,s.view_settings.exposure,s.cycles.max_bounces=old[:8]
        for o_,v_ in keep: o_.visible_camera=v_
        if fogobj: fogobj.hide_render=False
        M=np.stack(G,-1).astype('float32'); M=np.clip(M/max(1,np.percentile(M,99.5))*255,0,255).astype('uint8'); Image.fromarray(M).save(out+'map.png'); H=[[round(gz(-4+8*i/40,-4+12*j/40),3) for i in range(41)] for j in range(41)]
        cc=c.matrix_world.to_3x3(); json.dump(dict(sun=[round(x,4) for x in sd],h=H,solids=solids,cam=cam,**(extra or {})),open(out+'env.json','w')); print('RENDER map',tag,round(time.time()-t),flush=True)
        if fogobj: fogobj.hide_viewport=False
    if 'depth' in mo:
        if fogobj: fogobj.hide_render=True
        k=N('dz'); cd=k.n('ShaderNodeCameraData'); e=k.n('ShaderNodeEmission'); k.set(e.inputs[0],cd.outputs['View Z Depth']); k.surf(e.outputs[0]); vl=bpy.context.view_layer; vl.material_override=k.m; dof=c.data.dof.use_dof; c.data.dof.use_dof=False
        cy=s.cycles; o=(cy.samples,cy.use_denoising,cy.pixel_filter_type,cy.filter_width); cy.samples=1; cy.use_denoising=False; cy.filter_width=.01; bgv=bg.inputs[1].default_value; bg.inputs[1].default_value=0
        im=s.render.image_settings; im.file_format='OPEN_EXR'; im.color_depth='32'; s.view_settings.exposure=0; s.render.resolution_x=w; s.render.resolution_y=h; render(out+'z.exr'); im.file_format='PNG'; im.color_depth='8'
        z=OpenEXR.File(out+'z.exr').channels(); z=(z.get('RGB') or z.get('RGBA')).pixels[:,:,0] if ('RGB' in z or 'RGBA' in z) else z['R'].pixels; z=np.where(z<=0,60,z); z=np.clip(z/60,0,.99999)**.5; q=(z*65535).astype('uint16'); from PIL import Image; Image.fromarray(np.stack([q>>8,q&255,q*0],-1).astype('uint8')).save(out+'z.png'); print('RENDER depth',tag,flush=True)
        vl.material_override=None; cy.samples,cy.use_denoising,cy.pixel_filter_type,cy.filter_width=o; c.data.dof.use_dof=dof; bg.inputs[1].default_value=bgv
        if fogobj: fogobj.hide_render=False
    for m in('sun','amb','pano'):
        if m not in mo: continue
        L.hide_render=(m=='amb'); [setattr(q_,'hide_render',m=='sun') for q_ in FILL]; bg.inputs[1].default_value=0 if m=='sun' else amb; s.view_settings.exposure=ex-2 if m!='amb' else ex-1; s.render.resolution_x=w; s.render.resolution_y=h; s.cycles.samples=spp
        if m=='pano': c.data.type='PANO'; c.data.panorama_type='EQUIRECTANGULAR'; c.data.dof.use_dof=False; c.location=(0,0,.95); c.rotation_euler=(math.pi/2,0,0); s.render.resolution_x=1024 if w>400 else 512; s.render.resolution_y=512 if w>400 else 256
        t=time.time(); render(out+m+'.png'); print('RENDER',tag,m,round(time.time()-t),'s',flush=True)
