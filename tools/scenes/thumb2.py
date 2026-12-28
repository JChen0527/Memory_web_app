"""選擇圖和解鎖圖。後三個場景直接用引擎的畫面；前三個底圖較粗，背景換成 shot.py 算的高解析度版本。
步驟：shot.py（前三個）→ tests/browser/shot.cjs → 這支。輸出 assets/thumb/<場景>.webp（選擇圖）和 l_<場景>.webp（解鎖卡片）、assets/ball/<場景>.webp（小圓球）"""
import sys,json,os; import numpy as np; from PIL import Image,ImageDraw; from scipy import ndimage as nd
R='/home/user/memory_web_app/'; O=R+'tests/browser/out/'; load=lambda f:np.asarray(Image.open(f).convert('RGB')).astype('f4')/255
G=lambda a,s:nd.gaussian_filter(a,(s,s,0),mode='nearest')
def hq(e,A,N,q):
    import OpenEXR; ch=OpenEXR.File(f'/home/user/render/shot/{e}.exr').channels(); x=(ch.get('RGB') or ch.get('RGBA')).pixels[:,:,:3].astype('f4'); H,W=A.shape[:2]; full=round(1000*1350/624); y0=round(full*.10); off=round((full-H)/2)
    x=np.clip(x/np.percentile(x,99.7),0,1.2)**(1/2.2); B=np.zeros_like(A); a,b=y0-off,min(H,y0-off+x.shape[0]); B[a:b]=x[:b-a]; n=N[a:b]; s=B[a:b]
    k=G(n,14)/np.maximum(G(s,14),.02); t=np.clip(s*np.clip(k,.2,4),0,1)                        # 亮度和顏色跟著引擎的畫面
    d0,d1=n-G(n,14),t-G(t,14); t=np.clip(G(t,14)+d1*np.clip(d0.std()*1.15/d1.std(),.6,1.8),0,1)   # 細節的對比也跟著
    sh=np.clip(G(A,2.5)/np.maximum(G(N,2.5),.02),.05,1.25)[a:b]                                  # 球的影子
    yy,xx=np.mgrid[a:b,0:W]; c=(q[0]*W,q[1]*H); r=q[2]*W; dist=np.hypot(xx-c[0],yy-c[1]); far=np.clip((dist-r*2.4)/(r*.8),0,1)[...,None]; sh=sh*(1-far)+far
    diff=np.abs(A-N).max(-1)[a:b]; ball=(dist<r*1.05)&(nd.gaussian_filter(diff,1.2)>.035); ball=nd.binary_fill_holes(nd.binary_opening(ball,iterations=2))|(dist<r*.8); m=nd.gaussian_filter(ball.astype('f4'),.8)[...,None]
    o=np.zeros_like(A); o[a:b]=np.clip(t*sh,0,1)*(1-m)+A[a:b]*m; return o,a,b
for e in sys.argv[1:]:
    A,N=load(O+f'shot_{e}.png'),load(O+f'shot_{e}_n.png'); q=json.load(open(O+f'shot_{e}.json')); H,W=A.shape[:2]; o,a,b=hq(e,A,N,q) if e in('forest','city','snow') else (A,0,H)
    h=round(W*324/252); y=int(q[1]*H-h*.60); y=max(a,min(b-h,y)); im=Image.fromarray((o[y:y+h]*255+.5).astype('uint8')); im.save(R+f'assets/thumb/l_{e}.webp',quality=84,method=6); im.resize((540,694),Image.LANCZOS).save(R+f'assets/thumb/{e}.webp',quality=82,method=6)
    r=q[2]*W; P=r*1.04; cx,cy=q[0]*W,q[1]*H; m=Image.new('L',(1200,1200)); k=1200/(2*P); ImageDraw.Draw(m).ellipse((600-r*k*.985,)*2+(600+r*k*.985,)*2,fill=255); c=Image.fromarray((A*255+.5).astype('uint8')).crop((round(cx-P),round(cy-P),round(cx+P),round(cy+P))).resize((1200,1200),Image.LANCZOS); c.putalpha(m); c.resize((168,168),Image.LANCZOS).save(R+f'assets/ball/{e}.webp',quality=88)
    print(e,(W,h),*[os.path.getsize(R+f)//1024 for f in(f'assets/thumb/l_{e}.webp',f'assets/thumb/{e}.webp')],'KB')
