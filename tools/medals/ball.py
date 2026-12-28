"""把 tests/browser/cutout.cjs 算出的球去背，存成 assets/ball/<場景>.webp；locked.webp 是灰色、看不出種類的那顆。
用法（在 repo 根目錄）：python3 tools/medals/ball.py <球心 y> <半徑>，數字是 cutout 印出來的比例"""
from PIL import Image,ImageDraw,ImageFilter,ImageOps,ImageEnhance
import os,sys
cy,r=map(float,sys.argv[1:3]); os.makedirs('assets/ball',exist_ok=True)
for n in ['forest','city','snow','reef','dune','alp']:
    im=Image.open(f'tests/browser/out/ball_{n}.png').convert('RGB'); im=im.point(lambda v:int(255*(v/255)**(.72 if n=='forest' else .9))); W,H=im.size; R=r*W*1.012; x,y=W/2,cy*H; P=R*1.06
    k=4; m=Image.new('L',(int(P*2)*k,)*2,0); c=P*k; ImageDraw.Draw(m).ellipse((c-R*k,c-R*k,c+R*k,c+R*k),fill=255); o=im.crop((int(x-P),int(y-P),int(x-P)+int(P*2),int(y-P)+int(P*2))); o.putalpha(m.resize(o.size,Image.LANCZOS)); o=o.resize((440,440),Image.LANCZOS)
    o.save(f'assets/ball/{n}.webp',quality=86)
    if n=='reef':
        a=o.getchannel('A'); g=ImageOps.autocontrast(ImageOps.grayscale(o.convert('RGB').filter(ImageFilter.GaussianBlur(1.2))),cutoff=2); g=g.point(lambda v:int(70+v*.62)); q=Image.merge('RGBA',(g,g,g,a)); q.save('assets/ball/locked.webp',quality=86)
