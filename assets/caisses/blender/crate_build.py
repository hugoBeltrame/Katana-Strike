"""Katana Strike — CRATE-001 : construit la caisse et ses 4 animations d'ouverture (une par rareté) dans Blender.
Usage : python crate_build.py --out OUT_DIR      (bpy 5.3 ; ou blender --background --python crate_build.py -- --out OUT_DIR)
Sortie : OUT_DIR/ks_caisses.blend (+ texte KS_CRATE_TIMELINE.json dans le .blend)

Tout est procédural : la géométrie (caisse laquée japonaise, ferrures d'or, sceau ofuda, serrure) et l'animation sont
calculées image par image ici puis posées en clés Blender (une Action par objet et par rareté : <Objet>__<Rareté>).
Mise en scène (« dopamine ») :
  1. Intro : la caméra s'approche, la caisse respire.
  2. Montée en tension : un palier par rareté atteinte (bleu -> violet -> or -> rouge). À chaque palier la caisse saute,
     tremble plus fort, le couvercle claque et laisse fuir la lumière, une onde part du pied, la caméra se rapproche.
     Mythique : faux arrêt après l'or (tout s'éteint), puis explosion rouge.
  3. Ouverture : la serrure saute, le sceau se déchire, le couvercle s'ouvre (Commun/Rare, Épique) ou est soufflé
     (Légendaire, Mythique) ; flash, onde de choc, gerbe d'étincelles.
  4. Révélation : l'arme monte de la caisse en tournant (plus de tours et plus de rayons selon la rareté), ralentit,
     se pose en diagonale face à la caméra.
  5. Pose : boucle de 2,5 s (l'arme flotte, les rayons tournent) pendant que le nom s'affiche.
"""
import bpy, bmesh, math, random, json, os, sys
from mathutils import Vector, Matrix, Euler
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from cratelib import *

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else sys.argv[1:]
OUT = argv[argv.index("--out") + 1] if "--out" in argv else os.path.join(os.path.dirname(os.path.abspath(__file__)), "out")
os.makedirs(OUT, exist_ok=True)

bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
sc.render.fps = FPS
coll_crate = bpy.data.collections.new("KS_Caisse"); sc.collection.children.link(coll_crate)
coll_fx = bpy.data.collections.new("KS_Caisse_FX"); sc.collection.children.link(coll_fx)
coll_video = bpy.data.collections.new("KS_VideoSeulement"); sc.collection.children.link(coll_video)

# ---------------------------------------------------------------- matériaux
M = {
    "lacquer": mat_basic("Laque", (70, 14, 18), metal=0.0, rough=0.18),
    "inner": mat_basic("Velours", (110, 14, 22), rough=0.95),
    "gold": mat_basic("Or", (232, 182, 86), metal=1.0, rough=0.28),
    "wood": mat_basic("BoisSombre", (48, 30, 22), rough=0.7),
    "paper": mat_basic("Washi", (240, 228, 200), rough=0.9, emit=(255, 120, 90), emit_power=0.0),
    "stone": mat_basic("PierreScene", (30, 30, 36), rough=0.45),
    "fx": mat_fx("Lumiere_Neon"),
    "core": mat_fx("Noyau_Neon", "soft"),
    "rays": mat_fx("Rayons_Neon", "radial"),
}

# ---------------------------------------------------------------- caisse
root = bpy.data.objects.new("CrateRoot", None); coll_crate.objects.link(root)
root.empty_display_type = "CUBE"; root.empty_display_size = 0.2

W, D, Z0, Z1, TH = 2.4, 1.6, 0.15, 1.4, 0.08  # largeur, profondeur, bas et haut du corps, épaisseur
bm = bmesh.new()
bm_box(bm, 0, 0, Z0 + TH / 2, W, D, TH, 0.02)  # fond
bm_box(bm, 0, -D / 2 + TH / 2, (Z0 + Z1) / 2, W, TH, Z1 - Z0, 0.02)
bm_box(bm, 0, D / 2 - TH / 2, (Z0 + Z1) / 2, W, TH, Z1 - Z0, 0.02)
bm_box(bm, -W / 2 + TH / 2, 0, (Z0 + Z1) / 2, TH, D - 2 * TH, Z1 - Z0, 0.02)
bm_box(bm, W / 2 - TH / 2, 0, (Z0 + Z1) / 2, TH, D - 2 * TH, Z1 - Z0, 0.02)
body = new_obj("Body", bm, M["lacquer"], root, coll_crate)

bm = bmesh.new(); e = 0.015
bm_box(bm, 0, 0, Z0 + TH + e, W - 2 * TH - 0.02, D - 2 * TH - 0.02, 2 * e)
bm_box(bm, 0, -D / 2 + TH + e, (Z0 + Z1) / 2 + 0.05, W - 2 * TH - 0.02, 2 * e, Z1 - Z0 - 0.12)
bm_box(bm, 0, D / 2 - TH - e, (Z0 + Z1) / 2 + 0.05, W - 2 * TH - 0.02, 2 * e, Z1 - Z0 - 0.12)
bm_box(bm, -W / 2 + TH + e, 0, (Z0 + Z1) / 2 + 0.05, 2 * e, D - 2 * TH - 0.06, Z1 - Z0 - 0.12)
bm_box(bm, W / 2 - TH - e, 0, (Z0 + Z1) / 2 + 0.05, 2 * e, D - 2 * TH - 0.06, Z1 - Z0 - 0.12)
inner = new_obj("Inner", bm, M["inner"], root, coll_crate)

