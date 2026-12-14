#!/usr/bin/env python3
"""Reusable Blender scene template (headless). Builds a grounded 3D scene,
animates camera + objects, renders a PNG frame range (resumable).

Usage (after `--` Blender passes our args):
  blender -b --python scripts/render_template.py -- \
    --out output/smoke/frames --frames 24 --fps 24 \
    --width 360 --height 640 --engine CYCLES --samples 16

Notes:
- CYCLES = CPU-safe (headless me bhi chalega), photoreal look ke liye.
- EEVEE_NEXT = GPU wali machine par fast preview/final ke liye.
- Ye sirf template/smoke scene hai (primitives). Asli video ke liye
  tumhari script ke hisaab se is scene me objects/camera badle jayenge.
"""
import argparse, math, os, sys
import bpy
from mathutils import Vector


def parse_args():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    p = argparse.ArgumentParser()
    p.add_argument("--out", required=True, help="Frames output dir")
    p.add_argument("--frames", type=int, default=24, help="Total frames to render from frame 1")
    p.add_argument("--frame-start", type=int, default=1)
    p.add_argument("--fps", type=int, default=24)
    p.add_argument("--width", type=int, default=360)
    p.add_argument("--height", type=int, default=640)
    p.add_argument("--engine", default="CYCLES", choices=["CYCLES", "EEVEE_NEXT", "BLENDER_EEVEE_NEXT"])
    p.add_argument("--samples", type=int, default=16)
    p.add_argument("--skip-existing", action="store_true", help="Existing PNGs skip karo (resume)")
    p.add_argument("--denoise", action="store_true", help="Cycles denoiser ON (sirf official Blender build me; Debian dfsg build me OIDN nahi hai)")
    return p.parse_args(argv)


def make_material(name, color, metallic=0.0, roughness=0.6):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    bsdf = m.node_tree.nodes["Principled BSDF"]
    bsdf.inputs["Base Color"].default_value = (*color, 1.0)
    bsdf.inputs["Metallic"].default_value = metallic
    bsdf.inputs["Roughness"].default_value = roughness
    return m


def look_at(obj, target):
    obj.rotation_euler = (Vector(target) - obj.location).to_track_quat("-Z", "Y").to_euler()


def build_scene(total_frames):
    # Default scene saaf karo
    bpy.ops.object.select_all(action="SELECT")
    bpy.ops.object.delete()

    ground_mat = make_material("Ground", (0.16, 0.16, 0.18), roughness=0.95)
    metal_mat = make_material("ChromeBall", (0.9, 0.9, 0.92), metallic=1.0, roughness=0.15)
    accent_mat = make_material("Accent", (0.85, 0.35, 0.08), roughness=0.45)
    dark_mat = make_material("Pedestal", (0.08, 0.08, 0.1), roughness=0.8)

    bpy.ops.mesh.primitive_plane_add(size=40, location=(0, 0, 0))
    ground = bpy.context.object
    ground.name = "Ground"
    ground.data.materials.append(ground_mat)

    bpy.ops.mesh.primitive_cylinder_add(radius=1.4, depth=0.5, location=(0, 0, 0.25))
    ped = bpy.context.object; ped.name = "Pedestal"; ped.data.materials.append(dark_mat)

    bpy.ops.mesh.primitive_uv_sphere_add(radius=0.65, location=(0, 0, 1.55))
    ball = bpy.context.object; ball.name = "MetalBall"; ball.data.materials.append(metal_mat)
    bpy.ops.object.shade_smooth()

    bpy.ops.mesh.primitive_cube_add(size=0.9, location=(1.7, -0.4, 0.45))
    cube = bpy.context.object; cube.name = "AccentCube"; cube.data.materials.append(accent_mat)
    cube.rotation_euler = (0, 0, math.radians(30))

    bpy.ops.mesh.primitive_torus_add(major_radius=1.0, minor_radius=0.08, location=(-1.6, 0.5, 0.9))
    ring = bpy.context.object; ring.name = "Ring"; ring.data.materials.append(accent_mat)
    ring.rotation_euler = (math.radians(65), 0, math.radians(20))

    # Ball upar-neeche (halki, readable motion)
    for f in range(1, total_frames + 1, max(1, total_frames // 4)):
        ball.location.z = 1.55 + 0.18 * math.sin(2 * math.pi * (f - 1) / max(1, total_frames))
        ball.keyframe_insert("location", frame=f)
    cube.rotation_euler.z = math.radians(30)
    cube.keyframe_insert("rotation_euler", frame=1)
    cube.rotation_euler.z = math.radians(115)
    cube.keyframe_insert("rotation_euler", frame=total_frames)

    # Lights: key sun + fill area (contact shadow ground par ayega)
    bpy.ops.object.light_add(type="SUN", location=(5, -4, 8))
    sun = bpy.context.object; sun.data.energy = 3.0; sun.data.angle = math.radians(8)
    look_at(sun, (0, 0, 0.5))

    bpy.ops.object.light_add(type="AREA", location=(-4, -3, 4))
    fill = bpy.context.object; fill.data.energy = 250; fill.data.size = 4
    look_at(fill, (0, 0, 0.8))

    # World
    world = bpy.data.worlds["World"] if "World" in bpy.data.worlds else bpy.data.worlds.new("World")
    bpy.context.scene.world = world
    world.use_nodes = True
    world.node_tree.nodes["Background"].inputs[0].default_value = (0.05, 0.05, 0.06, 1)
    world.node_tree.nodes["Background"].inputs[1].default_value = 0.6

    # Camera orbit (empty rotation keyframe)
    bpy.ops.object.empty_add(type="PLAIN_AXES", location=(0, 0, 0.9))
    rig = bpy.context.object; rig.name = "CameraRig"
    bpy.ops.object.camera_add(location=(0, -6.2, 2.4))
    cam = bpy.context.object; cam.name = "Camera"
    con = cam.constraints.new("TRACK_TO"); con.target = rig; con.track_axis = "TRACK_NEGATIVE_Z"; con.up_axis = "UP_Y"
    cam.parent = rig
    rig.rotation_euler.z = math.radians(-18)
    rig.keyframe_insert("rotation_euler", frame=1)
    rig.rotation_euler.z = math.radians(18)
    rig.keyframe_insert("rotation_euler", frame=total_frames)
    bpy.context.scene.camera = cam


def main():
    a = parse_args()
    os.makedirs(a.out, exist_ok=True)
    build_scene(a.frames)

    sc = bpy.context.scene
    sc.frame_start, sc.frame_end = 1, a.frames
    sc.render.fps = a.fps
    sc.render.resolution_x, sc.render.resolution_y = a.width, a.height
    sc.render.resolution_percentage = 100
    sc.render.image_settings.file_format = "PNG"
    sc.render.filepath = os.path.join(a.out, "frame_")

    engine = "BLENDER_EEVEE_NEXT" if a.engine == "EEVEE_NEXT" else a.engine
    sc.render.engine = engine
    if engine == "CYCLES":
        sc.cycles.samples = a.samples
        sc.cycles.use_denoising = a.denoise
        sc.cycles.device = "CPU"
        sc.cycles.threads_mode = "AUTO"

    for f in range(a.frame_start, a.frames + 1):
        path = os.path.join(a.out, f"frame_{f:04d}.png")
        if a.skip_existing and os.path.exists(path):
            print(f"SKIP existing {path}")
            continue
        sc.frame_set(f)
        sc.render.filepath = path
        bpy.ops.render.render(write_still=True)
        print(f"RENDERED {path}")
    print("DONE")


main()
