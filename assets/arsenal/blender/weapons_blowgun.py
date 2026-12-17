# weapons_blowgun.py — ARSENAL-001 · Sarbacane (classe Blowgun). Origine = main arrière, bouche vers +Y.
# Gabarit (comme _DefaultBlowgun) : tube de y = -0.7 à y ≈ 3.1, rayon ≈ 0.06 à 0.12 ; accessoires pendus jusqu'à z = -0.7.
import math
import arsenal_lib as L

WEAPONS = []


def weapon(item_id, name, rarity):
    def deco(fn):
        WEAPONS.append({"itemId": item_id, "name": name, "classId": "Blowgun", "rarity": rarity, "build": fn})
        return fn
    return deco


def tube(key, r=0.07, y0=-0.7, y1=3.1, seg=16):
    L.cyl(key, r, y1 - y0, loc=(0, (y0 + y1) / 2, 0), seg=seg)


def bands(key, ys, r, w=0.05):
    for y in ys:
        L.cyl(key, r, w, loc=(0, y, 0), seg=16)


def mouthpiece(key, y0=-0.7, r=0.09, length=0.18):
    L.cyl(key, r, length, r2=r * 0.7, loc=(0, y0 - length / 2 + 0.02, 0), rot=(90, 0, 0), seg=16)


def muzzle(key, y1=3.1, r=0.085, length=0.12):
    L.cyl(key, r * 0.8, length, r2=r, loc=(0, y1 + length / 2 - 0.02, 0), rot=(-90, 0, 0), seg=16)


# ---------------------------------------------------------------- COMMUN
@weapon("skin_blowgun_roseau", "Sarbacane de roseau", "Commun")
def roseau():
    L.mat("roseau", (138, 156, 84), "Wood")
    L.mat("noeud", (104, 118, 60), "Wood")
    L.mat("corde", (150, 126, 90), "Fabric")
    tube("roseau", r=0.06)
    for y in (0.2, 1.0, 1.8, 2.6):
        L.torus("noeud", 0.062, 0.014, loc=(0, y, 0), seg=16, mseg=6)
    L.cyl("corde", 0.075, 0.5, loc=(0, 0.0, 0), grip=True)
    mouthpiece("noeud", r=0.07)


@weapon("skin_blowgun_cerisier", "Fukiya de cerisier", "Commun")
def cerisier():
    L.mat("cerisier", (128, 62, 44), "Wood")
    L.mat("laiton", (180, 140, 70), "Metal")
    L.mat("cuir", (60, 36, 26), "Fabric")
    tube("cerisier", r=0.07)
    bands("laiton", (-0.55, 0.6, 1.6, 2.6), 0.078)
    L.cyl("cuir", 0.082, 0.55, loc=(0, 0.02, 0), grip=True)
    mouthpiece("laiton")
    muzzle("laiton")


@weapon("skin_blowgun_fer", "Tube de fer", "Commun")
def fer():
    L.mat("fer", (82, 84, 90), "Metal")
    L.mat("fer_s", (50, 50, 54), "Metal")
    L.mat("cuir", (84, 56, 36), "Fabric")
    tube("fer", r=0.065)
    bands("fer_s", (0.5, 1.5, 2.5), 0.075, w=0.07)
    L.cyl("cuir", 0.08, 0.6, loc=(0, 0.0, 0), grip=True)
    mouthpiece("fer_s", r=0.085)
    muzzle("fer_s", r=0.08)


@weapon("skin_blowgun_chasse", "Sarbacane du chasseur", "Commun")
def chasse():
    L.mat("bambou", (190, 164, 98), "Wood")
    L.mat("noeud", (150, 124, 70), "Wood")
    L.mat("cuir", (96, 62, 38), "Fabric")
    L.mat("plume", (226, 220, 206), "Fabric")
    tube("bambou", r=0.075)
    for y in (0.4, 1.3, 2.2):
        L.torus("noeud", 0.077, 0.016, loc=(0, y, 0), seg=16, mseg=6)
    L.cyl("cuir", 0.085, 0.5, loc=(0, 0.0, 0), grip=True)
    # carquois de fléchettes pendu sous la poignée
    L.cyl("cuir", 0.07, 0.42, loc=(0.0, 0.55, -0.32), seg=12)
    L.box("cuir", (0.02, 0.02, 0.24), loc=(0, 0.55, -0.15))
    for dx in (-0.025, 0.025):
        L.cyl("plume", 0.018, 0.08, r2=0.004, loc=(dx, 0.79, -0.32), seg=8)
    mouthpiece("noeud", r=0.085)


