# ks_outfit_lib.py — OUTFIT-001 (D-048) : bibliothèque Blender des tenues complètes de Katana Strike.
#
# Même format que les costumes de classe (Assets/Costumes/<Classe>) : une pièce = un maillage rattaché à UNE partie
# du corps R15 (jamais à cheval sur deux parties : pas de déchirure pendant les animations), avec :
#   Part   = nom de la partie R15 ; Offset = position de la pièce par rapport au centre de cette partie sur le
#   mannequin R15 de référence (CosmeticService.REF_SIZE) ; Flow = tissu qui flotte (ClothController).
#
# Repère Blender : Z en haut, le personnage regarde -Y, son côté DROIT est en -X (convention Blender, .L = +X).
# Conversion vers Roblox (personnage regarde -Z, droite = +X) : (x, y, z)_Blender -> (-x, z, y)_Roblox (rotation, pas miroir).
# 1 unité Blender = 1 stud.
import bpy, bmesh, math, json, os
from mathutils import Vector, Matrix

# ---------------------------------------------------------------------------
# Mannequin R15 de référence (tailles = CosmeticService.REF_SIZE ; Blender : (largeur X, profondeur Y, hauteur Z))
# ---------------------------------------------------------------------------
def _bp(x, z, sx, sz, sy=1.0):
    return (Vector((x, 0.0, z)), Vector((sx, sy, sz)))

BODY = {
    "LowerTorso": _bp(0, 0.0, 2, 0.4),
    "UpperTorso": _bp(0, 1.0, 2, 1.6),
    "Head": _bp(0, 2.4, 1.2, 1.2, 1.2),
    "RightUpperArm": _bp(-1.5, 1.215, 1, 1.17), "LeftUpperArm": _bp(1.5, 1.215, 1, 1.17),
    "RightLowerArm": _bp(-1.5, 0.105, 1, 1.05), "LeftLowerArm": _bp(1.5, 0.105, 1, 1.05),
    "RightHand": _bp(-1.5, -0.57, 1, 0.3), "LeftHand": _bp(1.5, -0.57, 1, 0.3),
    "RightUpperLeg": _bp(-0.5, -0.81, 1, 1.22), "LeftUpperLeg": _bp(0.5, -0.81, 1, 1.22),
    "RightLowerLeg": _bp(-0.5, -2.015, 1, 1.19), "LeftLowerLeg": _bp(0.5, -2.015, 1, 1.19),
    "RightFoot": _bp(-0.5, -2.76, 1, 0.3), "LeftFoot": _bp(0.5, -2.76, 1, 0.3),
}

def C(part):
    return BODY[part][0].copy()

def S(part):
    return BODY[part][1].copy()

def side_name(s, base):
    """s = +1 -> Right, -1 -> Left ; base = 'UpperArm'..."""
    return ("Right" if s > 0 else "Left") + base

def sx(s):
    """signe Blender de l'extérieur du côté s (droite = -X)."""
    return -1.0 if s > 0 else 1.0

# ---------------------------------------------------------------------------
# Couleurs / matériaux (sRGB 0-255 + matériau Roblox)
# ---------------------------------------------------------------------------
def rgb(h):
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))

_MATS = {}

def _srgb_to_lin(c):
    c = c / 255.0
    return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4

