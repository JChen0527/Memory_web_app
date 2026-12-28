"""成就玻璃珠。分四層，改哪一層就動哪裡：bowl 珠子裡的顏色、emblem 圖案、shell 玻璃、stand 銅座。
達成的是擦亮的玻璃，還沒達成的蒙著一層霧（shell 變粗、bowl 變灰）。
用法：python3.13 medals.py <輸出資料夾> [id ...]（要有 bpy）。每顆出兩張：<id>.png 達成、<id>_off.png 還沒達成"""
import bpy,sys,math,os
from math import pi,cos,sin
from mathutils import Vector
OUT=sys.argv[1]; ONLY=sys.argv[2:]
BRASS=(.86,.55,.20); CREAM=(.98,.90,.72)
# id: 珠子顏色, 圖案。放回憶的日子：芽一直長大；擦亮：月牙越來越圓；閃卡：一張、一疊
MEDALS={'city':((.10,.34,.13),('plant',1)),'reef':((.04,.30,.33),('plant',2)),'alp':((.50,.20,.05),('plant',3)),
 'snow':((.10,.20,.42),('shine',1)),'dune':((.55,.31,.05),('shine',2)),'foil1':((.42,.09,.13),('cards',1)),'foils':((.27,.10,.38),('cards',3)),
 # 新手成就：第一次做到
 'first_memory':((.44,.16,.07),('letter',1)),'first_enter':((.07,.17,.38),('door',1)),'first_media':((.05,.32,.27),('photo',1)),
 'first_fav':((.55,.33,.06),('star',1)),'first_share':((.10,.33,.50),('plane',1)),'first_shine':((.36,.13,.34),('spark',1))}
def mat(name,col,rough,metal=0,trans=0,emit=0):
    m=bpy.data.materials.new(name); m.use_nodes=True; b=m.node_tree.nodes['Principled BSDF']
    for k,v in (('Base Color',(*col,1)),('Roughness',rough),('Metallic',metal),('Transmission Weight',trans),('IOR',1.32 if trans else 1.5),('Emission Color',(*col,1)),('Emission Strength',emit)): b.inputs[k].default_value=v
    return m
def deep(m,col,k):  # 珠子的深度：中間偏下最亮，往邊緣變深
    n=m.node_tree; b=n.nodes['Principled BSDF']; geo=n.nodes.new('ShaderNodeNewGeometry'); d=n.nodes.new('ShaderNodeVectorMath'); d.operation='DISTANCE'; d.inputs[1].default_value=(.10,-.30,-.88); r=n.nodes.new('ShaderNodeValToRGB'); e=r.color_ramp.elements
    e[0].position=0; e[0].color=(*[min(1,x*1.5*k+.05) for x in col],1); e[1].position=1; e[1].color=(*[x*.14*k for x in col],1); q=r.color_ramp.elements.new(.5); q.color=(*[x*.62*k for x in col],1)
    n.links.new(geo.outputs['Position'],d.inputs[0]); n.links.new(d.outputs['Value'],r.inputs[0]); [n.links.new(r.outputs[0],b.inputs[i]) for i in ('Base Color','Emission Color')]
def put(o,m,sm=True):
    o.data.materials.append(m)
    if sm: 
        for p in o.data.polygons: p.use_smooth=True
    return o
def solid(loops,z,m,h=.05,bevel=.028):
    c=bpy.data.curves.new('emblem','CURVE'); c.dimensions='2D'; c.fill_mode='BOTH'; c.extrude=h/2; c.bevel_depth=bevel; c.bevel_resolution=5
    for L in loops:
        s=c.splines.new('POLY'); s.points.add(len(L)-1); s.use_cyclic_u=True
        for p,(x,y) in zip(s.points,L): p.co=(x,y,0,1)
    o=bpy.data.objects.new('emblem',c); o.location.z=z; bpy.context.collection.objects.link(o); c.materials.append(m)
