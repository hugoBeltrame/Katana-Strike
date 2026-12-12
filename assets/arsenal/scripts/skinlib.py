"""Bibliothèque de modélisation procédurale pour les skins d'armes Katana Strike.

Conventions (identiques à combat/katanas3d) :
- 1 unité Blender = 1 stud Roblox.
- Origine = point de prise (poignée). L'arme pointe vers +Y (= avant dans Roblox), haut = +Z.
- Chaque skin = un Armature "Rig" (os "Root" à l'origine + os des pièces mobiles) et des maillages
  rigides (chaque maillage suit un seul os, poids 1). Les animations n'utilisent que position et rotation
  (Roblox n'anime pas l'échelle des os).
- Les os pointent tous vers +Y avec un roll nul : leurs axes locaux = axes du monde, pivot = tête de l'os.
"""
import bpy, bmesh, math
from mathutils import Vector, Matrix, Euler

TAU = math.tau

# ---------------------------------------------------------------- géométrie (listes V, F)

def merge(*parts):
    V, F = [], []
    for pv, pf in parts:
        o = len(V)
        V.extend(Vector(v) for v in pv)
        F.extend(tuple(i + o for i in f) for f in pf)
    return V, F


def xf(part, m):
    V, F = part
    return [m @ Vector(v) for v in V], F


def T(x=0, y=0, z=0):
    return Matrix.Translation((x, y, z))


def R(x=0, y=0, z=0):
    """Rotation en degrés (ordre XYZ)."""
    return Euler((math.radians(x), math.radians(y), math.radians(z)), "XYZ").to_matrix().to_4x4()


def S(x=1, y=None, z=None):
    y = x if y is None else y
    z = x if z is None else z
    return Matrix.Diagonal((x, y, z, 1))


def loft(rings, closed=True, cap0=True, cap1=True):
    """Relie des anneaux de même taille. rings = [[(x,y,z),...], ...]."""
    V, F = [], []
    n = len(rings[0])
    for r in rings:
        V.extend(Vector(p) for p in r)
    for k in range(len(rings) - 1):
        a, b = k * n, (k + 1) * n
        for j in range(n if closed else n - 1):
            j2 = (j + 1) % n
            F.append((a + j, a + j2, b + j2, b + j))
    if closed and cap0:
        F.append(tuple(reversed(range(n))))
    if closed and cap1:
        last = (len(rings) - 1) * n
        F.append(tuple(range(last, last + n)))
    return V, F


def circle(r, seg, y=0.0, rz=None, phase=0.0, cx=0.0, cz=0.0):
    rz = r if rz is None else rz
    return [(cx + r * math.cos(phase + TAU * k / seg), y, cz + rz * math.sin(phase + TAU * k / seg)) for k in range(seg)]


def lathe(profile, seg=24, rz_scale=1.0, cap0=True, cap1=True, phase=0.0):
    """Corps de révolution autour de Y. profile = [(rayon, y), ...]. Rayon 0 => pointe."""
    rings = [circle(max(r, 1e-4), seg, y, max(r, 1e-4) * rz_scale, phase) for r, y in profile]
    return loft(rings, True, cap0 and profile[0][0] > 1e-3, cap1 and profile[-1][0] > 1e-3)


def lathe_loop(profile, seg=24):
    """Corps de révolution à profil fermé (anneau épais) : [(r, y), ...] sans répéter le premier point."""
    rings = [circle(r, seg, y) for r, y in profile] + [circle(profile[0][0], seg, profile[0][1])]
    return loft(rings, True, False, False)


def box(sx, sy, sz, c=(0, 0, 0)):
    cx, cy, cz = c
    hx, hy, hz = sx / 2, sy / 2, sz / 2
    V = [(cx + x * hx, cy + y * hy, cz + z * hz) for x in (-1, 1) for y in (-1, 1) for z in (-1, 1)]
    F = [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)]
    return V, F


def sphere(r, c=(0, 0, 0), seg=16, rings=10, sy=1.0, sz=1.0):
    prof = []
    for i in range(rings + 1):
        a = math.pi * i / rings
        prof.append((r * math.sin(a), -r * math.cos(a) * sy))
    V, F = lathe(prof, seg, rz_scale=sz)
    return xf((V, F), T(*c))