def blender_material(color, mat, transp):
    key = (color, mat, round(transp, 2))
    if key in _MATS:
        return _MATS[key]
    m = bpy.data.materials.new(f"{mat}_{color[0]}_{color[1]}_{color[2]}_{int(transp*100)}")
    m.use_nodes = True
    bsdf = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")  # nom traduit selon la langue de Blender
    lin = (_srgb_to_lin(color[0]), _srgb_to_lin(color[1]), _srgb_to_lin(color[2]), 1.0)
    bsdf.inputs["Base Color"].default_value = lin
    rough = {"Fabric": 0.95, "Leather": 0.6, "Metal": 0.32, "Foil": 0.2, "SmoothPlastic": 0.35, "Glass": 0.05,
             "Neon": 0.5, "ForceField": 0.4, "Wood": 0.7, "Plastic": 0.5, "Marble": 0.25}.get(mat, 0.5)
    bsdf.inputs["Roughness"].default_value = rough
    if mat in ("Metal", "Foil"):
        bsdf.inputs["Metallic"].default_value = 0.9
    if mat == "Neon":
        bsdf.inputs["Emission Color"].default_value = lin
        bsdf.inputs["Emission Strength"].default_value = 4.0
    alpha = 1.0 - transp
    if mat == "ForceField":
        alpha = min(alpha, 0.45)
        bsdf.inputs["Emission Color"].default_value = lin
        bsdf.inputs["Emission Strength"].default_value = 0.8
    if alpha < 0.999:
        bsdf.inputs["Alpha"].default_value = alpha
        try:
            m.surface_render_method = "BLENDED"
        except Exception:
            pass
    m.diffuse_color = (lin[0], lin[1], lin[2], alpha)
    _MATS[key] = m
    return m

# ---------------------------------------------------------------------------
# Tenue en cours de construction
# ---------------------------------------------------------------------------
class Outfit:
    def __init__(self, item_id, name, class_id, rarity):
        self.item_id = item_id
        self.name = name
        self.class_id = class_id
        self.rarity = rarity
        self.pieces = []
        self.collection = bpy.data.collections.new(item_id)
        bpy.context.scene.collection.children.link(self.collection)

    def names(self):
        return {p["name"] for p in self.pieces}

CURRENT = {"outfit": None}

def begin(item_id, name, class_id, rarity):
    o = Outfit(item_id, name, class_id, rarity)
    CURRENT["outfit"] = o
    return o

def _register(obj, part, name, color, mat="SmoothPlastic", flow=False, transp=0.0, smooth=40):
    o = CURRENT["outfit"]
    assert part in BODY, part
    full = f"{part}__{name}"
    base, k = full, 2
    while full in o.names():
        full = f"{base}{k}"
        k += 1
    obj.name = full
    obj.data.name = full
    for c in list(obj.users_collection):
        c.objects.unlink(obj)
    o.collection.objects.link(obj)
    if isinstance(color, str):
        color = rgb(color)
    obj.data.materials.clear()
    obj.data.materials.append(blender_material(color, mat, transp))
    # lissage : faces lisses + arêtes vives au-delà de `smooth` degrés (normales exportées dans le FBX)
    for f in obj.data.polygons:
        f.use_smooth = True
    if smooth:
        me = obj.data
        bm = bmesh.new()
        bm.from_mesh(me)
        for e in bm.edges:
            if len(e.link_faces) == 2:
                ang = e.link_faces[0].normal.angle(e.link_faces[1].normal, 0)
                e.smooth = ang < math.radians(smooth)
            else:
                e.smooth = True
        bm.to_mesh(me)
        bm.free()
    o.pieces.append({"name": full, "part": part, "flow": bool(flow), "color": list(color), "material": mat,
                     "transparency": float(transp), "obj": obj})
    return obj

def _mesh_from(verts, faces, name="tmp"):
    me = bpy.data.meshes.new(name)
    me.from_pydata([tuple(v) for v in verts], [], faces)
    me.validate()
    me.update()
    obj = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(obj)
    return obj

def _solidify(obj, thick, offset=1.0):
    if not thick:
        return
    mod = obj.modifiers.new("solid", "SOLIDIFY")
    mod.thickness = thick
    mod.offset = offset
    mod.use_even_offset = True
    mod.use_quality_normals = True
    bpy.context.view_layer.objects.active = obj
    for o in bpy.context.selected_objects:
        o.select_set(False)
    obj.select_set(True)
    bpy.ops.object.modifier_apply(modifier=mod.name)

