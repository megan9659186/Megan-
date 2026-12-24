#!/bin/sh
# 開場白影片:配音 → 逐格 → video/intro.mp4、img/intro.jpg。用法: sh tools/intro.sh <暫存資料夾>(在 endo-prep-b/ 執行)
# 最後一段「操作說明」的示範畫面由 intro-demo.cjs 開網頁擷取(放在 tools/intro/demo/)
# 改了台詞長度後,index.html 的 INTRO 字幕秒數和 HOWAT(操作說明從…)要照這裡印出的「每句開始」更新
F=${FFMPEG:-$HOME/.local/ffmpeg-full/node_modules/ffmpeg-static/ffmpeg};A=$HOME/Desktop/衛教影片片段
[ -f tools/intro/w7.wav ] || node tools/eat-voices.mjs tools/intro w1 w2 w3 w4 w5 w6 w7 h1 h2 h3 h4 h5 || exit 1
"$HOME/.local/py-anim/bin/python" tools/intro.py "$A" "$HOME/Desktop/麻醉衛教_新專案/麻醉衛教比賽/第五幕/大合照_口號/嘴型/綠衣護理師_嘴型.png" . "$1" || exit 1
$F -nostdin -loglevel error -y -framerate 24 -i "$1/frames/%05d.jpg" -i "$1/voice.wav" -af loudnorm=I=-16:TP=-1.5:LRA=11 -c:v libx264 -preset slow -crf 23 -pix_fmt yuv420p -c:a aac -b:a 128k -ar 44100 -movflags +faststart -shortest video/intro.mp4
cp "$1/frames/00060.jpg" img/intro.jpg
