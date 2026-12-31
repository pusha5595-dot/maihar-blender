#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
python3 -m unittest discover -s tests -v
blender -b --disable-autoexec scenes/Maihar-V4.blend -t 2 --python-exit-code 1 -P camera.py -- --smoke
ffmpeg -v error -framerate 2 -start_number 0 -i build/check-%02d.png -frames:v 12 -an -c:v libx264 -crf 17 -pix_fmt yuv420p -movflags +faststart -y build/preview.mp4
test "$(ffprobe -v error -select_streams v:0 -show_entries stream=width,height,nb_frames -of csv=p=0 build/preview.mp4)" = '216,384,12'
ffmpeg -v error -xerror -i build/preview.mp4 -f null -
blender -b --disable-autoexec scenes/Maihar-V4.blend -t 2 --python-exit-code 1 -P route.py
