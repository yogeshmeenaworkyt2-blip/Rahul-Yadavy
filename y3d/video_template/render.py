"""Headless render settings + ffmpeg encode (Section 8/9).
Ek video me Route A ya B — dono mix nahi."""
import os
import subprocess
import time

import bpy


def log_line(log_path, msg):
    os.makedirs(os.path.dirname(log_path), exist_ok=True)
    with open(log_path, "a", encoding="utf-8") as f:
        f.write(msg + "\n")
    print(msg)


def setup_cyles_gpu(cfg, log_path):
    """OPTIX try karo; GPU na ho to CPU fallback + log (yahi is sandbox me hoga)."""
    prefs = bpy.context.preferences.addons['cycles'].preferences
    try:
        prefs.compute_device_type = cfg.get("cycles_device", "OPTIX")
        devices = [d.name for d in prefs.devices]
        log_line(log_path, f"Cycles devices: {devices}")
        return devices
    except Exception as e:
        log_line(log_path, f"GPU setup fail ({e}) — Cycles CPU fallback")
        prefs.compute_device_type = 'NONE'
        return []


def apply_settings(scene, cfg, log_path, preview=False):
    w, h = cfg["resolution"]
    scale = cfg["preview_scale"] if preview else 1.0
    scene.render.resolution_x = int(w * scale)
    scene.render.resolution_y = int(h * scale)
    scene.render.resolution_percentage = 100
    scene.render.fps = cfg["fps"]
    scene.render.use_motion_blur = bool(cfg["motion_blur"]) and not preview
    scene.render.motion_blur_shutter = cfg["motion_blur_shutter"]
    scene.render.film_transparent = False
    # AgX + look (Blender 4.2)
    try:
        scene.view_settings.view_transform = 'AgX'
        scene.view_settings.look = cfg["color_look"]
    except Exception as e:
        log_line(log_path, f"Color look set nahi hua: {e}")

    if cfg["engine"] == "CYCLES":
        scene.render.engine = 'CYCLES'
        setup_cyles_gpu(cfg, log_path)
        c = scene.cycles
        c.samples = cfg["preview_cycles_samples"] if preview else cfg["cycles_samples"]
        c.use_denoising = bool(cfg["cycles_denoise"])
        c.max_bounces = 8
        c.diffuse_bounces = 4
        c.glossy_bounces = 4
        c.transmission_bounces = 12
    else:
        scene.render.engine = 'BLENDER_EEVEE_NEXT'
        ev = scene.eevee
        if hasattr(ev, "taa_render_samples"):
            # Preview sirf layout check hai (Rule 9) — 16 samples, full quality --render me 128
            ev.taa_render_samples = 16 if preview else cfg["eevee_taa_samples"]
        if hasattr(ev, "use_raytracing"):
            ev.use_raytracing = bool(cfg["eevee_raytracing"])
        if hasattr(ev, "use_shadows"):
            ev.use_shadows = True
    scene.render.image_settings.file_format = 'PNG'


def render_preview_frames(scene, frames, out_dir, cfg, log_path):
    os.makedirs(out_dir, exist_ok=True)
    done = []
    for fr in frames:
        t0 = time.time()
        scene.frame_set(fr)
        scene.render.filepath = os.path.join(out_dir, f"frame_{fr:04d}.png")
        bpy.ops.render.render(write_still=True)
        done.append((fr, round(time.time() - t0, 1)))
        log_line(log_path, f"preview frame {fr} -> {scene.render.filepath} ({done[-1][1]}s)")
    return done


def encode_mp4(frames_dir, out_mp4, fps, audio=None):
    os.makedirs(os.path.dirname(out_mp4), exist_ok=True)
    cmd = ["ffmpeg", "-y", "-framerate", str(fps), "-i",
           os.path.join(frames_dir, "frame_%04d.png"),
           "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "17", out_mp4]
    subprocess.run(cmd, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    final = out_mp4
    if audio and os.path.exists(audio):
        final = out_mp4.replace(".mp4", "_final.mp4")
        # YouTube loudness -14 LUFS (Section 9)
        cmd2 = ["ffmpeg", "-y", "-i", out_mp4, "-i", audio,
                "-af", "loudnorm=I=-14:TP=-1.5:LRA=11", "-c:v", "copy",
                "-c:a", "aac", "-shortest", final]
        subprocess.run(cmd2, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    return final