def leaf(x,y,a,l,w): return [(x+cos(a)*l*t-sin(a)*s*w*sin(pi*t**.8)*l,y+sin(a)*l*t+cos(a)*s*w*sin(pi*t**.8)*l) for s,T in ((1,range(0,25)),(-1,range(23,0,-1))) for t in [i/24 for i in T]]
def stem(y0,y1,w=.022): return [(-w,y0),(w,y0),(w*.7,y1),(-w*.7,y1)]
def ring(x,y,r,n=64): return [(x+r*cos(i*2*pi/n),y+r*sin(i*2*pi/n)) for i in range(n)]
def rrect(w,h,r,a,ox,oy): return [(ox+cos(a)*x-sin(a)*y,oy+sin(a)*x+cos(a)*y) for sx,sy,q in ((1,1,0),(-1,1,1),(-1,-1,2),(1,-1,3)) for t in [q*pi/2+j*pi/16 for j in range(9)] for x,y in [(sx*(w-r)+r*cos(t),sy*(h-r)+r*sin(t))]]
def star(x,y,R,k,n=5): return [(x+q*cos(a),y+q*sin(a)) for i in range(2*n) for q,a in [(R*(k if i%2 else 1),pi/2+i*pi/n)]]
def emblem(kind,v,m):
    z=.12
    if kind=='letter':   # 信封：底、封口
        solid([rrect(.50,.34,.05,0,0,-.04)],z,m); solid([[(-.46,.27),(.46,.27),(0,-.10)],[(-.33,.215),(0,-.035),(.33,.215)]],z+.10,m,.02,.014)
    elif kind=='door':   # 拱門，半開
        arch=lambda w,b,t:[(-w,b),(w,b)]+[(w*cos(a),t+w*sin(a)) for a in [pi*i/32 for i in range(33)]]
        solid([arch(.36,-.52,.14),arch(.26,-.46,.14)],z,m); solid([[(-.24,-.44),(.04,-.54),(.04,.30),(-.02,.33),(-.24,.26)],ring(-.03,-.10,.030,24)],z+.06,m,.03,.014)
    elif kind=='photo':  # 相片：框、山、太陽
        solid([rrect(.50,.42,.06,-.10,0,0),rrect(.40,.32,.02,-.10,0,0)],z,m); solid([[(-.36,-.22),(-.12,.10),(.02,-.05),(.14,.06),(.36,-.29)]],z,m,.03,.014); solid([ring(.17,.17,.065)],z,m,.03,.014)
    elif kind=='star': solid([star(0,-.02,.56,.50)],z,m)
    elif kind=='plane':  # 紙飛機：兩片機翼
        solid([[(.52,.42),(-.52,.06),(-.16,-.08)]],z,m,.03,.016); solid([[(.52,.42),(-.06,-.13),(.20,-.40)]],z+.05,m,.03,.016); solid([[(-.13,-.13),(-.05,-.17),(-.10,-.42)]],z,m,.03,.012)
    elif kind=='spark':
        for x,y,q in ((-.10,-.08,.50),(.34,.32,.23),(.36,-.32,.14)): solid([[(x+k*cos(a),y+k*sin(a)) for a in [i*pi/48+.0327 for i in range(96)] for k in [q*(abs(cos(a))**.72+abs(sin(a))**.72)**(-1/.72)]]],z,m,.04,.018)
    elif kind=='plant' or kind=='shine' or kind=='cards': old(kind,v,m,z)
