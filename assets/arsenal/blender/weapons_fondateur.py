# weapons_fondateur.py — FOND-001 : skins « Fondateur » (un par classe), les plus détaillés du jeu (au-dessus du Divin).
# Palette Fondateur : noir laqué, or royal, rouge impérial (lumineux). Mêmes gabarits / repères que les armes de la classe
# (voir weapons_<classe>.py) : la Handle et la prise ne changent pas, seule l'apparence change.
import math
import arsenal_lib as L
import weapons_katana as K
import weapons_shuriken as S
import weapons_fan as F
import weapons_blowgun as B

WEAPONS = []


def weapon(item_id, name, class_id, long=False):
    def deco(fn):
        w = {"itemId": item_id, "name": name, "classId": class_id, "rarity": "Fondateur", "build": fn}
        if long:
            w["handleRotY"] = 180
        WEAPONS.append(w)
        return fn
    return deco


def founder_mats():
    L.mat("laque", (14, 12, 14), "SmoothPlastic")      # noir laqué
    L.mat("or_royal", (232, 184, 72), "Metal")          # or royal
    L.mat("or_pale", (250, 222, 150), "Metal")          # rehauts d'or
    L.mat("rouge", (150, 14, 24), "SmoothPlastic")      # rouge impérial (laque)
    L.mat("rouge_feu", (255, 40, 50), "Neon")           # rouge impérial lumineux
    L.mat("lumiere_or", (255, 214, 120), "Neon")        # or lumineux


def beads(key, pts, r):
    for p in pts:
        L.sphere(key, r, loc=p, seg=8)


def circle_pts(center, radius, n, axis="Y", start=0.0):
    out = []
    for i in range(n):
        a = math.radians(start + i * 360 / n)
        if axis == "Y":
            out.append((center[0] + radius * math.sin(a), center[1], center[2] + radius * math.cos(a)))
        else:
            out.append((center[0] + radius * math.sin(a), center[1] + radius * math.cos(a), center[2]))
    return out


# ---------------------------------------------------------------- SAMOURAÏ
@weapon("skin_katana_fondateur", "Tenka, la lame du Fondateur", "Katana")
def tenka():
    founder_mats()
    L.mat("acier_noir", (40, 38, 44), "Metal")
    L.mat("damas", (150, 150, 160), "Metal")
    # poignée : same noir, tressage rouge serré, menuki dragons d'or, fuchi / kashira sculptés
    K.grip("laque", y0=-0.6, y1=0.55, r=0.088)
    L.wrap("rouge", -0.5, 0.47, 0.088, 12, loc_z=-0.06, size=0.046)
    for side in (1, -1):  # menuki : petits dragons (chaîne de perles d'or)
        for i in range(7):
            L.sphere("or_royal", 0.026 - 0.002 * i, loc=(side * 0.092, -0.15 + i * 0.05, -0.06 + 0.02 * math.sin(i * 1.3)), seg=8)
    L.cyl("or_royal", 0.1, 0.08, loc=(0, 0.515, -0.06))
    L.torus("or_pale", 0.1, 0.012, loc=(0, 0.48, -0.06), seg=24, mseg=6)
    L.cyl("or_royal", 0.105, 0.1, loc=(0, -0.65, -0.06), r2=0.08)
    beads("or_pale", circle_pts((0, -0.62, -0.06), 0.1, 12), 0.014)
    L.sphere("rouge_feu", 0.035, loc=(0, -0.71, -0.06), seg=10)       # joyau du pommeau
    # double gland rouge et or
    K.tassel("rouge", "or_royal", y=-0.68, drop=0.5)
    # garde : laque noire, anneau-dragon d'or, 8 pétales sculptés, bord perlé, rubis
    L.cyl("laque", 0.25, 0.06, loc=(0, 0.6, -0.06), seg=40)
    L.torus("or_royal", 0.25, 0.02, loc=(0, 0.6, -0.06), seg=40, mseg=8)
    beads("or_pale", circle_pts((0, 0.6, -0.06), 0.25, 24), 0.016)
    for i in range(8):  # pétales sculptés dans le plan de la garde (XZ), tournés autour de l'axe de la lame
        a = i * 45
        L.prism("or_royal", [(-0.05, 0.1), (0.05, 0.1), (0.035, 0.2), (0.0, 0.235), (-0.035, 0.2)], 0.075, plane="XY",
                loc=(0, 0.6, -0.06), rot=(90, a, 0))
    for p in circle_pts((0, 0.6, -0.06), 0.165, 8, start=22.5):
        L.sphere("rouge_feu", 0.022, loc=(p[0], p[1] + 0.035, p[2]), seg=8)
    K.habaki("or_royal", 0.635, length=0.11)
    # lame : acier noir, fil damassé, gravures d'or sur le shinogi, hamon rouge lumineux, pointe dorée
    L.blade("acier_noir", 3.25, 0.215, 0.075, start=0.7, sori=0.14, tip=0.12, loc=(0, 0, 0.02))
    L.blade("damas", 3.15, 0.06, 0.06, start=0.74, sori=0.14, tip=0.13, loc=(0, 0, -0.14))
    K.hamon("rouge_feu", 3.25, start=0.7, sori=0.14, steps=28, w=0.014)
    for side in (1, -1):  # inscriptions d'or (petits caractères) le long du shinogi
        for i in range(14):
            t = (i + 0.5) / 14
            y = 0.85 + t * 1.6
            z = 0.02 + 0.14 * ((y - 0.7) / 3.25) ** 2 - 0.055
            L.box("or_royal", (0.006, 0.05, 0.016 if i % 3 else 0.03), loc=(side * 0.034, y, z), rot=(0 if i % 2 else 35, 0, 0))
    # pointe : chape d'or sur le dos du kissaki (pièce unique qui suit la courbe)
    L.blade("or_pale", 0.5, 0.05, 0.085, start=3.42, sori=0.0, tip=0.6, edge_down=False, loc=(0, 0, 0.02 + 0.14 * 0.83 - 0.005))
    # couronne flottante au-dessus de la garde : 3 anneaux d'or, 5 éclats rouges
    for i, (r, tilt) in enumerate(((0.32, 0), (0.36, 60), (0.36, -60))):
        L.torus("or_royal" if i == 0 else "or_pale", r, 0.011, loc=(0, 0.72, -0.06), rot=(90, tilt, 0), seg=40, mseg=6)
    for p in circle_pts((0, 0.72, -0.06), 0.42, 5, start=36):
        L.ico("rouge_feu", 0.035, loc=p, sub=1, scale=(0.6, 0.6, 1.4))