def spiral(key, y0, y1, r, turns, n, size=0.03):
    for i in range(n):
        t = i / (n - 1)
        a = t * turns * 2 * math.pi
        L.box(key, (size, size * 1.6, size), loc=(r * math.sin(a), y0 + (y1 - y0) * t, r * math.cos(a)), rot=(0, math.degrees(a), 0))


# ---------------------------------------------------------------- RARE
@weapon("skin_blowgun_laque", "Fukiya laqué", "Rare")
def laque():
    L.mat("laque", (150, 20, 26), "SmoothPlastic")
    L.mat("or", (222, 178, 84), "Metal")
    L.mat("noir", (20, 18, 20), "Fabric")
    tube("laque", r=0.075)
    bands("or", (-0.62, 0.32, 1.2, 2.0, 2.8), 0.083, w=0.04)
    L.cyl("noir", 0.085, 0.6, loc=(0, -0.02, 0), grip=True)
    mouthpiece("or", r=0.09)
    muzzle("or", r=0.09)
    for y in (0.7, 1.6, 2.4):  # petits mon (blasons) dorés
        L.cyl("or", 0.04, 0.02, loc=(0, y, 0.078), rot=(0, 0, 0), seg=12)


@weapon("skin_blowgun_os", "Sarbacane d'os", "Rare")
def os_():
    L.mat("os", (226, 214, 186), "SmoothPlastic")
    L.mat("joint", (150, 126, 90), "SmoothPlastic")
    L.mat("cuir", (52, 34, 26), "Fabric")
    L.mat("dent", (240, 236, 222), "SmoothPlastic")
    for i in range(6):  # segments d'os renflés
        y0 = -0.6 + i * 0.62
        L.cyl("os", 0.075, 0.56, r2=0.065, loc=(0, y0 + 0.28, 0), rot=(-90, 0, 0), seg=14)
        L.torus("joint", 0.075, 0.02, loc=(0, y0, 0), seg=16, mseg=6)
    L.cyl("cuir", 0.085, 0.55, loc=(0, 0.0, 0), grip=True)
    for a in range(0, 360, 60):  # couronne de dents à la bouche
        r = math.radians(a)
        L.cyl("dent", 0.02, 0.1, r2=0.0, loc=(math.sin(r) * 0.07, 3.12, math.cos(r) * 0.07), rot=(-90, 0, 0), seg=6)


@weapon("skin_blowgun_ebene", "Ébène incrusté", "Rare")
def ebene():
    L.mat("ebene", (34, 26, 24), "Wood")
    L.mat("argent", (206, 210, 218), "Metal")
    L.mat("cuir", (96, 30, 30), "Fabric")
    tube("ebene", r=0.072)
    spiral("argent", 0.4, 3.0, 0.074, 4, 64)
    bands("argent", (-0.6, 0.35, 3.02), 0.08, w=0.05)
    L.cyl("cuir", 0.082, 0.6, loc=(0, -0.02, 0), grip=True)
    mouthpiece("argent", r=0.085)
    muzzle("argent", r=0.085)


@weapon("skin_blowgun_aotake", "Bambou bleu", "Rare")
def aotake():
    L.mat("bambou", (64, 120, 150), "Wood")
    L.mat("noeud", (40, 84, 110), "Wood")
    L.mat("soie", (236, 236, 240), "Fabric")
    L.mat("gland", (200, 160, 60), "Fabric")
    tube("bambou", r=0.075)
    for y in (0.5, 1.3, 2.1, 2.9):
        L.torus("noeud", 0.077, 0.017, loc=(0, y, 0), seg=16, mseg=6)
    L.cyl("soie", 0.085, 0.55, loc=(0, 0.0, 0), grip=True)
    L.torus("gland", 0.08, 0.012, loc=(0, 0.35, 0), seg=16, mseg=5)
    L.cyl("gland", 0.012, 0.3, loc=(0, 0.35, -0.23), rot=(0, 0, 0), seg=6)
    L.cyl("gland", 0.04, 0.14, r2=0.012, loc=(0, 0.35, -0.42), rot=(180, 0, 0), seg=10)
    mouthpiece("noeud", r=0.085)