def _fix_normals(obj, inside=False):
    bm = bmesh.new()
    bm.from_mesh(obj.data)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    if inside:
        bmesh.ops.reverse_faces(bm, faces=bm.faces)
    bm.to_mesh(obj.data)
    bm.free()

def _transform(obj, mat):
    obj.data.transform(mat)
    obj.data.update()

# ---------------------------------------------------------------------------
# Primitives
# ---------------------------------------------------------------------------
def _se(t, a, b, n):
    """point d'une super-ellipse (n=2 ellipse, n=4 rectangle arrondi). t=-pi/2 : devant (-Y)."""
    c, s = math.cos(t), math.sin(t)
    x = a * math.copysign(abs(c) ** (2.0 / n), c)
    y = b * math.copysign(abs(s) ** (2.0 / n), s)
    return x, y

def loft(rings, segs=24, closed=True, arc=None, cap_top=False, cap_bottom=False, thick=None, offset=1.0):
    """Surface lissée par anneaux de super-ellipses empilés.
    rings : liste de dicts {z, a, b, cx=0, cy=0, n=2, tilt=(0,0)} du bas vers le haut (coordonnées monde).
    arc   : (t0, t1) en radians pour une surface ouverte (panneau courbe) ; closed ignoré.
    thick : épaisseur (solidify vers l'extérieur) pour les tissus et plaques ; sinon caps pour les volumes."""
    verts, faces = [], []
    if arc:
        t0, t1 = arc
        ts = [t0 + (t1 - t0) * i / segs for i in range(segs + 1)]
        nu = segs + 1
        wrap = False
    else:
        ts = [-math.pi / 2 + 2 * math.pi * i / segs for i in range(segs)]
        nu = segs
        wrap = True
    for r in rings:
        a, b, n = r["a"], r["b"], r.get("n", 2)
        cx, cy, z = r.get("cx", 0.0), r.get("cy", 0.0), r["z"]
        tx, ty = r.get("tilt", (0.0, 0.0))  # inclinaison de l'anneau : z += tx*x + ty*y
        for t in ts:
            x, y = _se(t, a, b, n)
            verts.append(Vector((cx + x, cy + y, z + tx * x + ty * y)))
    nr = len(rings)
    for j in range(nr - 1):
        for i in range(nu if wrap else nu - 1):
            i2 = (i + 1) % nu
            faces.append((j * nu + i, j * nu + i2, (j + 1) * nu + i2, (j + 1) * nu + i))
    if wrap and cap_bottom:
        c = len(verts)
        r = rings[0]
        verts.append(Vector((r.get("cx", 0), r.get("cy", 0), r["z"])))
        for i in range(nu):
            faces.append((c, (i + 1) % nu, i))
    if wrap and cap_top:
        c = len(verts)
        r = rings[-1]
        base = (nr - 1) * nu
        verts.append(Vector((r.get("cx", 0), r.get("cy", 0), r["z"])))
        for i in range(nu):
            faces.append((c, base + i, base + (i + 1) % nu))
    obj = _mesh_from(verts, faces)
    if thick:
        _solidify(obj, thick, offset)
    return obj

