#!/bin/zsh
# 香菸動畫:zsh smoke-film.sh <原影片.mp4> <smoke-film-1~7.wav 所在資料夾> <輸出.mp4>
# 裁掉影片內的字幕列(網頁在白色區塊顯示字幕)、第 4 句那段(11–15 秒)放慢 1.35 倍讓旁白講得完、依字幕時間放入旁白
F=${FFMPEG:-ffmpeg}; V=$1; W=$2
T=(0 3 7 11 16.4 21.4 25.4); i=(); d=""; m=""
for k in {1..7}; do i+=(-i $W/smoke-film-$k.wav); ms=$(( T[k]*1000+100 )); d+="[${k}:a]aresample=44100,adelay=${ms%.*}:all=1[a$k];"; m+="[a$k]"; done
$F -nostdin -loglevel error -y -i $V $i -filter_complex "[0:v]crop=1920:936:0:0,split=3[x][y][z];[x]trim=0:11,setpts=PTS-STARTPTS[p];[y]trim=11:15,setpts=(PTS-STARTPTS)*1.35[q];[z]trim=15:30,setpts=PTS-STARTPTS[r];[p][q][r]concat=n=3,fps=24,scale=1280:624,hqdn3d=3:2:4:4[v];${d}${m}amix=inputs=7:normalize=0,loudnorm=I=-16:TP=-1.5,apad[a]" -map "[v]" -map "[a]" -t 31.4 -c:v libx264 -crf 27 -preset slow -pix_fmt yuv420p -c:a aac -ar 44100 -b:a 96k -movflags +faststart $3
