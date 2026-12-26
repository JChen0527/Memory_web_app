cd /home/user/render; g(){ grep --line-buffered -E "RENDER|Error|line "; }
one(){ v/bin/python e_$1.py 624 1350 36 map,depth,sun,amb,pano 2>&1 | g; v/bin/python e_$1.py 624 1350 16 sdf,cast,live 2>&1 | g; echo DONE $1; }
for p in "reef dune" "alp grotto" "alcove glass"; do for e in $p; do one $e >> go6.log & done; wait; done
for e in reef dune alp; do v/bin/python inpano2.py $e 2048 40 2>&1 | g >> go6.log; done; echo ALLDONE >> go6.log
