#!/bin/sh
# 口號關:影片專案定案的「最後一幕_全員口號_四句版」→ 網頁用(只留人聲,背景音樂由網頁播)
# 配音 2026-12-20 改歡樂版(配音/tts_歡樂.mjs → choir_歡樂.py);秒數同四句版,嘴型字幕不變
# 用法: sh tools/slogan.sh(在 endo-prep-b/ 執行)
FF=~/.local/ffmpeg-full/node_modules/ffmpeg-static/ffmpeg
P=~/Desktop/麻醉衛教_新專案/麻醉衛教比賽
$FF -v error -y -i "$P/劇本與預覽/最後一幕_全員口號_四句版.mp4" -i "$P/第五幕/大合照_口號/配音/全員齊唸_口號_歡樂.wav" -map 0:v -map 1:a -vf scale=1280:720:flags=lanczos -c:v libx264 -preset slow -crf 25 -pix_fmt yuv420p -af "loudnorm=I=-16:TP=-2:LRA=11" -c:a aac -b:a 128k -ar 48000 -t 16 -movflags +faststart video/slogan.mp4
$FF -v error -y -ss 15 -i video/slogan.mp4 -frames:v 1 -q:v 3 img/slogan.jpg
