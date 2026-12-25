#!/bin/bash
# 把四個鏡頭接成首尾相連的循環短片。用法：cut.sh <拍好的資料夾> <p|l> <輸出資料夾>
D=$1; S=$2; O=$3; n(){ ls $D/${S}_$1 | wc -l; }; A=$(n fall); B=$(n rub); C=$(n in); E=$(n snow)
F=$(python3 -c "
a,b,c,e=$A/24,$B/24,$C/24,$E/24;x=.5;o1=a-x;o2=o1+b-x;o3=o2+c-x;o4=o3+e-x
f='fps=24,settb=1/24,format=yuv420p,setsar=1,scale=trunc(iw/2)*2:trunc(ih/2)*2'
print(';'.join('[%d]%s[v%d]'%(i,f,i) for i in range(5))+';[v0][v1]xfade=fade:duration=0.5:offset=%.4f[a];[a][v2]xfade=fade:duration=0.5:offset=%.4f[b];[b][v3]xfade=fade:duration=0.5:offset=%.4f[c];[c][v4]xfade=fade:duration=0.5:offset=%.4f,trim=start_frame=14,setpts=PTS-STARTPTS[o]'%(o1,o2,o3,o4))")
i(){ echo "-framerate 24 -i $D/${S}_$1/%03d.jpg"; }
ffmpeg -y -loglevel error $(i fall) $(i rub) $(i in) $(i snow) -framerate 24 -t 0.5834 -i $D/${S}_fall/%03d.jpg -filter_complex "$F" -map "[o]" -an -c:v ffv1 $D/$S.mkv
ffmpeg -y -loglevel error -i $D/$S.mkv -an -c:v libx264 -preset slow -crf 28 -profile:v high -pix_fmt yuv420p -movflags +faststart -map_metadata -1 $O/$S.mp4 &
ffmpeg -y -loglevel error -i $D/$S.mkv -an -c:v libvpx-vp9 -b:v 0 -crf 46 -row-mt 1 -cpu-used 3 -threads 4 -map_metadata -1 $O/$S.webm & wait
ls -la $O/$S.*; ffprobe -v error -show_entries stream=width,height,nb_frames,duration -of csv $O/$S.mp4
