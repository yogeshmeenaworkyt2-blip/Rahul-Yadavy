"""Materials + simple placeholder props, sirf bpy data API (Rule 1, 6).
Asli GLB/FBX assets yahan import karke pehle normalize karo (Section 6):
1 unit = 1 meter, origin ground (z=0) par, naam English me (car_sedan_red.glb)."""
import bpy


def make_material(name, rgba):
    """Sirf Principled BSDF. Naam style: MAT_car_paint_red."""
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    bsdf = mat.node_tree.nodes["Principled BSDF"]
    bsdf.inputs["Base Color"].default_value = rgba
    bsdf.inputs["Roughness"].default_value = 0.55
    return mat


def _link(obj, collection):
    collection.objects.link(obj)
    return obj


def make_box(name, size, location, material, collection):
    sx, sy, sz = size[0] / 2, size[1] / 2, size[2] / 2
    verts = [(-sx, -sy, -sz), (sx, -sy, -sz), (sx, sy, -sz), (-sx, sy, -sz),
             (-sx, -sy, sz), (sx, -sy, sz), (sx, sy, sz), (-sx, sy, sz)]
    faces = [(0, 1, 2, 3), (4, 7, 6, 5), (0, 4, 5, 1), (1, 5, 6, 2), (2, 6, 7, 3), (3, 7, 4, 0)]
    mesh = bpy.data.meshes.new(name + "_MESH")
    mesh.from_pydata(verts, [], faces)
    mesh.update()
    obj = bpy.data.objects.new(name, mesh)
    obj.location = location
    if material:
        mesh.materials.append(material)
    return _link(obj, collection)


def make_cylinder(name, radius, depth, location, material, collection, vertices=20):
    import math
    verts, faces = [], []
    for z in (-depth / 2, depth / 2):
        for i in range(vertices):
            a = 2 * math.pi * i / vertices
            verts.append((radius * math.cos(a), radius * math.sin(a), z))
    for i in range(vertices):
        j = (i + 1) % vertices
        faces.append((i, j, vertices + j, vertices + i))
    faces.append(tuple(range(vertices - 1, -1, -1)))
    faces.append(tuple(range(vertices, 2 * vertices)))
    mesh = bpy.data.meshes.new(name + "_MESH")
    mesh.from_pydata(verts, [], faces)
    mesh.update()
    obj = bpy.data.objects.new(name, mesh)
    obj.location = location
    obj.rotation_euler = (0, 0, 0)
    if material:
        mesh.materials.append(material)
    return _link(obj, collection)


def make_ground(name, size, material, collection):
    sx, sy = size[0] / 2, size[1] / 2
    mesh = bpy.data.meshes.new(name + "_MESH")
    mesh.from_pydata([(-sx, -sy, 0), (sx, -sy, 0), (sx, sy, 0), (-sx, sy, 0)], [], [(0, 1, 2, 3)])
    mesh.update()
    obj = bpy.data.objects.new(name, mesh)
    if material:
        mesh.materials.append(material)
    return _link(obj, collection)


def normalize_imported(obj, target_height_m=None):
    """Imported GLB/FBX ke liye: origin ground par lao, chaho to height scale karo.
    Bina normalize kiye scene me mat daalo — 'ganda video' ki sabse badi wajah (Section 6)."""
    if target_height_m and obj.dimensions.z > 0:
        s = target_height_m / obj.dimensions.z
        obj.scale = (s, s, s)
    bpy.context.view_layer.update()
    obj.location.z -= obj.dimensions.z / 2
    return obj


def build_demo_set(colls):
    """Har shot = alag Collection (Rule 3). Naam: S<shot>_object (Rule 2)."""
    mat_ground = make_material("MAT_ground_asphalt", (0.08, 0.08, 0.09, 1))
    mat_car = make_material("MAT_car_paint_red", (0.75, 0.05, 0.04, 1))
    mat_glass = make_material("MAT_glass_dark", (0.02, 0.05, 0.09, 1))
    mat_tyre = make_material("MAT_tyre_black", (0.01, 0.01, 0.01, 1))
    mat_building = make_material("MAT_building_blue", (0.10, 0.22, 0.45, 1))

    all_objs = {}
    ground = make_ground("S01_ground_plane", (30, 30), mat_ground, colls["S01"])
    for c in colls.values():  # ground har shot me dikhe (preview per-shot visibility ke liye)
        if ground.name not in c.objects:
            c.objects.link(ground)
    # Placeholder 'car' (asli car_sedan_red.glb aaye to make_box ki jagah wahi, normalize karke)
    body = make_box("S02_car_red_BODY", (4.2, 1.8, 0.7), (-4, 0, 0.75), mat_car, colls["S02"])
    car_parts = [body]
    cabin = make_box("S02_car_red_CABIN", (2.0, 1.6, 0.6), (-4.2, 0, 1.35), mat_glass, colls["S02"])
    car_parts.append(cabin)
    for i, (x, y) in enumerate([(-5.4, 0.95), (-5.4, -0.95), (-2.6, 0.95), (-2.6, -0.95)]):
        w = make_cylinder(f"S02_car_red_WHEEL_{i+1:02d}", 0.38, 0.25, (x, y, 0.38), mat_tyre, colls["S02"])
        w.rotation_euler = (1.5708, 0, 0)
        car_parts.append(w)
    # Cabin/wheels ko BODY ke neeche parent karo — body animate ho to poori car saath chale
    # (asli asset me ek hi GLB/parent empty hota hai, ye wahi pattern hai)
    bpy.context.view_layer.update()
    for part in car_parts[1:]:
        part.parent = body
        part.matrix_parent_inverse = body.matrix_world.inverted()
    b1 = make_box("S04_building_blue_01", (3, 3, 6), (3, 3, 3), mat_building, colls["S04"])
    b2 = make_box("S04_building_blue_02", (2.4, 2.4, 4), (-3.5, 4, 2), mat_building, colls["S04"])
    for b in (b1, b2):  # S01 intro me bhi skyline dikhe (warna intro frame khaali hoga)
        colls["S01"].objects.link(b)
    all_objs["car_body"] = body
    return all_objs
