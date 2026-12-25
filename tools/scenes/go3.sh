cd /home/user/render; for e in hollow shop cabin; do v/bin/python e_$e.py 624 1350 36 map,depth,sun,amb,pano 2>&1 | grep --line-buffered -E 'RENDER|Error'; done; echo ALLDONE
