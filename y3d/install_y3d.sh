#!/usr/bin/env bash
# Y3D setup — apni Ubuntu 22.04/24.04 (NVIDIA GPU wali) PC par chalao.
# Is sandbox (Debian 13, no GPU) par yahi steps haath se chalaye gaye hain;
# jo package yahan nahi mila uska alternative comments me diya hai.
set -uo pipefail
SUDO=""; [ "$(id -u)" -ne 0 ] && SUDO=sudo

# 0. Verify
nvidia-smi || echo "WARN: GPU nahi dikha — driver pehle fix karo, Blender GPU nahi chalega"
nproc; free -h; df -h /

# 1. System packages
$SUDO apt update
# Ubuntu 24.04 par libgl1-mesa-glx naam badal gaya hai -> libglu1-mesa libegl1 try karo.
# Debian 13 par fonts-noto-devanagari nahi hai -> fonts-deva + fonts-lohit-deva + fonts-samyak-deva.
$SUDO apt install -y build-essential git git-lfs curl wget unzip ffmpeg \
  imagemagick libsm6 libxext6 libxrender1 libxi6 libxxf86vm1 libxfixes3 \
  libegl1 libgl1 libxkbcommon-x11-0 libxkbcommon0 \
  fonts-noto-core fonts-noto-cjk fonts-dejavu-core \
  fonts-deva fonts-lohit-deva fonts-samyak-deva fontconfig \
  python3-pip python3-venv python3-dev lsb-release ca-certificates xz-utils || \
$SUDO apt install -y --no-install-recommends build-essential git git-lfs curl wget unzip ffmpeg \
  imagemagick libsm6 libxext6 libxrender1 libxi6 libxxf86vm1 libxfixes3 \
  libegl1 libgl1 libxkbcommon-x11-0 libxkbcommon0 libglu1-mesa \
  fonts-noto-core fonts-noto-cjk fonts-dejavu-core \
  fonts-deva fonts-lohit-deva fonts-samyak-deva fontconfig \
  python3-pip python3-venv python3-dev lsb-release ca-certificates xz-utils
git lfs install || true

# 2. Blender 4.2 LTS (version lock — Section 2)
cd /tmp
wget -c https://download.blender.org/release/Blender4.2/blender-4.2.3-linux-x64.tar.xz
$SUDO mkdir -p /opt && $SUDO tar -xf blender-4.2.3-linux-x64.tar.xz -C /opt
$SUDO ln -sf /opt/blender-4.2.3-linux-x64/blender /usr/local/bin/blender
blender --version | head -1
blender -b --python-expr "import bpy; print(bpy.app.version_string)"

# 4.2.3 tarball me LoopTools/BoolTool/F2/Extra Objects shipped nahi hote —
# extensions.blender.org se lagao (online access pehle ON karo):
blender -b --python-expr "import bpy; bpy.context.preferences.system.use_online_access=True; bpy.ops.wm.save_userpref()" \
  --command extension sync
for p in looptools bool_tool f2 extra_mesh_objects; do
  blender --command extension install "$p" || true
done
blender -b --python-expr "
import bpy
for m in ['rigify','bl_ext.blender_org.looptools','bl_ext.blender_org.bool_tool','bl_ext.blender_org.f2','bl_ext.blender_org.extra_mesh_objects']:
    bpy.ops.preferences.addon_enable(module=m); print('ENABLED', m)
bpy.ops.wm.save_userpref()
"
# MB-Lab/MPFB + BlenderKit: GUI/account wala hissa hai — Rigify base rig se shuru karo (Section 5).
# HardOps/Boxcutter paid hain, file ke hisaab se abhi nahi.

# 4. Python packages (system venv + Blender andar wala python, dono alag)
python3 -m venv "$(dirname "$0")/.venv"
"$(dirname "$0")/.venv/bin/pip" install pillow numpy requests faster-whisper || true
/opt/blender-4.2.3-linux-x64/4.2/python/bin/python3.11 -m pip install pillow requests || true

# 3. Fonts (Baloo2/Hind/Poppins) — already assets/fonts/ me hain, ~/.fonts me bhi copy karo
mkdir -p ~/.fonts && cp -n "$(dirname "$0")"/assets/fonts/*.ttf ~/.fonts/ 2>/dev/null || true
fc-cache -f >/dev/null 2>&1 || true
fc-list | grep -i devanagari | head -3

# 11. Verify checklist
blender --version | head -1
blender -b --python-expr "import bpy; s=bpy.context.scene; s.render.engine='CYCLES'; print('GPU devices:', [d.name for d in bpy.context.preferences.addons['cycles'].preferences.devices])"
ffmpeg -version | head -1
nvidia-smi --query-gpu=name,memory.total --format=csv 2>/dev/null || echo "GPU: nahi (CPU fallback chalega)"
echo "OK -> ab: blender -b video_template/scene.py -- --preview"