bm = bmesh.new(); g = 0.05
for sx in (-1, 1):
    for sy in (-1, 1):  # cornières verticales (deux lames en L)
        bm_box(bm, sx * (W / 2 + g / 2 - 0.01), sy * (D / 2 - 0.12), (Z0 + Z1) / 2, g, 0.26, Z1 - Z0 + 0.02, 0.008)
        bm_box(bm, sx * (W / 2 - 0.14), sy * (D / 2 + g / 2 - 0.01), (Z0 + Z1) / 2, 0.30, g, Z1 - Z0 + 0.02, 0.008)
for z in (Z0 + 0.06, Z1 - 0.05):  # bandeaux haut et bas
    bm_box(bm, 0, -D / 2 - 0.012, z, W - 0.5, 0.03, 0.07, 0.006)
    bm_box(bm, 0, D / 2 + 0.012, z, W - 0.5, 0.03, 0.07, 0.006)
    bm_box(bm, -W / 2 - 0.012, 0, z, 0.03, D - 0.5, 0.07, 0.006)
    bm_box(bm, W / 2 + 0.012, 0, z, 0.03, D - 0.5, 0.07, 0.006)
for sx in (-1, 1):  # poignées latérales (anneaux)
    bm_torus(bm, sx * (W / 2 + 0.07), 0, 0.95, 0.16, 0.025, axis="X", seg=20, rseg=6)
    bm_box(bm, sx * (W / 2 + 0.03), 0, 1.1, 0.05, 0.14, 0.1, 0.01)
trim = new_obj("Trim", bm, M["gold"], root, coll_crate)

bm = bmesh.new()
for sx in (-1, 1):
    for sy in (-1, 1):
        bm_box(bm, sx * (W / 2 - 0.16), sy * (D / 2 - 0.14), Z0 / 2, 0.26, 0.24, Z0, 0.02)
legs = new_obj("Legs", bm, M["wood"], root, coll_crate)

# couvercle (charnière : arête arrière haute)
HINGE = Vector((0, D / 2 + 0.03, Z1))
bm = bmesh.new()
bm_box(bm, 0, 0, Z1 + 0.11, W + 0.1, D + 0.1, 0.22, 0.03)
bm_box(bm, 0, 0, Z1 + 0.29, W - 0.25, D - 0.25, 0.16, 0.05)
lid = new_obj("Lid", bm, M["lacquer"], root, coll_crate)

bm = bmesh.new()
bm_cyl(bm, 0, 0, Z1 + 0.385, 0.36, 0.03, seg=32)
bm_torus(bm, 0, 0, Z1 + 0.40, 0.30, 0.025, axis="Z", seg=32, rseg=6)
for i in range(3):  # mon : trois virgules (tomoe) stylisées
    a = math.tau * i / 3
    bm_cyl(bm, 0.14 * math.cos(a), 0.14 * math.sin(a), Z1 + 0.41, 0.07, 0.03, seg=12)
for y in (-(D + 0.1) / 2 - 0.01, (D + 0.1) / 2 + 0.01):
    bm_box(bm, 0, y, Z1 + 0.11, W + 0.06, 0.03, 0.06, 0.008)
for x in (-(W + 0.1) / 2 - 0.01, (W + 0.1) / 2 + 0.01):
    bm_box(bm, x, 0, Z1 + 0.11, 0.03, D + 0.06, 0.06, 0.008)
lidtrim = new_obj("LidTrim", bm, M["gold"], root, coll_crate)

# serrure (plaque + anse)
bm = bmesh.new()
bm_box(bm, 0, -D / 2 - 0.07, Z1 - 0.02, 0.42, 0.05, 0.46, 0.02)
bm_torus(bm, 0, -D / 2 - 0.1, Z1 - 0.28, 0.12, 0.028, axis="Y", seg=20, rseg=6)
bm_cyl(bm, 0, -D / 2 - 0.1, Z1 - 0.02, 0.05, 0.03, axis="Y", seg=12)
lock = new_obj("Lock", bm, M["gold"], root, coll_crate)

# sceau ofuda (une bande de papier sur le couvercle et le corps, déchirée à l'ouverture)
SX = 0.62
bm = bmesh.new()
bm_box(bm, SX, -(D + 0.1) / 2 - 0.012, Z1 + 0.11, 0.3, 0.012, 0.22)
bm_box(bm, SX, -(D + 0.1) / 2 + 0.25, Z1 + 0.225, 0.3, 0.5, 0.012)
sealtop = new_obj("SealTop", bm, M["paper"], root, coll_crate)
bm = bmesh.new()
bm_box(bm, SX, -D / 2 - 0.035, Z1 - 0.33, 0.3, 0.012, 0.66)
sealbot = new_obj("SealBottom", bm, M["paper"], root, coll_crate)

# lumière intérieure (plan sous le couvercle)
bm = bmesh.new()
bm_box(bm, 0, 0, Z1 - 0.25, W - 0.3, D - 0.3, 0.01)
glow = new_obj("Glow", bm, M["fx"], root, coll_crate)