# ---------------------------------------------------------------- ÉPIQUE
@weapon("skin_blowgun_ryujin", "Souffle du Ryūjin", "Epique")
def ryujin():
    L.mat("bleu", (24, 50, 110), "Metal")
    L.mat("ecaille", (40, 90, 170), "Metal")
    L.mat("or", (226, 182, 84), "Metal")
    L.mat("souffle", (80, 220, 255), "Neon")
    tube("bleu", r=0.08, y1=2.75)
    for i in range(14):  # rangées d'écailles
        y = 0.45 + i * 0.16
        for k in range(6):
            a = math.radians(k * 60 + (i % 2) * 30)
            L.box("ecaille", (0.05, 0.08, 0.02), loc=(0.083 * math.sin(a), y, 0.083 * math.cos(a)), rot=(0, math.degrees(a), 0))
    L.cyl("or", 0.09, 0.6, loc=(0, -0.02, 0), grip=True)
    # tête de dragon à la bouche
    L.cyl("or", 0.1, 0.4, r2=0.06, loc=(0, 2.95, 0.02), rot=(-90, 0, 0), seg=12)
    for sx in (1, -1):
        L.cyl("or", 0.02, 0.3, r2=0.0, loc=(sx * 0.07, 2.78, 0.17), rot=(-30, 0, sx * 20), seg=8)
        L.sphere("souffle", 0.025, loc=(sx * 0.07, 2.98, 0.08), seg=8)
    L.cyl("souffle", 0.05, 0.06, loc=(0, 3.16, 0.02), seg=12)
    mouthpiece("or", r=0.09)


@weapon("skin_blowgun_hotaru", "Sarbacane des lucioles", "Epique")
def hotaru():
    import random
    rnd = random.Random(5)
    L.mat("bambou", (60, 70, 50), "Wood")
    L.mat("noeud", (40, 50, 34), "Wood")
    L.mat("luciole", (190, 255, 110), "Neon")
    L.mat("verre", (170, 230, 190), "Glass", alpha=0.4)
    L.mat("cuir", (50, 40, 30), "Fabric")
    tube("bambou", r=0.072)
    for y in (0.5, 1.4, 2.3):
        L.torus("noeud", 0.074, 0.017, loc=(0, y, 0), seg=16, mseg=6)
    L.cyl("verre", 0.09, 0.4, loc=(0, 1.85, 0), seg=16)  # lanterne de verre autour du tube
    for _ in range(10):
        a = rnd.uniform(0, 2 * math.pi)
        L.sphere("luciole", 0.022, loc=(0.18 * math.sin(a), rnd.uniform(0.4, 2.9), 0.18 * math.cos(a)), seg=8)
    L.cyl("cuir", 0.082, 0.55, loc=(0, 0.0, 0), grip=True)
    mouthpiece("noeud", r=0.085)
    muzzle("noeud", r=0.085)


@weapon("skin_blowgun_kabuto", "Carapace de scarabée", "Epique")
def kabuto():
    L.mat("carapace", (20, 40, 30), "Metal")
    L.mat("reflet", (60, 120, 80), "Metal")
    L.mat("fente", (120, 255, 120), "Neon")
    L.mat("cuir", (30, 26, 22), "Fabric")
    for i in range(8):  # segments de carapace
        y0 = -0.75 + i * 0.48
        L.cyl("carapace", 0.085, 0.42, r2=0.07, loc=(0, y0 + 0.21, 0), rot=(-90, 0, 0), seg=14)
        L.box("fente", (0.03, 0.05, 0.02), loc=(0, y0 + 0.45, 0.075))
        L.box("reflet", (0.04, 0.3, 0.02), loc=(0, y0 + 0.2, 0.082))
    L.cyl("cuir", 0.09, 0.55, loc=(0, 0.0, 0), grip=True)
    L.cyl("carapace", 0.03, 0.35, r2=0.0, loc=(0, 3.15, 0.12), rot=(-60, 0, 0), seg=8)  # corne
    mouthpiece("carapace", r=0.085)


@weapon("skin_blowgun_hanami", "Fukiya en fleurs", "Epique")
def hanami():
    L.mat("laque", (236, 170, 190), "SmoothPlastic")
    L.mat("bois", (80, 40, 40), "Wood")
    L.mat("petale", (255, 120, 170), "Neon")
    L.mat("or", (226, 182, 84), "Metal")
    tube("laque", r=0.072)
    for y in (0.6, 1.5, 2.4):  # couronnes de pétales lumineux
        for k in range(5):
            a = math.radians(k * 72)
            L.sphere("petale", 0.04, loc=(0.085 * math.sin(a), y, 0.085 * math.cos(a)), scale=(1, 0.5, 1), seg=8)
        L.torus("or", 0.076, 0.012, loc=(0, y, 0), seg=16, mseg=5)
    L.cyl("bois", 0.082, 0.55, loc=(0, 0.0, 0), grip=True)
    mouthpiece("or", r=0.085)
    muzzle("or", r=0.085)


