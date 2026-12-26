# scanned CC0 materials and models (Poly Haven) for the seaside, desert and highland scenes
from bits2 import *
import os
PHD='/home/user/render/ph/'
def _im(n,m,data=False):
    f=next(PHD+f'{n}_{m}.{e}' for e in('jpg','png') if os.path.exists(PHD+f'{n}_{m}.{e}')); i=D.images.load(f,check_existing=True)
    if data: i.colorspace_settings.name='Non-Color'
    return i
def scanpix(n,m='disp'): # the picture as an array, for real displacement
    i=_im(n,m,True); a=np.empty(len(i.pixels),'f'); i.pixels.foreach_get(a); return a.reshape(i.size[1],i.size[0],-1)[:,:,0]
def samp(a,u,v): # tiled, bilinear
    h,w=a.shape; x=(u%1)*w-.5; y=(v%1)*h-.5; x0=np.floor(x).astype(int); y0=np.floor(y).astype(int); fx=x-x0; fy=y-y0; g=lambda j,i:a[j%h,i%w]
    return (g(y0,x0)*(1-fx)+g(y0,x0+1)*fx)*(1-fy)+(g(y0+1,x0)*(1-fx)+g(y0+1,x0+1)*fx)*fy
def _tex(k,n,m,sc,data=False,off=0.,stretch=(1,1,1)):
    mp=k.n('ShaderNodeMapping'); k.set(mp.inputs[0],k.co); mp.inputs['Scale'].default_value=tuple(s/sc for s in stretch); mp.inputs['Location'].default_value=(off,off*.7,off*.4); x=k.n('ShaderNodeTexImage'); x.image=_im(n,m,data); x.projection='BOX'; x.projection_blend=.35; k.set(x.inputs[0],mp.outputs[0]); return x.outputs[0]
def _two(k,n,m,sc,data,mask,stretch): # two sizes and offsets mixed by noise, so the tile never shows
    return k.mix(mask,_tex(k,n,m,sc,data,0.,stretch),_tex(k,n,m,sc*1.37,data,.37,stretch))
def grade(k,c,tint=(1,1,1),sat=1.,val=1.,con=1.):
    h=k.n('ShaderNodeHueSaturation'); h.inputs['Saturation'].default_value=sat; h.inputs['Value'].default_value=val; k.set(h.inputs['Color'],c); c=h.outputs[0]
    if con!=1: g=k.n('ShaderNodeGamma'); g.inputs[1].default_value=con; k.set(g.inputs[0],c); c=g.outputs[0]
    m=k.n('ShaderNodeMix',data_type='RGBA',blend_type='MULTIPLY'); m.inputs[0].default_value=1.; k.set(m.inputs[6],c); m.inputs[7].default_value=(*tint,1); return m.outputs[2]
def scanmat(n,sc=2.,tint=(1,1,1),sat=1.,val=1.,con=1.,dist=.04,st=1.,wetz=None,wetc=.40,over=None,stretch=(1,1,1),rough=None,extra=None,macro=.35):
    """over: (scan, size, tint, how much, 'up'|'noise') a second material on top; extra: function(k) -> extra height"""
    k=N('sc_'+n); g=k.n('ShaderNodeNewGeometry'); k.co=g.outputs['Position']; mk=k.ramp(k.noise(.9/sc*2,4,.55),[(.42,0),(.58,1)]); col=grade(k,_two(k,n,'diff',sc,False,mk,stretch),tint,sat,val,con); hh=_two(k,n,'disp',sc,True,mk,stretch); ro=_two(k,n,'rough',sc,True,mk,stretch) if rough is None else rough
    big=k.noise(.35,5,.6); col=k.mix(k.math('MULTIPLY',k.ramp(big,[(.35,1),(.65,0)]),macro),col,grade(k,col,(.62,.60,.58)))
    sp=k.n('ShaderNodeSeparateXYZ'); k.set(sp.inputs[0],k.co)
    if over:
        n2,s2,t2,amt,how=over; no=k.noise(1.7,8,.68); nz_=k.n('ShaderNodeSeparateXYZ'); k.set(nz_.inputs[0],g.outputs['Normal']); w=k.math('ADD',k.math('MULTIPLY',no,.8),k.math('MULTIPLY',nz_.outputs[2],.55 if how=='up' else 0)); w=k.math('ADD',w,k.math('MULTIPLY',k.math('SUBTRACT',hh,.5),-.35)); w=k.ramp(w,[(max(0,1-amt-.05),0),(min(1,1-amt+.05),1)]); col=k.mix(w,col,grade(k,_tex(k,n2,'diff',s2),t2)); hh=k.mix(w,hh,k.math('ADD',k.math('MULTIPLY',_tex(k,n2,'disp',s2,True),.5),.45))
    if wetz is not None:
        we=k.ramp(k.math('ADD',k.math('MULTIPLY',k.math('SUBTRACT',sp.outputs[2],wetz),1.7),k.math('MULTIPLY',k.math('SUBTRACT',k.noise(.9,6,.6),.5),.7)),[(.10,1),(.36,0)]); col=k.mix(we,col,grade(k,col,(wetc,wetc*.96,wetc*.88),1.15)); ro=k.mix(we,ro if not isinstance(ro,float) else (ro,)*3,(.22,.22,.22))
    if extra: hh=k.math('ADD',hh,extra(k,sp))
    return k.surf(k.bsdf(Base_Color=col,Roughness=ro,Normal=k.bump(hh,st,dist)))
