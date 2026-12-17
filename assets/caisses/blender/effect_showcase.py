"""Katana Strike — CRATE-004 : présentation d'un EFFET de particules sur l'arme équipée, faite dans Blender.

Dans Blender, l'arme (stock COS-004) est posée debout, axe long = Z, hauteur = 1 unité « L » (longueur de l'arme),
centrée sur l'origine. Les émetteurs de l'effet suivent des trajectoires animées autour d'elle :
  * SpiralA / SpiralB : deux hélices qui montent le long de l'arme en sens opposé (les particules s'enroulent) ;
  * Edge              : une vague qui glisse le long du tranchant (côté caméra) ;
  * Tip               : la pointe, qui pulse ;
  * Ring              : un anneau qui s'ouvre au moment de la révélation puis tourne lentement à mi-lame.
Chaque émetteur a une intensité par image (gerbe au début, puis régime stable qui « respire »).

Usage :
  python effect_showcase.py --export ../luau/EffectShowcase.luau
      -> données cuites image par image (boucle de 3 s à 30 i/s), coordonnées en unités L dans le repère de boîte de
         l'arme (X = droite, Y = -caméra, Z = axe long), lues par Assets/VFX/CrateReveal/EffectShowcase.
  python effect_showcase.py --render DIR --skin skin_katana_homura --effect effect_ryujin [--size 640x640] [--samples 10]
      -> vidéo d'aperçu (images DIR/f####.png) : la vraie arme du stock + particules émissives aux couleurs de l'effet.
"""
import bpy, math, os, random, sys
from mathutils import Vector, Matrix
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from cratelib import *

a = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else sys.argv[1:]
arg = lambda k, d=None: a[a.index(k) + 1] if k in a else d

FPS = 30
LOOP = 3.0                 # durée de la boucle (s) : toutes les trajectoires bouclent sans raccord
N = int(LOOP * FPS)        # 90 images
INTRO = 0.5                # gerbe du début (s), jouée une fois à la révélation (intensité x3 qui retombe)

# couleurs des effets (mêmes valeurs que luau/studio/CreateCrateCosmetics.luau), pour l'aperçu seulement
EFFECT_COLORS = {
    "effect_poussiere": [(196, 178, 146), (196, 178, 146)],
    "effect_lucioles": [(210, 255, 120), (160, 230, 90)],
    "effect_rosee": [(170, 220, 255), (110, 170, 255)],
    "effect_brume": [(235, 240, 250), (235, 240, 250)],
    "effect_kitsunebi": [(120, 200, 255), (40, 90, 255)],
    "effect_momiji": [(255, 120, 40), (200, 30, 20)],
    "effect_hinotama": [(255, 210, 90), (255, 70, 20)],
    "effect_yuki": [(255, 255, 255), (190, 230, 255)],
    "effect_ryujin": [(255, 220, 110), (230, 30, 50)],
}


# ---------------------------------------------------------------- trajectoires (fonctions du temps de boucle u)
def spiral(t, phase, direction):
    """Hélice : 2 tours par boucle, monte de bas en haut ; deux passages décalés d'une demi-boucle -> pas de trou."""
    u = (t / LOOP + phase) % 1.0
    z = -0.48 + 0.96 * u
    ang = direction * 2 * math.pi * (2 * u) + phase * 2 * math.pi
    r = 0.12 + 0.06 * math.sin(math.pi * u)          # plus large au milieu de la lame
    return Vector((r * math.cos(ang), r * math.sin(ang), z))


def edge(t):
    """Vague le long du tranchant, côté caméra (-Y), aller lent / retour rapide caché (période 1,5 s)."""
    u = (t / (LOOP / 2)) % 1.0
    e = ease_in_out(min(u / 0.8, 1.0))
    return Vector((0.0, -0.035, -0.3 + 0.78 * e))


def tip(t):
    return Vector((0.0, 0.0, 0.5 + 0.015 * math.sin(2 * math.pi * 2 * t / LOOP)))