# ---------------------------------------------------------------- LÉGENDAIRE
@weapon("skin_blowgun_tengu", "Bâton du tengu", "Legendaire")
def tengu():
    L.mat("rouge", (170, 24, 24), "SmoothPlastic")
    L.mat("noir", (20, 18, 20), "SmoothPlastic")
    L.mat("plume", (30, 30, 36), "Fabric")
    L.mat("vent", (140, 240, 255), "Neon")
    L.mat("or", (226, 182, 84), "Metal")
    tube("rouge", r=0.078)
    bands("noir", (0.5, 1.1, 1.7, 2.3), 0.084, w=0.08)
    L.cyl("noir", 0.088, 0.6, loc=(0, -0.02, 0), grip=True)
    for k in range(7):  # éventail de plumes du tengu près de la bouche
        a = -45 + k * 15
        L.prism("plume", [(-0.04, 0.0), (0.04, 0.0), (0.05, 0.45), (0.0, 0.55), (-0.05, 0.45)], 0.02, plane="YZ",
                loc=(0, 2.55, 0.08), rot=(a, 0, 0))
    L.torus("vent", 0.1, 0.015, loc=(0, 3.05, 0), seg=20, mseg=6)
    L.torus("vent", 0.14, 0.012, loc=(0, 3.25, 0), seg=20, mseg=6)
    mouthpiece("or", r=0.09)
    muzzle("or", r=0.095)


@weapon("skin_blowgun_seiryu", "Seiryū, le dragon azur", "Legendaire")
def seiryu():
    L.mat("tube", (230, 236, 244), "SmoothPlastic")
    L.mat("azur", (40, 110, 220), "Metal")
    L.mat("oeil", (120, 240, 255), "Neon")
    L.mat("or", (230, 186, 86), "Metal")
    tube("tube", r=0.07)
    for i in range(48):  # dragon azur enroulé en hélice
        t = i / 47
        a = t * 5 * math.pi
        L.sphere("azur", 0.05 * (1.3 - 0.7 * t), loc=(0.1 * math.sin(a), -0.3 + 3.2 * t, 0.1 * math.cos(a)), seg=8)
    L.sphere("azur", 0.09, loc=(0.0, -0.35, 0.12), scale=(1, 1.4, 1), seg=12)  # tête près de la main
    for sx in (1, -1):
        L.sphere("oeil", 0.025, loc=(sx * 0.05, -0.28, 0.19), seg=8)
    L.cyl("or", 0.08, 0.5, loc=(0, 0.1, 0), grip=True)
    mouthpiece("or", r=0.085)
    muzzle("or", r=0.085)


@weapon("skin_blowgun_kinzoku", "Canon d'or gravé", "Legendaire")
def kinzoku():
    L.mat("or", (238, 192, 84), "Metal")
    L.mat("coeur", (255, 250, 220), "Neon")
    L.mat("noir", (30, 26, 24), "Metal")
    L.cyl("coeur", 0.04, 3.7, loc=(0, 1.2, 0), seg=10)                 # âme lumineuse
    for i in range(9):  # segments d'or séparés par des fentes
        y0 = -0.7 + i * 0.42
        L.cyl("or", 0.082, 0.34, loc=(0, y0 + 0.17, 0), seg=16)
    for y in (0.9, 1.9, 2.8):  # anneaux flottants
        L.torus("or", 0.13, 0.014, loc=(0, y, 0), seg=24, mseg=6)
    L.cyl("noir", 0.09, 0.55, loc=(0, 0.0, 0), grip=True)
    mouthpiece("or", r=0.09)
    muzzle("or", r=0.1)