def torus(R_, r, seg=40, seg2=10, c=(0, 0, 0), axis="Y", arc=1.0, rz=None):
    """Tore dans le plan XZ (axe Y) par défaut. arc<1 => portion de tore (ouverte)."""
    rz = r if rz is None else rz
    rings = []
    n = seg if arc >= 1 else seg + 1
    for i in range(n):
        a = TAU * arc * i / seg
        ca, sa = math.cos(a), math.sin(a)
        ring = []
        for j in range(seg2):
            b = TAU * j / seg2
            rr = R_ + r * math.cos(b)
            ring.append((rr * ca, rz * math.sin(b), rr * sa))
        rings.append(ring)
    V, F = [], []
    for rg in rings:
        V.extend(Vector(p) for p in rg)
    for i in range(n if arc >= 1 else n - 1):
        i2 = (i + 1) % n
        for j in range(seg2):
            j2 = (j + 1) % seg2
            F.append((i * seg2 + j, i * seg2 + j2, i2 * seg2 + j2, i2 * seg2 + j))
    if arc < 1:
        F.append(tuple(reversed(range(seg2))))
        F.append(tuple(range((n - 1) * seg2, n * seg2)))
    m = {"Y": Matrix.Identity(4), "Z": R(90, 0, 0), "X": R(0, 0, 90)}[axis]
    return xf((V, F), T(*c) @ m)


def frames(path, up=(0, 0, 1)):
    """Repères (tangente, normale, binormale) par transport parallèle le long d'un chemin."""
    P = [Vector(p) for p in path]
    n = len(P)
    tans = []
    for i in range(n):
        a = P[max(i - 1, 0)]
        b = P[min(i + 1, n - 1)]
        tans.append((b - a).normalized())
    u = Vector(up)
    if abs(u.dot(tans[0])) > 0.95:
        u = Vector((1, 0, 0))
    nrm = (u - tans[0] * u.dot(tans[0])).normalized()
    out = []
    for i in range(n):
        t = tans[i]
        nrm = (nrm - t * nrm.dot(t)).normalized()
        out.append((t, nrm, t.cross(nrm)))
    return P, out


def sweep(path, radius, seg=10, up=(0, 0, 1), rscale=(1.0, 1.0), cap0=True, cap1=True, twist=0.0):
    """Tube le long d'un chemin. radius = float, liste, ou fonction t->r. rscale = (normale, binormale)."""
    P, fr = frames(path, up)
    n = len(P)
    rings = []
    for i in range(n):
        t = i / (n - 1)
        r = radius(t) if callable(radius) else (radius[i] if isinstance(radius, (list, tuple)) else radius)
        r = max(r, 1e-4)
        _, nn, bb = fr[i]
        ring = []
        for k in range(seg):
            a = TAU * k / seg + twist * t
            ring.append(P[i] + nn * (math.cos(a) * r * rscale[0]) + bb * (math.sin(a) * r * rscale[1]))
        rings.append(ring)
    return loft(rings, True, cap0, cap1)


def offset_poly(poly, d):
    """Décale un polygone 2D (sens anti-horaire) vers l'intérieur de d (onglets limités)."""
    n = len(poly)
    out = []
    for i in range(n):
        p0, p1, p2 = Vector(poly[i - 1]), Vector(poly[i]), Vector(poly[(i + 1) % n])
        e1 = (p1 - p0).normalized()
        e2 = (p2 - p1).normalized()
        n1 = Vector((-e1.y, e1.x))
        n2 = Vector((-e2.y, e2.x))
        bis = n1 + n2
        if bis.length < 1e-6:
            bis = n1
        bis.normalize()
        c = max(bis.dot(n1), 0.35)
        out.append(p1 + bis * (d / c))
    return out


def area2(poly):
    return sum(poly[i - 1][0] * poly[i][1] - poly[i][0] * poly[i - 1][1] for i in range(len(poly))) / 2