def ring(t, j, n=6):
    """Anneau de n points à mi-lame (on exporte le point 0 ; les autres sont décalés de 2*pi*j/n en jeu)."""
    ang = 2 * math.pi * (t / LOOP + j / n)
    return Vector((0.2 * math.cos(ang), 0.2 * math.sin(ang), 0.08 + 0.02 * math.sin(4 * math.pi * t / LOOP)))


def intensity(name, t):
    """Intensité stable (sans l'intro) ; respire avec la boucle."""
    w = 2 * math.pi * t / LOOP
    return {
        "SpiralA": 1.0,
        "SpiralB": 1.0,
        "Edge": 0.6 + 0.4 * math.sin(math.pi * ((t / (LOOP / 2)) % 1.0)),
        "Tip": 0.55 + 0.45 * (0.5 + 0.5 * math.sin(2 * w)),
        "Ring": 0.7 + 0.3 * math.sin(w),
    }[name]


EMITTERS = {
    "SpiralA": lambda t: spiral(t, 0.0, 1),
    "SpiralB": lambda t: spiral(t, 0.5, -1),
    "Edge": edge,
    "Tip": tip,
    "Ring": lambda t: ring(t, 0),
}


def intro_gain(t):
    return 1.0 + 2.0 * (1 - seg(t, 0.0, INTRO)) ** 2


def ring_open(t):
    return ease_out_back(seg(t, 0.0, 0.6))


# ---------------------------------------------------------------- scène Blender (les trajectoires y sont de vrais objets animés)
def build_scene():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    sc.render.fps = FPS
    sc.frame_start, sc.frame_end = 1, N
    for name, fn in EMITTERS.items():
        e = bpy.data.objects.new("FX_" + name, None)
        e.empty_display_type = "SPHERE"
        e.empty_display_size = 0.02
        sc.collection.objects.link(e)
        e["ks_intensity"] = 0.0
        for f in range(1, N + 1):
            t = (f - 1) / FPS
            p = fn(t)
            if name == "Ring":
                p = Vector((p.x * ring_open(t + LOOP), p.y * ring_open(t + LOOP), p.z))
            e.location = p
            e["ks_intensity"] = intensity(name, t)
            e.keyframe_insert("location", frame=f)
            e.keyframe_insert('["ks_intensity"]', frame=f)
    return sc


def export_luau(sc, path):
    O = bpy.data.objects
    lines = [
        "--!strict",
        "-- FICHIER GÉNÉRÉ par assets/caisses/blender/effect_showcase.py (Blender). Ne pas modifier à la main.",
        "-- ReplicatedStorage/Assets/VFX/CrateReveal/EffectShowcase (Colin). Trajectoires des émetteurs d'un effet",
        "-- autour de l'arme équipée : positions en unités L (longueur de l'arme) dans le repère de boîte de l'arme",
        "-- (X = droite, Y = vers l'arrière de la caméra, Z = axe long, origine = centre), une image par 1/fps s, en boucle.",
        "-- intensity = multiplicateur du Rate des ParticleEmitter (régime stable) ; intro = gerbe jouée une fois.",
        "return {",
        f"\tfps = {FPS},",
        f"\tframes = {N},",
        f"\tintro = {INTRO},",
        "\tintroGain = 3,",
        "\tringCount = 6,",
        "\temitters = {",
    ]
    for name in EMITTERS:
        ob = O["FX_" + name]
        pos, inten = [], []
        for f in range(1, N + 1):
            sc.frame_set(f)
            p = ob.matrix_world.translation
            pos += [round(p.x, 4), round(p.y, 4), round(p.z, 4)]
            inten.append(round(float(ob["ks_intensity"]), 3))
        lines.append(f"\t\t{name} = {{")
        lines.append("\t\t\tpos = {" + ",".join(str(v) for v in pos) + "},")
        lines.append("\t\t\tintensity = {" + ",".join(str(v) for v in inten) + "},")
        lines.append("\t\t},")
    lines += ["\t},", "}", ""]
    with open(path, "w", encoding="utf-8") as fh:
        fh.write("\n".join(lines))
    print("écrit", path)


