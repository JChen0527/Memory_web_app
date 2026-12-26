# what grows on the ball, as octahedral maps: colour + height, from CC0 scans and grown leaf by leaf / shell by shell
import numpy as np,sys,math; from PIL import Image; from scipy import ndimage as nd; from scipy.spatial import cKDTree
S=1024; P='/home/user/render/ph/'; import glob
g=(np.arange(S)+.5)/S*2-1; X,Y=np.meshgrid(g,g); Z=1-abs(X)-abs(Y); t=np.clip(-Z,0,None); X=X-np.sign(X)*t; Y=Y-np.sign(Y)*t; D=np.stack([X,Y,Z],-1).astype('f'); D/=np.linalg.norm(D,axis=-1,keepdims=True); F=D.reshape(-1,3)
lin=lambda x:x**2.2; enc=lambda x:np.clip(x,0,1)**(1/2.2)
def im(n,m): 
    a=np.asarray(Image.open(glob.glob(P+f'{n}_{m}.*')[0]).convert('RGB' if m=='diff' else 'L').resize((1024,1024),3)).astype('f')/255; return lin(a) if m=='diff' else a[...,None]
def tap(a,u,v): 
    h=a.shape[0]; return np.stack([nd.map_coordinates(a[...,i],[(v%1)*h,(u%1)*h],order=1,mode='grid-wrap') for i in range(a.shape[2])],-1)
def tri(a,sc,off=0.,k=6): # three straight looks at the ball, blended where they meet
    w=np.abs(D)**k; w/=w.sum(-1,keepdims=True); q=D/sc+off; return tap(a,q[...,1],q[...,2])*w[...,:1]+tap(a,q[...,0]+.31,q[...,2]+.17)*w[...,1:2]+tap(a,q[...,0]+.63,q[...,1]+.41)*w[...,2:]
R=np.random.default_rng(7); G=R.random((48,48,48)).astype('f')
def noise(f,o=5,g_=.5,off=0.,p=None):
    p=D if p is None else p; s=0;a=1.;n=0
    for i in range(o): q=(p*f+off+i*9.7)%48; s=s+a*nd.map_coordinates(G,[q[...,0],q[...,1],q[...,2]],order=1,mode='grid-wrap'); n+=a; a*=g_; f*=2.03
    return s/n
ss=lambda a,b,x: (lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1)); mx=lambda a,b,w: a*(1-w)+b*w
lum=lambda c:(c*[.3,.6,.1]).sum(-1)
def save(n,c,h,q=90):
    c=np.asarray(Image.fromarray((enc(c)*255+.5).astype('uint8'))); Image.fromarray(c).save(n+'.webp',quality=84,method=6); Image.fromarray((np.clip(h,0,1)*255+.5).astype('uint8')).save(n+'_h.webp',quality=82,method=6); print(n,[round(float(x),3) for x in np.percentile(h,(1,25,50,75,99))],flush=True)
tree=None
def near(c,r):
    global tree
    if tree is None: tree=cKDTree(F)
    return np.array(tree.query_ball_point(c,r))
def fib(n,seed,j=.35): # even points with a little disorder
    r=np.random.default_rng(seed); i=np.arange(n)+.5; ph=np.arccos(1-2*i/n); th=np.pi*(1+5**.5)*i; p=np.stack([np.cos(th)*np.sin(ph),np.sin(th)*np.sin(ph),np.cos(ph)],-1); p+=r.normal(0,j*2/np.sqrt(n),p.shape); return p/np.linalg.norm(p,axis=1,keepdims=True)
