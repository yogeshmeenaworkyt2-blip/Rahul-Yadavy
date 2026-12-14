#!/usr/bin/env bash
# Linux (Debian/Ubuntu) par Blender + ffmpeg + Python install.
# Is sandbox me yahi use hua: Blender 4.3.2 (Debian trixie apt) — stable.
set -euo pipefail
sudo apt-get update
sudo apt-get install -y --no-install-recommends blender ffmpeg python3
blender --version | head -1
ffmpeg -version | head -1
python3 --version
