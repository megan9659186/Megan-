#!/bin/sh
# 終章(原「口號」):2026-12-26 起改寬版 2560x720(背景往左右真的畫寬,見 slogan-wide.py),只留人聲,背景音樂由網頁播
# 配音 2026-12-22 改六人齊唸(醫師、麻醉專科護理師、藥人、檳榔人、香菸人、恢復室護理師):
#   slogan-voice/tts.mjs → slogan-voice/choir.py;整段加快為 0.9 倍時間,畫面同比例加快,嘴型字幕才對得上
# 用法: sh tools/slogan.sh(在 endo-prep-b/ 執行,約 1 分鐘)
set -e
FF=~/.local/ffmpeg-full/node_modules/ffmpeg-static/ffmpeg; PY=~/.local/py-anim/bin/python
T=$(mktemp -d); trap 'rm -rf "$T"' EXIT
i=0; while [ $i -lt 480 ]; do
 ( $PY tools/slogan-wide.py part $i $((i+60)) | $FF -v error -y -f rawvideo -pix_fmt rgb24 -s 3840x1080 -r 30 -i - -vf scale=2560:720:flags=lanczos -c:v libx264rgb -preset ultrafast -qp 0 "$T/$(printf %03d $i).mkv" ) &
 echo "file '$T/$(printf %03d $i).mkv'" >> "$T/list.txt"; i=$((i+60)); done; wait
$FF -v error -y -f concat -safe 0 -i "$T/list.txt" -i tools/slogan-voice/六人齊唸_定案.wav -map 0:v -map 1:a -vf "setpts=0.9*PTS,fps=30,scale=out_color_matrix=bt709:out_range=tv,format=yuv420p" -c:v libx264 -preset slow -crf 25 -colorspace bt709 -color_primaries bt709 -color_trc iec61966-2-1 -color_range tv -af "loudnorm=I=-16:TP=-2:LRA=11" -c:a aac -b:a 128k -ar 48000 -t 14.4 -movflags +faststart video/slogan.mp4
$FF -v error -y -ss 13.5 -i video/slogan.mp4 -frames:v 1 -q:v 3 img/slogan.jpg
sh tools/tag-color.sh slogan
