import sys; from PIL import Image # the little picture of a scene in the picker, cut from tests/browser/sun.cjs shots at 10:00
R='/home/user/memory_web_app/'
for e in sys.argv[1:]:
    im=Image.open(R+f'tests/browser/out/sun_{e}_10.jpg').convert('RGB'); w,h=im.size; H=int(w*324/252); y=int(h*.41+w*.5*.26-H*.6); im.crop((0,y,w,y+H)).resize((252,324),3).save(R+f'assets/thumb/{e}.webp',quality=86,method=6)
