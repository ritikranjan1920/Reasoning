#!/bin/bash
# finish.sh PYTHON FRAMES WORKDIR OUTPUT.mp4 : joins shots in order, adds letterbox and sound
set -e; cd "$(dirname "$0")"; mkdir -p "$3"
$1 sound.py "$3/sound.wav"
F=$(realpath "$2"); ls $F/{A,B,C,D}_*.png | sed "s/.*/file '&'\nduration 0.0416667/" > "$3/list.txt"
[ $(grep -c file "$3/list.txt") = 476 ] || { echo "expected 476 frames"; exit 1; }
ffmpeg -v error -y -r 24 -f concat -safe 0 -i "$3/list.txt" -i "$3/sound.wav" -vf "pad=1920:1080:0:138:black,format=yuv420p" -r 24 -frames:v 476 \
  -c:v libx264 -preset slow -crf 17 -color_primaries bt709 -color_trc bt709 -colorspace bt709 -c:a aac -b:a 192k -movflags +faststart -shortest "$4"
