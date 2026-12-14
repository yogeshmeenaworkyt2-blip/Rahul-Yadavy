#!/usr/bin/env bash
# Chhota technical smoke test: 24 frames (1 sec) @ 360x640, Cycles 16 samples.
# Ye actual video preview NAHI hai — sirf pipeline verify karne ke liye.
set -euo pipefail
cd "$(dirname "$0")/.."
mkdir -p output/smoke/frames
blender -b --python scripts/render_template.py -- \
  --out output/smoke/frames --frames 24 --fps 24 \
  --width 360 --height 640 --engine CYCLES --samples 16 --skip-existing
ffmpeg -y -framerate 24 -i output/smoke/frames/frame_%04d.png \
  -c:v libx264 -pix_fmt yuv420p -crf 18 output/smoke/smoke_test.mp4
ffprobe -v error -select_streams v:0 -show_entries stream=width,height,r_frame_rate,codec_name \
  -show_entries format=duration,size output/smoke/smoke_test.mp4
echo "SMOKE OK -> output/smoke/smoke_test.mp4"
