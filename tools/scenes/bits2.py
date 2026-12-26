# pieces for the seaside, desert and highland scenes
from kit import *; from bits import sky,grid,blob,group
nz=lambda x,y,s=1.,q=0.: mn.noise(Vector((x*s,y*s,q)))
sst=lambda a,b,x: (lambda t:t*t*(3-2*t))(min(1,max(0,(x-a)/(b-a))))
def ridged(x,y,q,o=6):
    s=0;a=.5;f=1.
    for i in range(o): s+=a*(1-abs(mn.noise(Vector((x*f,y*f,q+i*3.1))))*2)**2; a*=.48; f*=2.07
    return s
def sandmat(c1,c2,rip=1.,wetz=None,spk=.0,rs=9.,rd=(1,.35)): # wind ripples, grain, darker when wet
    k=N('sand'); g=k.n('ShaderNodeNewGeometry'); k.co=g.outputs['Position']; a=k.noise(.55,8,.6); b=k.noise(6,8,.7); c=k.noise(210,3,.7); sp=k.n('ShaderNodeSeparateXYZ'); k.set(sp.inputs[0],k.co)
    ph=k.math('ADD',k.math('ADD',k.math('MULTIPLY',sp.outputs[0],rd[0]),k.math('MULTIPLY',sp.outputs[1],rd[1])),k.math('MULTIPLY',k.noise(.8,4,.5),1.5)); w=k.math('POWER',k.math('ADD',k.math('MULTIPLY',k.math('SINE',k.math('MULTIPLY',ph,rs*3.1)),.5),.5),1.4); am=k.ramp(k.noise(.45,3,.5),[(.38,.15),(.62,1)])
    col=k.mix(k.ramp(k.math('ADD',k.math('MULTIPLY',a,.7),k.math('MULTIPLY',b,.3)),[(.35,0),(.65,1)]),c1,c2); col=k.mix(k.ramp(c,[(.56,0),(.70,.45)]),col,tuple(x*.45 for x in c1)); ro=.95
    if wetz is not None: we=k.ramp(k.math('ADD',k.math('MULTIPLY',k.math('SUBTRACT',sp.outputs[2],wetz),1.6),k.math('MULTIPLY',b,.12)),[(.06,1),(.34,0)]); col=k.mix(we,col,tuple(x*.42 for x in c1)); ro=k.math('SUBTRACT',.95,k.math('MULTIPLY',we,.72))
    h=k.math('ADD',k.math('MULTIPLY',k.math('MULTIPLY',w,am),rip),k.math('ADD',k.math('MULTIPLY',b,.5),k.math('MULTIPLY',c,.22))); return k.surf(k.bsdf(Base_Color=col,Roughness=ro,Normal=k.bump(h,.75,.035)))
def strata(c1,c2,c3,sz=2.2,wetz=None): # layered rock
    k=N('strata'); g=k.n('ShaderNodeNewGeometry'); k.co=g.outputs['Position']; sp=k.n('ShaderNodeSeparateXYZ'); k.set(sp.inputs[0],k.co); a=k.noise(1.1,9,.65); b=k.noise(13,9,.75); z=k.math('ADD',k.math('MULTIPLY',sp.outputs[2],sz),k.math('MULTIPLY',a,1.3)); fr=k.math('FRACT',z); cb=k.n('ShaderNodeCombineXYZ'); k.set(cb.inputs[2],k.math('MULTIPLY',z,1.7)); ln=k.noise(2.2,6,.8,0,cb.outputs[0])
    col=k.ramp(k.math('ADD',k.math('MULTIPLY',ln,.75),k.math('MULTIPLY',b,.25)),[(.33,c1),(.50,c2),(.68,c3)])
    if wetz is not None: col=k.mix(k.ramp(k.math('ADD',k.math('SUBTRACT',sp.outputs[2],wetz),k.math('MULTIPLY',a,.5)),[(.25,.85),(.62,0)]),col,(.030,.036,.026))
    return k.surf(k.bsdf(Base_Color=col,Roughness=.92,Normal=k.bump(k.math('ADD',k.math('MULTIPLY',ln,.9),k.math('MULTIPLY',b,.55)),1.,.07)))
