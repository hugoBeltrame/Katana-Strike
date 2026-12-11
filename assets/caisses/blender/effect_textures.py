# effect_textures.py — CRATE-004 (Colin). Textures de particules des effets de caisse, faites dans Blender (bpy 5.3).
# Chaque texture est une forme BLANCHE sur fond transparent (la couleur vient du ParticleEmitter dans Roblox) :
#   ks_flame (flamme), ks_leaf (feuille d'érable), ks_snow (flocon), ks_drop (goutte), ks_glow (luciole),
#   ks_mist (brume), ks_scale (écaille de dragon), ks_star (étincelle à 4 branches), ks_petal (pétale).
# Lancer :  Blender -b -P blender/effect_textures.py -- --out <dossier>      (256 × 256, PNG RGBA)
import bpy, bmesh, math, os, sys
import numpy as np

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
OUT = argv[argv.index("--out") + 1] if "--out" in argv else os.path.join(os.path.dirname(__file__), "..", "export", "effects")
os.makedirs(OUT, exist_ok=True)
RES = 256


def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    for eng in ("BLENDER_EEVEE", "BLENDER_EEVEE_NEXT"):
        try:
            sc.render.engine = eng
            break
        except TypeError:
            pass
    sc.render.resolution_x = sc.render.resolution_y = RES
    sc.render.film_transparent = True
    sc.render.image_settings.file_format = "PNG"
    sc.render.image_settings.color_mode = "RGBA"
    sc.view_settings.view_transform = "Standard"
    cam_data = bpy.data.cameras.new("Cam")
    cam_data.type = "ORTHO"
    cam_data.ortho_scale = 2.0
    cam = bpy.data.objects.new("Cam", cam_data)
    cam.location = (0, 0, 5)
    sc.collection.objects.link(cam)
    sc.camera = cam
    world = bpy.data.worlds.new("W")
    world.color = (0, 0, 0)
    sc.world = world
    return sc


