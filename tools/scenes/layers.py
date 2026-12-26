"""Every scene is built in layers, so one can be changed without touching the rest.
  ground 地面・水 | far 遠景（山、石柱、雲海）| shell 建築・洞壁 | rocks 石頭 | trees 樹 | plants 花草藤蔓 | props 器物家具 | bits 小碎物（貝殼、石子、落葉）| light 光・鏡頭
In Blender they are collections with these names. From the command line:
  SAVE=1            also write layers/<scene>.blend (open it in Blender, edit a layer, or swap it)
  ONLY=rocks,trees  render only these layers      HIDE=plants  leave these out
Each layer's look is set by its own material variable near the top of its block in e_<scene>.py; scanned materials come from scan.py (scanmat / model / leafmodel)."""
import bpy,os
L=dict(ground='fl ground dcast grass snowf',far='stack butte peak fog ridge',shell='cave wall roof bar floor core',rocks='rk',trees='trunk b bb tw s',plants='v p iv mp fe fl_ mo w',props='l box tube crate l_ g',bits='lf leaf snow',light='sun fill cam lamp top')
OF={n:k for k,v in L.items() for n in v.split()}
def of(o): return OF.get(o.name.split('.')[0],'light' if o.type in('LIGHT','CAMERA') else 'props')
def sort(tag):
    s=bpy.context.scene; C={}
    for k in L: c=bpy.data.collections.new(k); s.collection.children.link(c); C[k]=c
    n={k:0 for k in L}
    for o in list(s.collection.objects): k=of(o); C[k].objects.link(o); s.collection.objects.unlink(o); n[k]+=1
    only=set(filter(None,os.environ.get('ONLY','').split(','))); hide=set(filter(None,os.environ.get('HIDE','').split(',')))
    for k,c in C.items(): c.hide_render=(bool(only) and k not in only and k!='light') or k in hide
    if os.environ.get('SAVE'):
        d='/home/user/render/layers/'; os.makedirs(d,exist_ok=True); bpy.ops.wm.save_as_mainfile(filepath=d+tag+'.blend',compress=True); print('RENDER saved',tag,n,flush=True)
    return n