WOB=5.5 # how far a line of surf wanders
def watermat(deep,shal,foam=None,rough=.06,bs=3.):
    k=N('water'); g=k.n('ShaderNodeNewGeometry'); k.co=g.outputs['Position']; m=k.n('ShaderNodeMapping'); k.set(m.inputs[0],k.co); m.inputs['Scale'].default_value=(.55,1.2,1); a=k.noise(bs*.35,6,.6,.4,m.outputs[0]); b=k.noise(bs,6,.6,.5,m.outputs[0]); sp=k.n('ShaderNodeSeparateXYZ'); k.set(sp.inputs[0],k.co)
    y=k.math('ADD',k.math('ADD',sp.outputs[1],k.math('MULTIPLY',k.math('SUBTRACT',k.noise(.22,4,.55),.5),WOB)),k.math('MULTIPLY',k.math('SUBTRACT',a,.5),4.)); col=k.mix(k.ramp(k.math('MULTIPLY',k.math('SUBTRACT',y,5.),.045),[(.0,0),(.34,.7),(.9,1)]),shal,deep); ro=rough
    if foam: 
        fo=0.
        for y0,wd,st in foam:
            d=k.math('ABSOLUTE',k.math('SUBTRACT',y,y0)); f_=k.math('MULTIPLY',k.ramp(k.math('DIVIDE',d,wd),[(.0,1),(1.,0)]),st); fo=k.math('MAXIMUM',f_,fo)
        fo=k.ramp(k.math('ADD',k.math('MULTIPLY',fo,.75),k.math('ADD',k.math('MULTIPLY',k.noise(5.5,9,.75,1.2),.62),k.math('MULTIPLY',k.math('SUBTRACT',k.noise(.45,4,.6),.5),.9))),[(.60,0),(.80,.92)]); col=k.mix(fo,col,(.86,.90,.90)); ro=k.math('ADD',rough,k.math('MULTIPLY',fo,.8))
    return k.surf(k.bsdf(Base_Color=col,Roughness=ro,IOR=1.33,Normal=k.bump(k.math('ADD',a,k.math('MULTIPLY',b,.45)),.35,.16)))
def rockform(q,mat,sub=5,amp=.5,flat=1.,step=0.): # sharper than a pebble: ledges and cuts
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=sub,radius=1); o=bpy.context.object
    for v in o.data.vertices:
        c=v.co*1.; r=1+amp*mn.noise(c*.9+Vector((q*7,0,0)))+amp*.55*abs(mn.noise(c*2.1+Vector((q,3,0))))+.14*(ridged(c.x*1.7+c.z,c.y*1.7+q,q,4)-.5)+.035*mn.noise(c*11); p=c*r; p.z*=flat
        if step: s=p.z/step; f=math.floor(s); p.z=(f+sst(.25,.75,s-f))*step
        v.co=p
    o.data.materials.append(mat); bpy.ops.object.shade_smooth(); m=o.data; D.objects.remove(o); return m
def palm(R,x,y,z,H,lean,bark,leaf,stem,q=1.,n=19,date=False):
    a0=R.random()*6.28 if lean[0]==0 and lean[1]==0 else math.atan2(lean[1],lean[0]); L=math.hypot(*lean); pts=[]; 
    vs=[];fs=[];m=70;nn=18
    for j in range(m+1):
        t=j/m; cx=x+math.cos(a0)*L*t**1.7; cy=y+math.sin(a0)*L*t**1.7; r=q*(.17-.075*t+.13*math.exp(-t*14))*(1+.085*((j*.5)%1))
        for i in range(nn): a=i/nn*6.2832; vs.append((cx+r*math.cos(a),cy+r*math.sin(a),z-.1+(H+.1)*t))
        pts.append((cx,cy,z+H*t))
    for j in range(m):
        for i in range(nn): fs.append((j*nn+i,j*nn+(i+1)%nn,(j+1)*nn+(i+1)%nn,(j+1)*nn+i))
    obj('trunk',mesh('t',vs,fs,bark,True)); top=pts[-1]
    if not hasattr(palm,'fr'): palm.fr={}
    key=(leaf.name,date)
    if key not in palm.fr:
        palm.fr[key]=[]
        for s_ in range(3):
            RR=random.Random(s_+5); vs=[];fs=[];mi=[]; p=Vector((0,0,0)); a=.75; Lf=2.2; m=44
            for j in range(m):
                t=j/m; d=Vector((math.cos(a),0,math.sin(a))); q2=p+d*Lf/m; b=len(vs); w=.022*(1-t)+.004; vs+=[p+Vector((0,-w,0)),p+Vector((0,w,0)),q2+Vector((0,w*.95,0)),q2+Vector((0,-w*.95,0))]; fs.append((b,b+1,b+2,b+3)); mi.append(1)
                if t>.12:
                    ll=(.62 if not date else .46)*math.sin(math.pi*min(1,t*.86+.12))**.7
                    for sd in(-1,1):
                        v_,f_=leafblade(ll*RR.uniform(.85,1.1),.024,(1.1 if not date else .35)*RR.uniform(.6,1.3),.2,3,p,sd*RR.uniform(.85,1.1),a*.35+(.05 if not date else .35)); b=len(vs); vs+=v_; fs+=[tuple(i+b for i in f) for f in f_]; mi+=[0]*len(f_)
                p=q2; a-=(1.95 if not date else 1.5)/m
            me=mesh('fr',vs,fs,leaf); me.materials.append(stem); me.polygons.foreach_set('material_index',mi); palm.fr[key].append(me)
    for i in range(n): obj('b',R.choice(palm.fr[key]),top,(R.uniform(-.2,.2),R.uniform(-.55,.75) if i%3 else R.uniform(.5,1.1),i*2.4+R.uniform(-.2,.2)),q*R.uniform(.8,1.12))
    for i in range(5): blob((top[0]+.17*q*math.cos(i*1.26),top[1]+.17*q*math.sin(i*1.26),top[2]-.14*q),(.10*q,.10*q,.12*q),stem,12)