# ---------------------------------------------------------------- effets (monde)
bm = bmesh.new()
bmesh.ops.create_uvsphere(bm, u_segments=24, v_segments=16, radius=0.5)
core = new_obj("Core", bm, M["core"], None, coll_fx)
bm = bmesh.new(); bm_torus(bm, 0, 0, 0, 1.0, 0.035, axis="Z", seg=48, rseg=6)
ring = new_obj("Ring", bm, M["fx"], None, coll_fx)
bm = bmesh.new(); NR = 14
for i in range(NR):  # éventail de rayons dans le plan XZ (face à la caméra)
    a0 = math.tau * i / NR; a1 = a0 + math.tau / NR * 0.42
    v0 = bm.verts.new((0, 0, 0))
    v1 = bm.verts.new((6 * math.cos(a0), 0, 6 * math.sin(a0)))
    v2 = bm.verts.new((6 * math.cos(a1), 0, 6 * math.sin(a1)))
    bm.faces.new((v0, v1, v2))
rays = new_obj("Rays", bm, M["rays"], None, coll_fx)

# scène (disque de pierre + liseré d'or)
bm = bmesh.new(); bm_cyl(bm, 0, 0, -0.06, 3.2, 0.12, seg=64)
stage = new_obj("Stage", bm, M["stone"], None, coll_crate)
bm = bmesh.new(); bm_torus(bm, 0, 0, 0.0, 3.2, 0.04, axis="Z", seg=64, rseg=6)
stage_ring = new_obj("StageRing", bm, M["gold"], None, coll_crate)

for ob in [body, inner, trim, legs, lid, lidtrim, lock, sealtop, sealbot, glow, core, ring, rays, stage, stage_ring]:
    recenter(ob)
REST = {ob.name: ob.matrix_basis.copy() for ob in [body, inner, trim, legs, lid, lidtrim, lock, sealtop, sealbot, glow, core, ring, rays]}
for ob in [body, inner, trim, legs, lid, lidtrim, lock, sealtop, sealbot, glow, core, ring, rays, stage, stage_ring]:
    ob["ks_rest"] = [x for row in ob.matrix_basis for x in row]  # pose de repos (repère du parent), lue par crate_export.py

for ob in [glow, core, ring, rays]:
    ob["ks_color"] = [1.0, 1.0, 1.0]; ob["ks_power"] = 0.0; ob["ks_alpha"] = 0.0
    ob.visible_shadow = False

anchor = bpy.data.objects.new("WeaponAnchor", None); coll_fx.objects.link(anchor)
anchor.empty_display_type = "ARROWS"; anchor.empty_display_size = 0.6

# ---------------------------------------------------------------- caméra, lumières, monde
cam_data = bpy.data.cameras.new("RevealCam"); cam_data.sensor_fit = "VERTICAL"
cam = bpy.data.objects.new("RevealCam", cam_data); sc.collection.objects.link(cam); sc.camera = cam


def light(name, kind, loc, energy, rgb, size=1.0):
    ld = bpy.data.lights.new(name, kind); ld.energy = energy; ld.color = srgb(rgb)
    if kind == "AREA":
        ld.size = size
    if kind == "POINT":
        ld.shadow_soft_size = size
    ob = bpy.data.objects.new(name, ld); sc.collection.objects.link(ob); ob.location = loc
    return ob


key = light("KeyLight", "AREA", (-3.5, -4.5, 5.0), 2600, (255, 236, 214), 3.0)
key.rotation_euler = (math.radians(50), 0, math.radians(-35))
fill = light("FillLight", "AREA", (2.5, -6.0, 2.0), 700, (220, 225, 255), 4.0)
fill.rotation_euler = (math.radians(75), 0, math.radians(22))
rim = light("RimLight", "AREA", (3.5, 3.5, 4.0), 1800, (150, 180, 255), 2.5)
rim.rotation_euler = (math.radians(-55), 0, math.radians(140))
crate_light = light("CrateLight", "POINT", (0, 0, 1.0), 0, (255, 255, 255), 0.4)
reveal_light = light("RevealLight", "POINT", (0, -2.2, 3.6), 0, (255, 255, 255), 0.6)
glint_light = light("GlintLight", "POINT", (0, 0, 3), 0, (255, 250, 240), 0.08)

world = bpy.data.worlds.new("Nuit"); sc.world = world; world.use_nodes = True
bg = world.node_tree.nodes["Background"]; bg.inputs["Color"].default_value = (*srgb((22, 22, 38)), 1); bg.inputs["Strength"].default_value = 1.0

# ---------------------------------------------------------------- chronologie
RANK = {r: i + 1 for i, r in enumerate(RARITIES)}


def make_timeline(r):
    k = RANK[r]
    t = 0.7
    steps, fake = [], None
    for i in range(1, k + 1):
        if r == "Mythique" and i == 4:
            fake = (t, 0.7); t += 0.7
        dur = 0.6 if i < k else 0.85
        steps.append((t, dur, i)); t += dur
    climax = t
    rs = climax + 0.25
    rise = 1.0 + 0.2 * k
    sc0 = rs + rise
    showcase = 1.8 + 0.4 * k  # présentation : l'arme fait un tour lent, la caméra glisse, reflet sur la lame
    hs = sc0 + showcase
    hold = 2.5
    return {"rarity": r, "rank": k, "steps": steps, "fake": fake, "climax": climax, "revealStart": rs,
            "rise": rise, "showcaseStart": sc0, "showcase": showcase, "holdStart": hs, "hold": hold, "duration": hs + hold,
            "frames": int(round((hs + hold) * FPS)) + 1}


