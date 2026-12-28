"""選擇圖／解鎖圖用的高解析度背景（沒有球）：同一個場景、同一個鏡頭，只算中間那一塊。
用法：python shot.py <場景> <寬> <spp>，存成 shot/<場景>.exr（線性）。接著跑 tests/browser/shot.cjs 和 thumb2.py 把球放上去"""
import sys,runpy,time,math
R='/home/user/render/'; sys.path.insert(0,R); import kit,bpy
E,W,SPP=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]); H=round(W*1350/624)
def shot(tag,w,h,spp,L,amb,gz,solids,cam=((0,-6.3,2.7),(0,0,1.25)),fogobj=None,modes='',ex=0,fstop=None,extra=None):
    import layers; layers.sort(tag); s=bpy.context.scene; s.view_settings.view_transform='Standard'; s.view_settings.look='None'; s.cycles.sample_clamp_indirect=4
    kit.camera(*cam,math.radians(35)) if not fstop else kit.camera(*cam,math.radians(35),fstop,6.6)
    s.world.node_tree.nodes['Background'].inputs[1].default_value=amb; s.view_settings.exposure=0; r=s.render; r.resolution_x=W; r.resolution_y=H; r.use_border=r.use_crop_to_border=True; r.border_min_x,r.border_max_x,r.border_min_y,r.border_max_y=0,1,1-.72,1-.10
    s.cycles.samples=SPP; r.threads_mode='AUTO'; r.image_settings.file_format='OPEN_EXR'; r.image_settings.color_depth='16'; t=time.time(); r.filepath=R+f'shot/{tag}.exr'; bpy.ops.render.render(write_still=True); print('RENDER shot',tag,round(time.time()-t),'s',flush=True)
kit.bake_env=shot; sys.argv=[R+f'e_{E}.py',str(W),str(H),str(SPP),'shot']; runpy.run_path(sys.argv[0],run_name='__main__')
