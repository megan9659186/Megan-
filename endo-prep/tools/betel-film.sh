#!/bin/zsh
# 檳榔關動畫:FFMPEG=<ffmpeg> zsh betel-film.sh <誤吸.mp4> <no-list.cjs 產生的圖片資料夾> <輸出資料夾>
# 裁掉影片內的字幕列(網頁在下方顯示字幕)。betel-nurse:前 12.97 秒加快到 10.84 秒(配合前兩句旁白),食物到細支氣管後照原速停留約 3 秒,14.15 秒淡入打叉段落;betel-asp:無聲原速
# 旁白 nurse-risk.wav 切段重排:「不能吃東西」「也不能喝水」「連檳榔」「抽煙都不行喔」放慢成 0.75 倍,中間多留停頓。改秒數時 no-list.cjs 的 CROSS、index.html 的字幕秒數要一起改
F=${FFMPEG:-ffmpeg}; N=$1; L=$2; D=$3; W=${0:a:h}/nurse-risk.wav
E=(-c:v libx264 -crf 24 -preset slow -pix_fmt yuv420p -movflags +faststart)
a=""; m=""; k=0
# 起 迄 倍速 放到第幾毫秒
for x in "0 11.1 1 0" "11.24 14.2 1 14160" "14.46 15.6 .75 17420" "15.86 16.96 .75 19420" "17.26 18.05 .75 21547" "18.06 19.4 .75 23023"; do
 p=(${=x}); a+="[2:a]atrim=${p[1]}:${p[2]},asetpts=PTS-STARTPTS,aresample=44100,atempo=${p[3]},adelay=${p[4]}:all=1[a$k];"; m+="[a$k]"; k=$((k+1)); done
$F -nostdin -loglevel error -y -i $N -framerate 30 -start_number 0 -i $L/%d.jpg -i $W -filter_complex "[0:v]setpts='if(lt(T,12.97),PTS*10.84/12.97,PTS-2.13/TB)',crop=iw:iw*624/1280:0:0,scale=1280:624,setsar=1,fps=30,trim=0:14.45,settb=1/30[a];[1:v]trim=start_frame=1,setpts=PTS-STARTPTS,crop=1280:624:0:48,setsar=1,fps=30,settb=1/30,format=yuv420p[b];[a]format=yuv420p[c];[c][b]xfade=duration=0.3:offset=14.133[v];${a}${m}amix=inputs=$k:normalize=0,volume=.89,apad[s]" -map "[v]" -map "[s]" -t 26.3 $E -c:a aac -ar 44100 -ac 1 -b:a 128k $D/betel-nurse.mp4
[[ -f $D/betel-asp.mp4 ]] || $F -nostdin -loglevel error -y -i $N -vf "crop=iw:iw*624/1280:0:0,scale=1280:624,setsar=1" -an $E $D/betel-asp.mp4
# 檳榔關選錯用(betel-flash-nurse):同一支誤吸動畫,食物從胃跑進氣管的過程較快(13.4 秒縮成 7.7 秒),食物卡在細支氣管時閃光停 5 秒,再接原速的打叉段落
# 先用 food-flash.cjs 產生閃光圖片,資料夾放第 4 個參數
G=$4; V=${0:a:h}; a=""; m=""; k=0
# 口白 betel-flash-1~4.wav(voices.mjs):第幾個檔 起 迄 倍速 放到第幾毫秒;「很危險哦」對到閃光開始
for x in "1 0 1.8 1 360" "2 0 1.45 1 2740" "2 1.6 3.9 1 4650" "2 4 5.2 1 7700" "3 0 2.7 1 12720" "3 2.8 3.94 .75 15960" "3 4.2 5.4 .75 17960" "4 0 0.82 .75 20087" "4 0.82 2.3 .75 21567"; do
 p=(${=x}); a+="[$((p[1]+2)):a]atrim=${p[2]}:${p[3]},asetpts=PTS-STARTPTS,aresample=44100,atempo=${p[4]},adelay=${p[5]}:all=1[a$k];"; m+="[a$k]"; k=$((k+1)); done
$F -nostdin -loglevel error -y -i $N -framerate 30 -start_number 0 -i $G/%d.png -framerate 30 -start_number 0 -i $L/%d.jpg -i $V/betel-flash-1.wav -i $V/betel-flash-2.wav -i $V/betel-flash-3.wav -i $V/betel-flash-4.wav -filter_complex "[0:v]trim=0:13.4,setpts=PTS*7.7/13.4,crop=iw:iw*624/1280:0:0,scale=1280:624,setsar=1,fps=30,trim=0:7.7,format=yuv420p,settb=1/30[x];[1:v]setsar=1,format=yuv420p,settb=1/30[y];[x][y]concat=n=2,fps=30,settb=1/30[c];[2:v]trim=start_frame=1,setpts=PTS-STARTPTS,crop=1280:624:0:48,setsar=1,fps=30,format=yuv420p,settb=1/30[b];[c][b]xfade=duration=0.2:offset=12.7[v];${a}${m}amix=inputs=$k:normalize=0,volume=.89,apad[s]" -map "[v]" -map "[s]" -t 24.9 $E -c:a aac -ar 44100 -ac 1 -b:a 128k $D/betel-flash-nurse.mp4