def rust():
    a,ah=im('rust_coarse_01','diff'),im('rust_coarse_01','disp'); b,bh=im('rusty_metal_05','diff'),im('rusty_metal_05','disp'); c=im('coast_land_rocks_01','disp'); A=tri(a,1.5); B=tri(b,1.7,.3); H1=tri(ah,1.5)[...,0]; H2=tri(bh,1.7,.3)[...,0]; H3=tri(c,1.25,.6)[...,0]
    n=noise(2.4,6,.55); n2=noise(5,6,.6,11); n3=noise(26,5,.62,4); W=ss(.44,.60,n+.35*(H2-H2.mean()))[...,None]
    col=mx(A*[1.05,.95,.85],B*[1.0,.85,.70],W*.75); l=lum(col)[...,None]; col=col*.75+.25*l*np.array([1.9,.75,.32]) # keep it iron, not paint
    fl=ss(.50,.56,n2+.25*(H3-H3.mean())); pit=ss(.60,.70,noise(13,4,.6,23))*ss(.45,.6,n) # flakes lifting, pits eaten in
    dust=ss(.55,.75,noise(3.1,6,.62,31)); col=mx(col,col*.45+np.array([.30,.105,.025])*.55,(dust*.55)[...,None]); col*=mx(.55,1.25,(ss(.35,.7,n3)))[...,None]; col=mx(col,np.array([.028,.012,.008]),(pit*.75)[...,None]); col=mx(col,col*.55,(fl*(1-ss(.56,.66,n2+.25*(H3-H3.mean())))*.8)[...,None])
    h=.34+.30*fl+.42*(H3-H3.mean())+.9*(H1-H1.mean())+.5*(H2-H2.mean())+.20*(n3-.5)-.34*pit; return col*1.12,h
def snow():
    a,ah=im('snow_02','diff'),im('snow_02','disp'); H=tri(ah,1.3)[...,0]; n=noise(2.2,4,.5,3); cl=noise(9,5,.6,8); gr=noise(70,3,.7); cr=1-abs(noise(4.,4,.5,14)*2-1); h=.30+.50*(n-.5)*1.4+.55*(H-H.mean())+.28*(cl-.5)+.13*(gr-.5)+.10*ss(.86,.97,cr); c=np.ones(D.shape)*[.88,.91,.955]; c=c*mx(.86,1.04,ss(.3,.7,cl))[...,None]*mx(.94,1.04,gr)[...,None]; return c,h
def salt():
    a,ah=im('coral_mud_01','diff'),im('coral_mud_01','disp'); b,bh=im('coral_ground_02','diff'),im('coral_ground_02','disp'); A=tri(a,1.35); H=tri(ah,1.35)[...,0]; B=tri(b,1.6,.4); H2=tri(bh,1.6,.4)[...,0]; n=noise(2.3,6,.58,5); W=ss(.42,.58,n)[...,None]
    c=mx(B*[.95,.98,1.0],A*[1.05,1.10,1.18],W); l=lum(c)[...,None]; c=mx(c,l*np.array([1.18,1.14,1.05]),.50); cry=noise(34,4,.7,9); wh=ss(.50,.66,noise(4.2,6,.62,21)+.35*(H-H.mean())); c=mx(c,np.array([.80,.785,.74])*mx(.70,1.12,cry)[...,None],(wh*.80)[...,None]); al=ss(.60,.72,noise(3.2,6,.6,41)); c=mx(c,c*[.42,.52,.30],(al*.55)[...,None])
    h=.24+.85*(H-H.mean())+.55*(H2-H2.mean())+.20*wh*cry+.10*(n-.5); birth=np.zeros(S*S,'f'); cf,hf=c.reshape(-1,3).copy(),h.reshape(-1).copy(); top=np.full(S*S,-1.,'f')
    C=fib(2600,3,.55); r=np.random.default_rng(4); den=noise(2.0,4,.5,60,C[None])[0]
    for i,p in enumerate(C):
        k=(den[i]-.50)*9
        if r.random()>k: continue
        s=r.uniform(.020,.050)*(.75+.5*min(1,k)); ix=near(p,s*1.25); q=F[ix]-p; u=np.cross(p,[.3,.5,.81]); u/=np.linalg.norm(u); v=np.cross(p,u); a_=r.random()*6.28; x=q@u; y=(q@v)*r.uniform(1.,1.25); d=np.hypot(x,y)/s; th=np.arctan2(y,x)+a_
        edge=1+.07*np.sin(th*6)+.05*np.sin(th*17+i)+.03*np.sin(th*31); d=d/edge; lip=.36+.05*np.cos(th*2); pl=np.abs(((th/6.2832*6)%1)-.5)*2; rib=.5+.5*np.sin(th*38+4*np.sin(d*5))
        z=np.where(d<lip,.10+.10*np.clip(1-np.abs(np.sin(th))*2,0,1)*(d/lip),1-np.clip((d-lip)/(1-lip),0,None)**.8*.88); z=z-.10*ss(.80,1.,pl)*(d>lip)+.06*rib*(d>lip); m=d<1; zz=.22+z*(.30+7*s); o=m&(zz>top[ix]); I=ix[o]; top[I]=zz[o]
        base=np.array([.62,.585,.53])*r.uniform(.75,1.15)*(1 if r.random()<.75 else np.array([1.0,.82,.80])); cc=base*(.60+.45*rib[o])[:,None]*(1-.55*ss(.82,1.,pl[o]))[:,None]*(.72+.40*ss(1.,.4,d[o]))[:,None]; cc=np.where((d[o]<lip[o])[:,None],np.array([.045,.036,.032])+.10*(np.abs(np.sin(th[o]))<.30)[:,None]*(d[o]<.27)[:,None],cc); cf[I]=cc; hf[I]=np.clip(zz[o],0,1); birth[I]=.25+.75*r.random()
    return cf.reshape(S,S,3),hf.reshape(S,S),birth.reshape(S,S)