# ---------------------------------------------------------------- NINJA
@weapon("skin_shuriken_fondateur", "Sceau du Fondateur", "Shuriken")
def sceau():
    founder_mats()
    L.mat("acier_noir", (36, 34, 40), "Metal")
    # trois couches d'étoile : noire (8 pointes), liseré or, cœur rouge lumineux
    L.star("acier_noir", 8, 0.76, 0.3, 0.06, twist=0.18)
    L.star("or_royal", 8, 0.62, 0.26, 0.072, twist=0.18, rot=(0, 0, 22.5))
    L.star("rouge_feu", 8, 0.42, 0.17, 0.09, twist=0.18)
    # médaillon central gravé (mon) : disques et anneaux concentriques, perles, rubis
    L.cyl("laque", 0.17, 0.11, rot=(0, 0, 0), seg=40, grip=True)
    for r in (0.19, 0.14, 0.09):
        L.torus("or_pale", r, 0.01, axis="Z", rot=(0, 0, 0), seg=36, mseg=6)
    beads("or_royal", circle_pts((0, 0, 0.05), 0.165, 16, axis="Z"), 0.012)
    for i in range(3):  # tomoe du mon
        a = math.radians(i * 120)
        L.sphere("rouge_feu", 0.03, loc=(0.06 * math.sin(a), 0.06 * math.cos(a), 0.055), scale=(1, 1, 0.5), seg=10)
    L.sphere("lumiere_or", 0.028, loc=(0, 0, 0.06), seg=10)
    # anneau de filigrane et 8 joyaux en orbite
    L.torus("or_royal", 0.68, 0.014, axis="Z", rot=(0, 0, 0), seg=64, mseg=6)
    beads("or_pale", circle_pts((0, 0, 0), 0.68, 32, axis="Z"), 0.012)
    for p in circle_pts((0, 0, 0), 0.8, 8, axis="Z", start=22.5):
        L.ico("rouge_feu", 0.035, loc=p, sub=1)


