# 空腹禁食選錯「不小心吃喝了怎麼辦」麻醉專科護理師＋麻醉科醫師:配音 → 動畫 → video/eat-duo.mp4
# 用法: sh tools/eat-duo.sh <配音資料夾> <暫存資料夾>(在 endo-prep-b/ 執行;配音用 node tools/eat-voices.mjs <配音資料夾>,再把 d2、d3、d4 用 atempo=.83 放慢;需要 python3+numpy+Pillow、完整版 ffmpeg)
F=${FFMPEG:-$HOME/.local/ffmpeg-full/node_modules/ffmpeg-static/ffmpeg};PY=${PY:-$HOME/.local/py-anim/bin/python}
$PY tools/eat-duo.py "$HOME/Desktop/衛教影片片段" "$1" "$2" || exit 1
$F -nostdin -loglevel error -y -framerate 24 -i "$2/frames/%05d.jpg" -i "$2/voice.wav" -af loudnorm=I=-16:TP=-1.5:LRA=11 -ar 48000 -c:v libx264 -preset slow -crf 21 -pix_fmt yuv420p -c:a aac -b:a 128k -movflags +faststart video/eat-duo.mp4
sips -s format jpeg -s formatOptions 82 "$2/frames/00000.jpg" --out img/eat-duo.jpg >/dev/null # 封面