def ripples(rs=9.,am=.5,rd=(1,.35)): # soft wind ripples that come and go
    def f(k,sp):
        ph=k.math('ADD',k.math('ADD',k.math('MULTIPLY',sp.outputs[0],rd[0]),k.math('MULTIPLY',sp.outputs[1],rd[1])),k.math('MULTIPLY',k.noise(.7,5,.55),1.7)); s=k.math('SINE',k.math('MULTIPLY',ph,rs*3.1)); s=k.math('POWER',k.math('ADD',k.math('MULTIPLY',s,.5),.5),1.7); return k.math('MULTIPLY',k.math('MULTIPLY',s,k.ramp(k.noise(.4,4,.55),[(.40,.05),(.66,1)])),am)
    return f
_seen={}
def tune(m,tint=(1,1,1),sat=1.,val=1.,wetz=None,rough=None):
    """regrade a scanned model's own material"""
    c=m.copy(); t=c.node_tree; b=next((x for x in t.nodes if x.type=='BSDF_PRINCIPLED'),None)
    if b is None: return c
    k=N.__new__(N); k.m=c; k.t=t
    if b.inputs['Base Color'].links:
        s=b.inputs['Base Color'].links[0].from_socket; o=grade(k,s,tint,sat,val)
        if wetz is not None:
            g=k.n('ShaderNodeNewGeometry'); sp=k.n('ShaderNodeSeparateXYZ'); k.set(sp.inputs[0],g.outputs['Position']); k.co=g.outputs['Position']; we=k.ramp(k.math('ADD',k.math('SUBTRACT',sp.outputs[2],wetz),k.math('MULTIPLY',k.math('SUBTRACT',k.noise(1.3,6,.6),.5),.5)),[(.10,1),(.42,0)]); o=k.mix(we,o,grade(k,o,(.33,.33,.27)))
        t.links.new(o,b.inputs['Base Color'])
    if rough is not None:
        for l in list(b.inputs['Roughness'].links): t.links.remove(l)
        b.inputs['Roughness'].default_value=rough
    return c
def model(n,pick=None,unit=None,base=0.,**g):
    """meshes of a scanned model. unit: scale so half its widest side = 1 (rocks) ; pick: function(name) -> bool"""
    with D.libraries.load(PHD+f'm/{n}/{n}.blend') as (a,b): b.objects=[x for x in a.objects]
    ob=[x for x in b.objects if x and x.type=='MESH' and (pick is None or pick(x.name))]; ob.sort(key=lambda x:x.name); out=[]; ms={}
    for x in ob:
        m=x.data.copy(); m.transform(Matrix.LocRotScale(None,x.rotation_euler,x.scale)); v=np.empty(len(m.vertices)*3,'f'); m.vertices.foreach_get('co',v); v=v.reshape(-1,3); lo,hi=v.min(0),v.max(0); q=1.
        if unit: q=2*unit/max(hi[0]-lo[0],hi[1]-lo[1])
        c=np.array([(lo[0]+hi[0])/2,(lo[1]+hi[1])/2,lo[2]+base*(hi[2]-lo[2])]) if unit or base is None else np.array([(lo[0]+hi[0])/2,(lo[1]+hi[1])/2,lo[2]])
        m.vertices.foreach_set('co',((v-c)*q).astype('f').ravel()); m.update()
        if g:
            for i,s in enumerate(list(m.materials)):
                if s is None: continue
                if s.name not in ms: ms[s.name]=tune(s,**g)
                m.materials[i]=ms[s.name]
        out.append(m)
    for x in b.objects:
        if x: D.objects.remove(x)
    if not out: print('Error nothing picked from',n,flush=True)
    return out
def leafmodel(n,pick=None,tint=(1,1,1),sat=1.,val=1.,tr=.35,q=1.): # plants: scanned cards with light coming through and a little colour change from one to the next
    out=model(n,pick); done={}
    for m in out:
        if q!=1: m.transform(Matrix.Scale(q,4))
        for i,s in enumerate(list(m.materials)):
            if s is None: continue
            if s.name not in done:
                c=s.copy(); t=c.node_tree; b=next((x for x in t.nodes if x.type=='BSDF_PRINCIPLED'),None)
                if b and b.inputs['Base Color'].links:
                    k=N.__new__(N); k.m=c; k.t=t; r=k.n('ShaderNodeObjectInfo').outputs['Random']; o=grade(k,b.inputs['Base Color'].links[0].from_socket,tint,sat,val); o=k.mix(k.math('MULTIPLY',r,.55),o,grade(k,o,(1.25,1.02,.62),.95,.88)); t.links.new(o,b.inputs['Base Color'])
                    al=b.inputs['Alpha'].links[0].from_socket if b.inputs['Alpha'].links else None
                    outn=next(x for x in t.nodes if x.type=='OUTPUT_MATERIAL' and x.is_active_output); tl=k.n('ShaderNodeBsdfTranslucent'); k.set(tl.inputs[0],grade(k,o,(1.25,1.25,.75))); 
                    for l in list(b.inputs['Alpha'].links): t.links.remove(l)
                    b.inputs['Alpha'].default_value=1.; x1=k.n('ShaderNodeMixShader'); x1.inputs[0].default_value=tr; t.links.new(b.outputs[0],x1.inputs[1]); t.links.new(tl.outputs[0],x1.inputs[2]); last=x1
                    if al: x2=k.n('ShaderNodeMixShader'); t.links.new(al,x2.inputs[0]); t.links.new(k.n('ShaderNodeBsdfTransparent').outputs[0],x2.inputs[1]); t.links.new(x1.outputs[0],x2.inputs[2]); last=x2
                    t.links.new(last.outputs[0],outn.inputs[0])
                done[s.name]=c
            m.materials[i]=done[s.name]
    return out