def tier_color(i):
    return srgb(TIER_RGB[RARITIES[i - 1]]) if i >= 1 else srgb(IDLE_RGB)


def charge_state(tl, t):
    """(palier courant, temps depuis son début, durée) ; palier 0 avant le premier."""
    cur = (0, t, 1.0)
    for (s, d, i) in tl["steps"]:
        if t >= s:
            cur = (i, t - s, d)
    return cur


def hinge(angle_deg, extra=Matrix.Identity(4)):
    """Matrice du couvercle (dans le repère de CrateRoot) pour un angle autour de la charnière."""
    return extra @ Matrix.Translation(HINGE) @ Matrix.Rotation(math.radians(angle_deg), 4, "X") @ Matrix.Translation(-HINGE)


def frame_state(tl, t):
    """Calcule l'état de toute la scène au temps t (secondes)."""
    k, cl, rs, hs = tl["rank"], tl["climax"], tl["revealStart"], tl["holdStart"]
    i, ti, di = charge_state(tl, t)
    S = {}
    rnd = random.Random(int(t * 1000) * 7 + k)  # bruit déterministe
    # --- tremblement et sauts de la caisse
    amp = 0.0
    jump = 0.0
    lid_rattle = 0.0
    if t < cl:
        if i > 0:
            amp = 0.010 * i * (1 + 0.8 * ti / di)
            h = 0.06 + 0.05 * i
            if tl["rarity"] == "Mythique" and i == 4:
                h *= 1.7
            jump = h * math.sin(math.pi * seg(ti, 0, 0.3)) if ti < 0.3 else 0.0
            lid_rattle = (3 + 3 * i) * abs(math.sin(2 * math.pi * 7 * t)) * (0.5 + 0.5 * ti / di)
        if tl["fake"] and tl["fake"][0] <= t < tl["fake"][0] + tl["fake"][1]:
            amp, jump, lid_rattle = 0.0, 0.0, 0.0
    else:
        u = seg(t, cl, cl + 0.5)
        amp = 0.04 * k * (1 - u) ** 2
        jump = -0.05 * math.sin(math.pi * seg(t, cl, cl + 0.25)) if t < cl + 0.25 else 0.0
    breathe = 0.012 * math.sin(2 * math.pi * t / 1.6) if t < tl["steps"][0][0] else 0.0
    sx = amp * (math.sin(2 * math.pi * 23 * t) + 0.5 * math.sin(2 * math.pi * 31 * t + 1.3))
    sy = amp * 0.6 * math.sin(2 * math.pi * 19 * t + 0.7)
    rz = math.radians(amp * 90 * math.sin(2 * math.pi * 17 * t + 2.1))
    rx = math.radians(amp * 40 * math.sin(2 * math.pi * 13 * t + 0.4))
    S["CrateRoot"] = Matrix.Translation((sx, sy, jump + breathe)) @ Euler((rx, 0, rz)).to_matrix().to_4x4()

    # --- couvercle
    if t < cl:
        lidm = hinge(-lid_rattle)
    elif k <= 2:
        lidm = hinge(-112 * ease_out_back(seg(t, cl, cl + 0.45), 2.2))
    else:
        a = -70 * ease_out_cubic(seg(t, cl, cl + 0.15))
        u = ease_out_cubic(seg(t, cl + 0.1, cl + (0.8 if k == 3 else 0.65)))
        fly = Matrix.Translation((0, 2.6 * u, (5.5 if k == 4 else 4.2) * u)) @ Matrix.Translation(HINGE) @ \
            Euler((math.radians(-380 * u), math.radians(70 * u), 0)).to_matrix().to_4x4() @ Matrix.Translation(-HINGE)
        lidm = fly @ hinge(a)
    for n in ("Lid", "LidTrim", "SealTop"):
        S[n] = lidm @ REST[n]
    # --- sceau du bas : se décolle et tombe
    u = seg(t, cl, cl + 0.7)
    top = Vector((SX, -D / 2 - 0.035, Z1))
    S["SealBottom"] = Matrix.Translation((0, -0.25 * u, -0.9 * ease_in_cubic(u))) @ Matrix.Translation(top) @ \
        Matrix.Rotation(math.radians(80 * ease_out_cubic(u)), 4, "X") @ Matrix.Translation(-top) @ REST["SealBottom"]
    # --- serrure : saute vers la caméra et retombe à plat
    u = seg(t, cl, cl + 0.65)
    p0 = REST["Lock"].to_translation()
    pos = Vector((0.35 * u, p0.y - 1.7 * u, p0.z + 1.4 * u - (p0.z + 1.4 - 0.06) * u * u))
    S["Lock"] = Matrix.Translation(pos) @ Euler((math.radians(450 * ease_out_cubic(u)), 0, math.radians(30 * u))).to_matrix().to_4x4()
    for n in ("Body", "Inner", "Trim", "Legs"):
        S[n] = REST[n]
    # --- lumière intérieure
    col = tier_color(i)
    if i > 0 and ti < 0.18 and t < cl:
        col = lerp3(tier_color(i - 1), tier_color(i), ti / 0.18)
    pulse = 1 + 0.35 * math.sin(2 * math.pi * 6 * t)
    if t < cl:
        gpow = (0.6 + 3.5 * i) * pulse * (1.6 if ti < 0.12 and i > 0 else 1.0)
        if tl["fake"] and tl["fake"][0] <= t < tl["fake"][0] + tl["fake"][1]:
            gpow = 4.0 * (1 - ease_out_cubic(seg(t, tl["fake"][0], tl["fake"][0] + 0.35)))
            col = tier_color(3)
    else:
        col = tier_color(k)
        gpow = 6 + 30 * k * (1 - seg(t, cl, cl + 0.8)) ** 2
    S["Glow"] = (REST["Glow"], col, gpow, 1.0 if t >= tl["steps"][0][0] * 0.5 else 0.0)
    # --- noyau
    if t < cl:
        cs, cpow, ca = 0.001, 0.0, 0.0
    else:
        cs = lerp(0.01, 1.0 + 0.12 * k, ease_out_back(seg(t, cl, cl + 0.25), 2.5))
        cs = lerp(cs, 0.35, ease_in_out(seg(t, cl + 0.3, rs + tl["rise"])))
        cpow, ca = 25 * (1 - seg(t, cl, rs + 0.6)) + 6, 1.0
    S["Core"] = (Matrix.Translation((0, 0, 1.25 + 0.3 * seg(t, cl, rs + tl["rise"]))) @ Matrix.Scale(cs, 4), tier_color(k), cpow, ca)
    # --- onde : une à chaque palier, une grosse à l'ouverture
    if t >= cl:
        u = seg(t, cl, cl + 0.75)
        S["Ring"] = (Matrix.Translation((0, 0, 0.15)) @ Matrix.Scale(lerp(1.2, 5.5 + k, ease_out_cubic(u)), 4), tier_color(k), 12 * (1 - u), (1 - u) ** 1.5)
    elif i > 0 and ti < 0.45:
        u = ti / 0.45
        S["Ring"] = (Matrix.Translation((0, 0, 0.1)) @ Matrix.Scale(lerp(1.1, 2.0 + 0.35 * i, ease_out_cubic(u)), 4), tier_color(i), 8 * (1 - u), 0.9 * (1 - u))
    else:
        S["Ring"] = (Matrix.Scale(0.001, 4), tier_color(i), 0.0, 0.0)
    # --- arme
    HERO = Vector((0, -0.4, 3.15))
    if t < rs:
        S["WeaponAnchor"] = Matrix.Translation((0, 0, 0.9)) @ Matrix.Scale(0.001, 4)
    else:
        u = seg(t, rs, rs + tl["rise"])
        pos = Vector((0, 0, 0.9)).lerp(HERO, ease_out_cubic(u))
        sca = lerp(0.12, 1.0, ease_out_back(seg(t, rs, rs + tl["rise"] * 0.6), 1.4))
        turns = [1, 2, 2, 3][k - 1]
        spin = math.radians(360 * turns * ease_out_quart(u))
        tilt = math.radians(-28 * ease_in_out(seg(t, rs + tl["rise"] * 0.4, rs + tl["rise"])))
        bob, yaw = 0.0, 0.0
        sc0, sd = tl["showcaseStart"], tl["showcase"]
        if sc0 <= t < hs:  # présentation : un tour lent complet autour de l'axe long, l'arme se soulève un peu
            v = seg(t, sc0, hs)
            yaw = math.radians(360 * ease_in_out(v))
            bob = 0.18 * math.sin(math.pi * v)
        if t >= hs:
            ph = (t - hs) / tl["hold"]
            bob = 0.06 * math.sin(2 * math.pi * ph)
            yaw = math.radians(14 * math.sin(2 * math.pi * ph))
        S["WeaponAnchor"] = Matrix.Translation(pos + Vector((0, 0, bob))) @ Matrix.Rotation(tilt, 4, "Y") @ \
            Matrix.Rotation(spin + yaw, 4, "Z") @ Matrix.Scale(sca, 4)
    # --- rayons derrière l'arme
    if t < cl:
        S["Rays"] = (Matrix.Scale(0.001, 4), tier_color(k), 0.0, 0.0)
    else:
        u = ease_out_cubic(seg(t, cl, cl + 0.7))
        alpha = [0.035, 0.07, 0.10, 0.13][k - 1] * u
        speed = k * (360 / NR) / tl["hold"]  # tour entier de motif sur la boucle de pose : la boucle est sans raccord
        ang = math.radians(speed * (t - hs)) if t >= hs else math.radians(-speed * 0.5 * (hs - t) ** 2 / max(1e-3, hs - cl))
        S["Rays"] = (Matrix.Translation(HERO + Vector((0, 0.9, 0))) @ Matrix.Rotation(ang, 4, "Y") @ Matrix.Scale((0.45 + 0.12 * k) * u + 0.001, 4),
                     tier_color(k), 1.5 + 0.8 * k, alpha)
    # --- caméra
    P0, P1 = Vector((0, -8.4, 2.3)), Vector((0, -6.4, 2.0))
    T0 = Vector((0, 0, 1.15))
    pre = ease_in_out(seg(t, 0, cl))
    pos, tgt = P0.lerp(P1, pre), T0.copy()
    if t >= cl:
        sc0 = tl["showcaseStart"]
        u = ease_in_out(seg(t, cl + 0.1, sc0))
        pos = pos.lerp(Vector((0, -5.3, 3.3)), u)  # montée : on se rapproche, plan un peu bas (héroïque)
        tgt = tgt.lerp(HERO + Vector((0, 0, 0.05)), u)
        v = ease_in_out(seg(t, sc0, hs))
        pos = pos.lerp(Vector((0, -6.1, 3.05)), v)  # présentation : on recule pour la pose finale
        tgt = tgt.lerp(HERO + Vector((0, 0, -0.05)), v)
        side = -(32 + 8 * (k == 4))  # la caméra part sur le côté pendant la montée puis glisse vers la face
        orbit = math.radians(side * ease_in_out(seg(t, cl, sc0)) * (1 - v))
        off = pos - tgt
        pos = tgt + Matrix.Rotation(orbit, 3, "Z") @ off
    shake = amp * 1.4 + (0.10 * k * (1 - seg(t, cl, cl + 0.45)) ** 2 if t >= cl else 0.0)
    pos = pos + Vector((shake * math.sin(2 * math.pi * 21 * t), 0, shake * math.sin(2 * math.pi * 27 * t + 1.1)))
    fov = 34.0
    if i > 0 and t < cl and ti < 0.25:
        fov -= 2.0 * i * math.sin(math.pi * ti / 0.25)
    if t >= cl:
        fov = lerp(34 + 5, 33, ease_out_cubic(seg(t, cl, cl + 1.2)))
    look = (tgt - pos).normalized()
    rot = look.to_track_quat("-Z", "Y").to_matrix().to_4x4()
    S["RevealCam"] = (Matrix.Translation(pos) @ rot, fov)
    # --- lampes
    if t < cl:
        e = 0 if i == 0 else 60 * i * pulse
        if tl["fake"] and tl["fake"][0] <= t < tl["fake"][0] + tl["fake"][1]:
            e = 0
        S["CrateLight"] = (col, e)
    else:
        S["CrateLight"] = (tier_color(k), 150 * k + 1400 * k * (1 - seg(t, cl, cl + 0.6)) ** 2)
    sc0, sd = tl["showcaseStart"], tl["showcase"]
    g0, g1 = sc0 + 0.3 * sd, sc0 + 0.72 * sd
    gu = seg(t, g0, g1)
    anc = S["WeaponAnchor"]
    S["GlintLight"] = (anc @ Vector((0, -0.35, lerp(-1.4, 1.4, ease_in_out(gu)))), 0.0 if gu in (0.0, 1.0) else 900 * math.sin(math.pi * gu))
    S["RevealLight"] = (lerp3((1, 1, 1), tier_color(k), 0.2), 0 if t < rs else 480 * ease_out_cubic(seg(t, rs, rs + 0.6)) * (1 + 0.25 * (k - 1)))
    return S


