"""Katana Strike — caisses (CRATE-001). Bibliothèque commune aux scripts Blender (bpy 5.3).
Conventions : 1 unité Blender = 1 stud. Z en haut, la caisse fait face à -Y (vers la caméra), pied de la caisse en z = 0.
Repère Roblox : X = X, Y = Z Blender, Z = -Y Blender (voir to_roblox). Les axes LOCAUX d'un objet ne sont pas
renommés : la caméra regarde toujours selon son -Z local (comme une Camera Roblox) ; pour WeaponAnchor, XVector = droite,
ZVector = haut de l'arme, -YVector = vers la caméra."""
import bpy, bmesh, math
from mathutils import Vector, Matrix, Euler, Quaternion

FPS = 30
RARITIES = ["Rare", "Epique", "Legendaire", "Mythique"]
LABELS = {"Rare": "Commun / Rare", "Epique": "Épique", "Legendaire": "Légendaire", "Mythique": "Mythique"}
# couleurs de palier (mêmes que config/crate_config.json, linéarisées à l'usage)
TIER_RGB = {"Rare": (110, 170, 235), "Epique": (170, 90, 235), "Legendaire": (245, 180, 50), "Mythique": (235, 50, 70)}
IDLE_RGB = (255, 236, 200)
# skin montré dans la vidéo d'aperçu de chaque rareté (une arme différente par rareté)
PREVIEW_SKIN = {"Rare": "skin_shuriken_hira", "Epique": "skin_fan_karasu", "Legendaire": "skin_blowgun_jade", "Mythique": "skin_katana_tenku"}

# objets exportés vers Roblox : nom -> parent dans l'animation (None = repère de la scène)
CRATE_PIECES = ["Body", "Inner", "Trim", "Legs", "Lid", "LidTrim", "Lock", "SealTop", "SealBottom", "Glow"]
FX_PIECES = ["Core", "Ring", "Rays"]
FX_ANIMATED = ["Glow", "Core", "Ring", "Rays"]  # couleur / transparence animées (propriétés ks_color, ks_alpha, ks_power)
REVEAL_SIZE = 2.6  # plus grande dimension de l'arme révélée, en studs


def srgb(c):
    def f(x):
        x /= 255.0
        return x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4
    return tuple(f(x) for x in c)


def lerp(a, b, t):
    return a + (b - a) * t


def lerp3(a, b, t):
    return tuple(lerp(a[i], b[i], t) for i in range(3))


def clamp01(x):
    return 0.0 if x < 0 else 1.0 if x > 1 else x


def ease_out_cubic(t):
    t = clamp01(t); return 1 - (1 - t) ** 3


def ease_in_cubic(t):
    t = clamp01(t); return t ** 3


def ease_in_out(t):
    t = clamp01(t); return 3 * t * t - 2 * t ** 3


def ease_out_back(t, s=1.70158):
    t = clamp01(t) - 1; return 1 + (s + 1) * t ** 3 + s * t ** 2


def ease_out_quart(t):
    t = clamp01(t); return 1 - (1 - t) ** 4


def ease_out_elastic(t):
    t = clamp01(t)
    if t in (0, 1):
        return t
    return 2 ** (-10 * t) * math.sin((t * 10 - 0.75) * (2 * math.pi / 3)) + 1


def seg(t, a, b):
    """0 avant a, 1 après b, linéaire entre les deux."""
    return clamp01((t - a) / (b - a)) if b > a else float(t >= a)


# ---------------------------------------------------------------- repère Roblox
C = Matrix(((1, 0, 0), (0, 0, 1), (0, -1, 0)))


def to_roblox(m4):
    """Matrice monde Blender -> (position, quaternion xyzw, échelle uniforme) dans le repère Roblox."""
    loc, rot, sca = m4.decompose()
    p = C @ loc
    r = C @ rot.to_matrix()  # seul le repère monde change ; les axes locaux gardent leur sens Blender
    q = r.to_quaternion()
    if q.w < 0:
        q = -q
    s = (sca.x + sca.y + sca.z) / 3
    return [p.x, p.y, p.z], [q.x, q.y, q.z, q.w], s


# ---------------------------------------------------------------- matériaux
def mat_basic(name, rgb, metal=0.0, rough=0.5, emit=None, emit_power=0.0):
    m = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    b = nt.nodes.get("Principled BSDF")
    b.inputs["Base Color"].default_value = (*srgb(rgb), 1)
    b.inputs["Metallic"].default_value = metal
    b.inputs["Roughness"].default_value = rough
    if emit:
        b.inputs["Emission Color"].default_value = (*srgb(emit), 1)
        b.inputs["Emission Strength"].default_value = emit_power
    m.diffuse_color = (*srgb(rgb), 1)
    return m


