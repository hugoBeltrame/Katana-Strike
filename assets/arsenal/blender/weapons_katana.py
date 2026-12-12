# weapons_katana.py — ARSENAL-001 · Samouraï (classe Katana). Une fonction par arme, regroupées par rareté.
# Gabarit (comme _DefaultKatana) : poignée y ∈ [-0.55, 0.55], garde vers y = 0.6, lame jusqu'à y ≈ 3.8 (nodachi ≤ 4.3).
# Tranchant vers -Z. La hitbox du jeu ne dépend PAS du modèle : rester dans ce gabarit pour ne pas tromper le joueur.
import math
import arsenal_lib as L

WEAPONS = []


def weapon(item_id, name, rarity):
    def deco(fn):
        WEAPONS.append({"itemId": item_id, "name": name, "classId": "Katana", "rarity": rarity, "build": fn})
        return fn
    return deco


# ---------------------------------------------------------------- pièces communes
def grip(key, y0=-0.55, y1=0.55, r=0.085, oval=1.25):
    """Tsuka : cylindre ovale (plus haut que large)."""
    o = L.cyl(key, r, y1 - y0, loc=(0, (y0 + y1) / 2, -0.06), grip=True)
    o.scale = (1, 1, 1)
    return o


def tsuba_round(key, y, r=0.2, t=0.05):
    L.cyl(key, r, t, loc=(0, y, -0.06), seg=24)


def tsuba_square(key, y, s=0.36, t=0.05):
    L.box(key, (s, t, s), loc=(0, y, -0.06), bevel=0.015)


def tsuba_oval(key, y, rx=0.17, rz=0.21, t=0.05):
    o = L.cyl(key, 1, t, loc=(0, y, -0.06), seg=24)
    o.scale = (rx, 1, rz)


def habaki(key, y, length=0.09):
    L.box(key, (0.05, length, 0.17), loc=(0, y + length / 2, -0.08))


def caps(key, y0=-0.55, y1=0.55, r=0.095):
    """Fuchi (côté garde) et kashira (pommeau)."""
    L.cyl(key, r, 0.07, loc=(0, y1 - 0.035, -0.06))
    L.cyl(key, r, 0.08, loc=(0, y0 - 0.04, -0.06), r2=r * 0.8)


# ---------------------------------------------------------------- COMMUN
@weapon("skin_katana_minarai", "Lame de l'apprenti", "Commun")
def minarai():
    L.mat("acier", (196, 200, 206), "Metal")
    L.mat("fer", (58, 58, 62), "Metal")
    L.mat("tsuka", (34, 30, 30), "Fabric")
    L.mat("laiton", (176, 140, 72), "Metal")
    grip("tsuka")
    L.wrap("fer", -0.45, 0.45, 0.085, 6, loc_z=-0.06, size=0.045)
    caps("fer")
    tsuba_round("fer", 0.6, r=0.19)
    habaki("laiton", 0.625)
    L.blade("acier", 3.15, 0.2, 0.07, start=0.65, sori=0.12, tip=0.12, loc=(0, 0, 0.02))


@weapon("skin_katana_bokken", "Bokken de chêne", "Commun")
def bokken():
    L.mat("chene", (150, 104, 62), "Wood")
    L.mat("chene_f", (120, 80, 46), "Wood")
    L.mat("cuir", (70, 42, 26), "Fabric")
    grip("chene_f", r=0.09)
    L.cyl("cuir", 0.15, 0.04, loc=(0, 0.6, -0.06), seg=20)  # tsuba de cuir
    # lame de bois : section ronde aplatie, pas de tranchant vif
    o = L.blade("chene", 3.1, 0.21, 0.11, start=0.62, sori=0.1, tip=0.08, ridge=0.5, loc=(0, 0, 0.02))
    L.cyl("chene_f", 0.092, 0.06, loc=(0, -0.58, -0.06), r2=0.07)