@weapon("skin_blowgun_doku", "Venin écarlate", "Legendaire")
def doku():
    L.mat("verre", (40, 30, 34), "Glass", alpha=0.35)
    L.mat("venin", (255, 30, 60), "Neon")
    L.mat("noir", (20, 16, 18), "Metal")
    L.mat("os", (226, 214, 190), "SmoothPlastic")
    tube("verre", r=0.085)
    L.cyl("venin", 0.04, 3.4, loc=(0, 1.25, 0), seg=10)
    for i in range(10):  # bulles de venin
        L.sphere("venin", 0.03, loc=(0.045 * math.sin(i * 2.1), 0.2 + i * 0.3, 0.045 * math.cos(i * 2.1)), seg=8)
    bands("noir", (-0.6, 0.35, 1.3, 2.2, 3.05), 0.092, w=0.06)
    L.cyl("noir", 0.095, 0.55, loc=(0, -0.02, 0), grip=True)
    for a in range(0, 360, 90):  # crochets à la bouche
        r = math.radians(a)
        L.cyl("os", 0.02, 0.16, r2=0.0, loc=(math.sin(r) * 0.08, 3.18, math.cos(r) * 0.08), rot=(-90, 0, 0), seg=6)
    mouthpiece("noir", r=0.095)


# ---------------------------------------------------------------- MYTHIQUE
@weapon("skin_blowgun_hiryu", "Hiryū, le dragon volant", "Mythique")
def hiryu():
    L.mat("ecaille", (120, 20, 24), "Metal")
    L.mat("or", (240, 196, 88), "Metal")
    L.mat("souffle", (255, 140, 40), "Neon")
    L.mat("aile", (255, 90, 60), "Neon")
    tube("ecaille", r=0.08, y1=2.7)
    for i in range(10):
        L.torus("or", 0.083, 0.012, loc=(0, 0.3 + i * 0.24, 0), seg=16, mseg=5)
    L.cyl("or", 0.09, 0.6, loc=(0, -0.02, 0), grip=True)
    L.cyl("ecaille", 0.11, 0.45, r2=0.06, loc=(0, 2.92, 0.03), rot=(-90, 0, 0), seg=12)  # tête
    for sx in (1, -1):
        L.cyl("or", 0.02, 0.32, r2=0.0, loc=(sx * 0.08, 2.75, 0.2), rot=(-30, 0, sx * 25), seg=8)
        L.prism("aile", [(0.0, 0.0), (0.6, 0.15), (0.45, -0.1), (0.3, -0.25)], 0.02, plane="XY",
                loc=(sx * 0.08, 2.2, 0.05), rot=(0, 0, 0) if sx > 0 else (0, 180, 0))
    L.cyl("souffle", 0.055, 0.08, loc=(0, 3.18, 0.03), seg=12)
    mouthpiece("or", r=0.09)


@weapon("skin_blowgun_hoshibue", "Flûte des étoiles", "Mythique")
def hoshibue():
    import random
    rnd = random.Random(8)
    L.mat("verre", (60, 60, 120), "Glass", alpha=0.35)
    L.mat("etoile", (240, 236, 255), "Neon")
    L.mat("or", (240, 200, 100), "Metal")
    L.mat("nuit", (20, 20, 50), "Fabric")
    tube("verre", r=0.085)
    for _ in range(26):
        a = rnd.uniform(0, 2 * math.pi)
        r = rnd.uniform(0, 0.05)
        L.ico("etoile", 0.014, loc=(r * math.sin(a), rnd.uniform(-0.4, 3.0), r * math.cos(a)))
    for y in (0.8, 1.7, 2.6):
        L.torus("or", 0.15, 0.013, loc=(0, y, 0), seg=24, mseg=5, rot=(90, 20, 0))
    L.cyl("nuit", 0.092, 0.55, loc=(0, -0.02, 0), grip=True)
    mouthpiece("or", r=0.095)
    muzzle("or", r=0.1)


@weapon("skin_blowgun_shinju", "Perle de l'abysse", "Mythique")
def shinju():
    L.mat("nacre", (236, 230, 240), "SmoothPlastic")
    L.mat("perle", (200, 240, 255), "Neon")
    L.mat("argent", (200, 210, 224), "Metal")
    L.mat("abysse", (16, 30, 60), "Fabric")
    for i in range(7):
        y0 = -0.6 + i * 0.52
        L.cyl("nacre", 0.08, 0.46, r2=0.07, loc=(0, y0 + 0.23, 0), rot=(-90, 0, 0), seg=16)
        L.torus("argent", 0.078, 0.014, loc=(0, y0, 0), seg=16, mseg=5)
    for i in range(6):  # perles flottantes
        a = math.radians(i * 60)
        L.sphere("perle", 0.04, loc=(0.17 * math.sin(a), 0.4 + i * 0.45, 0.17 * math.cos(a)), seg=10)
    L.cyl("abysse", 0.09, 0.55, loc=(0, -0.02, 0), grip=True)
    mouthpiece("argent", r=0.09)


