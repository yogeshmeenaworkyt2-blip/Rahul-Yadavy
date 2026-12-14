"""Main entry — sirf order control kare (Rule 8/9/10).
Usage:
  blender -b --python scene.py -- --preview   # har shot ka 1 frame (pehle ye!)
  blender -b --python scene.py -- --render    # full render + mp4
Pehle 5-frame preview approve karo, tabhi full render (Rule 9)."""
import os
import random
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import bpy  # noqa: E402
import numpy as np  # noqa: E402

from config import CONFIG  # noqa: E402
import assets_build, camera_shots, animation, text_cards, render as render_mod  # noqa: E402

random.seed(CONFIG["seed"])   # Rule 7
np.random.seed(CONFIG["seed"])


def clean_scene():
    for obj in list(bpy.data.objects):
        bpy.data.objects.remove(obj, do_unlink=True)
    for coll in list(bpy.data.collections):
        bpy.data.collections.remove(coll)


def main():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    preview = "--preview" in argv
    do_render = "--render" in argv
    cfg = CONFIG
    p = cfg["paths"]
    for k in ("frames", "preview", "logs"):
        os.makedirs(p[k], exist_ok=True)
    log_path = os.path.join(p["logs"], f"run_{time.strftime('%Y%m%d_%H%M%S')}.log")
    t0 = time.time()

    clean_scene()
    scene = bpy.context.scene
    # Har shot = alag Collection (Rule 3)
    colls = {}
    for s in cfg["shots"]:
        c = bpy.data.collections.new(s["name"])
        scene.collection.children.link(c)
        colls[s["id"]] = c

    objs = assets_build.build_demo_set(colls)
    ranges = camera_shots.shot_ranges(cfg["shots"])
    camera_shots.setup_camera(scene, cfg["shots"])
    if "S02" in ranges:
        animation.animate_car(objs["car_body"], ranges["S02"][0], ranges["S02"][1])
    text_cards.build_text_cards(colls, p["fonts"], os.path.join(p["output"], "text_cards"))
    # Ek Sun light (data API)
    sun_data = bpy.data.lights.new("S01_sun_DATA", type='SUN')
    sun_data.energy = 3.0
    sun = bpy.data.objects.new("S01_sun_LIGHT", sun_data)
    sun.location = (5, -5, 10)
    sun.rotation_euler = (0.8, 0.2, 0.4)
    sun_data.energy = 5.0
    scene.collection.objects.link(sun)  # har shot me roshni (shot collection se bahar)
    # Halka world background — warna EEVEE frame kala-kaala lagta hai
    if scene.world is None:
        scene.world = bpy.data.worlds.new("World")
    scene.world.use_nodes = True
    bg = scene.world.node_tree.nodes["Background"]
    bg.inputs[0].default_value = (0.35, 0.40, 0.50, 1)
    bg.inputs[1].default_value = 0.7

    scene.frame_start = 1
    scene.frame_end = ranges[cfg["shots"][-1]["id"]][1]

    if preview:
        render_mod.apply_settings(scene, cfg, log_path, preview=True)
        # Per-shot visibility: preview frame me sirf usi shot ki collection dikhe
        # (full --render me asli production har shot alag-se render karta hai)
        for sid, (a, b) in ranges.items():
            scene.frame_set((a + b) // 2)
            for oid, c in colls.items():
                c.hide_render = (oid != sid)
            bpy.context.view_layer.update()
            render_mod.render_preview_frames(scene, [(a + b) // 2], p["preview"], cfg, log_path)
        for c in colls.values():
            c.hide_render = False
        render_mod.log_line(log_path, f"PREVIEW DONE total={round(time.time()-t0,1)}s engine={scene.render.engine} res={scene.render.resolution_x}x{scene.render.resolution_y}")
        return
    if do_render:
        render_mod.apply_settings(scene, cfg, log_path, preview=False)
        scene.render.filepath = os.path.join(p["frames"], "frame_")
        bpy.ops.render.render(animation=True)
        out_mp4 = os.path.join(p["output"], "video.mp4")
        audio_files = [f for f in os.listdir(p["audio"]) if f.lower().endswith((".wav", ".mp3"))]
        final = render_mod.encode_mp4(p["frames"], out_mp4, cfg["fps"],
                                      audio=os.path.join(p["audio"], audio_files[0]) if audio_files else None)
        render_mod.log_line(log_path, f"RENDER DONE frames={scene.frame_end} time={round(time.time()-t0,1)}s -> {final}")
        return
    render_mod.log_line(log_path, "Scene ready. Pehle --preview chalao (Rule 9), phir --render.")


if __name__ == "__main__":
    main()
