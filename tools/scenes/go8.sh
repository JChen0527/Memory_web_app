cd /home/user/render; g(){ grep --line-buffered -E "RENDER|Error|line "; }
one(){ v/bin/python e_$1.py 832 1800 36 map,depth,sun,amb,pano 2>&1 | g; v/bin/python e_$1.py 832 1800 16 sdf,cast,live 2>&1 | g; echo DONE $1; }
for p in "$@"; do for e in $p; do one $e >> go8.log & done; wait; done; echo ALLDONE >> go8.log