def events(tl):
    ev = [{"t": 0.0, "name": "intro"}]
    for (s, d, i) in tl["steps"]:
        ev.append({"t": round(s, 3), "name": "charge", "tier": RARITIES[i - 1], "level": i})
    if tl["fake"]:
        ev.append({"t": round(tl["fake"][0], 3), "name": "fakeout"})
    ev.append({"t": round(tl["climax"], 3), "name": "climax", "burst": [20, 45, 80, 130][tl["rank"] - 1]})
    ev.append({"t": round(tl["revealStart"], 3), "name": "reveal"})
    sc0, sd = tl["showcaseStart"], tl["showcase"]
    ev.append({"t": round(sc0, 3), "name": "showcase"})
    ev.append({"t": round(sc0 + 0.3 * sd, 3), "name": "glint", "duration": round(0.42 * sd, 3)})
    ev.append({"t": round(sc0 + 0.72 * sd, 3), "name": "flare"})
    ev.append({"t": round(tl["holdStart"], 3), "name": "hold"})
    return ev


# ---------------------------------------------------------------- étincelles (vidéo seulement : en jeu, des ParticleEmitter)
def make_sparks(n):
    out = []
    for j in range(n):
        bm = bmesh.new()
        bmesh.ops.create_icosphere(bm, subdivisions=1, radius=0.045)
        for v in bm.verts:
            v.co.z *= 3.5
        ob = new_obj(f"Spark{j:03d}", bm, M["fx"], None, coll_video)
        ob["ks_color"] = [1.0, 1.0, 1.0]; ob["ks_power"] = 0.0; ob["ks_alpha"] = 0.0
        ob.visible_shadow = False
        out.append(ob)
    return out


