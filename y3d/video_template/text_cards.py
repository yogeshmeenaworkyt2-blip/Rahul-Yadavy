"""Hindi text RULE (Section 3): Blender Text Object me Hindi kabhi nahi.
PIL se PNG banao (Devanagari font), phir image ko 3D plane par lagao."""
import os

import bpy
from PIL import Image, ImageDraw, ImageFont


def find_font(fonts_dir, bold=True, text=""):
    # Script-wise font: Devanagari text -> Noto Devanagari, Latin -> Poppins.
    # (Ek hi font dono me chalane par dusri script tofu □□ ban jati hai — preview me dekha.)
    if any('\u0900' <= ch <= '\u097f' for ch in text):
        name = "NotoSansDevanagari-Bold.ttf" if bold else "NotoSansDevanagari-Regular.ttf"
    else:
        name = "Poppins-Bold.ttf" if bold else "Poppins-Regular.ttf"
    p = os.path.join(fonts_dir, name)
    if os.path.exists(p):
        return p
    for root, _d, files in os.walk("/usr/share/fonts"):
        if name in files:
            return os.path.join(root, name)
    raise FileNotFoundError(f"font nahi mila: {name}")


def render_text_png(text, png_path, fonts_dir, size=(1024, 256), font_px=110):
    img = Image.new("RGBA", size, (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    font = ImageFont.truetype(find_font(fonts_dir, text=text), font_px)
    # layout_engine='raqm' ho to conjunct (क्ष त्र ज्ञ) sahi bante hain; na ho to warning log karo
    try:
        from PIL import features
        if not features.check('raqm'):
            print("WARN: PIL raqm nahi hai — Devanagari conjunct shaping limited ho sakti hai")
    except Exception:
        pass
    bbox = draw.textbbox((0, 0), text, font=font)
    w, h = bbox[2] - bbox[0], bbox[3] - bbox[1]
    draw.text(((size[0] - w) / 2 - bbox[0], (size[1] - h) / 2 - bbox[1]),
              text, font=font, fill=(255, 255, 255, 255))
    os.makedirs(os.path.dirname(png_path), exist_ok=True)
    img.save(png_path)
    return png_path


def make_text_plane(name, png_path, location, width_m, collection):
    img = bpy.data.images.load(png_path)
    mat = bpy.data.materials.new("MAT_text_" + name)
    mat.use_nodes = True
    nt = mat.node_tree
    bsdf = nt.nodes["Principled BSDF"]
    tex = nt.nodes.new("ShaderNodeTexImage")
    tex.image = img
    nt.links.new(tex.outputs["Color"], bsdf.inputs["Base Color"])
    if "Alpha" in bsdf.inputs:
        nt.links.new(tex.outputs["Alpha"], bsdf.inputs["Alpha"])
    mat.blend_method = 'BLEND'
    try:
        mat.shadow_method = 'HASHED'  # transparent hissa shadow na dale
    except Exception:
        pass
    w, h = width_m, width_m * img.size[1] / max(1, img.size[0])
    verts = [(-w/2, 0, -h/2), (w/2, 0, -h/2), (w/2, 0, h/2), (-w/2, 0, h/2)]
    mesh = bpy.data.meshes.new(name + "_MESH")
    mesh.from_pydata(verts, [], [(0, 1, 2, 3)])
    uv = mesh.uv_layers.new(name="UVMap")
    for loop in mesh.loops:
        uv.data[loop.index].uv = [(0, 0), (1, 0), (1, 1), (0, 1)][loop.vertex_index]
    mesh.update()
    mesh.materials.append(mat)
    obj = bpy.data.objects.new(name, mesh)
    obj.location = location
    obj.visible_shadow = False  # text plane ka poora quad shadow na dale
    collection.objects.link(obj)
    return obj


def build_text_cards(colls, fonts_dir, out_dir):
    # क्ष त्र ज्ञ conjunct test ke saath Hindi + English caption
    png1 = render_text_png("क्षेत्र ज्ञान", os.path.join(out_dir, "card_hindi.png"), fonts_dir)
    png2 = render_text_png("IMAGE PLANE TEXT", os.path.join(out_dir, "card_en.png"), fonts_dir, font_px=84)
    make_text_plane("S03_text_hindi_PLANE", png1, (0, 2.5, 2.0), 5.0, colls["S03"])
    make_text_plane("S05_text_en_PLANE", png2, (0, 2.5, 1.8), 5.0, colls["S05"])
    return png1, png2
