import sys; from PIL import Image; import os,json
os.makedirs('a',exist_ok=True)
import numpy as np,OpenEXR,shutil; from scipy import ndimage as nd
ALL=('forest','city','snow','room','hollow','shop','cabin','gray','reef','dune','alp','grotto','alcove','glass')
lin=lambda x: np.where(x<=.04045,x/12.92,((x+.055)/1.055)**2.4); enc=lambda x: np.where(x<=.0031308,12.92*x,1.055*np.clip(x,1e-9,None)**(1/2.4)-.055)
rd=lambda e,k: lin(np.asarray(Image.open(f'../env/{e}_{k}.png').convert('RGB')).astype('f')/255)
def indirect(e): # light that has already bounced (and hangs in fog), without the old shadows: this layer stays while the sun moves
    fog=json.load(open(f'../env/{e}_env.json'))['fog']; ch=OpenEXR.File(f'../env/{e}_z.exr').channels(); z=(ch.get('RGB') or ch.get('RGBA')).pixels[:,:,0] if('RGB' in ch or 'RGBA' in ch) else ch['R'].pixels; z=np.where(z<=0,60,z)
    T=np.exp(-z*(fog if fog>.0045 else 0))[...,None]; a=rd(e,'alb'); r=np.clip(rd(e,'sun')*4-rd(e,'dir')*4*T,0,None); g=lambda x,q: np.stack([nd.gaussian_filter(x[...,i],q) for i in range(3)],-1)
    far=g(np.stack([nd.median_filter(r[...,i],5) for i in range(3)],-1),2.2); lit=(rd(e,'dir').sum(-1,keepdims=True)*4*T<.02).astype('f'); w=lit+.02; near=a*g(r*w,45)/(g(a*w,45)+.004); k=np.clip((z-7)/6,0,1)[...,None]; k=k*k*(3-2*k)
    return near*(1-k)+far*k
only=sys.argv[1:] or ALL
for e in only:
    im=lambda k: Image.open(f'../env/{e}_{k}.png').convert('RGB')
    ms=np.asarray(Image.open(f'../env/{e}_mist.png').convert('L')).astype('f')[...,None]/255 if os.path.exists(f'../env/{e}_mist.png') else None
    for k in('amb','pano','alb'): im(k).save(f'a/{e}_{k}.webp',quality=88 if k=='alb' else 90,method=5)
    im('nrm').save(f'a/{e}_nrm.webp',quality=82,method=5)
    x=indirect(e)
    if ms is not None: x=x*(1-ms)+(lambda q: q*min(1,1.2/(float((q.mean(-1,keepdims=True)*(ms>.8)).sum()/max(1,(ms>.8).sum()))+1e-6)))(np.clip(rd(e,'sun')*4,0,4))*ms; Image.fromarray((np.asarray(im('alb'))*(1-ms)).astype('uint8')).save(f'a/{e}_alb.webp',quality=88,method=5)
    Image.fromarray((np.clip(enc(x/4),0,1)*255+.5).astype("uint8")).resize((624,1350),3).save(f'a/{e}_ind.webp',quality=88,method=5)
    im('z').save(f'a/{e}_z.png',optimize=True)
    for k in('sdf','cast'): shutil.copy(f'../env/{e}_{k}.bin',f'a/{e}_{k}.bin')
    for k in(f'{e}_sun.webp',f'{e}_map.png'):
        if os.path.exists('a/'+k): os.remove('a/'+k)
Image.open('../f_photo.png').convert('RGB').save('a/photo.webp',quality=88)
for e in('forest','city','snow','reef','dune','alp'):
    if os.path.exists(f'../env/{e}_panoin.png'): Image.open(f'../env/{e}_panoin.png').convert('RGB').save(f'a/{e}_panoin.webp',quality=90,method=5)
old=json.loads(open('envs.js').read().split('=',1)[1].rstrip(';\n')); envs={e:json.load(open(f'../env/{e}_env.json')) for e in ALL if os.path.exists(f'../env/{e}_env.json')}; envs={e:v if 'E' in v else old[e] for e,v in envs.items()} # a scene that is being baked right now keeps its last finished numbers
open('envs.js','w').write('window.MoliangEnvs='+json.dumps(envs,separators=(',',':'))+';')