def scatter(q,ms,n,x,y,gz,sc,ok=lambda x,y:True,zo=-.02,name='v',tilt=.15,pw=1.):
    for _ in range(n):
        px=q.uniform(*x); py=y[0]+(y[1]-y[0])*q.random()**pw
        if ok(px,py): obj(name,q.choice(ms),(px,py,gz(px,py)+zo),(q.uniform(-tilt,tilt),q.uniform(-tilt,tilt),q.random()*6.28),q.uniform(*sc))
def lupin(R,ms,mp,h=.7):
    v=[];f=[];fm=[]
    def quad(a,b,c,d,m): i=len(v); v.extend([a,b,c,d]); f.append((i,i+1,i+2,i+3)); fm.append(m)
    for s in range(R.choice((2,3,4))):
        a=R.random()*6.28; L=R.uniform(.03,.20); H=h*R.uniform(.7,1.1); P=lambda t:Vector((math.cos(a)*L*(.4+t*t),math.sin(a)*L*(.4+t*t),H*t))
        for i in range(5): p,q=P(i/5),P((i+1)/5); quad(p-Vector((.005,0,0)),p+Vector((.005,0,0)),q+Vector((.004,0,0)),q-Vector((.004,0,0)),0)
        for i in range(58):
            t=.45+.55*i/58; p=P(t); g=i*2.4; r=.052*(1.12-t)**.55*1.25+.004; d=Vector((math.cos(g),math.sin(g),.25)); o=Vector((-math.sin(g),math.cos(g),0)); z=Vector((0,0,.018)); quad(p+d*r*.25,p+d*r*.8+o*.014,p+d*r*1.25+z,p+d*r*.8-o*.014,1)
        for i in range(9): 
            y=R.random()*6.28; b=P(R.uniform(.05,.4)); c=Vector((math.cos(y),math.sin(y),.35))*R.uniform(.07,.15); o=Vector((-math.sin(y),math.cos(y),0))*.018; quad(b,b+c*.5+o,b+c,b+c*.5-o,0)
    m=mesh('fl',v,f); m.materials.append(ms); m.materials.append(mp); m.polygons.foreach_set('material_index',fm); return m
def daisy(R,ms,mp,mc,h=.35):
    v=[];f=[];fm=[]
    def poly(p,m): i=len(v); v.extend(p); f.append(tuple(range(i,i+len(p)))); fm.append(m)
    for s in range(R.choice((3,4,5))):
        a=R.random()*6.28; L=R.uniform(.02,.16); H=h*R.uniform(.6,1.15); e=Vector((math.cos(a)*L,math.sin(a)*L,H)); w=Vector((.0035,0,0)); b=Vector((math.cos(a)*L*.2,math.sin(a)*L*.2,0)); poly([b-w,b+w,e+w,e-w],0); n=Vector((R.uniform(-.5,.5),R.uniform(-.8,.2),1)).normalized(); u=n.orthogonal().normalized(); t=n.cross(u); r=R.uniform(.032,.055)
        for k in range(11): g=k*.5712; d=u*math.cos(g)+t*math.sin(g); o=u*-math.sin(g)+t*math.cos(g); poly([e+d*r*.2,e+d*r*.65+o*r*.17,e+d*r+n*r*.12,e+d*r*.65-o*r*.17],1)
        poly([e+n*.006+(u*math.cos(k*.785)+t*math.sin(k*.785))*r*.27 for k in range(8)],2)
    m=mesh('fl',v,f); [m.materials.append(x) for x in(ms,mp,mc)]; m.polygons.foreach_set('material_index',fm); return m
def background(gz,mat,x=44,y0=-44,y1=-5.4,hx=11,y2=20): # the half behind the visitor
    grid('ground',-x,x,y0,y1,260,200,gz,mat); grid('ground',-x,-hx,y1,y2,110,130,gz,mat); grid('ground',hx,x,y1,y2,110,130,gz,mat)