@weapon("skin_katana_ashigaru", "Sabre d'ashigaru", "Commun")
def ashigaru():
    L.mat("acier", (170, 174, 180), "Metal")
    L.mat("fer", (44, 44, 48), "Metal")
    L.mat("tsuka", (96, 62, 38), "Fabric")
    L.mat("corde", (150, 120, 80), "Fabric")
    grip("tsuka")
    for i in range(5):
        L.torus("corde", 0.09, 0.012, loc=(0, -0.42 + i * 0.21, -0.06), seg=16, mseg=6)
    caps("fer")
    tsuba_square("fer", 0.6)
    habaki("fer", 0.625)
    L.blade("acier", 3.1, 0.23, 0.08, start=0.65, sori=0.05, tip=0.1, taper=0.85, loc=(0, 0, 0.02))


@weapon("skin_katana_wakizashi", "Long wakizashi", "Commun")
def wakizashi():
    L.mat("acier", (205, 208, 214), "Metal")
    L.mat("bronze", (128, 86, 52), "Metal")
    L.mat("tsuka", (110, 36, 28), "Fabric")
    L.mat("same", (225, 220, 205), "SmoothPlastic")
    grip("same", y0=-0.5, y1=0.5, r=0.08)
    L.wrap("tsuka", -0.4, 0.4, 0.08, 5, loc_z=-0.06, size=0.05)
    caps("bronze", y0=-0.5, y1=0.5, r=0.09)
    tsuba_oval("bronze", 0.56)
    habaki("bronze", 0.585)
    L.blade("acier", 2.7, 0.19, 0.07, start=0.61, sori=0.14, tip=0.13, loc=(0, 0, 0.02))


def hamon(key, length, start=0.65, sori=0.12, depth=0.15, z0=0.02, steps=20, w=0.012):
    """Ligne de trempe (hamon) ondulée de chaque côté de la lame."""
    for side in (1, -1):
        for i in range(steps):
            t = (i + 0.5) / steps
            y = start + t * length * 0.88
            z = z0 + sori * t * t - depth * (1 - 0.35 * t) + 0.012 * math.sin(i * 1.7)
            L.box(key, (0.004, length * 0.88 / steps * 1.05, w), loc=(side * 0.027 * (1 - 0.55 * t), y, z))


def menuki(key, y, z=-0.06, r=0.088):
    for side in (1, -1):
        L.sphere(key, 0.035, loc=(side * r, y, z), scale=(0.6, 1.6, 1), seg=10)


def tassel(cord_key, knot_key, y=-0.62, z=-0.06, drop=0.45):
    L.torus(cord_key, 0.05, 0.012, loc=(0, y - 0.04, z), axis="X", seg=14, mseg=5)
    L.cyl(cord_key, 0.012, drop, loc=(0, y - 0.09, z - drop / 2), rot=(0, 0, 0), seg=6)
    L.sphere(knot_key, 0.04, loc=(0, y - 0.09, z - drop), scale=(1, 1, 1.3), seg=10)
    L.cyl(knot_key, 0.045, 0.16, r2=0.015, loc=(0, y - 0.09, z - drop - 0.1), rot=(180, 0, 0), seg=10)


# ---------------------------------------------------------------- RARE
@weapon("skin_katana_sakuraba", "Lame aux pétales", "Rare")
def sakuraba():
    L.mat("acier", (214, 218, 224), "Metal")
    L.mat("hamon", (245, 245, 250), "SmoothPlastic")
    L.mat("soie", (232, 150, 170), "Fabric")
    L.mat("same", (250, 238, 240), "SmoothPlastic")
    L.mat("or", (226, 182, 86), "Metal")
    L.mat("fer", (52, 46, 50), "Metal")
    grip("same")
    L.wrap("soie", -0.45, 0.45, 0.085, 7, loc_z=-0.06, size=0.05)
    caps("or")
    menuki("or", 0.05)
    tsuba_round("fer", 0.6, r=0.2)
    for i in range(5):  # tsuba en fleur de cerisier
        a = math.radians(i * 72)
        L.cyl("soie", 0.07, 0.055, loc=(math.sin(a) * 0.15, 0.6, -0.06 + math.cos(a) * 0.15), seg=12)
    habaki("or", 0.625)
    L.blade("acier", 3.15, 0.2, 0.07, start=0.65, sori=0.13, tip=0.12, loc=(0, 0, 0.02))
    hamon("hamon", 3.15, sori=0.13)


