# props shared with the old-house scene, cut out of e_city.py so both stay the same
from kit import *
def load(g):
    s=open('/home/user/render/e_city.py').read().split('\n'); a=lambda p:next(i for i,l in enumerate(s) if l.startswith(p))
    out=s[a('F=SF='):a('floor=tiles')]+s[a('CON=flat'):a('W=2.75')]+s[a('def text'):a('def couplet')]+s[a('LM=leafmat'):a('for x,y,q,m,p,ps in((-2.38')]+s[a('def stool'):a('stool(1.75')]+s[a('def crate'):a("    obj('crate'")+1]
    exec('\n'.join(out),g)
def sky(top,hor,cl=(.95,.90,.84),st=1.,amt=.5,sc=2.2,seed=0.):
    w=D.worlds.new('w'); bpy.context.scene.world=w; w.use_nodes=True; t=w.node_tree; bg=t.nodes['Background']; n=t.nodes.new; lk=t.links.new
    co=n('ShaderNodeTexCoord'); s=n('ShaderNodeSeparateXYZ'); lk(co.outputs['Generated'],s.inputs[0]); r=n('ShaderNodeValToRGB'); lk(s.outputs[2],r.inputs[0]); e=r.color_ramp.elements; e[0].color=(*hor,1); e[0].position=.0; e[1].color=(*top,1); e[1].position=.55
    ad=n('ShaderNodeMath'); ad.operation='ADD'; ad.inputs[1].default_value=.16; lk(s.outputs[2],ad.inputs[0]); dv=[]
    for i in(0,1): d=n('ShaderNodeMath'); d.operation='DIVIDE'; lk(s.outputs[i],d.inputs[0]); lk(ad.outputs[0],d.inputs[1]); dv.append(d)
    cb=n('ShaderNodeCombineXYZ'); lk(dv[0].outputs[0],cb.inputs[0]); lk(dv[1].outputs[0],cb.inputs[1]); cb.inputs[2].default_value=seed
    no=n('ShaderNodeTexNoise'); lk(cb.outputs[0],no.inputs['Vector']); no.inputs['Scale'].default_value=sc*.45; no.inputs['Detail'].default_value=9; no.inputs['Roughness'].default_value=.58; no.inputs['Distortion'].default_value=.25
    cr=n('ShaderNodeValToRGB'); lk(no.outputs['Fac'],cr.inputs[0]); cr.color_ramp.elements[0].position=1-amt; cr.color_ramp.elements[0].color=(0,0,0,1); cr.color_ramp.elements[1].position=min(1,1-amt+.22); hz=n('ShaderNodeMapRange'); lk(s.outputs[2],hz.inputs[0]); hz.inputs[1].default_value=.0; hz.inputs[2].default_value=.12
    mu=n('ShaderNodeMath'); mu.operation='MULTIPLY'; lk(cr.outputs[0],mu.inputs[0]); lk(hz.outputs[0],mu.inputs[1]); mx=n('ShaderNodeMix'); mx.data_type='RGBA'; lk(mu.outputs[0],mx.inputs[0]); lk(r.outputs[0],mx.inputs[6]); mx.inputs[7].default_value=(*cl,1); lk(mx.outputs[2],bg.inputs[0]); bg.inputs[1].default_value=st
def grid(name,x0,x1,y0,y1,nx,ny,fz,mat,pw=1.): 
    v=[(x0+(x1-x0)*i/nx,(yy:=y0+(y1-y0)*(j/ny)**pw),fz(x0+(x1-x0)*i/nx,yy)) for j in range(ny+1) for i in range(nx+1)]; return obj(name,mesh(name,v,[(q:=j*(nx+1)+i,q+1,q+nx+2,q+nx+1) for j in range(ny) for i in range(nx)],mat,True))
def ridge(x0,x1,y,h,seed,mat,dp=9,base=-1.,f=.10):  # a mountain range: height field that rises towards y
    fz=lambda x,yy: base+(h*(.45+.75*(mn.noise(Vector((x*f,seed,0)))+.5)+.18*h*mn.noise(Vector((x*f*3.1,yy*.12,seed)))+.10*h*mn.noise(Vector((x*f*8,yy*.4,seed)))))*max(0,math.sin(min(1,(yy-y)/dp)*math.pi/2))
    grid('ridge',x0,x1,y,y+dp,220,40,fz,mat)
def blob(c,r,m,n=28,rot=(0,0,0)):
    v=[(r[0]*math.sin(a*math.pi/14)*math.cos(b/n*6.2832),r[1]*math.sin(a*math.pi/14)*math.sin(b/n*6.2832),r[2]*math.cos(a*math.pi/14)) for a in range(15) for b in range(n)]; return obj('bb',mesh('bb',v,[(a*n+b,a*n+(b+1)%n,(a+1)*n+(b+1)%n,(a+1)*n+b) for a in range(14) for b in range(n)],m,True),c,rot)
def group(fn,loc,rz=0,q=1.,tilt=(0,0)):
    b0=set(D.objects); e=D.objects.new('g',None); link(e); fn()
    for o in set(D.objects)-b0-{e}:
        if not o.parent: o.parent=e
    e.location=loc; e.rotation_euler=(tilt[0],tilt[1],rz); e.scale=(q,)*3; return e