def old(kind,v,m,z):
    if kind=='plant':
        solid([stem(-.46,[0,-.02,.20,.18][v])],z,m)
        for y,l in [[(-.06,.44)],[(-.20,.34),(.16,.34)],[(-.26,.32),(.02,.28)]][v-1]:
            solid([leaf(.02,y,.62,l,.26)],z+.02,m); solid([leaf(-.02,y+(.05 if v>1 else 0),pi-.62,l,.26)],z+.02,m)
        if v==3:
            for i in range(5): a=pi/2+i*2*pi/5; solid([leaf(.05*cos(a),.30+.05*sin(a),a,.25,.36)],z+.05,m,.03,.02)
    elif kind=='shine':
        R=.42; tilt=lambda P:[(cos(pi/4)*x-sin(pi/4)*y,sin(pi/4)*x+cos(pi/4)*y) for x,y in P]   # 轉 45 度，缺口朝右上
        bow=lambda k:[(-R*k*sin(pi*i/48),-R*cos(pi*i/48)) for i in range(5,44)]; left=[(-R*sin(pi*i/48),R*cos(pi*i/48)) for i in range(4,45)]
        if v==1: solid([tilt([(x*1.05,y) for x,y in left]+bow(.42))],z,m)
        else: solid([ring(0,0,R*.96),tilt([(-x*.72,-y*.72) for x,y in left]+[(-x*.72,-y*.72) for x,y in bow(.5)])],z,m)
        if v==2:
            for i in range(9): a=pi/4+i*2*pi/9; solid([rrect(.075,.018,.017,a,.60*cos(a),.60*sin(a))],z,m,.03,.016)
        else: solid([ring(.20,.20,.085)],z,m); solid([ring(.42,.04,.045)],z,m)
    else:
        for i,a in enumerate([-.16] if v==1 else [.40,.02,-.36]): c,s=cos(a),sin(a); q=-.52; solid([rrect(.22,.32,.05,a,-s*(.52 if v>1 else 0),(q+c*.54) if v>1 else 0)]+([rrect(.09,.09,.02,a+pi/4,0,0)] if v==1 else []),z+i*.075,m,.03,.018)
def scene(col,em,off):
    bpy.ops.wm.read_factory_settings(use_empty=True); s=bpy.context.scene; w=bpy.data.worlds.new('w'); s.world=w; w.use_nodes=True; w.node_tree.nodes['Background'].inputs[0].default_value=(.16,.19,.18,1)
    g=(.20,.25,.23); bowl=mat('bowl',g if off else col,.6,emit=.10 if off else .55); deep(bowl,g if off else col,.8 if off else 1); em_m=mat('emblem',(.36,.41,.38) if off else CREAM,.34,0 if off else .35,emit=0 if off else .12)
    bpy.ops.mesh.primitive_uv_sphere_add(segments=96,ring_count=48,radius=.93); o=put(bpy.context.object,bowl)   # 只留後半邊，前面看得到裡面
    for f in list(o.data.polygons): f.select=False
    import bmesh; b=bmesh.new(); b.from_mesh(o.data); bmesh.ops.delete(b,geom=[v for v in b.verts if v.co.z>.02],context='VERTS'); b.to_mesh(o.data); b.free()
    emblem(*em,em_m)
    bpy.ops.mesh.primitive_uv_sphere_add(segments=128,ring_count=64,radius=1); put(bpy.context.object,mat('shell',(.86,.90,.88) if off else (1,1,1),.30 if off else .0,trans=1))
    bpy.ops.mesh.primitive_torus_add(major_radius=.46,minor_radius=.055,major_segments=96,location=(0,-.97,0),rotation=(pi/2,0,0)); put(bpy.context.object,mat('stand',(.20,.24,.22) if off else BRASS,.5 if off else .25,0 if off else 1))
    for loc,size,e in (((-2.4,2.8,4.2),(1.5,.9),190),((3.4,.6,2.4),(.5,3),50),((0,-4,3),(4,1),40)):
        l=bpy.data.lights.new('l','AREA'); l.shape='RECTANGLE'; l.size,l.size_y=size; l.energy=e*(.55 if off else 1); o=bpy.data.objects.new('l',l); o.location=loc; o.rotation_euler=(-Vector(loc)).to_track_quat('-Z','Y').to_euler(); s.collection.objects.link(o)
    c=bpy.data.cameras.new('c'); c.type='ORTHO'; c.ortho_scale=2.2; o=bpy.data.objects.new('c',c); o.location=(0,1.2,6); o.rotation_euler=(-math.atan2(1.22,6),0,0); s.collection.objects.link(o); s.camera=o
    s.render.engine='CYCLES'; s.cycles.samples=40; s.cycles.use_denoising=True; s.cycles.caustics_refractive=True; s.cycles.max_bounces=10; s.render.film_transparent=True; s.render.resolution_x=s.render.resolution_y=360; s.view_settings.view_transform='Standard'
for i,(col,em) in MEDALS.items():
    if ONLY and i not in ONLY: continue
    for off in (False,True): scene(col,em,off); bpy.context.scene.render.filepath=os.path.join(OUT,i+('_off' if off else '')+'.png'); bpy.ops.render.render(write_still=True)