def plate(poly, thick, bevel=None, plane="XY", z=0.0):
    """Plaque biseautée : contour tranchant (épaisseur ~0) et plat central d'épaisseur 'thick'.
    poly : points 2D (u,v). plane : 'XY' (normale Z), 'YZ' (normale X), 'XZ' (normale Y)."""
    poly = [tuple(p) for p in poly]
    if area2(poly) < 0:
        poly = poly[::-1]
    bevel = thick * 2.2 if bevel is None else bevel
    inner = offset_poly(poly, bevel) if bevel > 0 else [Vector(p) for p in poly]
    n = len(poly)
    edge_h = thick * 0.12
    V = []
    V += [(u, v, edge_h) for u, v in poly]
    V += [(u, v, -edge_h) for u, v in poly]
    V += [(p.x, p.y, thick) for p in inner]
    V += [(p.x, p.y, -thick) for p in inner]
    F = []
    for i in range(n):
        j = (i + 1) % n
        F.append((i, j, 2 * n + j, 2 * n + i))          # biseau haut
        F.append((n + j, n + i, 3 * n + i, 3 * n + j))  # biseau bas
        F.append((n + i, n + j, j, i))                  # liseré
    F.append(tuple(range(2 * n, 3 * n)))
    F.append(tuple(reversed(range(3 * n, 4 * n))))
    return _plane((V, F), plane, z)


def plate2(sideA, sideB, thick, plane="XY", z=0.0, edge=0.004):
    """Lame à section losange entre deux bords (listes 2D de même longueur, du pied vers la pointe)."""
    rings = []
    for (ax, ay), (bx, by) in zip(sideA, sideB):
        mx, my = (ax + bx) / 2, (ay + by) / 2
        rings.append([(ax, ay, edge), (mx, my, thick), (bx, by, edge), (bx, by, -edge), (mx, my, -thick), (ax, ay, -edge)])
    V, F = loft(rings)
    return _plane((V, F), plane, z)


def split_loop(pts):
    """Sépare un contour 'aller (bord A) puis retour (bord B)' en deux bords de même longueur."""
    n = len(pts) // 2
    A = pts[:n]
    B = list(reversed(pts[len(pts) - n:]))
    return A, B


def slab(poly, thick, plane="XY", z=0.0):
    """Plaque à bords droits (prisme)."""
    poly = [tuple(p) for p in poly]
    if area2(poly) < 0:
        poly = poly[::-1]
    n = len(poly)
    V = [(u, v, thick / 2) for u, v in poly] + [(u, v, -thick / 2) for u, v in poly]
    F = [tuple(range(n)), tuple(reversed(range(n, 2 * n)))]
    for i in range(n):
        j = (i + 1) % n
        F.append((n + i, n + j, j, i))
    return _plane((V, F), plane, z)


def _plane(part, plane, z):
    V, F = part
    if plane == "XY":
        V = [(u, v, w + z) for u, v, w in V]
    elif plane == "YZ":
        V = [(w + z, u, v) for u, v, w in V]
    elif plane == "XZ":
        V = [(u, w + z, v) for u, v, w in V]
    return [Vector(v) for v in V], F


def ring2d(r_out, r_in, seg, a0=0.0, a1=TAU, cx=0.0, cy=0.0):
    """Polygone 2D d'un anneau partiel (a1-a0 < TAU) pour plate/slab."""
    pts = []
    for k in range(seg + 1):
        a = a0 + (a1 - a0) * k / seg
        pts.append((cx + r_out * math.cos(a), cy + r_out * math.sin(a)))
    for k in range(seg, -1, -1):
        a = a0 + (a1 - a0) * k / seg
        pts.append((cx + r_in * math.cos(a), cy + r_in * math.sin(a)))
    return pts


def disc_ring(r_out, r_in, thick, seg=48, plane="XY"):
    """Anneau plat fermé (rondelle)."""
    V, F = [], []
    for z in (thick / 2, -thick / 2):
        for r in (r_out, r_in):
            V.extend(Vector((r * math.cos(TAU * k / seg), r * math.sin(TAU * k / seg), z)) for k in range(seg))
    # 0: haut ext, 1: haut int, 2: bas ext, 3: bas int
    def idx(layer, k):
        return layer * seg + (k % seg)
    for k in range(seg):
        F.append((idx(0, k), idx(0, k + 1), idx(1, k + 1), idx(1, k)))
        F.append((idx(2, k + 1), idx(2, k), idx(3, k), idx(3, k + 1)))
        F.append((idx(2, k), idx(2, k + 1), idx(0, k + 1), idx(0, k)))
        F.append((idx(1, k), idx(1, k + 1), idx(3, k + 1), idx(3, k)))
    return _plane((V, F), plane, 0)


def star2d(n, r_out, r_in, phase=0.0, sharp=None):
    pts = []
    for k in range(2 * n):
        r = r_out if k % 2 == 0 else r_in
        a = phase + math.pi * k / n
        pts.append((r * math.cos(a), r * math.sin(a)))
    return pts


