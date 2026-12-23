#!/bin/sh
# 2026-12-23:藥人+阿伯(pill-3)、麻醉過程三樣東西(bed-h1~3)、兒子拿鑰匙放慢(ride-3)
# 用法: sh tools/extra-voice.sh(在 endo-prep-b/ 執行);原檔與單句錄音放在 tools/extra-voice/
F=${FFMPEG:-$HOME/.local/ffmpeg-full/node_modules/ffmpeg-static/ffmpeg}; D=tools/extra-voice
[ -f $D/k3.wav ] || node tools/eat-voices.mjs $D p3 k1 k2 k3 || exit 1
for i in 1 2 3; do $F -nostdin -loglevel error -y -i $D/k$i.wav -af "adelay=150,loudnorm=I=-16:TP=-1.5:LRA=11" -ar 44100 -ac 1 -b:a 128k audio/bed-h$i.mp3; done
# 藥人說完停約半秒,換阿伯(原錄音不變)。阿伯開始的秒數要和 index.html 的字幕一致
$F -nostdin -loglevel error -y -i $D/p3.wav -i $D/pill-3_阿伯.mp3 -filter_complex "[0]atrim=0:2.8,loudnorm=I=-14:TP=-1.5:LRA=11,aresample=44100,aformat=channel_layouts=mono,apad=whole_len=145530[a];[1]aresample=44100,aformat=channel_layouts=mono[b];[a][b]concat=n=2:v=0:a=1[o]" -map "[o]" -b:a 160k audio/pill-3.mp3
$F -nostdin -loglevel error -y -i $D/ride-3_原速.mp3 -af atempo=0.86 -b:a 192k audio/ride-3.mp3 # 音高不變,慢一點點
