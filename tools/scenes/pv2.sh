# small quick looks: pv2.sh out.png scene...   (never touches the real plates)
cd /home/user/render; O=$1; shift; mkdir -p pv; for e in $@; do (sed "s#/home/user/render/env/#/home/user/render/pv/#g" kit.py >/dev/null; PVD=1 timeout ${LIM:-115} v/bin/python e_$e.py ${SZ:-300 649} ${SPP:-10} ${MO:-sun,amb} 2>&1 | grep -E "RENDER|Error|line " | tail -4)& done; wait
v/bin/python - $O $@ <<'P'
import sys,os; from PIL import Image; import numpy as np
I=[]
for e in sys.argv[2:]:
    try: L=lambda k: (np.asarray(Image.open(f'pv/{e}_{k}.png').convert('RGB')).astype('f')/255)**2.2; I.append(Image.fromarray((np.clip(1-np.exp(-(L('sun')*4+L('amb')*2)*1.15),0,1)**(1/2.2)*255).astype('uint8')))
    except Exception as x: print(e,x)
o=Image.new('RGB',(sum(i.width+6 for i in I),max(i.height for i in I))); x=0
for i in I: o.paste(i,(x,0)); x+=i.width+6
o.save(sys.argv[1])
P