# ---------------------------------------------------------------- aperçu (Cycles)
def load_skin(sc, skin, skins_blend):
    """Arme du stock, debout : axe le plus long -> Z, hauteur 1 L * SCALE, centrée (comme le repère de boîte en jeu)."""
    with bpy.data.libraries.load(skins_blend, link=False) as (src, dst):
        dst.collections = [c for c in src.collections if c.startswith(skin + " |")]
    col = dst.collections[0]
    sc.collection.children.link(col)
    rig = next(o for o in col.all_objects if o.name.endswith(".Rig"))
    meshes = [o for o in col.all_objects if o.type == "MESH"]
    inv = rig.matrix_world.inverted()
    pts = [inv @ (o.matrix_world @ Vector(c)) for o in meshes for c in o.bound_box]
    mn = Vector((min(p.x for p in pts), min(p.y for p in pts), min(p.z for p in pts)))
    mx = Vector((max(p.x for p in pts), max(p.y for p in pts), max(p.z for p in pts)))
    ext, ctr = mx - mn, (mn + mx) / 2
    order = sorted(range(3), key=lambda i: -ext[i])
    target = {order[0]: Vector((0, 0, 1)), order[1]: Vector((1, 0, 0)), order[2]: Vector((0, -1, 0))}
    R = Matrix((target[0], target[1], target[2])).transposed()
    if R.determinant() < 0:
        target[order[2]] = -target[order[2]]
        R = Matrix((target[0], target[1], target[2])).transposed()
    s = SCALE / ext[order[0]]
    rig.matrix_world = Matrix.Scale(s, 4) @ R.to_4x4() @ Matrix.Translation(-ctr)
    if rig.animation_data:
        rig.animation_data.action = None
    return rig


SCALE = 2.6  # hauteur de l'arme dans l'aperçu (= revealSize de l'ouverture)