SPARKS = make_sparks(150)


def spark_plan(tl):
    rnd = random.Random(99 + tl["rank"])
    plan = []
    for (s, d, i) in tl["steps"]:
        for _ in range(4 * i):
            plan.append((s + rnd.uniform(0, 0.25), rnd.uniform(0.5, 0.9), Vector((rnd.uniform(-1.1, 1.1), -0.85, 1.42)),
                         Vector((rnd.uniform(-0.8, 0.8), rnd.uniform(-1.8, -0.6), rnd.uniform(1.0, 2.5))), i))
    burst = [20, 45, 80, 130][tl["rank"] - 1]
    for _ in range(burst):
        a = rnd.uniform(0, math.tau); sp = rnd.uniform(2.5, 7.5)
        v = Vector((math.cos(a) * sp * 0.55, math.sin(a) * sp * 0.55 - 1.0, rnd.uniform(3.5, 8.0)))
        plan.append((tl["climax"] + rnd.uniform(0, 0.12), rnd.uniform(0.8, 1.7), Vector((rnd.uniform(-0.6, 0.6), rnd.uniform(-0.4, 0.4), 1.4)), v, tl["rank"]))
    return plan[: len(SPARKS)]


def spark_state(sp, t):
    t0, life, p0, v, tier = sp
    u = (t - t0) / life
    if u < 0 or u > 1:
        return None
    dt = t - t0
    pos = p0 + v * dt + Vector((0, 0, -7.0 * dt * dt / 2))
    vel = v + Vector((0, 0, -7.0 * dt))
    rot = vel.normalized().to_track_quat("Z", "Y").to_matrix().to_4x4()
    col = lerp3((1, 0.97, 0.9), tier_color(tier), min(1, u * 6))  # blanc chaud une fraction de seconde, puis couleur de rareté
    return Matrix.Translation(pos) @ rot @ Matrix.Scale(1 - u * 0.7, 4), col, 9 * (1 - u) + 3, 1 - u ** 2