def material(name, alpha="flat", strength=1.0):
    """Émission blanche ; alpha = 1 (flat), dégradé radial (radial) ou dégradé vertical, fort en bas (vertical)."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    try:
        m.surface_render_method = "BLENDED"
    except AttributeError:
        m.blend_method = "BLEND"
    nt = m.node_tree
    for n in list(nt.nodes):
        nt.nodes.remove(n)
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    mix = nt.nodes.new("ShaderNodeMixShader")
    tr = nt.nodes.new("ShaderNodeBsdfTransparent")
    em = nt.nodes.new("ShaderNodeEmission")
    em.inputs["Color"].default_value = (1, 1, 1, 1)
    em.inputs["Strength"].default_value = strength
    nt.links.new(tr.outputs[0], mix.inputs[1])
    nt.links.new(em.outputs[0], mix.inputs[2])
    nt.links.new(mix.outputs[0], out.inputs["Surface"])
    if alpha == "flat":
        mix.inputs["Fac"].default_value = 1.0
    else:
        tc = nt.nodes.new("ShaderNodeTexCoord")
        mp = nt.nodes.new("ShaderNodeMapping")
        gr = nt.nodes.new("ShaderNodeTexGradient")
        ramp = nt.nodes.new("ShaderNodeValToRGB")
        nt.links.new(tc.outputs["Object"], mp.inputs["Vector"])
        if alpha == "radial":
            gr.gradient_type = "SPHERICAL"
            mp.inputs["Scale"].default_value = (1.1, 1.1, 1.1)
            ramp.color_ramp.elements[0].position = 0.0
            ramp.color_ramp.elements[0].color = (0, 0, 0, 1)
            ramp.color_ramp.elements[1].position = 0.85
            ramp.color_ramp.elements[1].color = (1, 1, 1, 1)
        else:  # vertical : opaque en bas, transparent en haut (flamme)
            gr.gradient_type = "LINEAR"
            mp.inputs["Rotation"].default_value = (0, 0, math.radians(-90))
            mp.inputs["Location"].default_value = (0, 1.0, 0)
            mp.inputs["Scale"].default_value = (0.55, 0.55, 0.55)
            ramp.color_ramp.elements[0].position = 0.05
            ramp.color_ramp.elements[0].color = (0, 0, 0, 1)
            ramp.color_ramp.elements[1].position = 0.75
            ramp.color_ramp.elements[1].color = (1, 1, 1, 1)
        nt.links.new(mp.outputs[0], gr.inputs["Vector"])
        nt.links.new(gr.outputs["Fac"], ramp.inputs["Fac"])
        nt.links.new(ramp.outputs["Color"], mix.inputs["Fac"])
    return m


def poly(name, pts, mat, z=0.0, loc=(0, 0), center=None):
    """Polygone plein, triangulé en éventail depuis `center` (formes étoilées : feuille, flamme, goutte…)."""
    me = bpy.data.meshes.new(name)
    bm = bmesh.new()
    cx = sum(x for x, _ in pts) / len(pts) if center is None else center[0]
    cy = sum(y for _, y in pts) / len(pts) if center is None else center[1]
    c = bm.verts.new((cx + loc[0], cy + loc[1], z))
    verts = [bm.verts.new((x + loc[0], y + loc[1], z)) for x, y in pts]
    for i in range(len(verts)):
        a, b = verts[i], verts[(i + 1) % len(verts)]
        try:
            bm.faces.new((c, a, b))
        except ValueError:
            pass
    bm.to_mesh(me)
    bm.free()
    me.materials.append(mat)
    ob = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(ob)
    return ob


def circle(r, n=64, cx=0.0, cy=0.0, sx=1.0, sy=1.0):
    return [(cx + r * sx * math.cos(2 * math.pi * i / n), cy + r * sy * math.sin(2 * math.pi * i / n)) for i in range(n)]


def rect(cx, cy, w, h, ang):
    c, s = math.cos(ang), math.sin(ang)
    pts = [(-w / 2, -h / 2), (w / 2, -h / 2), (w / 2, h / 2), (-w / 2, h / 2)]
    return [(cx + x * c - y * s, cy + x * s + y * c) for x, y in pts]


def blur(path, radius):
    """Bords doux : flou séparable (boîte, 3 passes ≈ gaussien) sur le PNG rendu, en RGBA prémultiplié."""
    if radius <= 0:
        return
    img = bpy.data.images.load(path)
    w, h = img.size
    px = np.array(img.pixels[:], dtype=np.float32).reshape(h, w, 4)
    rgb = px[:, :, :3] * px[:, :, 3:4]
    a = px[:, :, 3:4]
    data = np.concatenate([rgb, a], axis=2)
    k = np.ones(2 * radius + 1, dtype=np.float32) / (2 * radius + 1)
    for _ in range(3):
        for axis in (0, 1):
            data = np.apply_along_axis(lambda v: np.convolve(v, k, mode="same"), axis, data)
    a = np.clip(data[:, :, 3:4], 0, 1)
    rgb = np.where(a > 1e-4, data[:, :, :3] / np.maximum(a, 1e-4), 0)
    out = np.concatenate([np.clip(rgb, 0, 1), a], axis=2)
    img.pixels[:] = out.reshape(-1).tolist()
    img.filepath_raw = path
    img.file_format = "PNG"
    img.save()


def vfade(path):
    """Flamme : opaque en bas, s'efface vers la pointe (alpha × dégradé vertical)."""
    img = bpy.data.images.load(path)
    w, h = img.size
    px = np.array(img.pixels[:], dtype=np.float32).reshape(h, w, 4)
    y = np.linspace(0, 1, h, dtype=np.float32)[:, None]  # 0 = bas de l'image
    px[:, :, 3] *= np.clip(1.25 - 1.1 * y, 0, 1) ** 1.4
    img.pixels[:] = px.reshape(-1).tolist()
    img.filepath_raw = path
    img.save()


def render(name, build, soft, fade=False):
    sc = reset()
    build()
    path = os.path.join(OUT, name + ".png")
    sc.render.filepath = path
    bpy.ops.render.render(write_still=True)
    blur(path, soft)
    if fade:
        vfade(path)
    print("texture :", path)


# ------------------------------------------------------------------ formes
def flame():
    pts = []
    n = 120
    for i in range(n):
        a = 2 * math.pi * i / n
        # corps arrondi en bas (r 0.42), pointe ondulée en haut
        up = max(0.0, math.sin(a))
        r = 0.42 + 0.55 * up ** 3
        x, y = r * math.cos(a), r * math.sin(a) - 0.25
        x += 0.12 * up ** 2 * math.sin(3 * a + 1.2)
        pts.append((x, y))
    poly("Flame", pts, material("FlameM"), center=(0, -0.25))