def tube(points, radii, sides=10, closed=False, caps=True, flat=1.0):
    """Tube balayé le long d'une polyligne (cornes, queues, cordons, pattes, halos).
    radii : nombre ou liste (un rayon par point). flat < 1 : section aplatie (plume, lame)."""
    pts = [Vector(p) for p in points]
    n = len(pts)
    if not isinstance(radii, (list, tuple)):
        radii = [radii] * n
    tangents = []
    for i in range(n):
        if closed:
            t = pts[(i + 1) % n] - pts[i - 1]
        else:
            t = pts[min(i + 1, n - 1)] - pts[max(i - 1, 0)]
        tangents.append(t.normalized())
    # repère de transport parallèle
    up = Vector((0, 0, 1)) if abs(tangents[0].z) < 0.9 else Vector((0, 1, 0))
    normal = tangents[0].cross(up).normalized()
    frames = []
    for i in range(n):
        if i > 0:
            axis = tangents[i - 1].cross(tangents[i])
            if axis.length > 1e-6:
                ang = tangents[i - 1].angle(tangents[i])
                normal = Matrix.Rotation(ang, 3, axis.normalized()) @ normal
        binorm = tangents[i].cross(normal).normalized()
        frames.append((normal.copy(), binorm))
    verts, faces = [], []
    for i in range(n):
        nn, bb = frames[i]
        for k in range(sides):
            a = 2 * math.pi * k / sides
            verts.append(pts[i] + (nn * math.cos(a) + bb * math.sin(a) * flat) * radii[i])
    rows = n if closed else n - 1
    for i in range(rows):
        i2 = (i + 1) % n
        for k in range(sides):
            k2 = (k + 1) % sides
            faces.append((i * sides + k, i * sides + k2, i2 * sides + k2, i2 * sides + k))
    if caps and not closed:
        c0 = len(verts)
        verts.append(pts[0])
        for k in range(sides):
            faces.append((c0, (k + 1) % sides, k))
        c1 = len(verts)
        verts.append(pts[-1])
        base = (n - 1) * sides
        for k in range(sides):
            faces.append((c1, base + k, base + (k + 1) % sides))
    obj = _mesh_from(verts, faces)
    _fix_normals(obj)
    return obj

def surface(f, nu, nv, thick=0.05, offset=0.0):
    """Surface paramétrique f(u, v) -> (x, y, z), u, v dans [0, 1] (capes, écharpes, plumes, panneaux)."""
    verts, faces = [], []
    for j in range(nv + 1):
        for i in range(nu + 1):
            verts.append(Vector(f(i / nu, j / nv)))
    for j in range(nv):
        for i in range(nu):
            a = j * (nu + 1) + i
            faces.append((a, a + 1, a + nu + 2, a + nu + 1))
    obj = _mesh_from(verts, faces)
    if thick:
        _solidify(obj, thick, offset)
    _fix_normals(obj)
    return obj

def rbox(size, center, n=5, bevel_rings=2, rot=None):
    """Boîte arrondie fermée (boucles, sacoches, plaques épaisses, nœuds)."""
    w, d, h = size
    rings = []
    k = 0.18
    rings.append({"z": -h / 2, "a": w / 2 * (1 - k), "b": d / 2 * (1 - k), "n": n})
    for i in range(1, bevel_rings + 1):
        f = i / (bevel_rings + 1)
        sh = math.sin(f * math.pi / 2)
        rings.append({"z": -h / 2 + h * k * f, "a": w / 2 * (1 - k + k * sh), "b": d / 2 * (1 - k + k * sh), "n": n})
    rings.append({"z": h / 2 - h * k, "a": w / 2, "b": d / 2, "n": n})
    for i in range(bevel_rings, 0, -1):
        f = i / (bevel_rings + 1)
        sh = math.sin(f * math.pi / 2)
        rings.append({"z": h / 2 - h * k * f, "a": w / 2 * (1 - k + k * sh), "b": d / 2 * (1 - k + k * sh), "n": n})
    rings.append({"z": h / 2, "a": w / 2 * (1 - k), "b": d / 2 * (1 - k), "n": n})
    obj = loft(rings, segs=20, cap_top=True, cap_bottom=True)
    _fix_normals(obj)
    m = Matrix.Translation(Vector(center))
    if rot:
        m = m @ rot
    _transform(obj, m)
    return obj

def lathe(profile, center, segs=24, rot=None, n=2, sy=1.0):
    """Révolution d'un profil [(rayon, z), ...] autour de Z (bols de casque, chapeaux, disques, perles)."""
    rings = [{"z": z, "a": max(r, 1e-4), "b": max(r, 1e-4) * sy, "n": n} for r, z in profile]
    obj = loft(rings, segs=segs, cap_top=profile[-1][0] > 1e-3, cap_bottom=profile[0][0] > 1e-3)
    _fix_normals(obj)
    m = Matrix.Translation(Vector(center))
    if rot:
        m = m @ rot
    _transform(obj, m)
    return obj

