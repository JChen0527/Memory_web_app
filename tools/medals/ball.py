"""解鎖卡片中間那顆灰球（看不出種類）：把 tests/browser/cutout.cjs（M=reef）算出的球去背、轉灰，存成 assets/ball/locked.webp。
用法（在 repo 根目錄）：python3 tools/medals/ball.py <球心 y> <半徑>，數字是 cutout 印出來的比例。彩色小球由 tools/scenes/thumb2.py 產生"""
from PIL import Image,ImageDraw,ImageFilter,ImageOps
import sys
cy,r=map(float,sys.argv[1:3]); im=Image.open('tests/browser/out/ball_reef.png').convert('RGB'); W,H=im.size; R=r*W*float(sys.argv[3] if len(sys.argv)>3 else 1); x,y=W/2,cy*H; P=R*1.04; n=840; k=2*n/(2*P)
m=Image.new('L',(2*n,2*n)); ImageDraw.Draw(m).ellipse((n-R*k*.985,)*2+(n+R*k*.985,)*2,fill=255); a=m.resize((n,n),Image.LANCZOS)
o=im.crop((round(x-P),round(y-P),round(x+P),round(y+P))).resize((n,n),Image.LANCZOS); g=ImageOps.autocontrast(ImageOps.grayscale(o.filter(ImageFilter.GaussianBlur(.8))),cutoff=1,mask=a.point(lambda v:255*(v>250))).point(lambda v:int(64+v*.62)); Image.merge('RGBA',(g,g,g,a)).save('assets/ball/locked.webp',quality=84)
