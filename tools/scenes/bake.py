import sys; sys.path.insert(0,'/home/user/render'); from kit import *
from PIL import Image
s=reset(8,8,1); s.cycles.use_denoising=False; s.render.bake.margin=0; A=[];M=[]
for i,(kd,ag) in enumerate((('rust',.62),('moss',.62),('frost',.6))):
    b,k=ball(kd,ag,0,128,seed=i*3.1); t=k.t
    for l in list(k.out.inputs[2].links): t.links.remove(l)
    def go(sock,name):
        im=D.images.new(name,1024,512,float_buffer=True); im.colorspace_settings.name='Non-Color'; tx=t.nodes.new('ShaderNodeTexImage'); tx.image=im; t.nodes.active=tx
        e=t.nodes.new('ShaderNodeEmission'); t.links.new(sock,e.inputs[0]); t.links.new(e.outputs[0],k.out.inputs[0]); bpy.ops.object.select_all(action='DESELECT'); b.select_set(True); C.view_layer.objects.active=b
        bpy.ops.object.bake(type='EMIT'); a=np.array(im.pixels[:],dtype=np.float32).reshape(512,1024,4)[::-1,:,:3]; return a
    c=go(k.parts['c'],'c'); m=go(k.parts['mask'],'m')[:,:,0]; H=go(k.parts['H'],'h')[:,:,0]; print(kd,m.mean(),H.min(),H.max())
    A.append(np.clip(c,0,1)**(1/2.2)); M.append(np.stack([m,np.clip(H/.1,0,1),m*0],-1)); D.objects.remove(b)
Image.fromarray((np.concatenate(A)*255).astype('uint8')).save('skin.png'); Image.fromarray((np.clip(np.concatenate(M),0,1)*255).astype('uint8')).save('data.png')
