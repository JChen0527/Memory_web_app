import sys,numpy as np; from PIL import Image
def T(tag,ex=1.):
    a=(np.asarray(Image.open(f'env/{tag}_amb.png').convert('RGB'))/255.)**2.2*2; s=(np.asarray(Image.open(f'env/{tag}_sun.png').convert('RGB'))/255.)**2.2*4
    c=(a+s)*ex; M=np.array([[.842479062253094,.0784335999999992,.0792237451477643],[.0423282422610123,.878468636469772,.0791661274605434],[.0423756549057051,.0784336,.879142973793104]])
    v=c@M.T; v=np.clip(np.log2(np.maximum(v,1e-10)),-12.47393,4.026069); v=(v+12.47393)/16.5; x2=v*v;x4=x2*x2; v=15.5*x4*x2-40.14*x4*v+31.96*x4-6.868*x2*v+.4298*x2+.1191*v-.00232
    l=v@np.array([.2126,.7152,.0722]); v=np.power(np.maximum(v,0),1.28); l=np.maximum(v,0)@np.array([.2126,.7152,.0722]); v=l[...,None]+1.22*(v-l[...,None])
    Mi=np.array([[1.19687900512017,-.0980208811401368,-.0990297440797205],[-.0528968517574562,1.15190312990417,-.0989611768448433],[-.0529716355144438,-.0980434501171241,1.15107367264116]]); v=v@Mi.T; return Image.fromarray((np.clip(v,0,1)*255).astype('uint8'))
ims=[T(t) for t in sys.argv[2:]]; o=Image.new('RGB',(sum(i.width for i in ims),max(i.height for i in ims))); x=0
for i in ims: o.paste(i,(x,0)); x+=i.width
o.save(sys.argv[1])