def leaf():
    pts = []
    lobes = [(90, 0.88), (45, 0.6), (18, 0.78), (-25, 0.55), (-50, 0.62), (230, 0.62), (205, 0.55), (162, 0.78), (135, 0.6)]
    n = 180
    for i in range(n):
        a = 2 * math.pi * i / n
        deg = math.degrees(a)
        r = 0.18
        for ld, lr in lobes:
            d = abs((deg - ld + 180) % 360 - 180)
            r = max(r, lr * max(0.0, 1 - d / 22) ** 0.8)
        # dents
        r *= 1 + 0.06 * math.sin(deg / 360 * 2 * math.pi * 36)
        pts.append((r * math.cos(a), r * math.sin(a) + 0.05))
    poly("Leaf", pts, material("LeafM"))
    poly("Stem", rect(0.0, -0.5, 0.05, 0.45, 0.25), material("StemM"))


def snow():
    m = material("SnowM")
    for k in range(6):
        a = k * math.pi / 3
        poly(f"Arm{k}", rect(0.42 * math.cos(a), 0.42 * math.sin(a), 0.84, 0.07, a), m)
        for d, ln in ((0.45, 0.28), (0.7, 0.2)):
            for side in (-1, 1):
                b = a + side * math.radians(55)
                cx = d * math.cos(a) + 0.5 * ln * math.cos(b)
                cy = d * math.sin(a) + 0.5 * ln * math.sin(b)
                poly(f"Br{k}{d}{side}", rect(cx, cy, ln, 0.055, b), m)
    poly("Hub", circle(0.12, 6), m, z=0.01)


def drop():
    cx, cy, r = 0.0, -0.22, 0.45
    pts = []
    n = 90
    for i in range(n):
        a = math.pi / 2 + 2 * math.pi * i / n
        d = (a - math.pi / 2) % (2 * math.pi)
        if d < math.radians(40) or d > math.radians(320):
            if not pts or pts[-1] != (0.0, 0.78):
                pts.append((0.0, 0.78))  # pointe
            continue
        pts.append((cx + r * math.cos(a), cy + r * math.sin(a)))
    poly("Drop", pts, material("DropM", "flat", 0.85), center=(cx, cy))
    poly("Hi", circle(0.07, 32, -0.16, -0.12, 1, 1.7), material("HiM", "flat", 1.0), z=0.01)


def glow():
    poly("Halo", circle(0.95), material("HaloM", "radial", 0.9))
    poly("Dot", circle(0.16), material("DotM", "flat", 1.0), z=0.01)


def mist():
    m = material("MistM", "radial", 0.8)
    blobs = [(0, 0, 0.6), (-0.35, 0.1, 0.42), (0.38, -0.05, 0.45), (0.1, 0.3, 0.4), (-0.15, -0.3, 0.38), (0.32, 0.32, 0.3)]
    for i, (x, y, r) in enumerate(blobs):
        ob = poly(f"Blob{i}", circle(1.0), m, z=0.01 * i)
        ob.location = (x, y, 0.01 * i)
        ob.scale = (r, r, 1)


def scale():
    pts = []
    for i in range(70):
        t = i / 69 * math.pi
        pts.append((0.55 * math.cos(t), 0.2 + 0.5 * math.sin(t)))
    pts += [(-0.55, 0.2), (0.0, -0.75), (0.55, 0.2)][1:2]
    poly("Scale", pts, material("ScaleM"))
    inner = [(x * 0.62, (y - 0.05) * 0.62 + 0.02) for x, y in pts]
    poly("Ridge", inner, material("RidgeM", "flat", 0.55), z=0.01)


def star():
    pts = []
    for i in range(8):
        a = math.pi / 2 + i * math.pi / 4
        r = 0.95 if i % 2 == 0 else 0.13
        pts.append((r * math.cos(a), r * math.sin(a)))
    poly("Star", pts, material("StarM"))
    poly("Halo", circle(0.45), material("SHaloM", "radial", 0.7), z=-0.01)


def petal():
    pts = []
    for i in range(80):
        t = i / 79 * 2 * math.pi
        x = 0.42 * math.sin(t)
        y = 0.8 * math.cos(t) * (0.75 + 0.25 * math.cos(t))
        if y > 0.55:  # encoche du pétale de cerisier
            x *= 1 + 0.3 * (y - 0.55)
            y -= 0.25 * max(0, 0.18 - abs(x)) * 4
        pts.append((x, y - 0.05))
    poly("Petal", pts, material("PetalM"))


for spec in (
    ("ks_flame", flame, 4, True),
    ("ks_leaf", leaf, 1),
    ("ks_snow", snow, 1),
    ("ks_drop", drop, 2),
    ("ks_glow", glow, 3),
    ("ks_mist", mist, 10),
    ("ks_scale", scale, 1),
    ("ks_star", star, 2),
    ("ks_petal", petal, 1),
):
    render(*spec)