def rot_x(deg):
    return Matrix.Rotation(math.radians(deg), 4, "X")

def rot_y(deg):
    return Matrix.Rotation(math.radians(deg), 4, "Y")

def rot_z(deg):
    return Matrix.Rotation(math.radians(deg), 4, "Z")

def place(obj, mat):
    _transform(obj, mat)
    return obj

def about(center, rot):
    """matrice : rotation autour d'un point"""
    c = Vector(center)
    return Matrix.Translation(c) @ rot @ Matrix.Translation(-c)

# ---------------------------------------------------------------------------
# Pièces de vêtement prêtes à l'emploi (rattachées à une partie du corps)
# ---------------------------------------------------------------------------
def sleeve(part, name, color, mat="Fabric", z0=-0.5, z1=0.5, pad=0.06, flare=0.0, flare_y=None, n=3.2,
           thick=0.05, segs=24, flow=False, front_open=None, bot_drop=0.0, transp=0.0):
    """Manchon autour d'une partie (manche, jambe de pantalon, bandeau, ceinture, brassard).
    z0, z1 : fractions de la hauteur de la partie (-0.5 bas, 0.5 haut) ; flare : élargissement du bas (0.3 = +30 %)."""
    c, s = C(part), S(part)
    rings = []
    steps = 4 if (flare or bot_drop) else 1
    fy = flare if flare_y is None else flare_y
    for i in range(steps + 1):
        f = i / steps  # 0 = bas
        z = c.z + s.z * (z0 + (z1 - z0) * f)
        k = 1 + flare * (1 - f) ** 1.4
        ky = 1 + fy * (1 - f) ** 1.4
        r = {"z": z - bot_drop * (1 - f), "a": (s.x / 2 + pad) * k, "b": (s.y / 2 + pad) * ky, "n": n, "cx": c.x, "cy": c.y}
        rings.append(r)
    arc = None
    if front_open:
        w = front_open
        arc = (-math.pi / 2 + w, 3 * math.pi / 2 - w)
    obj = loft(rings, segs=segs, arc=arc, thick=thick)
    return _register(obj, part, name, color, mat, flow=flow, transp=transp)

def band(part, name, color, z, h=0.08, pad=0.08, mat="Fabric", n=3.4, thick=0.04, transp=0.0):
    s = S(part)
    return sleeve(part, name, color, mat, z0=z - h / 2 / s.z, z1=z + h / 2 / s.z, pad=pad, n=n, thick=thick, transp=transp)

def plate_front(part, name, color, z0, z1, width=0.9, pad=0.08, mat="SmoothPlastic", thick=0.07, back=False, curve=1.0,
                n=3.0, tilt=0.0, flow=False, transp=0.0, segs=12):
    """Plaque courbe épousant l'avant (ou l'arrière) d'une partie : plastron, lame de dô, jambière."""
    c, s = C(part), S(part)
    w = width * math.pi / 2  # demi-ouverture angulaire
    mid = math.pi / 2 if back else -math.pi / 2
    rings = []
    for i, f in enumerate((0.0, 1.0)):
        z = c.z + s.z * (z0 + (z1 - z0) * f)
        lean = tilt * (f - 0.5) * (1 if not back else -1)
        rings.append({"z": z, "a": s.x / 2 + pad, "b": (s.y / 2 + pad) * curve, "n": n, "cx": c.x, "cy": c.y + lean})
    obj = loft(rings, segs=segs, arc=(mid - w, mid + w), thick=thick)
    return _register(obj, part, name, color, mat, flow=flow, transp=transp)