def sand():
    a,ah=im('dense_sand','diff'),im('dense_sand','disp'); H=tri(ah,1.2)[...,0]; A=tri(a,1.2); w=noise(1.6,3,.5,7); w2=noise(4,4,.5,19); ph=D[...,2]*30+w*26+w2*7+D[...,0]*4; f=(ph/6.2832)%1; rp=np.where(f<.70,ss(0,.70,f),1-ss(.70,1.,f)); am=mx(.15,1.,ss(.38,.62,noise(1.9,3,.5,33))); gr=noise(90,3,.75); pb=ss(.735,.77,noise(30,2,.5,50))
    c=A*[1.62,1.02,.62]*1.25; c=c*mx(.78,1.14,rp*am)[...,None]*mx(.80,1.20,gr)[...,None]; dk=ss(.62,.70,noise(75,2,.6,71)); c=mx(c,c*.42,(dk*.6)[...,None]); c=mx(c,np.array([.20,.12,.075]),pb[...,None]*.8)
    return c,.26+.40*(w-.5)+.24*rp*am+.55*(H-H.mean())+.12*(gr-.5)+.22*pb
def ivy():
    n=S*S; hf=np.zeros(n,'f'); birth=np.zeros(n,'f'); cf=np.tile(np.array([.050,.038,.022],'f'),(n,1))*(.5+noise(20,4,.6).reshape(-1,1)); r=np.random.default_rng(12)
    st=[] # stems wander over the glass
    for i in range(46):
        p=r.normal(size=3); p/=np.linalg.norm(p); d=np.cross(p,r.normal(size=3)); d/=np.linalg.norm(d)
        for k in range(150):
            d=d+np.cross(p,d)*r.normal(0,.10); p=p+d*.011; p/=np.linalg.norm(p); d=d-p*(d@p); d/=np.linalg.norm(d); st.append((p.copy(),d.copy(),i,k))
    Q=np.array([s[0] for s in st]); dist,_=cKDTree(Q).query(F,distance_upper_bound=.02); m=dist<.0085; hf[m]=.16+.10*np.sqrt(1-(dist[m]/.0085)**2); cf[m]=np.array([.13,.085,.045])*(.6+.6*r.random()); 
    L=[(p,d) for p,d,i,k in st if r.random()<.20]; C=fib(620,9,.6); L+=[(p,None) for p in C]
    lob=[(0,1.,2.1),(.92,.80,3.0),(-.92,.80,3.0),(1.95,.56,3.6),(-1.95,.56,3.6)]; print('leaves',len(L))
    order=r.permutation(len(L)); BV=noise(1.7,3,.5,77,np.array([p for p,_ in L])[None])[0]+.10*r.random(len(L)); BV=.06+.94*np.argsort(np.argsort(BV))/len(L)
    for i in order:
        p,d=L[i]; s=r.uniform(.080,.158); d=r.normal(size=3) if d is None else d+np.cross(p,d)*r.choice([-1,1])*r.uniform(.4,1.4); d=d-np.array([0,0,.9]); d=d-p*(d@p); d/=np.linalg.norm(d)+1e-6; e=np.cross(p,d); c0=p+d*s*.35; c0/=np.linalg.norm(c0); ix=near(c0,s*1.05); q=F[ix]-c0; u=(q@d)/s+.35; v=(q@e)/s*(1+r.uniform(-.1,.25)); rr=np.hypot(u,v); th=np.arctan2(v,u)
        out=np.max([l*np.clip(np.cos(np.clip((th-a+np.pi)%(2*np.pi)-np.pi,-1.57,1.57)),0,1)**pw for a,l,pw in lob],0); out=np.maximum(out,.30)*(1-.55*np.exp(-((np.abs(th)-np.pi)/.22)**2)); e_=rr/out; m=e_<1
        if not m.any(): continue
        vein=np.min([np.abs(np.sin(th-a))*rr+(np.cos(th-a)<0)*9 for a,_,_ in lob],0); sv=np.abs(((rr*7+np.abs(np.min([np.abs((th-a+np.pi)%(2*np.pi)-np.pi) for a,_,_ in lob],0))*5)%1)-.5)*2; z0=r.uniform(.36,.62); tl=r.uniform(-.05,.20); z=z0+tl*u+.10*vein-.16*np.clip(e_-.55,0,1)**1.5+.05*np.sin(u*5+i)*rr-.035*(vein<.018); o=m&(z>hf[ix]); I=ix[o]; hf[I]=z[o]
        a=r.random(); bv=BV[i]; base=mx(np.array([.028,.075,.014]),np.array([.150,.235,.050]),a) if r.random()<.90 else np.array([.26,.20,.045]) if r.random()<.6 else np.array([.24,.075,.03]); vv=ss(.030,.006,vein[o]); s2=ss(.82,.97,sv[o])*.35; cc=base*(1-.28*ss(.6,1.,e_[o]))[:,None]*(.86+.28*r.random()); cc=mx(cc,base*1.3+np.array([.075,.105,.040]),(vv*.75+s2*.5*(1-vv))[:,None]); cf[I]=cc; birth[I]=bv
    np.save('b_stem.npy',((hf>.02)&(birth==0)).reshape(S,S)); ii=nd.distance_transform_edt((birth==0).reshape(S,S),return_distances=False,return_indices=True); birth=birth.reshape(S,S)[ii[0],ii[1]]; hs=hf.reshape(S,S); occ=np.clip((nd.gaussian_filter(hs,5)-hs)*3.2,0,.75); return cf.reshape(S,S,3)*(1-occ)[...,None],hs,birth.reshape(S,S)
what=sys.argv[1:]
if 'rust' in what: save('rust',*rust())
if 'snow' in what: save('snow',*snow())
if 'sand' in what: save('sand',*sand())
if 'salt' in what: c,h,b=salt(); save('salt',c,h); np.save('b_salt.npy',b)
if 'ivy' in what: c,h,b=ivy(); save('ivy',c,h); np.save('b_ivy.npy',b)

if 'aux' in what: a=np.zeros((S,S,3),'uint8'); a[...,0]=np.clip(np.load('b_ivy.npy')*250,0,255); a[...,1]=np.clip(np.load('b_salt.npy')*250,0,255); a[...,2]=np.load('b_stem.npy')*255; Image.fromarray(a).save('aux.webp',lossless=True,method=6)
