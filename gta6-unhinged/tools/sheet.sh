#!/bin/sh
# sheet.sh <clip.mp4> <out.jpg> : one frame every 2 s, timestamped, 4 columns
f="$1"; o="$2"
ffmpeg -loglevel error -y -i "$f" -vf "fps=1/2,scale=480:-1,drawtext=fontfile=/home/user/fleeting/cold-cases/engine/fonts/JetBrainsMono.ttf:text='%{pts\:hms}':x=8:y=8:fontsize=26:fontcolor=yellow:box=1:boxcolor=black@0.6,tile=4x8" -frames:v 1 "$o"