@weapon("skin_blowgun_kaen", "Kaen, le souffle volcanique", "Mythique")
def kaen():
    L.mat("roche", (30, 24, 24), "Slate")
    L.mat("lave", (255, 90, 20), "Neon")
    L.mat("braise", (255, 190, 60), "Neon")
    L.mat("fer", (50, 44, 44), "Metal")
    tube("roche", r=0.09)
    for i in range(16):  # fissures de lave
        a = math.radians(i * 77)
        L.box("lave", (0.02, 0.22, 0.015), loc=(0.09 * math.sin(a), 0.1 + i * 0.19, 0.09 * math.cos(a)), rot=(0, math.degrees(a), 25))
    for i in range(5):  # braises en orbite
        a = math.radians(i * 72)
        L.ico("braise", 0.035, loc=(0.2 * math.sin(a), 2.2 + i * 0.18, 0.2 * math.cos(a)))
    L.cyl("fer", 0.1, 0.55, loc=(0, -0.02, 0), grip=True)
    L.cyl("lave", 0.06, 0.06, loc=(0, 3.13, 0), seg=12)
    mouthpiece("fer", r=0.1)


# ---------------------------------------------------------------- DIVIN (Robux uniquement, jamais en caisse)
def divine_tube(r=0.085):
    L.divine_mats()
    tube("nacre", r=r)
    L.cyl("lumiere", 0.035, 3.6, loc=(0, 1.2, 0), seg=10)
    bands("or_divin", (-0.62, 0.4, 1.2, 2.0, 2.8), r + 0.008, w=0.05)
    L.cyl("or_divin", r + 0.01, 0.6, loc=(0, -0.02, 0), grip=True)
    mouthpiece("or_divin", r=r + 0.01)
    muzzle("or_divin", r=r + 0.015)
    L.halo("or_divin", (0, 3.3, 0), 0.18, axis="Y", rays=10, ray_key="lumiere", ray_len=0.1)


@weapon("skin_blowgun_izanami", "Souffle d'Izanami", "Divin")
def izanami():
    divine_tube()
    L.mat("ame_divine", (200, 160, 255), "Neon")
    for i in range(6):
        a = math.radians(i * 60)
        L.sphere("ame_divine", 0.04, loc=(0.22 * math.sin(a), 0.6 + i * 0.4, 0.22 * math.cos(a)), scale=(1, 1.6, 1), seg=10)


@weapon("skin_blowgun_takemikazuchi", "Foudre de Takemikazuchi", "Divin")
def takemikazuchi():
    divine_tube()
    L.mat("foudre_divine", (170, 220, 255), "Neon")
    for i in range(14):  # éclair qui court le long du tube
        t = i / 13
        L.box("foudre_divine", (0.02, 0.26, 0.02), loc=(0.11 * (1 if i % 2 else -1), 0.2 + 2.8 * t, 0.05), rot=(0, 0, 25 if i % 2 else -25))


@weapon("skin_blowgun_ninigi", "Ninigi, l'envoyé du ciel", "Divin")
def ninigi():
    divine_tube()
    for i in range(3):  # trois trésors : miroir, joyau, épée miniature en orbite
        a = math.radians(i * 120)
        p = (0.26 * math.sin(a), 1.6, 0.26 * math.cos(a))
        if i == 0:
            L.cyl("lumiere", 0.08, 0.02, loc=p, rot=(0, 0, 90), seg=20)
        elif i == 1:
            L.sphere("lumiere", 0.06, loc=p, scale=(0.8, 1.2, 0.8), seg=10)
        else:
            L.box("or_divin", (0.02, 0.3, 0.05), loc=p)


@weapon("skin_blowgun_uzume", "Danse d'Uzume", "Divin")
def uzume():
    divine_tube()
    L.mat("ruban_divin", (255, 180, 220), "Neon")
    for k in range(4):  # rubans de danse
        a = math.radians(k * 90)
        for j in range(6):
            t = j / 5
            L.box("ruban_divin", (0.05, 0.12, 0.012), loc=((0.15 + 0.12 * t) * math.sin(a + t), 0.4 - 0.5 * t + k * 0.05, (0.15 + 0.12 * t) * math.cos(a + t) - 0.1 * t),
                  rot=(30 * t, math.degrees(a), 0))
