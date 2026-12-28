"""成就獎牌。分四層，改哪一層就動哪裡：plate 底板、rim 外框、enamel 琺瑯、emblem 圖案。
用法：python3.13 medals.py <輸出資料夾> <NotoSansTC.ttf> [id ...]   （要有 bpy）。每面牌出兩張：<id>.png 達成、<id>_off.png 還沒達成"""
import bpy,sys,math,os
from math import pi,cos,sin
OUT,FONT=sys.argv[1:3]; ONLY=sys.argv[3:]
SILVER,GOLD,ROSE=(.80,.81,.82),(.95,.68,.22),(.93,.62,.48)
# id: 形狀, 金屬, 琺瑯顏色（None = 整面金屬）, 圖案
MEDALS={
 'city': ('capsule',SILVER,None,('text','3')),
 'reef': ('hexagon',SILVER,(.012,.045,.13),('text','7')),
 'alp':  ('capsule',GOLD,None,('text','15')),
 'snow': ('circle',SILVER,(.03,.24,.19),('sparks',1)),
 'dune': ('hexagon',GOLD,(.30,.025,.02),('sparks',3)),
 'foil1':('square',SILVER,None,('cards',1)),
 'foils':('circle',ROSE,(.12,.02,.22),('cards',3))}
CORE={'circle':([(0,0)],1.),'capsule':([(0,.36),(0,-.36)],.66),'square':([(.66,.66),(-.66,.66),(-.66,-.66),(.66,-.66)],.26),
      'hexagon':([(.86*cos(pi/2+i*pi/3),.86*sin(pi/2+i*pi/3)) for i in range(6)],.16)}
def outline(shape,inset=0.):  # 圓角外形，往內縮 inset
    P,r=CORE[shape]; r-=inset
    if r<.02: k=1-(.02-r)/.75; P=[(x*k,y*k) for x,y in P]; r=.02
    if len(P)==1: return [(r*cos(a*pi/48),r*sin(a*pi/48)) for a in range(96)]
    out=[]; n=len(P)
    for i,(x,y) in enumerate(P):
        a0,a1=[math.atan2(-(q[0]-p[0]),q[1]-p[1]) for p,q in ((P[i-1],P[i]),(P[i],P[(i+1)%n]))]
        while a1<a0-1e-6: a1+=2*pi
        out+=[(x+r*cos(a0+(a1-a0)*t/16),y+r*sin(a0+(a1-a0)*t/16)) for t in range(17)]
    return out
def solid(name,loops,z,h,bevel,mat):
    c=bpy.data.curves.new(name,'CURVE'); c.dimensions='2D'; c.fill_mode='BOTH'; c.extrude=h/2; c.bevel_depth=bevel; c.bevel_resolution=5
    for L in loops:
        s=c.splines.new('POLY'); s.points.add(len(L)-1); s.use_cyclic_u=True
        for p,(x,y) in zip(s.points,L): p.co=(x,y,0,1)
    return add(name,c,z+h/2+bevel,mat)
def add(name,c,z,mat):
    o=bpy.data.objects.new(name,c); o.location.z=z; bpy.context.collection.objects.link(o); c.materials.append(mat); return o
def metal(col,rough):
    m=bpy.data.materials.new('metal'); m.use_nodes=True; n=m.node_tree; b=n.nodes['Principled BSDF']; b.inputs['Base Color'].default_value=(*col,1); b.inputs['Metallic'].default_value=1; b.inputs['Roughness'].default_value=rough
    g=n.nodes.new('ShaderNodeTexNoise'); g.inputs['Scale'].default_value=9; t=n.nodes.new('ShaderNodeTexCoord'); k=n.nodes.new('ShaderNodeMapping'); k.inputs['Scale'].default_value=(1,28,1); k.inputs['Rotation'].default_value=(0,0,.5); u=n.nodes.new('ShaderNodeBump'); u.inputs['Strength'].default_value=.035
    n.links.new(t.outputs['Object'],k.inputs[0]); n.links.new(k.outputs[0],g.inputs['Vector']); n.links.new(g.outputs[0],u.inputs['Height']); n.links.new(u.outputs[0],b.inputs['Normal'])
    gr=n.nodes.new('ShaderNodeTexGradient'); q=n.nodes.new('ShaderNodeMapping'); q.inputs['Location'].default_value=(.5,0,0); q.inputs['Rotation'].default_value=(0,0,.95); q.inputs['Scale'].default_value=(.62,.62,1); rp=n.nodes.new('ShaderNodeValToRGB'); e=rp.color_ramp.elements
    e[0].position=0; e[0].color=(*[x*.38 for x in col],1); e[1].position=1; e[1].color=(*[x*.62 for x in col],1)
    for p,k in ((.42,.80),(.60,1.),(.74,1.),(.86,.72)): z=rp.color_ramp.elements.new(p); z.color=(*[min(1,x*k*1.12) for x in col],1)  # 斜斜的一道光
    geo=n.nodes.new('ShaderNodeNewGeometry'); n.links.new(geo.outputs['Position'],q.inputs[0]); n.links.new(q.outputs[0],gr.inputs[0]); n.links.new(gr.outputs[0],rp.inputs[0]); n.links.new(rp.outputs[0],b.inputs['Base Color']); return m
