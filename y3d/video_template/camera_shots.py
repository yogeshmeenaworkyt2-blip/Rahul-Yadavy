"""Camera sirf location+rotation keyframes, BEZIER auto-clamped (Rule 4).
Per-frame Python loop se keyframe kabhi nahi."""
from mathutils import Euler, Vector


def _look_at_euler(location, target):
    direction = Vector(target) - Vector(location)
    return direction.to_track_quat('-Z', 'Y').to_euler()


def shot_ranges(shots):
    """{shot_id: (start_frame, end_frame)} — frame 1 se shuru."""
    out, cur = {}, 1
    for s in shots:
        out[s["id"]] = (cur, cur + s["duration_frames"] - 1)
        cur += s["duration_frames"]
    return out


def setup_camera(scene, shots):
    cam_data = bpy_data_camera()
    cam = bpy_data_object("S01_camera_MAIN", cam_data)
    scene.collection.objects.link(cam)
    scene.camera = cam
    ranges = shot_ranges(shots)
    # shot -> (location, look_at target) — Euler andaz se nahi, target se compute
    poses = {
        "S01": ((0, -16, 5.0), (0, 0, 1.5)),
        "S02": ((-10, -10, 3.5), (0, 0, 0.8)),
        "S03": ((0, -10, 2.6), (0, 2.5, 2.0)),
        "S04": ((11, -15, 7.0), (0, 2, 2.5)),
        "S05": ((0, -11, 2.4), (0, 2.5, 1.8)),
    }
    for sid, (start, end) in ranges.items():
        loc, target = poses.get(sid, poses["S01"])
        rot = _look_at_euler(loc, target)
        # hold pose: ASLI end frame par bhi wahi pose (nahi to agle shot ki taraf drift hoga)
        for frame, use_loc in ((start, loc), (end, loc)):
            cam.location = use_loc
            cam.rotation_euler = Euler(rot, 'XYZ')
            cam.keyframe_insert(data_path="location", frame=frame)
            cam.keyframe_insert(data_path="rotation_euler", frame=frame)
    if cam.animation_data and cam.animation_data.action:
        for layer in getattr(cam.animation_data.action, "layers", []):
            for strip in layer.strips:
                ch = getattr(strip, "channelbag", None)
                fcs = ch.fcurves if ch else []
                for fc in fcs:
                    for kp in fc.keyframe_points:
                        kp.interpolation = 'BEZIER'
                        kp.handle_left_type = kp.handle_right_type = 'AUTO_CLAMPED'
    return cam


def bpy_data_camera():
    import bpy
    return bpy.data.cameras.new("S01_camera_MAIN_DATA")


def bpy_data_object(name, data):
    import bpy
    return bpy.data.objects.new(name, data)
