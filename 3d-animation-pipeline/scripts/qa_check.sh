#!/usr/bin/env bash
# Final file ki basic QA: ffprobe info + shuru/beech/end ke 3 thumbnails.
# Poori video frame-by-frame QA ka daava nahi karta.
set -euo pipefail
cd "$(dirname "$0")/.."
VIDEO="${1:-output/final/video.mp4}"
mkdir -p output/qa

ffprobe -hide_banner "$VIDEO"
DUR=$(ffprobe -v error -show_entries format=duration -of csv=p=0 "$VIDEO")
for t in 0.5 $(python3 -c "print(float('$DUR')/2)") $(python3 -c "print(max(0.6, float('$DUR')-1))"); do
  ffmpeg -y -ss "$t" -i "$VIDEO" -frames:v 1 "output/qa/thumb_${t}.png" >/dev/null 2>&1
done
# Black segments detect (agar kuch mila to output me dikhega)
ffmpeg -i "$VIDEO" -vf "blackdetect=d=0.5:pix_th=0.10" -an -f null - 2>&1 | grep -i blackdetect || echo "No black segments detected (d>=0.5s)"
echo "Thumbnails -> output/qa/"