def plain(col,rough,coat=0):
    m=bpy.data.materials.new('plain'); m.use_nodes=True; b=m.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value=(*col,1); b.inputs['Roughness'].default_value=rough; b.inputs['Coat Weight'].default_value=coat; b.inputs['Coat Roughness'].default_value=.08; return m
def spark(x,y,r,p=.62): return [(x+k*cos(a),y+k*sin(a)) for a in [i*pi/48 for i in range(96)] for k in [r*(abs(cos(a))**p+abs(sin(a))**p)**(-1/p)]]
def card(a,s,dx=0,dy=0):
    w,h,r=.30*s,.44*s,.07*s; L=[(sx*(w-r)+r*cos(t),sy*(h-r)+r*sin(t)) for sx,sy,q in ((1,1,0),(-1,1,1),(-1,-1,2),(1,-1,3)) for t in [q*pi/2+j*pi/16 for j in range(9)]]
    return lambda P=L:[(cos(a)*(x+dx)-sin(a)*(y+dy),sin(a)*(x+dx)+cos(a)*(y+dy)) for x,y in P]
def emblem(kind,v,z,shape,mat):
    if kind=='text':
        c=bpy.data.curves.new('emblem','FONT'); f=bpy.data.fonts.load(FONT); c.font=f; c.body=v; c.align_x='CENTER'; c.align_y='CENTER'; c.size=1.16 if len(v)==1 else .68; c.offset=0; c.extrude=.045; c.bevel_depth=.022; c.bevel_resolution=4; o=add('emblem',c,z+.067,mat)
        bpy.context.view_layer.update(); b=[o.matrix_world@__import__('mathutils').Vector(q) for q in o.bound_box]; o.location.x-=(min(p.x for p in b)+max(p.x for p in b))/2; o.location.y-=(min(p.y for p in b)+max(p.y for p in b))/2
    elif kind=='sparks':
        for x,y,r in ([(0,0,.70)] if v==1 else [(-.14,-.06,.54),(.32,.34,.28),(.30,-.36,.20)]): solid('emblem',[spark(x,y,r)],z,.05,.03,mat)
    elif v==1: c=card(-.2,1.4); hole=[(cos(-.2)*x-sin(-.2)*y,sin(-.2)*x+cos(-.2)*y) for x,y in spark(0,0,.30)]; solid('emblem',[c(),hole],z,.05,.02,mat)
    else:
        for i,a in enumerate((.42,0,-.42)): solid('emblem',[card(a,1.16,0,.36)() and [(x,y-.40) for x,y in card(a,1.16,0,.36)()]],z+i*.07,.035,.02,mat)
def studio():
    s=bpy.context.scene; w=bpy.data.worlds.new('w'); s.world=w; w.use_nodes=True; w.node_tree.nodes['Background'].inputs[0].default_value=(.05,.065,.065,1)
    for loc,size,e in (((-2.6,3.2,4.5),(3.2,1.1),95),((3.2,1.0,3.6),(.7,3.4),30),((0,-4.2,2.6),(4,.8),14),((.2,.6,7),(1.1,5),34)):
        l=bpy.data.lights.new('l','AREA'); l.shape='RECTANGLE'; l.size,l.size_y=size; l.energy=e; o=bpy.data.objects.new('l',l); o.location=loc; o.rotation_euler=(-__import__('mathutils').Vector(loc)).to_track_quat('-Z','Y').to_euler(); s.collection.objects.link(o)
    c=bpy.data.cameras.new('c'); c.type='ORTHO'; c.ortho_scale=2.3; o=bpy.data.objects.new('c',c); o.location=(0,-.9,6); o.rotation_euler=(math.atan2(.9,6),0,0); s.collection.objects.link(o); s.camera=o
    s.render.engine='CYCLES'; s.cycles.samples=48; s.cycles.use_denoising=True; s.render.film_transparent=True; s.render.resolution_x=s.render.resolution_y=384; s.view_settings.view_transform='Standard'
for i,(shape,col,en,(kind,v)) in MEDALS.items():
    if ONLY and i not in ONLY: continue
    for off in (False,True):
        bpy.ops.wm.read_factory_settings(use_empty=True); studio()
        m=plain((.036,.082,.070),.40) if off else metal(col,.24); face=plain((.018,.044,.037),.55) if off else plain(en,.35,.7) if en else metal(tuple(x*.82 for x in col),.36)
        solid('plate',[outline(shape,.05)],0,.10,.03,m); solid('enamel',[outline(shape,.13)],.155,.02,.005,face); solid('rim',[outline(shape,.02),outline(shape,.13)],.10,.09,.022,m); emblem(kind,v,.18,shape,m)
        bpy.context.scene.render.filepath=os.path.join(OUT,i+('_off' if off else '')+'.png'); bpy.ops.render.render(write_still=True)