def mat_fx(name, falloff=None):
    """Matériau lumineux piloté par les propriétés d'objet ks_color (RGB 0-1 linéaire), ks_power, ks_alpha.
    Suffixe _Neon : dans Studio, ces pièces passent en matériau Neon (couleur et transparence animées par le lecteur)."""
    m = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    col = nt.nodes.new("ShaderNodeAttribute"); col.attribute_type = "OBJECT"; col.attribute_name = "ks_color"
    pw = nt.nodes.new("ShaderNodeAttribute"); pw.attribute_type = "OBJECT"; pw.attribute_name = "ks_power"
    al = nt.nodes.new("ShaderNodeAttribute"); al.attribute_type = "OBJECT"; al.attribute_name = "ks_alpha"
    em = nt.nodes.new("ShaderNodeEmission")
    tr = nt.nodes.new("ShaderNodeBsdfTransparent")
    mix = nt.nodes.new("ShaderNodeMixShader")
    nt.links.new(col.outputs["Color"], em.inputs["Color"])
    nt.links.new(pw.outputs["Fac"], em.inputs["Strength"])
    alpha_out = al.outputs["Fac"]
    if falloff == "soft":  # sphère douce : transparente sur les bords (vu de face = opaque)
        lw = nt.nodes.new("ShaderNodeLayerWeight"); lw.inputs["Blend"].default_value = 0.5
        inv = nt.nodes.new("ShaderNodeMath"); inv.operation = "SUBTRACT"; inv.inputs[0].default_value = 1.0
        nt.links.new(lw.outputs["Facing"], inv.inputs[1])
        pw2 = nt.nodes.new("ShaderNodeMath"); pw2.operation = "POWER"; pw2.inputs[1].default_value = 2.0
        nt.links.new(inv.outputs[0], pw2.inputs[0])
        mul = nt.nodes.new("ShaderNodeMath"); mul.operation = "MULTIPLY"
        nt.links.new(alpha_out, mul.inputs[0]); nt.links.new(pw2.outputs[0], mul.inputs[1])
        alpha_out = mul.outputs[0]
    elif falloff == "radial":  # rayons : s'effacent avec la distance au centre (6 unités)
        tc = nt.nodes.new("ShaderNodeTexCoord")
        ln = nt.nodes.new("ShaderNodeVectorMath"); ln.operation = "LENGTH"
        nt.links.new(tc.outputs["Object"], ln.inputs[0])
        mr = nt.nodes.new("ShaderNodeMapRange"); mr.inputs["From Min"].default_value = 0.3; mr.inputs["From Max"].default_value = 6.0
        mr.inputs["To Min"].default_value = 1.0; mr.inputs["To Max"].default_value = 0.0
        nt.links.new(ln.outputs["Value"], mr.inputs["Value"])
        mul = nt.nodes.new("ShaderNodeMath"); mul.operation = "MULTIPLY"
        nt.links.new(alpha_out, mul.inputs[0]); nt.links.new(mr.outputs["Result"], mul.inputs[1])
        alpha_out = mul.outputs[0]
    nt.links.new(alpha_out, mix.inputs["Fac"])
    nt.links.new(tr.outputs[0], mix.inputs[1])
    nt.links.new(em.outputs[0], mix.inputs[2])
    nt.links.new(mix.outputs[0], out.inputs["Surface"])
    m.diffuse_color = (1, 1, 1, 1)
    try:
        m.surface_render_method = "BLENDED"
    except Exception:
        pass
    return m


# ---------------------------------------------------------------- géométrie
def new_obj(name, bm, mat, parent=None, coll=None):
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me); bm.free()
    me.materials.append(mat)
    ob = bpy.data.objects.new(name, me)
    (coll or bpy.context.scene.collection).objects.link(ob)
    if parent:
        ob.parent = parent
    for p in me.polygons:
        p.use_smooth = False
    return ob


def bm_box(bm, cx, cy, cz, sx, sy, sz, bevel=0.0):
    """Ajoute une boîte (centre, tailles) au bmesh, biseautée si bevel > 0."""
    tmp = bmesh.new()
    bmesh.ops.create_cube(tmp, size=1.0)
    for v in tmp.verts:
        v.co = Vector((cx + v.co.x * sx, cy + v.co.y * sy, cz + v.co.z * sz))
    if bevel > 0:
        bmesh.ops.bevel(tmp, geom=list(tmp.edges), offset=bevel, segments=2, affect="EDGES", profile=0.5)
    me = bpy.data.meshes.new("_tmp"); tmp.to_mesh(me); tmp.free()
    bm.from_mesh(me); bpy.data.meshes.remove(me)
    return bm


