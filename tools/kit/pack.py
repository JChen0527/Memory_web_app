import sys; from PIL import Image; import os,json
os.makedirs('a',exist_ok=True)
for e in ('forest','city','snow','room','hollow','shop','cabin','gray'):
    for k in('amb','sun','pano'):
        p=f'../env/{e}_{k}.png'
        if os.path.exists(p): Image.open(p).convert('RGB').save(f'a/{e}_{k}.webp',quality=90,method=5)
    for k in('z','map'):
        p=f'../env/{e}_{k}.png'
        if os.path.exists(p): Image.open(p).convert('RGB').save(f'a/{e}_{k}.png',optimize=True)

Image.open('../f_photo.png').convert('RGB').save('a/photo.webp',quality=88)
for e in('forest','city','snow'):
    if os.path.exists(f'../env/{e}_panoin.png'): Image.open(f'../env/{e}_panoin.png').convert('RGB').save(f'a/{e}_panoin.webp',quality=90,method=5)
import shutil
for e in ('forest','city','snow','room','hollow','shop','cabin','gray'):
    if os.path.exists(f'../env/{e}_sdf.bin'): shutil.copy(f'../env/{e}_sdf.bin',f'a/{e}_sdf.bin')
envs={e:json.load(open(f'../env/{e}_env.json')) for e in('forest','city','snow','room','hollow','shop','cabin','gray') if os.path.exists(f'../env/{e}_env.json')}
open('envs.js','w').write('window.MoliangEnvs='+json.dumps(envs,separators=(',',':'))+';')
