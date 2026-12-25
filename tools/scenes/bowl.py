import sys; sys.path.insert(0,'/home/user/render'); from kit import *
s=reset(640,640,48,.2); R=random.Random(5)
k=N('wood'); m=k.n('ShaderNodeMapping'); k.set(m.inputs[0],k.co); m.inputs['Scale'].default_value=(.6,7,1); n=k.noise(2.2,9,.65,1.2,m.outputs[0]); w=k.surf(k.bsdf(Base_Color=k.ramp(n,[(.3,(.10,.045,.02)),(.7,(.30,.15,.07))]),Roughness=k.ramp(n,[(.3,.28),(.7,.5)]),Normal=k.bump(n,.2,.02))); box(-9,9,-6,9,-.3,0,w)
def lathe(pr,mat,n=128,loc=(0,0,0)):
    v=[(r*math.cos(i/n*6.2832),r*math.sin(i/n*6.2832),z) for r,z in pr for i in range(n)]; f=[(j*n+i,j*n+(i+1)%n,(j+1)*n+(i+1)%n,(j+1)*n+i) for j in range(len(pr)-1) for i in range(n)]; return obj('l',mesh('l',v,f,mat,True),loc)
k=N('cer'); cer=k.surf(k.bsdf(Base_Color=(.62,.70,.70),Roughness=.18,Coat_Weight=.5))
pr=[(0,.05),(.62,.05),(.66,0),(.72,.05),(.8,.16),(1.25,.42),(1.62,.85),(1.78,1.22),(1.80,1.25),(1.77,1.27),(1.74,1.24),(1.57,.88),(1.2,.5),(.6,.28),(0,.25)]; lathe(pr,cer)
k=N('syr'); sy=k.surf(k.bsdf(Base_Color=(.62,.24,.05),Roughness=.03,Transmission_Weight=.75,IOR=1.36)); lathe([(0,.98),(1.62,.98)],sy)
k=N('tofu'); to=k.surf(k.bsdf(Base_Color=(.93,.88,.76),Roughness=.22,Subsurface_Weight=.8,Subsurface_Radius=(.2,.14,.08),Subsurface_Scale=.5,Normal=k.bump(k.noise(3,3),.15,.05)))
for i in range(13):
    a=i*2.4; r=.20+.29*math.sqrt(i)*1.15; bpy.ops.mesh.primitive_uv_sphere_add(segments=48,ring_count=24); o=bpy.context.object; o.location=(math.cos(a)*r*.9,math.sin(a)*r*.9,.96+.07*R.random()); o.scale=(.46,.36,.13); o.rotation_euler=(R.uniform(-.25,.25),R.uniform(-.25,.25),R.random()*3); o.data.materials.append(to); bpy.ops.object.shade_smooth()
k=N('pea'); pe=k.surf(k.bsdf(Base_Color=(.62,.36,.15),Roughness=.4,Subsurface_Weight=.2))
for i in range(24):
    a=R.random()*6.28; r=.75*math.sqrt(R.random()); bpy.ops.mesh.primitive_uv_sphere_add(segments=20,ring_count=12); o=bpy.context.object; o.location=(math.cos(a)*r+.25,math.sin(a)*r-.1,1.12+R.random()*.05); o.scale=(.10,.075,.065); o.rotation_euler=(R.random(),R.random(),R.random()*6); o.data.materials.append(pe); bpy.ops.object.shade_smooth()
k=N('st'); mt=k.surf(k.bsdf(Base_Color=(.8,.78,.74),Metallic=1.,Roughness=.16))
bpy.ops.mesh.primitive_uv_sphere_add(); o=bpy.context.object; o.scale=(.36,.24,.06); o.location=(-2.35,-1.1,.09); o.rotation_euler=(0,0,1.15); o.data.materials.append(mt); bpy.ops.object.shade_smooth()
bpy.ops.mesh.primitive_cylinder_add(radius=.045,depth=2.3); o=bpy.context.object; o.rotation_euler=(1.5708,.0,1.15-1.5708); o.location=(-1.78,.18,.09); o.data.materials.append(mt); bpy.ops.object.shade_smooth()
P=plaster((.55,.48,.36)); box(-9,9,7,7.4,-1,9,P); lathe([(0,.02),(.5,.02),(.62,.9),(.6,.95),(.46,.1),(0,.08)],cer,64,(2.5,2.6,0))
sun((-.62,-.35,-.42),7.,.02,(1.,.72,.42)); world((.35,.42,.55),(.8,.7,.6),.55); camera((-.4,-6.2,4.0),(0,.1,.85),math.radians(38),.9,6.6); render('/home/user/render/f_photo.png'); print('RENDER photo')