@weapon("skin_katana_nodachi", "Nodachi du col", "Rare")
def nodachi():
    L.mat("acier", (200, 204, 212), "Metal")
    L.mat("hamon", (240, 242, 248), "SmoothPlastic")
    L.mat("tsuka", (30, 40, 70), "Fabric")
    L.mat("same", (220, 214, 196), "SmoothPlastic")
    L.mat("fer", (40, 40, 46), "Metal")
    L.mat("argent", (200, 204, 210), "Metal")
    grip("same", y0=-0.8, y1=0.55, r=0.09)
    L.wrap("tsuka", -0.7, 0.45, 0.09, 9, loc_z=-0.06, size=0.05)
    caps("argent", y0=-0.8, y1=0.55, r=0.1)
    tsuba_square("fer", 0.6, s=0.4)
    for sx in (1, -1):
        L.box("argent", (0.05, 0.06, 0.05), loc=(sx * 0.13, 0.6, -0.06 + 0.13), rot=(0, 0, 0))
        L.box("argent", (0.05, 0.06, 0.05), loc=(sx * 0.13, 0.6, -0.06 - 0.13))
    habaki("argent", 0.625)
    L.blade("acier", 3.65, 0.22, 0.075, start=0.65, sori=0.16, tip=0.1, loc=(0, 0, 0.02))
    hamon("hamon", 3.65, sori=0.16, depth=0.14)


@weapon("skin_katana_kuroi", "Lame d'encre", "Rare")
def kuroi():
    L.mat("encre", (28, 28, 34), "Metal")
    L.mat("fil", (210, 214, 222), "Metal")
    L.mat("tsuka", (150, 24, 30), "Fabric")
    L.mat("same", (20, 20, 22), "SmoothPlastic")
    L.mat("fer", (60, 18, 22), "Metal")
    grip("same")
    L.wrap("tsuka", -0.45, 0.45, 0.085, 7, loc_z=-0.06, size=0.05)
    caps("fer")
    tsuba_oval("fer", 0.6, rx=0.19, rz=0.22)
    habaki("fil", 0.625)
    L.blade("encre", 3.15, 0.21, 0.07, start=0.65, sori=0.11, tip=0.12, loc=(0, 0, 0.02))
    L.blade("fil", 3.1, 0.06, 0.03, start=0.68, sori=0.11, tip=0.14, loc=(0, 0, -0.13))


@weapon("skin_katana_tachi", "Tachi de cour", "Rare")
def tachi():
    L.mat("acier", (206, 210, 218), "Metal")
    L.mat("hamon", (246, 246, 250), "SmoothPlastic")
    L.mat("bronze", (150, 104, 56), "Metal")
    L.mat("tsuka", (60, 30, 70), "Fabric")
    L.mat("same", (236, 230, 214), "SmoothPlastic")
    L.mat("gland", (200, 60, 50), "Fabric")
    grip("same")
    L.wrap("tsuka", -0.45, 0.45, 0.085, 7, loc_z=-0.06, size=0.05)
    caps("bronze")
    menuki("bronze", -0.05)
    tsuba_oval("bronze", 0.6, rx=0.18, rz=0.24)
    for i in range(4):
        a = math.radians(45 + i * 90)
        L.cyl("tsuka", 0.035, 0.06, loc=(math.sin(a) * 0.12, 0.6, -0.06 + math.cos(a) * 0.15), seg=10)
    habaki("bronze", 0.625)
    L.blade("acier", 3.1, 0.2, 0.07, start=0.65, sori=0.26, tip=0.11, loc=(0, 0, 0.02))
    hamon("hamon", 3.1, sori=0.26)
    tassel("gland", "bronze")
