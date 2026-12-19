#!/bin/zsh
# 檳榔關動畫:FFMPEG=<ffmpeg> zsh betel-film.sh <誤吸.mp4> <舊 aspiration-nurse.mp4> <輸出資料夾>
# 裁掉影片內的字幕列(網頁在下方顯示字幕)。betel-nurse:新動畫前 14.6 秒加快到 12.2 秒,11.9 秒起淡入舊片的打叉段落(更早會疊到舊動畫的肺),旁白沿用舊片;betel-asp:無聲原速
F=${FFMPEG:-ffmpeg}; N=$1; O=$2; D=$3
E=(-c:v libx264 -crf 24 -preset slow -pix_fmt yuv420p -movflags +faststart)
$F -nostdin -loglevel error -y -i $N -i $O -filter_complex "[0:v]trim=0:14.6,setpts=(PTS-STARTPTS)*12.2/14.6,crop=iw:iw*624/1280:0:0,scale=1280:624,setsar=1,fps=30,trim=0:12.2,settb=1/30[a];[1:v]trim=start=11.9,setpts=PTS-STARTPTS,crop=1280:624:0:48,setsar=1,fps=30,settb=1/30[b];[a][b]xfade=duration=0.3:offset=11.9[v]" -map "[v]" -map 1:a -c:a copy $E $D/betel-nurse.mp4
$F -nostdin -loglevel error -y -i $N -vf "crop=iw:iw*624/1280:0:0,scale=1280:624,setsar=1" -an $E $D/betel-asp.mp4