# ---------------------------------------------------------------- particules de présentation (vidéo ; en jeu : ParticleEmitter)
def make_pool(prefix, n, build):
    out = []
    for j in range(n):
        bm = bmesh.new(); build(bm)
        ob = new_obj(f"{prefix}{j:03d}", bm, M["fx"], None, coll_video)
        ob["ks_color"] = [1.0, 1.0, 1.0]; ob["ks_power"] = 0.0; ob["ks_alpha"] = 0.0
        ob.visible_shadow = False
        out.append(ob)
    return out


def _ember(bm):
    bmesh.ops.create_icosphere(bm, subdivisions=1, radius=0.035)


def _mote(bm):
    bmesh.ops.create_icosphere(bm, subdivisions=2, radius=0.06)


def _flare(bm):  # étoile à 4 branches (deux losanges croisés), dans le plan XZ
    for (ax, az, bx, bz) in ((1.0, 0, 0, 0.09), (0, 1.0, 0.09, 0), (0.45, 0.45, -0.05, 0.05), (-0.45, 0.45, 0.05, 0.05)):
        vs = [bm.verts.new((ax, 0, az)), bm.verts.new((bx, 0, bz)), bm.verts.new((-ax, 0, -az)), bm.verts.new((-bx, 0, -bz))]
        bm.faces.new(vs)


EMBERS = make_pool("Ember", 100, _ember)
MOTES = make_pool("Mote", 40, _mote)
FLARE = make_pool("Flare", 1, _flare)[0]
HERO_C = Vector((0, -0.4, 3.15))


def ember_state(tl, j, t):
    """Braises qui montent de la caisse ouverte (période = boucle de pose, donc boucle sans raccord)."""
    k, sc0 = tl["rank"], tl["revealStart"]
    if j >= 15 + 12 * k or t < sc0:
        return None
    rnd = random.Random(1000 + j)
    P = tl["hold"]
    ph = ((t - sc0) / P + rnd.random()) % 1.0
    x0, y0 = rnd.uniform(-0.9, 0.9), rnd.uniform(-0.55, 0.55)
    h = rnd.uniform(2.5, 4.5)
    wob = 0.15 * math.sin(2 * math.pi * (ph * 2 + rnd.random()))
    pos = Vector((x0 + wob, y0, 1.2 + h * ph))
    fade = seg(t, sc0, sc0 + 0.6)
    a = math.sin(math.pi * ph) * fade
    col = lerp3(tier_color(k), (1, 1, 1), 0.1 * rnd.random())
    return Matrix.Translation(pos) @ Matrix.Scale(0.5 + 0.6 * (1 - ph), 4), col, 4 + k, 0.85 * a


def mote_state(tl, j, t):
    """Lucioles en orbite autour de l'arme sur trois anneaux inclinés (vitesse = tours entiers par boucle)."""
    k, sc0 = tl["rank"], tl["showcaseStart"]
    if j >= 10 + 7 * k or t < sc0:
        return None
    rnd = random.Random(2000 + j)
    P = tl["hold"]
    ring = j % 3
    radius = [1.25, 1.55, 1.85][ring]
    turns = [1, -1, 2][ring]
    ang = 2 * math.pi * (turns * (t - sc0) / P + j / (10 + 7 * k))
    tilt = Matrix.Rotation(math.radians([20, -35, 60][ring]), 3, "X") @ Matrix.Rotation(math.radians(30 * ring), 3, "Y")
    pos = HERO_C + tilt @ Vector((radius * math.cos(ang), radius * math.sin(ang), 0.12 * math.sin(3 * ang)))
    a = seg(t, sc0, sc0 + 0.8) * (0.65 + 0.35 * math.sin(2 * math.pi * ((t - sc0) / P * 2 + rnd.random())))
    return Matrix.Translation(pos) @ Matrix.Scale(0.7, 4), tier_color(k), 5 + k, a


def flare_state(tl, t, cam_m):
    """Étoile de reflet à la pointe de l'arme à la fin du reflet."""
    sc0, sd = tl["showcaseStart"], tl["showcase"]
    t0 = sc0 + 0.72 * sd
    u = seg(t, t0 - 0.12, t0 + 0.4)
    if u <= 0 or u >= 1:
        return None
    anc = frame_state_cache["WeaponAnchor"]
    pos = anc @ Vector((0, -0.3, 1.25))
    sca = math.sin(math.pi * u) ** 1.5 * (0.3 + 0.07 * tl["rank"])
    rot = cam_m.to_quaternion().to_matrix().to_4x4() @ Matrix.Rotation(math.radians(90), 4, "X")  # face caméra
    rot = rot @ Matrix.Rotation(math.radians(90 * u), 4, "Y")
    return Matrix.Translation(pos) @ rot @ Matrix.Scale(sca + 0.001, 4), lerp3((1, 1, 1), tier_color(tl["rank"]), 0.3), 40, 1.0


