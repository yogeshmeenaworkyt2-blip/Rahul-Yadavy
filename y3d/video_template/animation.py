"""Object animation: sirf start/end keyframes (Rule 4/5).
Character ho to ek hi base rig reuse — har shot me naya character nahi (Rule 5)."""


def _bezier_auto(obj):
    if not (obj.animation_data and obj.animation_data.action):
        return
    import bpy  # noqa: F401
    for layer in getattr(obj.animation_data.action, "layers", []):
        for strip in layer.strips:
            ch = getattr(strip, "channelbag", None)
            for fc in (ch.fcurves if ch else []):
                for kp in fc.keyframe_points:
                    kp.interpolation = 'BEZIER'
                    kp.handle_left_type = kp.handle_right_type = 'AUTO_CLAMPED'


def animate_car(body, frame_start, frame_end):
    """Demo: car S02 me left -> right. Cabin/wheels BODY ke child hain
    (assets_build me parent kiye), isliye poori car saath chalti hai."""
    body.location = (-4, 0, 0.75)
    body.keyframe_insert(data_path="location", frame=frame_start)
    body.location = (4, 0, 0.75)
    body.keyframe_insert(data_path="location", frame=frame_end)
    _bezier_auto(body)
