# 第一幕醫師評估:配音 → 動畫 → video/visit.mp4、img/visit.jpg
# 用法: sh tools/visit.sh <配音資料夾> <暫存資料夾>(在 endo-prep-b/ 執行;需要 python3+numpy+Pillow、完整版 ffmpeg)
F=${FFMPEG:-$HOME/.local/ffmpeg-full/node_modules/ffmpeg-static/ffmpeg}
python3 tools/visit.py "$HOME/Desktop/衛教影片片段" "$1" "$2" || exit 1
$F -nostdin -loglevel error -y -framerate 24 -i "$2/frames/%05d.jpg" -i "$2/visit.wav" -af loudnorm=I=-16:TP=-1.5:LRA=11 -ar 48000 -c:v libx264 -preset slow -crf 21 -pix_fmt yuv420p -c:a aac -b:a 128k -movflags +faststart video/visit.mp4
$F -nostdin -loglevel error -y -i "$2/frames/00020.jpg" -q:v 4 img/visit.jpg
