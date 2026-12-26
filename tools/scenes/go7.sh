cd /home/user/render; until grep -q ALLDONE go6.log; do sleep 3; done
v/bin/python e_reef.py 624 1350 36 map,depth,sun,amb,pano 2>&1 | grep --line-buffered -E "RENDER|Error|line " > go7.log; v/bin/python e_reef.py 624 1350 16 sdf,cast,live 2>&1 | grep --line-buffered -E "RENDER|Error|line " >> go7.log; echo ALLDONE >> go7.log