def spike(base_r, length, seg=8, base=(0, 0, 0), direction=(0, 1, 0), bend=0.0, bend_axis=(1, 0, 0), steps=6):
    """Corne / épine conique éventuellement courbée."""
    d = Vector(direction).normalized()
    ax = Vector(bend_axis).normalized()
    path = []
    pos = Vector(base)
    step = length / steps
    for i in range(steps + 1):
        path.append(pos.copy())
        rot = Matrix.Rotation(bend / steps, 3, ax)
        d = (rot @ d).normalized()
        pos = pos + d * step
    return sweep(path, lambda t: base_r * (1 - t) + 0.002, seg, up=tuple(ax), cap1=False)


def flame(height, width, base=(0, 0, 0), lean=0.0, curl=0.6, seg=8, phase=0.0, axis=(0, 0, 1)):
    """Langue de flamme : tube effilé ondulé."""
    path = []
    steps = 10
    up = Vector(axis).normalized()
    side = up.orthogonal().normalized()
    other = up.cross(side)
    for i in range(steps + 1):
        t = i / steps
        off = side * (math.sin(phase + t * math.pi * 1.4) * width * curl * t) + other * (lean * t * t)
        path.append(Vector(base) + up * (height * t) + off)
    return sweep(path, lambda t: width * (math.sin(math.pi * (0.15 + 0.85 * t)) ** 0.8) * (1 - t) + 0.003, seg,
                 up=tuple(side), rscale=(1.0, 0.55), cap1=False)


def orient(part):
    """Oriente les faces d'une pièce fermée vers l'extérieur (volume signé positif)."""
    V, F = part
    vol = 0.0
    for f in F:
        a = Vector(V[f[0]])
        for i in range(1, len(f) - 1):
            vol += a.dot(Vector(V[f[i]]).cross(Vector(V[f[i + 1]])))
    if vol < 0:
        F = [tuple(reversed(f)) for f in F]
    return V, F


# ---------------------------------------------------------------- matériaux

def mat(name, color, metal=0.0, rough=0.5, emit=0.0, alpha=1.0):
    m = bpy.data.materials.get(name)
    if m:
        return m
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    b = m.node_tree.nodes.get("Principled BSDF")
    b.inputs["Base Color"].default_value = (*color, 1)
    b.inputs["Metallic"].default_value = metal
    b.inputs["Roughness"].default_value = rough
    if emit > 0:
        b.inputs["Emission Color"].default_value = (*color, 1)
        b.inputs["Emission Strength"].default_value = emit
    if alpha < 1:
        b.inputs["Alpha"].default_value = alpha
    m.diffuse_color = (*color, 1)
    m.use_backface_culling = False
    return m


# ---------------------------------------------------------------- skin = rig + pièces + animations

FPS = 30