def tower(name,x,y,r,H,seed,mat,disp,sq=1.,amp=.30,top=.94,foot=1.1,tile=3.2,z0=-1.,n=420,m=260,lean=0.,crag=.18,taper=.20,pow_=2.2): # a rock tower whose ledges come from a scanned cliff's height map
    A=scanpix(disp); th=np.arange(n)/n*2*np.pi; t=np.arange(m+1)/m; T_,TH=np.meshgrid(t,th,indexing='ij'); c,s=np.cos(TH),np.sin(TH)
    big=np.array([mn.noise(Vector((math.cos(a)*1.2+seed,math.sin(a)*1.2,seed*.3))) for a in th]); mid=np.array([[mn.noise(Vector((math.cos(a)*2.6+seed,math.sin(a)*2.6,q*2.2*H/r))) for a in th[::4]] for q in t[::4]]); mid=np.repeat(np.repeat(mid,4,0),4,1)[:m+1,:n]
    from numpy import convolve
    for ax,k_ in((0,5),(1,5)): mid=np.apply_along_axis(lambda v:np.convolve(np.pad(v,2,mode='wrap' if ax else 'edge'),np.ones(5)/5,'valid'),ax,mid)
    u=TH/(2*np.pi)*max(1,round(2*np.pi*r/tile)); v=T_*H/tile+seed*.37; d=samp(A,u,v)*.62+samp(A,u*2+.3,v*2)*.25+samp(A,u*.5+.6 if round(2*np.pi*r/tile)%2==0 else u+.6,v*.5)*.5
    skirt=1+foot*np.clip(1-T_/.30,0,1)**pow_; cap=np.where(T_<top,1,np.sqrt(np.clip(1-((T_-top)/(1-top))**2,0,1))); R_=r*(skirt-taper*T_)*(1+amp*big[None,:]*1.2+amp*.55*mid)*cap+r*crag*(d-.65)*np.minimum(1,(1-T_)*14)
    X=x+c*R_*sq+lean*T_*H; Y=y+s*R_; Z=z0+H*T_*(1+.10*mid*(T_>.5)); V=np.stack([X,Y,Z],-1).reshape(-1,3); j,i=np.meshgrid(np.arange(m),np.arange(n),indexing='ij'); q=(j*n+i).ravel(); w=(j*n+(i+1)%n).ravel(); F=np.stack([q,w,w+n,q+n],-1)
    me=D.meshes.new(name); me.vertices.add(len(V)); me.vertices.foreach_set('co',V.astype('f').ravel()); me.loops.add(F.size); me.loops.foreach_set('vertex_index',F.ravel().astype('i')); me.polygons.add(len(F)); me.polygons.foreach_set('loop_start',np.arange(len(F))*4); me.polygons.foreach_set('use_smooth',[True]*len(F)); me.update(); me.validate(); me.materials.append(mat); return obj(name,me)
def real_leaf(name,c1,c2,tr=.4): # like leafmat, but without the neon light-through colour: hue varies along the leaf, tips dry out
    k=N(name); inf=k.n('ShaderNodeObjectInfo'); k.co=k.n('ShaderNodeNewGeometry').outputs['Position']; no=k.noise(3.5,6,.65); c=k.mix(k.math('ADD',k.math('MULTIPLY',inf.outputs['Random'],.55),k.math('MULTIPLY',no,.45)),c1,c2); c=k.mix(k.ramp(k.noise(9,6,.7),[(.60,0),(.78,.65)]),c,(.30,.22,.09))
    p=k.bsdf(Base_Color=c,Roughness=.42); t=k.n('ShaderNodeBsdfTranslucent'); k.set(t.inputs[0],grade(k,c,(1.6,1.5,.7))); x=k.n('ShaderNodeMixShader'); x.inputs[0].default_value=tr; k.t.links.new(p.outputs[0],x.inputs[1]); k.t.links.new(t.outputs[0],x.inputs[2]); return k.surf(x)
def hold(n): # scanned cards need more see-through steps
    bpy.context.scene.cycles.transparent_max_bounces=n

__all__=[x for x in globals() if not x.startswith('__')]