def bm_cyl(bm, cx, cy, cz, r, depth, axis="Z", seg=16, r2=None):
    tmp = bmesh.new()
    bmesh.ops.create_cone(tmp, cap_ends=True, segments=seg, radius1=r, radius2=r if r2 is None else r2, depth=depth)
    rot = {"Z": Matrix.Identity(3), "X": Euler((0, math.pi / 2, 0)).to_matrix(), "Y": Euler((math.pi / 2, 0, 0)).to_matrix()}[axis]
    for v in tmp.verts:
        v.co = rot @ v.co + Vector((cx, cy, cz))
    me = bpy.data.meshes.new("_tmp"); tmp.to_mesh(me); tmp.free()
    bm.from_mesh(me); bpy.data.meshes.remove(me)
    return bm


def bm_torus(bm, cx, cy, cz, R, r, axis="Y", seg=32, rseg=8):
    tmp = bmesh.new()
    verts = []
    for i in range(seg):
        a = math.tau * i / seg
        row = []
        for j in range(rseg):
            b = math.tau * j / rseg
            x = (R + r * math.cos(b)) * math.cos(a); y = (R + r * math.cos(b)) * math.sin(a); z = r * math.sin(b)
            row.append(tmp.verts.new((x, y, z)))
        verts.append(row)
    for i in range(seg):
        for j in range(rseg):
            tmp.faces.new((verts[i][j], verts[(i + 1) % seg][j], verts[(i + 1) % seg][(j + 1) % rseg], verts[i][(j + 1) % rseg]))
    rot = {"Z": Matrix.Identity(3), "Y": Euler((math.pi / 2, 0, 0)).to_matrix(), "X": Euler((0, math.pi / 2, 0)).to_matrix()}[axis]
    for v in tmp.verts:
        v.co = rot @ v.co + Vector((cx, cy, cz))
    me = bpy.data.meshes.new("_tmp"); tmp.to_mesh(me); tmp.free()
    bm.from_mesh(me); bpy.data.meshes.remove(me)
    return bm


def recenter(ob):
    """Origine de l'objet = centre de sa boîte englobante (comme une MeshPart Roblox), sans le déplacer."""
    me = ob.data
    if not me.vertices:
        return
    xs = [v.co for v in me.vertices]
    c = Vector((sum(v.x for v in xs) / 1, 0, 0))
    mn = Vector((min(v.x for v in xs), min(v.y for v in xs), min(v.z for v in xs)))
    mx = Vector((max(v.x for v in xs), max(v.y for v in xs), max(v.z for v in xs)))
    c = (mn + mx) / 2
    me.transform(Matrix.Translation(-c))
    ob.location = ob.location + c


# ---------------------------------------------------------------- animation (une Action par rareté et par objet)
def _pick_slot(idblock, action):
    """Blender 4.4+ : une Action peut avoir plusieurs « slots » (objet + données). Prend celui du bon type."""
    for sl in getattr(action, "slots", []):
        if sl.target_id_type == idblock.id_type and (sl.name_display == idblock.name or True):
            return sl
    return None


def set_action(ob, action):
    ad = ob.animation_data or ob.animation_data_create()
    ad.action = action
    if action is not None and hasattr(ad, "action_slot"):
        sl = _pick_slot(ob, action)
        if sl is not None:
            ad.action_slot = sl


data_set_action = set_action


def activate(rarity):
    """Active les actions de la rareté sur tous les objets (et la lampe), règle la plage de la scène."""
    sc = bpy.context.scene
    for ob in bpy.data.objects:
        name = f"{ob.name}__{rarity}"
        act = bpy.data.actions.get(name)
        if act is not None or (ob.animation_data and ob.animation_data.action):
            set_action(ob, act)
    for li in bpy.data.lights:
        act = bpy.data.actions.get(f"L_{li.name}__{rarity}")
        if act is not None:
            data_set_action(li, act)
    for cam in bpy.data.cameras:
        act = bpy.data.actions.get(f"C_{cam.name}__{rarity}") or bpy.data.actions.get(f"{cam.name}__{rarity}")
        if act is not None:
            data_set_action(cam, act)
    meta = sc.get("ks_timeline_" + rarity)
    sc.frame_start = 1
    sc.frame_end = int(meta["frames"]) if meta else 240