def hanging_panel(part, name, color, x, y, z_top, w, h, mat="Fabric", thick=0.05, flare=0.15, curve=0.12, lean=0.0,
                  yaw=0.0, flow=True, segs_u=6, segs_v=6, ripple=0.0, taper=0.0, notch=0.0, transp=0.0):
    """Panneau qui pend (kusazuri, pans de jupe, tablier, obi darari, noren de cape) ; repère monde.
    x, y : centre du bord haut ; lean : décalage du bas vers l'arrière (+Y) ou l'avant (-Y) ; yaw : rotation (degrés)."""
    def f(u, v):
        # v = 0 en haut, 1 en bas
        width = w * (1 + flare * v) * (1 - taper * v)
        px = (u - 0.5) * width
        py = -curve * (1 - (2 * u - 1) ** 2) + lean * v + ripple * math.sin(u * math.pi * 4) * v
        pz = -h * v
        if notch and v > 0.999:
            pz += notch * abs(math.sin(u * math.pi * 3))
        return (px, py, pz)
    obj = surface(f, segs_u, segs_v, thick=thick)
    m = Matrix.Translation(Vector((x, y, z_top))) @ rot_z(yaw)
    _transform(obj, m)
    return _register(obj, part, name, color, mat, flow=flow, transp=transp)

def ribbon(part, name, color, pts, width=0.18, mat="Fabric", thick=0.035, flow=True, twist=0.0, taper=0.3, transp=0.0, normal=None):
    """Ruban le long d'une polyligne (pans d'écharpe, rubans d'obi, foulard) : largeur perpendiculaire à `normal`."""
    P = [Vector(p) for p in pts]
    nrm = Vector(normal) if normal else Vector((0, -1, 0))
    def f(u, v):
        t = v * (len(P) - 1)
        i = min(int(t), len(P) - 2)
        a = t - i
        p = P[i].lerp(P[i + 1], a)
        tang = (P[i + 1] - P[i]).normalized()
        side = tang.cross(nrm)
        if side.length < 1e-4:
            side = Vector((1, 0, 0))
        side.normalize()
        ang = twist * v
        side = Matrix.Rotation(ang, 3, tang) @ side
        wv = width * (1 - taper * v)
        return tuple(p + side * (u - 0.5) * wv)
    obj = surface(f, 2, max(4, len(P) * 3), thick=thick)
    return _register(obj, part, name, color, mat, flow=flow, transp=transp)

def stud(part, name, color, pos, r=0.06, depth=0.03, mat="Metal", facing=(0, -1, 0)):
    """Petit rivet / bouton / perle posé sur une surface (repère monde)."""
    prof = [(r * 0.7, 0), (r, depth * 0.4), (r * 0.8, depth * 0.85), (0.0001, depth)]
    obj = lathe(prof, (0, 0, 0), segs=12)
    fv = Vector(facing).normalized()
    q = Vector((0, 0, 1)).rotation_difference(fv).to_matrix().to_4x4()
    _transform(obj, Matrix.Translation(Vector(pos)) @ q)
    return _register(obj, part, name, color, mat)

def disc(part, name, color, pos, r, depth=0.04, facing=(0, -1, 0), mat="Metal", ring=0.0, segs=28, transp=0.0):
    """Disque (mon, médaillon, disque solaire) ou anneau si ring > 0 (épaisseur radiale)."""
    if ring:
        pts = []
        for i in range(segs):
            a = 2 * math.pi * i / segs
            pts.append((math.cos(a) * r, math.sin(a) * r, 0))
        obj = tube(pts, ring, sides=8, closed=True, flat=depth / ring if ring else 1)
    else:
        prof = [(r * 0.96, -depth / 2), (r, -depth * 0.2), (r, depth * 0.2), (r * 0.96, depth / 2)]
        obj = lathe(prof, (0, 0, 0), segs=segs)
    fv = Vector(facing).normalized()
    q = Vector((0, 0, 1)).rotation_difference(fv).to_matrix().to_4x4()
    _transform(obj, Matrix.Translation(Vector(pos)) @ q)
    return _register(obj, part, name, color, mat, transp=transp)

