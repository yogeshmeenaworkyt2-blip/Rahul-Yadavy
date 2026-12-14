#!/usr/bin/env bash
# Full render (APPROVAL ke baad hi chalao):
#   bash scripts/render_full.sh input/voiceover.wav 1080 1920 30 CYCLES 64
# Defaults neeche hain. Frames resumable hain (--skip-existing):
# interrupt ho to wahi command dobara chalao, bane frames reuse honge.
set -euo pipefail
cd "$(dirname "$0")/.."

VOICE="${1:-input/voiceover.wav}"
W="${2:-1080}"; H="${3:-1920}"; FPS="${4:-30}"; ENGINE="${5:-CYCLES}"; SAMPLES="${6:-64}"

[ -f "$VOICE" ] || { echo "Voiceover nahi mila: $VOICE"; exit 1; }
DUR=$(ffprobe -v error -show_entries format=duration -of csv=p=0 "$VOICE")
FRAMES=$(python3 -c "import math; print(math.ceil(float('$DUR') * $FPS))")
echo "Voiceover ${DUR}s -> ${FRAMES} frames @ ${FPS}fps, ${W}x${H}, ${ENGINE} samples=${SAMPLES}"

mkdir -p output/final/frames output/final
blender -b --python scripts/render_template.py -- \
  --out output/final/frames --frames "$FRAMES" --fps "$FPS" \
  --width "$W" --height "$H" --engine "$ENGINE" --samples "$SAMPLES" --skip-existing

ffmpeg -y -framerate "$FPS" -i output/final/frames/frame_%04d.png -i "$VOICE" \
  -map 0:v -map 1:a -c:v libx264 -pix_fmt yuv420p -crf 17 -preset medium \
  -c:a aac -b:a 160k -shortest output/final/video.mp4

echo "--- ffprobe ---"
ffprobe -v error -show_entries stream=codec_type,codec_name,width,height \
  -show_entries format=duration,size output/final/video.mp4
echo "FINAL -> output/final/video.mp4"
