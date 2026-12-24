#!/bin/sh
# 補上色彩標示(sRGB),不重新壓縮。兩側要延伸背景的影片(終章、檳榔、香菸)重做後一定要跑,否則延伸處和影片會有色差
# 用法(在 endo-prep-b/ 執行): sh tools/tag-color.sh slogan betel-nurse betel-flash-nurse smoke-nurse
F=${FFMPEG:-$HOME/.local/ffmpeg-full/node_modules/ffmpeg-static/ffmpeg}
for v in "$@"; do $F -v error -y -i "video/$v.mp4" -map 0 -c copy -bsf:v "h264_metadata=colour_primaries=1:transfer_characteristics=13:matrix_coefficients=1:video_full_range_flag=0" -movflags +faststart "video/$v.tmp.mp4" && mv "video/$v.tmp.mp4" "video/$v.mp4"; done