def render_preview(sc, out, skin, effect, size, samples, skins_blend):
    os.makedirs(out, exist_ok=True)
    W, H = size
    rig = load_skin(sc, skin, skins_blend)
    c0, c1 = EFFECT_COLORS.get(effect, [(255, 255, 255), (255, 255, 255)])
    c0, c1 = srgb(c0), srgb(c1)
    # pivot qui tourne lentement : l'arme et ses émetteurs (comme en jeu, les émetteurs suivent l'arme)
    piv = bpy.data.objects.new("Pivot", None)
    sc.collection.objects.link(piv)
    rig.parent = piv
    for name in EMITTERS:
        e = bpy.data.objects["FX_" + name]
        e.parent = piv
        e.scale = (SCALE, SCALE, SCALE)
    # particules : pool de petites sphères émissives, état calculé analytiquement (naissance sur la trajectoire,
    # durée de vie, montée + dérive) pour que l'aperçu boucle comme en jeu
    mat = bpy.data.materials.new("FX_Part")
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()
    em = nt.nodes.new("ShaderNodeEmission")
    tr = nt.nodes.new("ShaderNodeBsdfTransparent")
    mix = nt.nodes.new("ShaderNodeMixShader")
    attr = nt.nodes.new("ShaderNodeAttribute"); attr.attribute_type = "OBJECT"; attr.attribute_name = "ks_color"
    att2 = nt.nodes.new("ShaderNodeAttribute"); att2.attribute_type = "OBJECT"; att2.attribute_name = "ks_alpha"
    outn = nt.nodes.new("ShaderNodeOutputMaterial")
    nt.links.new(attr.outputs["Color"], em.inputs["Color"])
    em.inputs["Strength"].default_value = 2.2
    nt.links.new(att2.outputs["Fac"], mix.inputs["Fac"])
    nt.links.new(tr.outputs[0], mix.inputs[1])
    nt.links.new(em.outputs[0], mix.inputs[2])
    nt.links.new(mix.outputs[0], outn.inputs["Surface"])
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=2, radius=1)
    proto = bpy.context.active_object
    proto.data.materials.append(mat)
    pool = []
    for i in range(260):
        o = bpy.data.objects.new(f"P{i:03d}", proto.data)
        o["ks_color"] = (1, 1, 1); o["ks_alpha"] = 0.0
        sc.collection.objects.link(o)
        pool.append(o)
    bpy.data.objects.remove(proto)
    # lumière qui suit la pointe + caméra + monde sombre
    lt = bpy.data.lights.new("FxLight", "POINT"); lt.energy = 120; lt.color = c1
    lo = bpy.data.objects.new("FxLight", lt); sc.collection.objects.link(lo); lo.parent = piv
    key = bpy.data.lights.new("Key", "AREA"); key.energy = 260; key.size = 3
    ko = bpy.data.objects.new("Key", key); sc.collection.objects.link(ko)
    ko.location = (2.5, -3.5, 2.5); ko.rotation_euler = (math.radians(55), 0, math.radians(35))
    cam = bpy.data.cameras.new("Cam"); cam.lens = 50
    co = bpy.data.objects.new("Cam", cam); sc.collection.objects.link(co); sc.camera = co
    co.location = (0, -5.4, 0.2); co.rotation_euler = (math.radians(88), 0, 0)
    world = bpy.data.worlds.new("W"); world.use_nodes = True
    world.node_tree.nodes["Background"].inputs["Color"].default_value = (0.012, 0.012, 0.025, 1)
    sc.world = world
    sc.render.engine = "CYCLES"; sc.cycles.device = "CPU"; sc.cycles.samples = samples
    sc.cycles.use_denoising = True
    sc.render.resolution_x, sc.render.resolution_y = W, H
    sc.render.film_transparent = False
    sc.view_settings.view_transform = "Standard"
    births = {"SpiralA": 26, "SpiralB": 26, "Edge": 14, "Tip": 10, "Ring": 18}   # particules par seconde (régime stable)
    life = 0.9
    frames = [int(x) for x in arg("--frames", "").split(",") if x] or range(1, N + 1)
    for f in frames:
        t = (f - 1) / FPS
        piv.rotation_euler = (math.radians(-8), math.radians(10 * math.sin(2 * math.pi * t / LOOP)), 2 * math.pi * t / LOOP)
        sc.frame_set(f)
        lo.location = tip(t) * SCALE
        idx = 0
        for name, rate in births.items():
            n = int(rate * life)
            for k in range(n):
                rnd = random.Random(hash((name, k)) & 0xFFFF)
                age = (t / life + k / n + rnd.random() * 0.15) % 1.0     # âge normalisé, boucle
                tb = t - age * life
                if name == "Ring":
                    p0 = ring(tb, k % 6)
                else:
                    p0 = EMITTERS[name](tb)
                drift = Vector((rnd.uniform(-0.05, 0.05), rnd.uniform(-0.05, 0.05), 0.12 + rnd.uniform(0, 0.08))) * age
                local = (p0 + drift) * SCALE
                o = pool[idx]; idx += 1
                o.parent = piv
                o.location = local
                rad = (0.04 + 0.035 * rnd.random()) * (1 - age) ** 0.7 * (1.5 if name == "Tip" else 1)
                o.scale = (rad, rad, rad)
                o["ks_color"] = lerp3(c0, c1, age)
                o["ks_alpha"] = math.sin(math.pi * min(age * 1.3, 1.0)) * min(1.0, intensity(name, t))
        for o in pool[idx:]:
            o["ks_alpha"] = 0.0; o.scale = (0.001,) * 3
        sc.render.filepath = os.path.join(out, f"f{f:04d}.png")
        bpy.ops.render.render(write_still=True)
    print("aperçu :", out)


sc = build_scene()
if arg("--export"):
    export_luau(sc, arg("--export"))
if arg("--render"):
    W, H = map(int, arg("--size", "640x640").split("x"))
    frames_dir = arg("--render")
    render_preview(sc, frames_dir, arg("--skin", "skin_katana_homura"), arg("--effect", "effect_ryujin"), (W, H),
                   int(arg("--samples", "10")),
                   arg("--skins-blend", "/mnt/project-files/combat/skins-armes/ks_skins_armes.blend"))
