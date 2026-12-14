"""Saari settings yahi (Rule 8). Hardcode numbers functions ke andar nahi."""
import os
import random

random.seed(42)  # Rule 7

HERE = os.path.dirname(os.path.abspath(__file__))
Y3D_ROOT = os.path.dirname(HERE)

CONFIG = {
    # Route A: EEVEE (default) | Route B: CYCLES — ek video me dono mix nahi (Section 8)
    "route": "A_EEVEE",
    "engine": "BLENDER_EEVEE_NEXT",
    "resolution": (720, 1280),        # Shorts; Long = (1280, 720)
    "fps": 30,
    "seed": 42,
    # EEVEE Next
    "eevee_taa_samples": 128,
    "eevee_raytracing": True,
    "motion_blur": True,
    "motion_blur_shutter": 0.5,
    "color_look": "AgX - Medium High Contrast",   # Blender 4.2 enum naam yahi hai; flat = "None"
    # Cycles (Route B) — sirf jab chahiye
    "cycles_samples": 64,
    "cycles_denoise": True,
    "cycles_device": "OPTIX",          # no-GPU machine par render.py CPU fallback karega
    "preview_scale": 0.5,              # 5-frame preview sasta rakhne ke liye
    "preview_cycles_samples": 16,
    # 5 shots x 60 frames (2s @30fps) = 300 frames demo. Asli video me shot list yahan badlo.
    "shots": [
        {"id": "S01", "name": "Shot_01_intro",   "duration_frames": 60},
        {"id": "S02", "name": "Shot_02_car",     "duration_frames": 60},
        {"id": "S03", "name": "Shot_03_card",    "duration_frames": 60},
        {"id": "S04", "name": "Shot_04_wide",    "duration_frames": 60},
        {"id": "S05", "name": "Shot_05_outro",   "duration_frames": 60},
    ],
    "paths": {
        "assets": os.path.join(Y3D_ROOT, "assets"),
        "fonts": os.path.join(Y3D_ROOT, "assets", "fonts"),
        "audio": os.path.join(HERE, "audio"),
        "frames": os.path.join(HERE, "frames"),
        "output": os.path.join(HERE, "output"),
        "preview": os.path.join(HERE, "output", "preview"),
        "logs": os.path.join(HERE, "output", "logs"),
    },
}