def horn(part, name, color, base, direction, length, r0, r1=0.01, curl=(0, 0, 0), mat="SmoothPlastic", segs=8, sides=10, flat=1.0, transp=0.0):
    """Corne / défense / croc / plume rigide : tube effilé qui se courbe (curl = vecteur ajouté progressivement)."""
    b = Vector(base)
    d = Vector(direction).normalized()
    cu = Vector(curl)
    pts, radii = [], []
    for i in range(segs + 1):
        t = i / segs
        pts.append(b + d * length * t + cu * (t * t))
        radii.append(r0 + (r1 - r0) * t)
    obj = tube(pts, radii, sides=sides, flat=flat)
    return _register(obj, part, name, color, mat, transp=transp)

def leaf(part, name, color, base, direction, length, width, normal=(0, -1, 0), bend=0.0, mat="SmoothPlastic", thick=0.025,
         flow=False, transp=0.0, tip=1.0):
    """Feuille / plume / pétale / lame plate (forme en amande)."""
    b = Vector(base)
    d = Vector(direction).normalized()
    nrm = Vector(normal).normalized()
    side = d.cross(nrm).normalized()
    def f(u, v):
        w = width * math.sin(math.pi * min(v, 1.0) ** (0.8 * tip)) * (1 - 0.15 * v)
        p = b + d * length * v + side * (u - 0.5) * w + nrm * bend * (v * v) + nrm * (-0.04) * (1 - (2 * u - 1) ** 2) * width
        return tuple(p)
    obj = surface(f, 4, 8, thick=thick)
    return _register(obj, part, name, color, mat, flow=flow, transp=transp)

def cape(part, name, color, top_z, top_w, length, back_y=0.62, flare=0.5, mat="Fabric", thick=0.05, wave=0.05, curve=0.25,
         flow=True, tatter=0.0, transp=0.0, lean=0.25, x=0.0):
    """Cape dans le dos (rattachée à UpperTorso) : bord haut courbe autour des épaules, bas évasé."""
    def f(u, v):
        w = top_w * (1 + flare * v)
        px = x + (u - 0.5) * w
        py = back_y + curve * (1 - (2 * u - 1) ** 2) * (1 - 0.6 * v) + lean * v + wave * math.sin(u * math.pi * 5) * v
        pz = top_z - length * v
        if tatter and v > 0.85:
            pz += tatter * (0.5 + 0.5 * math.sin(u * 37.0)) * (v - 0.85) / 0.15
        return (px, py, pz)
    obj = surface(f, 10, 10, thick=thick)
    return _register(obj, part, name, color, mat, flow=flow, transp=transp)

# ---------------------------------------------------------------------------
# Export : FBX + manifeste JSON (Part, Offset, Flow, couleur, matériau, taille attendue)
# ---------------------------------------------------------------------------
def b2r(v):
    """vecteur Blender -> Roblox"""
    return [-v.x, v.z, v.y]

def _merge_pieces(o):
    """Fusionne les pièces rigides d'une même partie, couleur et matière en UN maillage (moins de MeshParts dans le jeu,
    moins d'assets) ; les tissus (Flow) restent séparés car chacun flotte autour de son bord haut."""
    groups = {}
    keep = []
    for p in o.pieces:
        if p["flow"]:
            keep.append(p)
            continue
        key = (p["part"], tuple(p["color"]), p["material"], round(p["transparency"], 2))
        groups.setdefault(key, []).append(p)
    for key, plist in groups.items():
        if len(plist) > 1:
            for x in bpy.context.selected_objects:
                x.select_set(False)
            for p in plist:
                p["obj"].select_set(True)
            bpy.context.view_layer.objects.active = plist[0]["obj"]
            bpy.ops.object.join()
        keep.append(plist[0])
    o.pieces = keep

