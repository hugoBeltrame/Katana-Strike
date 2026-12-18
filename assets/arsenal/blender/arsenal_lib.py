# arsenal_lib.py — ARSENAL-001 : briques Blender pour les armes des 4 classes (bpy 5.3, lancé par build_arsenal.py).
# Conventions (mêmes que COS-004, voir assets/skins-armes/README.md) :
#   1 unité Blender = 1 stud ; ORIGINE = point de prise ; l'arme pointe vers +Y (avant) ; +Z = haut ; +X = droite.
#   Katana : tranchant vers le bas (-Z), poignée centrée sur l'origine. Shuriken / kunaï : objet à plat (plan XY), pointe
#   vers +Y. Éventail : rivet à l'origine, ouvert à plat (plan XY) vers +Y. Sarbacane : origine = main arrière, bouche vers +Y.
# Chaque pièce porte une matière (clé courte) ; à l'export les pièces d'une même matière sont fusionnées (1 MeshPart par
# matière) et la poignée reste à part (« Grip »). Le manifeste JSON donne, pour chaque MeshPart, centre / taille dans le
# repère Roblox de l'arme (avant = -Z, haut = +Y) + couleur / matière / Neon : l'importeur Studio ne devine rien.
import bpy, bmesh, math, json, os
from mathutils import Vector, Matrix

# ---------------------------------------------------------------- matières
# m = matière Roblox (Metal, Wood, Fabric, SmoothPlastic, Neon, Glass, Marble, Slate, Foil, Leather...)
PALETTE = {}


def mat(key, rgb, material="SmoothPlastic", alpha=0.0):
    """Déclare une matière de l'arme courante (rgb 0-255)."""
    PALETTE[key] = {"c": list(rgb), "m": material, "t": alpha}
    return key