# ---------------------------------------------------------------- ÉVENTAIL
@weapon("skin_fan_fondateur", "Éventail impérial du Fondateur", "Fan")
def eventail():
    founder_mats()
    span, ribs, R = 160, 19, 1.75
    half = span / 2
    for i in range(ribs):  # baleines alternées laque noire / or incrusté
        a = -half + span * i / (ribs - 1)
        if i in (0, ribs - 1):  # baleines de garde sculptées : segments et perles
            L.rib("laque", R + 0.06, 0.1, 0.06, a, r0=-0.12, taper=0.8)
            r = math.radians(a)
            for k in range(7):
                d = 0.25 + k * 0.22
                L.sphere("or_royal", 0.03, loc=(d * math.sin(r), d * math.cos(r), 0.04 if i == 0 else -0.04), seg=8)
        else:
            L.rib("laque" if i % 2 else "or_royal", R * 0.98, 0.05, 0.025, a, r0=-0.1, taper=0.7)
    L.sector("laque", 0.55, R * 0.97, -half, half, thick=0.016, seg=(ribs - 1) * 2, pleats=1, pleat_h=0.018)
    # nuages d'or (arcs) et soleil rouge à rayons
    for k, (r, a0, a1) in enumerate(((0.8, -70, -30), (1.0, -55, -15), (1.25, 20, 65), (1.45, 35, 75), (0.9, 30, 55))):
        L.sector("or_royal", r, r + 0.05, a0, a1, thick=0.03, seg=10, loc=(0, 0, 0.02))
    L.cyl("rouge_feu", 0.28, 0.035, loc=(-0.25, 1.2, 0.03), rot=(0, 0, 0), seg=36)
    for i in range(16):
        a = math.radians(i * 22.5)
        L.box("or_pale", (0.025, 0.12, 0.03), loc=(-0.25 + 0.36 * math.sin(a), 1.2 + 0.36 * math.cos(a), 0.035), rot=(0, 0, -i * 22.5))
    # bord perlé d'or et liseré lumineux
    L.sector("lumiere_or", R * 0.95, R * 0.985, -half, half, thick=0.035, seg=40)
    pts = []
    for i in range(33):
        a = math.radians(-half + span * i / 32)
        pts.append((R * math.sin(a), R * math.cos(a), 0.0))
    beads("or_pale", pts, 0.022)
    # rivet joyau, poignée, double gland
    L.cyl("or_royal", 0.1, 0.14, rot=(0, 0, 0), seg=20)
    L.sphere("rouge_feu", 0.05, loc=(0, 0, 0.08), seg=10)
    L.box("laque", (0.17, 0.38, 0.11), loc=(0, -0.09, 0), bevel=0.02, grip=True)
    for sx in (-0.04, 0.04):
        L.cyl("rouge", 0.012, 0.45, loc=(sx, -0.3, -0.25), rot=(0, 0, 0), seg=6)
        L.cyl("or_royal", 0.035, 0.14, r2=0.012, loc=(sx, -0.3, -0.5), rot=(180, 0, 0), seg=10)


# ---------------------------------------------------------------- SARBACANE
@weapon("skin_blowgun_fondateur", "Souffle du Fondateur", "Blowgun")
def souffle():
    founder_mats()
    L.mat("jade", (30, 150, 100), "SmoothPlastic")
    B.tube("laque", r=0.082)
    L.cyl("rouge_feu", 0.03, 3.7, loc=(0, 1.2, 0), seg=10)
    for i in range(10):  # fentes laissant voir l'âme rouge
        y = 0.45 + i * 0.27
        L.box("rouge_feu", (0.03, 0.12, 0.02), loc=(0, y, 0.082))
    for y in (-0.6, 0.35, 1.0, 1.65, 2.3, 2.95):  # bagues d'or gravées (perles)
        L.cyl("or_royal", 0.092, 0.06, loc=(0, y, 0), seg=20)
        beads("or_pale", circle_pts((0, y, 0), 0.094, 12), 0.01)
    for i in range(60):  # dragon d'or enroulé (écailles)
        t = i / 59
        a = t * 6 * math.pi
        r = 0.115
        L.sphere("or_royal", 0.034 * (1.25 - 0.6 * t), loc=(r * math.sin(a), 0.2 + 2.8 * t, r * math.cos(a)), scale=(1, 1.3, 1), seg=8)
    # tête de dragon à la bouche : mâchoire, cornes, yeux rouges
    L.cyl("or_royal", 0.12, 0.38, r2=0.07, loc=(0, 3.25, 0.02), rot=(-90, 0, 0), seg=16)
    for sx in (1, -1):
        L.cyl("or_pale", 0.022, 0.32, r2=0.0, loc=(sx * 0.08, 3.1, 0.2), rot=(-35, 0, sx * 22), seg=8)
        L.sphere("rouge_feu", 0.025, loc=(sx * 0.07, 3.3, 0.1), seg=8)
    L.cyl("rouge_feu", 0.05, 0.06, loc=(0, 3.46, 0.02), seg=12)
    # poignée laquée, embout couronne, breloque de jade
    L.cyl("rouge", 0.095, 0.6, loc=(0, -0.02, 0), grip=True)
    L.wrap("or_royal", -0.25, 0.22, 0.095, 6, loc_z=0.0, size=0.04)
    B.mouthpiece("or_royal", r=0.1)
    for p in circle_pts((0, -0.86, 0), 0.08, 8):
        L.cyl("or_pale", 0.012, 0.06, r2=0.0, loc=p, rot=(90, 0, 0), seg=6)
    L.cyl("or_royal", 0.01, 0.3, loc=(0, 0.6, -0.24), rot=(0, 0, 0), seg=6)
    L.sphere("jade", 0.06, loc=(0, 0.6, -0.42), scale=(1, 0.5, 1.2), seg=12)
    L.torus("or_royal", 0.06, 0.008, loc=(0, 0.6, -0.42), axis="Y", seg=16, mseg=5)
