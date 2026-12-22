# 返家求助動畫:配音 → 動畫 → video/home-nurse.mp4
# 用法: sh tools/home-nurse.sh <配音資料夾> <暫存資料夾>(在 endo-prep-b/ 執行;python 用 ~/.local/py-anim,可用 PY= 指定;需要完整版 ffmpeg)
F=${FFMPEG:-$HOME/.local/ffmpeg-full/node_modules/ffmpeg-static/ffmpeg}
${PY:-$HOME/.local/py-anim/bin/python} tools/home-nurse.py "$HOME/Desktop/衛教影片片段" "$1" "$2" || exit 1
$F -nostdin -loglevel error -y -framerate 24 -i "$2/frames/%05d.jpg" -i "$2/voice.wav" -af loudnorm=I=-16:TP=-1.5:LRA=11 -ar 48000 -c:v libx264 -preset slow -crf 21 -pix_fmt yuv420p -c:a aac -b:a 128k -movflags +faststart video/home-nurse.mp4
sips -s format jpeg -s formatOptions 82 "$2/frames/00000.jpg" --out img/home-nurse.jpg >/dev/null # 封面
