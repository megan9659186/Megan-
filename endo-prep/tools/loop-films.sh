#!/bin/zsh
# 循環小動畫(無聲):FFMPEG=<ffmpeg> zsh loop-films.sh <素材資料夾> <輸出資料夾>
# 搖頭拒絕檳榔每 7.5 秒重複一次,只取一輪;暈眩整段 20 秒頭尾相接
F=${FFMPEG:-ffmpeg}; S=$1; D=$2
E=(-vf scale=1280:-2 -an -c:v libx264 -crf 25 -preset slow -pix_fmt yuv420p -movflags +faststart)
$F -nostdin -loglevel error -y -i $S/阿伯搖頭拒絕檳榔動畫.mp4 -t 7.5 $E $D/betel-refuse.mp4
$F -nostdin -loglevel error -y -i $S/阿伯暈眩_.mp4 $E $D/dizzy.mp4
# 搖頭動畫上方補滿用的紙紋(可上下無縫重複):取影片右上角沒有人物的紙面,左右、上下鏡射拼成
$F -nostdin -loglevel error -y -ss 1 -i $S/阿伯搖頭拒絕檳榔動畫.mp4 -frames:v 1 -filter_complex "[0:v]crop=840:200:1080:40,split=3[r][a][b];[a]hflip[m];[b]crop=240:200:600:0[l];[l][m][r]hstack=3,split[u][d];[u]vflip[v];[v][d]vstack,scale=1280:-2" -q:v 3 $D/../img/paper.jpg