def finish_outfit():
    """Origine de chaque pièce au centre de sa boîte ; calcule Offset / taille dans le repère Roblox."""
    o = CURRENT["outfit"]
    _merge_pieces(o)
    for p in o.pieces:
        obj = p["obj"]
        bpy.context.view_layer.objects.active = obj
        for x in bpy.context.selected_objects:
            x.select_set(False)
        obj.select_set(True)
        bpy.ops.object.origin_set(type="ORIGIN_GEOMETRY", center="BOUNDS")
        dims = obj.dimensions
        p["size"] = [round(dims.x, 4), round(dims.z, 4), round(dims.y, 4)]
        rel = obj.location - C(p["part"])
        p["offset"] = [round(x, 4) for x in b2r(rel)]
        p["tris"] = sum(len(f.vertices) - 2 for f in obj.data.polygons)
    return o

def export_outfit(o, export_dir):
    os.makedirs(export_dir, exist_ok=True)
    for x in bpy.context.selected_objects:
        x.select_set(False)
    for p in o.pieces:
        p["obj"].select_set(True)
    fbx = os.path.join(export_dir, f"{o.item_id}.fbx")
    bpy.ops.export_scene.fbx(filepath=fbx, use_selection=True, object_types={"MESH"}, apply_unit_scale=True,
                             apply_scale_options="FBX_SCALE_ALL", axis_forward="-Z", axis_up="Y",
                             mesh_smooth_type="FACE", use_mesh_modifiers=True, add_leaf_bones=False,
                             bake_space_transform=False, use_custom_props=False)
    manifest = {
        "itemId": o.item_id, "name": o.name, "classId": o.class_id, "rarity": o.rarity,
        "pieces": [{k: v for k, v in p.items() if k != "obj"} for p in o.pieces],
    }
    # manifeste compact : une pièce par ligne (diffs lisibles, fichier léger)
    pieces = manifest.pop("pieces")
    head = json.dumps(manifest, ensure_ascii=False, separators=(",", ":"))[:-1]
    body = ",\n".join(" " + json.dumps(p, ensure_ascii=False, separators=(",", ":")) for p in pieces)
    with open(os.path.join(export_dir, f"{o.item_id}.json"), "w", encoding="utf-8") as fh:
        fh.write(head + ',"pieces":[\n' + body + "\n]}\n")
    return fbx

# ---------------------------------------------------------------------------
# Mannequin de rendu (planche de validation)
# ---------------------------------------------------------------------------
SKIN = rgb("#e8b98f")

def build_mannequin(offset, collection):
    objs = []
    for part, (c, s) in BODY.items():
        if part == "Head":
            obj = lathe([(0.001, -0.6), (0.42, -0.59), (0.56, -0.45), (0.6, -0.2), (0.6, 0.2), (0.56, 0.45), (0.42, 0.59), (0.001, 0.6)],
                        (0, 0, 0), segs=24)
        else:
            obj = rbox((s.x * 0.98, s.y * 0.98, s.z * 0.98), (0, 0, 0), n=4)
        _transform(obj, Matrix.Translation(c + offset))
        obj.data.materials.append(blender_material(SKIN, "SmoothPlastic", 0))
        for f in obj.data.polygons:
            f.use_smooth = True
        for cc in list(obj.users_collection):
            cc.objects.unlink(obj)
        collection.objects.link(obj)
        objs.append(obj)
    # yeux
    hc = C("Head") + offset
    for sxx in (-1, 1):
        e = lathe([(0.001, -0.01), (0.07, 0.0), (0.06, 0.02), (0.001, 0.03)], (0, 0, 0), segs=12)
        _transform(e, Matrix.Translation(hc + Vector((0.2 * sxx, -0.6, 0.1))) @ rot_x(90))
        e.data.materials.append(blender_material((25, 20, 22), "SmoothPlastic", 0))
        for cc in list(e.users_collection):
            cc.objects.unlink(e)
        collection.objects.link(e)
    return objs