def blender_material(key):
    m = bpy.data.materials.get("KS_" + key)
    if m:
        return m
    p = PALETTE[key]
    m = bpy.data.materials.new("KS_" + key)
    m.use_nodes = True
    # par type (le nom du nœud est traduit quand l'interface de Blender est en français)
    bsdf = next((n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED"), None)
    if bsdf is None:
        bsdf = m.node_tree.nodes.new("ShaderNodeBsdfPrincipled")
        out = next((n for n in m.node_tree.nodes if n.type == "OUTPUT_MATERIAL"), None) or m.node_tree.nodes.new("ShaderNodeOutputMaterial")
        m.node_tree.links.new(bsdf.outputs[0], out.inputs[0])
    col = [c / 255 for c in p["c"]] + [1]

    def inp(ident):  # par identifiant (les noms affichés peuvent être traduits)
        return next(i for i in bsdf.inputs if i.identifier == ident)

    inp("Base Color").default_value = col
    if p["m"] in ("Metal", "Foil"):
        inp("Metallic").default_value = 0.85
        inp("Roughness").default_value = 0.3
    else:
        inp("Roughness").default_value = 0.6
    if p["m"] == "Neon":
        inp("Emission Color").default_value = col
        inp("Emission Strength").default_value = 1.3
    return m


PIECES = []  # (obj, matkey, isGrip)


def _finish(obj, key, grip=False):
    bpy.ops.object.select_all(action="DESELECT")
    obj.select_set(True)
    bpy.context.view_layer.objects.active = obj
    bpy.ops.object.transform_apply(location=False, rotation=True, scale=True)
    obj.data.materials.clear()
    obj.data.materials.append(blender_material(key))
    PIECES.append((obj, key, grip))
    return obj


def reset():
    PIECES.clear()
    PALETTE.clear()
    for o in list(bpy.data.objects):
        bpy.data.objects.remove(o, do_unlink=True)
    for m in list(bpy.data.meshes):
        bpy.data.meshes.remove(m)
    for m in list(bpy.data.materials):
        bpy.data.materials.remove(m)


def _mesh_obj(name, verts, faces):
    me = bpy.data.meshes.new(name)
    me.from_pydata([tuple(v) for v in verts], [], faces)
    me.validate()
    me.update()
    o = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(o)
    return o


# ---------------------------------------------------------------- primitives
def box(key, size, loc=(0, 0, 0), rot=(0, 0, 0), bevel=0.0, grip=False):
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc, rotation=[math.radians(a) for a in rot])
    o = bpy.context.active_object
    o.scale = size
    if bevel > 0:
        bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
        mod = o.modifiers.new("b", "BEVEL")
        mod.width = bevel
        mod.segments = 2
        bpy.ops.object.modifier_apply(modifier="b")
    return _finish(o, key, grip)


def cyl(key, r, length, loc=(0, 0, 0), axis="Y", seg=16, r2=None, rot=None, grip=False):
    """Cylindre (ou cône si r2) le long d'un axe, centré sur loc."""
    if r2 is None:
        bpy.ops.mesh.primitive_cylinder_add(vertices=seg, radius=r, depth=length, location=loc)
    else:
        bpy.ops.mesh.primitive_cone_add(vertices=seg, radius1=r, radius2=r2, depth=length, location=loc)
    o = bpy.context.active_object
    if rot is not None:
        o.rotation_euler = [math.radians(a) for a in rot]
    elif axis == "Y":
        o.rotation_euler = (math.radians(-90), 0, 0)  # +Z du cylindre -> +Y
    elif axis == "X":
        o.rotation_euler = (0, math.radians(90), 0)
    return _finish(o, key, grip)


def sphere(key, r, loc=(0, 0, 0), scale=(1, 1, 1), seg=16):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=seg, ring_count=max(6, seg // 2), radius=r, location=loc)
    o = bpy.context.active_object
    o.scale = scale
    return _finish(o, key)


def torus(key, R, r, loc=(0, 0, 0), axis="Y", seg=24, mseg=8, rot=None):
    bpy.ops.mesh.primitive_torus_add(major_radius=R, minor_radius=r, major_segments=seg, minor_segments=mseg, location=loc)
    o = bpy.context.active_object
    if rot is not None:
        o.rotation_euler = [math.radians(a) for a in rot]
    elif axis == "Y":
        o.rotation_euler = (math.radians(90), 0, 0)  # anneau autour de l'axe Y
    elif axis == "X":
        o.rotation_euler = (0, math.radians(90), 0)
    return _finish(o, key)


def ico(key, r, loc=(0, 0, 0), scale=(1, 1, 1), sub=1, rot=(0, 0, 0)):
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=sub, radius=r, location=loc)
    o = bpy.context.active_object
    o.scale = scale
    o.rotation_euler = [math.radians(a) for a in rot]
    return _finish(o, key)


def prism(key, outline, thick, loc=(0, 0, 0), plane="XY", edge=0.0, rot=(0, 0, 0)):
    """Plaque à partir d'un contour 2D (liste (u, v)) ; plane XY (à plat) ou YZ (vertical, épaisseur en X).
    edge > 0 : bord affûté (le contour extérieur est ramené à épaisseur 0 sur une bande de largeur `edge`)."""
    n = len(outline)
    cx = sum(p[0] for p in outline) / n
    cy = sum(p[1] for p in outline) / n
    verts, faces = [], []
    h = thick / 2

    def P(u, v, w):
        if plane == "XY":
            return Vector((u, v, w))
        return Vector((w, u, v))  # YZ : u -> Y, v -> Z, épaisseur en X

    if edge <= 0:
        for (u, v) in outline:
            verts.append(P(u, v, h))
        for (u, v) in outline:
            verts.append(P(u, v, -h))
        faces.append(list(range(n)))
        faces.append(list(range(2 * n - 1, n - 1, -1)))
        for i in range(n):
            j = (i + 1) % n
            faces.append([i, j, n + j, n + i])
    else:
        inner = []
        for (u, v) in outline:
            du, dv = u - cx, v - cy
            L = math.hypot(du, dv) or 1
            k = max(0.0, (L - edge) / L)
            inner.append((cx + du * k, cy + dv * k))
        for (u, v) in outline:
            verts.append(P(u, v, 0))  # bord
        for (u, v) in inner:
            verts.append(P(u, v, h))
        for (u, v) in inner:
            verts.append(P(u, v, -h))
        faces.append(list(range(n, 2 * n)))
        faces.append(list(range(3 * n - 1, 2 * n - 1, -1)))
        for i in range(n):
            j = (i + 1) % n
            faces.append([i, j, n + j, n + i])
            faces.append([2 * n + i, 2 * n + j, j, i])
    o = _mesh_obj(key, verts, faces)
    o.location = loc
    o.rotation_euler = [math.radians(a) for a in rot]
    return _finish(o, key)


def blade(key, length, width, thick, start=0.0, sori=0.0, tip=0.18, edge_down=True, taper=0.75, steps=24,
          ridge=0.62, back_tip=0.0, loc=(0, 0, 0), flat=False, double=False):
    """Lame le long de +Y à partir de y=start (vertical : plat en X). sori = courbure (montée du dos au bout).
    double = lame à deux tranchants (kunaï, ken, tanto à double fil) ; flat = posée à plat (plan XY, pour les lames
    lancées du Ninja)."""
    verts, faces = [], []
    sec = []
    for i in range(steps + 1):
        t = i / steps
        y = start + t * length
        w = width * (1 - (1 - taper) * t)
        if t > 1 - tip:  # pointe (kissaki)
            k = (t - (1 - tip)) / tip
            w *= max(0.0, 1 - k ** 1.6)
        zc = sori * t * t
        if double:
            top, bot = zc + w / 2, zc - w / 2
        else:
            top, bot = (zc, zc - w) if edge_down else (zc + w, zc)
        th = thick * (1 - 0.6 * t) / 2
        if double:
            ring = [(0, y, top), (th, y, zc), (0, y, bot), (-th, y, zc)]
        else:
            zr = top + (bot - top) * ridge
            ring = [(th, y, top), (th * 0.95, y, zr), (0, y, bot), (-th * 0.95, y, zr), (-th, y, top)]
        sec.append(ring)
    m = len(sec[0])
    for ring in sec:
        verts.extend(ring)
    for i in range(steps):
        a, b = i * m, (i + 1) * m
        for j in range(m):
            k = (j + 1) % m
            faces.append([a + j, a + k, b + k, b + j])
    faces.append(list(range(m - 1, -1, -1)))
    faces.append([steps * m + j for j in range(m)])
    if flat:  # plan XY : on tourne la section (Z -> X)
        verts = [(z, y, x) for (x, y, z) in verts]
    o = _mesh_obj(key, verts, faces)
    o.location = loc
    return _finish(o, key)


def star(key, points, r_out, r_in, thick, loc=(0, 0, 0), hole=0.0, twist=0.0, rot=(0, 0, 0)):
    """Étoile de shuriken à plat (plan XY), une pointe vers +Y, bords affûtés, moyeu épais."""
    outline = []
    for i in range(points * 2):
        a = math.pi / 2 + i * math.pi / points + (twist if i % 2 else 0)
        r = r_out if i % 2 == 0 else r_in
        outline.append((r * math.cos(a), r * math.sin(a)))
    o = prism(key, outline, thick, loc=loc, plane="XY", edge=min(r_in * 0.8, r_out * 0.35), rot=rot)
    return o


def sector(key, r1, r2, a0, a1, thick=0.02, seg=24, pleats=0, pleat_h=0.02, loc=(0, 0, 0)):
    """Feuille d'éventail : anneau entre r1 et r2, angles a0..a1 (degrés, 0 = +Y, positif vers +X), plis optionnels."""
    verts, faces = [], []
    for i in range(seg + 1):
        a = math.radians(a0 + (a1 - a0) * i / seg)
        z = (pleat_h if (i % 2) else -pleat_h) if pleats else 0.0
        s, c = math.sin(a), math.cos(a)
        verts.append((r1 * s, r1 * c, z + thick / 2))
        verts.append((r2 * s, r2 * c, z + thick / 2))
        verts.append((r1 * s, r1 * c, z - thick / 2))
        verts.append((r2 * s, r2 * c, z - thick / 2))
    for i in range(seg):
        a, b = i * 4, (i + 1) * 4
        faces += [[a, a + 1, b + 1, b], [a + 2, b + 2, b + 3, a + 3], [a, b, b + 2, a + 2], [a + 1, a + 3, b + 3, b + 1]]
    faces += [[0, 2, 3, 1], [seg * 4, seg * 4 + 1, seg * 4 + 3, seg * 4 + 2]]
    o = _mesh_obj(key, verts, faces)
    o.location = loc
    return _finish(o, key)


def rib(key, length, width, thick, angle, r0=0.0, loc_z=0.0, taper=0.6):
    """Baleine d'éventail : du rivet vers l'extérieur, angle en degrés (0 = +Y)."""
    a = math.radians(angle)
    outline = [(-width / 2, r0), (width / 2, r0), (width * taper / 2, r0 + length), (-width * taper / 2, r0 + length)]
    o = prism(key, outline, thick, loc=(0, 0, loc_z), plane="XY", rot=(0, 0, -angle))
    return o


def wrap(key, y0, y1, r, count, loc_z=0.0, size=0.05):
    """Losanges du tressage (ito-maki) sur une poignée le long de Y."""
    for i in range(count):
        y = y0 + (y1 - y0) * (i + 0.5) / count
        for side in (1, -1):
            box(key, (size * 0.6, size, size), loc=(side * r, y, loc_z), rot=(0, 0, 45))
            box(key, (size, size * 0.6, size), loc=(0, y, loc_z + side * r), rot=(45, 0, 0))


def ring_array(fn, count, radius, y=0.0, axis="Y", start=0.0):
    """Appelle fn(pos, angle_deg) pour count positions sur un cercle autour de l'axe."""
    for i in range(count):
        a = start + i * 360 / count
        r = math.radians(a)
        if axis == "Y":
            pos = (radius * math.sin(r), y, radius * math.cos(r))
        else:  # Z (plan XY)
            pos = (radius * math.sin(r), radius * math.cos(r), y)
        fn(pos, a)


# ---------------------------------------------------------------- export
def _bounds(objs):
    mn = Vector((1e9, 1e9, 1e9))
    mx = -mn
    for o in objs:
        for v in o.data.vertices:
            w = o.matrix_world @ v.co
            mn = Vector(map(min, mn, w))
            mx = Vector(map(max, mx, w))
    return mn, mx


def to_rbx(v):
    """Repère Blender de l'arme (X droite, Y avant, Z haut) -> repère Roblox de la Handle (X droite, Y haut, -Z avant)."""
    return [round(v.x, 4), round(v.z, 4), round(-v.y, 4)]


def export(meta, out_dir):
    """Fusionne par matière, centre chaque pièce sur sa boîte, exporte <ItemId>.fbx + <ItemId>.json."""
    os.makedirs(out_dir, exist_ok=True)
    groups = {}
    for o, key, grip in PIECES:
        groups.setdefault(("Grip" if grip else key), []).append((o, key))
    final = []
    for name, lst in groups.items():
        bpy.ops.object.select_all(action="DESELECT")
        for o, _ in lst:
            o.select_set(True)
        bpy.context.view_layer.objects.active = lst[0][0]
        if len(lst) > 1:
            bpy.ops.object.join()
        o = bpy.context.active_object
        o.name = name
        o.data.name = name
        mn, mx = _bounds([o])
        c = (mn + mx) / 2
        o.data.transform(Matrix.Translation(-c))
        o.location = c
        bpy.context.view_layer.update()
        final.append((o, lst[0][1], mn, mx))
    tris = 0
    pieces = []
    for o, key, mn, mx in final:
        me = o.data
        tris += sum(len(p.vertices) - 2 for p in me.polygons)
        p = PALETTE[key]
        size = mx - mn
        pieces.append({"n": o.name, "k": key, "c": p["c"], "m": p["m"], "t": p["t"],
                       "pos": to_rbx((mn + mx) / 2), "size": [round(size.x, 4), round(size.z, 4), round(size.y, 4)]})
    lo = [min(p["pos"][i] - p["size"][i] / 2 for p in pieces) for i in range(3)]
    hi = [max(p["pos"][i] + p["size"][i] / 2 for p in pieces) for i in range(3)]
    meta = dict(meta)
    meta.update({"pieces": pieces, "tris": tris, "boxMin": [round(v, 3) for v in lo], "boxMax": [round(v, 3) for v in hi]})
    item = meta["itemId"]
    bpy.ops.object.select_all(action="DESELECT")
    for f in final:
        f[0].select_set(True)
    bpy.ops.export_scene.fbx(filepath=os.path.join(out_dir, item + ".fbx"), use_selection=True, apply_unit_scale=True,
                             apply_scale_options="FBX_SCALE_ALL", axis_forward="-Z", axis_up="Y", object_types={"MESH"},
                             mesh_smooth_type="FACE", add_leaf_bones=False, bake_anim=False)
    with open(os.path.join(out_dir, item + ".json"), "w") as f:
        json.dump(meta, f, ensure_ascii=False, separators=(",", ":"))
    return meta


# ---------------------------------------------------------------- Divin (D-048 : blanc nacré et or)
DIVIN_NACRE = (250, 246, 236)
DIVIN_OR = (246, 210, 120)
DIVIN_LUMIERE = (255, 244, 214)


def divine_mats():
    mat("nacre", DIVIN_NACRE, "SmoothPlastic")
    mat("or_divin", DIVIN_OR, "Metal")
    mat("lumiere", DIVIN_LUMIERE, "Neon")


def halo(key, center, r, axis="Y", rays=0, ray_key=None, ray_len=0.12):
    """Auréole (anneau) + rayons, autour d'un axe."""
    torus(key, r, r * 0.07, loc=center, axis=axis, seg=40, mseg=6)
    for i in range(rays):
        a = math.radians(i * 360 / rays)
        if axis == "Y":
            p = (center[0] + (r + ray_len / 2) * math.sin(a), center[1], center[2] + (r + ray_len / 2) * math.cos(a))
            box(ray_key or key, (0.015, 0.015, ray_len), loc=p, rot=(-math.degrees(a), 0, 0) if False else (0, math.degrees(a), 0))
        else:
            p = (center[0] + (r + ray_len / 2) * math.sin(a), center[1] + (r + ray_len / 2) * math.cos(a), center[2])
            box(ray_key or key, (0.015, ray_len, 0.015), loc=p, rot=(0, 0, -math.degrees(a)))


def render_icon(path, size=512):
    """Icône de l'arme courante (avant export), fond transparent, vue 3/4 orthographique."""
    sc = bpy.context.scene
    engines = [e.identifier for e in bpy.types.RenderSettings.bl_rna.properties["engine"].enum_items]
    sc.render.engine = "BLENDER_EEVEE_NEXT" if "BLENDER_EEVEE_NEXT" in engines else "BLENDER_EEVEE"
    sc.render.resolution_x = sc.render.resolution_y = size
    sc.render.film_transparent = True
    objs = [p[0] for p in PIECES]
    mn, mx = _bounds(objs)
    c = (mn + mx) / 2
    span = max(mx - mn)
    cam = bpy.data.objects.new("KS_cam", bpy.data.cameras.new("KS_cam"))
    sc.collection.objects.link(cam)
    cam.data.type = "ORTHO"
    cam.data.ortho_scale = span * 1.1
    cam.location = c + Vector((0.55, -0.6, 0.65)).normalized() * span * 3
    cam.rotation_euler = (c - cam.location).to_track_quat("-Z", "Y").to_euler()
    sc.camera = cam
    lights = []
    for d, e in (((1, -1, 2), 4.0), ((-2, 1, 1), 2.0)):
        lo = bpy.data.objects.new("KS_sun", bpy.data.lights.new("KS_sun", "SUN"))
        lo.data.energy = e
        lo.rotation_euler = (-Vector(d)).to_track_quat("-Z", "Y").to_euler()
        sc.collection.objects.link(lo)
        lights.append(lo)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    keep = set(objs) | {cam} | set(lights)
    hidden = [o for o in sc.objects if o not in keep and not o.hide_render]
    for o in hidden:
        o.hide_render = True
    sc.render.filepath = path
    bpy.ops.render.render(write_still=True)
    for o in hidden:
        o.hide_render = False
    for o in [cam] + lights:
        bpy.data.objects.remove(o, do_unlink=True)