frame_state_cache = {}


# ---------------------------------------------------------------- clés
def key_obj(ob, m, f):
    ob.matrix_basis = m
    ob.keyframe_insert("location", frame=f); ob.keyframe_insert("rotation_euler", frame=f); ob.keyframe_insert("scale", frame=f)


def key_fx(ob, col, power, alpha, f):
    ob["ks_color"] = list(col); ob["ks_power"] = float(power); ob["ks_alpha"] = float(alpha)
    for p in ('["ks_color"]', '["ks_power"]', '["ks_alpha"]'):
        ob.keyframe_insert(p, frame=f)


def stash(idblock, name):
    ad = idblock.animation_data
    if ad and ad.action:
        if "__" not in ad.action.name:  # action partagée objet + données déjà rangée : on la garde telle quelle
            ad.action.name = name
        ad.action.use_fake_user = True
        ad.action = None


OBJS = {o.name: o for o in bpy.data.objects}
timeline_all = {}
for r in RARITIES:
    tl = make_timeline(r)
    plan = spark_plan(tl)
    for f in range(1, tl["frames"] + 1):
        t = (f - 1) / FPS
        S = frame_state(tl, t)
        frame_state_cache.clear(); frame_state_cache.update(S)
        for pool, fn in ((EMBERS, ember_state), (MOTES, mote_state)):
            for j, ob in enumerate(pool):
                st = fn(tl, j, t)
                if st is None:
                    if f in (1, tl["frames"]) or fn(tl, j, t + 1 / FPS) is not None:
                        key_obj(ob, Matrix.Scale(0.0001, 4), f); key_fx(ob, (1, 1, 1), 0, 0, f)
                else:
                    m, col, pw, al = st
                    key_obj(ob, m, f); key_fx(ob, col, pw, al, f)
        stf = flare_state(tl, t, S["RevealCam"][0])
        if stf is None:
            key_obj(FLARE, Matrix.Scale(0.0001, 4), f); key_fx(FLARE, (1, 1, 1), 0, 0, f)
        else:
            m, col, pw, al = stf
            key_obj(FLARE, m, f); key_fx(FLARE, col, pw, al, f)
        for n, v in S.items():
            if n in ("RevealCam",):
                m, fov = v
                key_obj(cam, m, f)
                cam_data.angle = math.radians(fov); cam_data.keyframe_insert("lens", frame=f)
            elif n == "GlintLight":
                pos, e = v
                glint_light.location = pos; glint_light.keyframe_insert("location", frame=f)
                glint_light.data.energy = e; glint_light.data.keyframe_insert("energy", frame=f)
            elif n in ("CrateLight", "RevealLight"):
                col, e = v
                ld = OBJS[n].data; ld.color = col; ld.energy = e
                ld.keyframe_insert("color", frame=f); ld.keyframe_insert("energy", frame=f)
            elif isinstance(v, tuple):
                m, col, pw, al = v
                key_obj(OBJS[n], m, f); key_fx(OBJS[n], col, pw, al, f)
            else:
                key_obj(OBJS[n], v, f)
        for j, sp in enumerate(plan):
            st = spark_state(sp, t)
            t0, life = sp[0], sp[1]
            if st is None:
                if (t0 - 1 / FPS) <= t <= (t0 + life + 1 / FPS) or f in (1, tl["frames"]):
                    key_obj(SPARKS[j], Matrix.Scale(0.0001, 4), f); key_fx(SPARKS[j], (1, 1, 1), 0, 0, f)
            else:
                m, col, pw, al = st
                key_obj(SPARKS[j], m, f); key_fx(SPARKS[j], col, pw, al, f)
    for ob in bpy.data.objects:
        stash(ob, f"{ob.name}__{r}")
    for li in bpy.data.lights:
        stash(li, f"L_{li.name}__{r}")
    stash(cam_data, f"C_{cam_data.name}__{r}")
    meta = {k: v for k, v in tl.items() if k not in ("steps", "fake")}
    meta["steps"] = [list(s) for s in tl["steps"]]
    meta["fake"] = list(tl["fake"]) if tl["fake"] else None
    meta["events"] = events(tl)
    timeline_all[r] = meta
    sc["ks_timeline_" + r] = {"frames": tl["frames"]}
    print(f"{r}: {tl['frames']} images ({tl['duration']:.2f} s), ouverture à {tl['climax']:.2f} s, pose à {tl['holdStart']:.2f} s")

# interpolation linéaire partout (une clé par image)
for act in bpy.data.actions:
    for layer in getattr(act, "layers", []):
        for strip in layer.strips:
            for cb in strip.channelbags:
                for fc in cb.fcurves:
                    for kp in fc.keyframe_points:
                        kp.interpolation = "LINEAR"

txt = bpy.data.texts.new("KS_CRATE_TIMELINE.json")
txt.write(json.dumps(timeline_all, ensure_ascii=False, indent=1))
activate("Mythique")
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, "ks_caisses.blend"))
json.dump(timeline_all, open(os.path.join(OUT, "timeline.json"), "w"), ensure_ascii=False, indent=1)
print("OK", os.path.join(OUT, "ks_caisses.blend"))