class Skin:
    def __init__(self, meta):
        self.meta = meta
        self.id = meta["ItemId"]
        self.bones = {"Root": ((0, 0, 0), None)}
        self.parts = {}  # (bone, matkey) -> [parts]
        self.mats = {}
        self.names = {}  # (bone, matkey) -> nom d'objet
        self.anims = {}

    # --- définition
    def material(self, key, color, metal=0.0, rough=0.5, emit=0.0, neon=False):
        suffix = "_Neon" if neon or emit >= 2 else ""
        self.mats[key] = mat(f"{self.id}.{key}{suffix}", color, metal, rough, emit)

    def bone(self, name, head, parent="Root"):
        self.bones[name] = (tuple(head), parent)

    def add(self, part, matkey, bone="Root", name=None):
        part = orient(part)
        k = (bone, matkey)
        self.parts.setdefault(k, []).append(part)
        if name:
            self.names[k] = name

    # --- construction
    def build(self, coll):
        rig_data = bpy.data.armatures.new(f"{self.id}.RigData")
        rig = bpy.data.objects.new(f"{self.id}.Rig", rig_data)
        coll.objects.link(rig)
        rig.show_in_front = True
        vl = bpy.context.view_layer
        for o in vl.objects:
            o.select_set(False)
        vl.objects.active = rig
        bpy.ops.object.mode_set(mode="EDIT")
        eb = {}
        for name, (head, parent) in self.bones.items():
            b = rig_data.edit_bones.new(name)
            b.head = head
            b.tail = (head[0], head[1] + (0.3 if name == "Root" else 0.12), head[2])
            b.roll = 0
            eb[name] = b
        for name, (head, parent) in self.bones.items():
            if parent:
                eb[name].parent = eb[parent]
                eb[name].use_connect = False
        bpy.ops.object.mode_set(mode="OBJECT")
        for pb in rig.pose.bones:
            pb.rotation_mode = "XYZ"
        self.rig = rig
        self.objects = []
        used = set()
        for (bone, mk), plist in self.parts.items():
            V, F = merge(*plist)
            nm = self.names.get((bone, mk)) or (bone if mk == "_" else f"{bone}_{mk}")
            base = nm
            i = 2
            while nm in used:
                nm = f"{base}{i}"
                i += 1
            used.add(nm)
            me = bpy.data.meshes.new(f"{self.id}.{nm}")
            bm = bmesh.new()
            vs = [bm.verts.new(v) for v in V]
            for f in F:
                try:
                    bm.faces.new([vs[i] for i in f])
                except ValueError:
                    pass
            bmesh.ops.triangulate(bm, faces=bm.faces, quad_method="BEAUTY", ngon_method="EAR_CLIP")
            bm.to_mesh(me)
            bm.free()
            mkey = mk if mk in self.mats else list(self.mats)[0]
            me.materials.append(self.mats[mkey])
            o = bpy.data.objects.new(f"{self.id}.{nm}", me)
            o["part"] = nm
            o["bone"] = bone
            coll.objects.link(o)
            o.parent = rig
            vg = o.vertex_groups.new(name=bone)
            vg.add(list(range(len(me.vertices))), 1.0, "REPLACE")
            md = o.modifiers.new("Rig", "ARMATURE")
            md.object = rig
            self.objects.append(o)
        rig["ItemId"] = self.id
        for k, v in self.meta.items():
            if isinstance(v, (str, int, float)):
                rig[k] = v
        return rig

    # --- animation
    def anim(self, name, length, keys, loop=False):
        """keys = {bone: [(frame, loc(x,y,z)|None, rot(deg x,y,z)|None, 'LINEAR'|None), ...]}"""
        rig = self.rig
        act = bpy.data.actions.new(f"{self.id}_{name}")
        act.use_fake_user = True
        if rig.animation_data is None:
            rig.animation_data_create()
        rig.animation_data.action = act
        prefs = bpy.context.preferences.edit
        for bone, ks in keys.items():
            pb = rig.pose.bones[bone]
            # valeurs repos aux bornes si absentes
            for k in ks:
                f, loc, rot = k[0], k[1], k[2]
                interp = k[3] if len(k) > 3 else None
                prefs.keyframe_new_interpolation_type = interp or "BEZIER"
                if loc is not None:
                    pb.location = loc
                    pb.keyframe_insert("location", frame=f)
                if rot is not None:
                    pb.rotation_euler = tuple(math.radians(a) for a in rot)
                    pb.keyframe_insert("rotation_euler", frame=f)
        prefs.keyframe_new_interpolation_type = "BEZIER"
        act.frame_range = (0, length)
        act.use_frame_range = True
        act["loop"] = bool(loop)
        # rangement NLA (une piste muette par animation, pour garder tout dans le .blend)
        tr = rig.animation_data.nla_tracks.new()
        tr.name = name
        st = tr.strips.new(name, 0, act)
        tr.mute = True
        rig.animation_data.action = None
        for pb in rig.pose.bones:
            pb.location = (0, 0, 0)
            pb.rotation_euler = (0, 0, 0)
        self.anims[name] = dict(action=act.name, frames=length, fps=FPS, loop=bool(loop),
                                seconds=round(length / FPS, 2))
        return act


def osc(bone_keys, length, n, fn):
    """Échantillonne fn(t) -> (loc, rot) sur n+1 clés régulières (boucle propre si fn(0)==fn(1))."""
    out = []
    for i in range(n + 1):
        f = round(length * i / n)
        loc, rot = fn(i / n)
        out.append((f, loc, rot))
    return out


def spin_keys(length, axis, turns=1.0, base=(0, 0, 0), n=4, loc=None):
    """Rotation continue linéaire (boucle) autour d'un axe ('X','Y','Z')."""
    i_ax = "XYZ".index(axis)
    out = []
    for i in range(n + 1):
        r = list(base)
        r[i_ax] += 360 * turns * i / n
        out.append((round(length * i / n), loc, tuple(r), "LINEAR"))
    return out
