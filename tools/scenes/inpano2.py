# inside-the-ball panorama for the scenes that carry their own back() half
import sys; tag,W0,SPP=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]); sys.argv=['x','624','1350',str(SPP),'none']
src=open(f'/home/user/render/e_{tag}.py').read(); i=src.index("L=sun("); tail=src[i:]; exec(src[:i],globals()); b0=set(D.objects); back()
for o in set(D.objects)-b0: o.visible_shadow=False
if D.objects.get('dcast'): D.objects.remove(D.objects['dcast'])
exec(tail[:tail.index("f=fog(")],globals()); fg={'reef':((-70,70,-46,58,-1,16),.0020,(.86,.94,1)),'dune':((-60,60,-46,56,-2,16),.0024,(1,.88,.72)),'alp':((-60,60,-46,56,-4,18),.0022,(.90,.94,1.))}[tag]; fog(*fg,.6)
ex,amb={'reef':(-.1,.95),'dune':(-.05,.62),'alp':(-.05,.85)}[tag]; s.view_settings.view_transform='Standard'; s.view_settings.look='None'; s.cycles.sample_clamp_indirect=4; s.world.node_tree.nodes['Background'].inputs[1].default_value=amb; s.view_settings.exposure=ex-2
c=camera((0,0,.95),(0,1,.95),1.); c.data.type='PANO'; c.data.panorama_type='EQUIRECTANGULAR'; c.rotation_euler=(math.pi/2,0,0); c.data.lens=50; c.data.dof.use_dof=True; c.data.dof.focus_distance=2.2; c.data.dof.aperture_fstop=50e-3/2/.027
s.render.resolution_x=W0; s.render.resolution_y=W0//2; import time; t=time.time(); render(out_dir()+tag+'_panoin.png'); print('RENDER',tag,'panoin',round(time.time()-t),'s',flush=True)
