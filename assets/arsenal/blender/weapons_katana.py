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


def zigzag(key, y0, y1, z0, amp, n, x=0.03, w=0.02):
    """Éclair / veine en zigzag le long de la lame (de chaque côté)."""
    pts = [(y0 + (y1 - y0) * i / n, z0 + (amp if i % 2 else -amp)) for i in range(n + 1)]
    for side in (1, -1):
        for (ya, za), (yb, zb) in zip(pts, pts[1:]):
            lng = math.hypot(yb - ya, zb - za)
            ang = math.degrees(math.atan2(zb - za, yb - ya))
            L.box(key, (0.006, lng + w, w), loc=(side * x, (ya + yb) / 2, (za + zb) / 2), rot=(ang, 0, 0))


def spine_teeth(key, y0, y1, n, z, h=0.08):
    for i in range(n):
        y = y0 + (y1 - y0) * (i + 0.5) / n
        L.prism(key, [(y - 0.07, z), (y + 0.07, z), (y + 0.05, z + h)], 0.03, plane="YZ")


# ---------------------------------------------------------------- ÉPIQUE
@weapon("skin_katana_raiden", "Lame de l'orage", "Epique")
def raiden():
    L.mat("acier", (60, 64, 80), "Metal")
    L.mat("eclair", (120, 200, 255), "Neon")
    L.mat("tsuka", (24, 30, 60), "Fabric")
    L.mat("argent", (210, 216, 230), "Metal")
    grip("tsuka")
    L.wrap("argent", -0.45, 0.45, 0.085, 8, loc_z=-0.06, size=0.045)
    caps("argent")
    tsuba_round("argent", 0.6, r=0.17)
    for i in range(8):  # pointes d'éclair autour de la garde
        a = math.radians(i * 45)
        L.prism("eclair", [(-0.03, 0.17), (0.03, 0.17), (0.0, 0.3)], 0.04, plane="YZ", loc=(0, 0.6, -0.06), rot=(-i * 45, 0, 0))
    habaki("argent", 0.625)
    L.blade("acier", 3.15, 0.21, 0.07, start=0.65, sori=0.12, tip=0.12, loc=(0, 0, 0.02))
    zigzag("eclair", 0.8, 3.4, -0.06, 0.035, 9, x=0.028)


@weapon("skin_katana_kitsune", "Croc du renard", "Epique")
def kitsune():
    L.mat("acier", (236, 236, 240), "Metal")
    L.mat("feu", (255, 120, 40), "Neon")
    L.mat("tsuka", (236, 236, 236), "Fabric")
    L.mat("laque", (190, 30, 30), "SmoothPlastic")
    L.mat("or", (230, 186, 90), "Metal")
    grip("laque")
    L.wrap("tsuka", -0.45, 0.45, 0.085, 8, loc_z=-0.06, size=0.05)
    caps("or")
    menuki("or", 0.0)
    L.cyl("laque", 0.17, 0.05, loc=(0, 0.6, -0.06), seg=20)
    for sx in (1, -1):  # oreilles de renard sur la garde (dans le plan de la garde, vers le haut)
        L.prism("laque", [(-0.06, 0.08), (0.06, 0.08), (sx * 0.02, 0.3)], 0.05, plane="YZ", loc=(sx * 0.07, 0.6, -0.04), rot=(0, 0, 0))
    habaki("or", 0.625)
    L.blade("acier", 3.15, 0.2, 0.07, start=0.65, sori=0.14, tip=0.14, loc=(0, 0, 0.02))
    L.blade("feu", 3.05, 0.03, 0.03, start=0.7, sori=0.14, tip=0.16, loc=(0, 0, -0.165))
    tassel("feu", "or", drop=0.35)


@weapon("skin_katana_ryu", "Dent du dragon", "Epique")
def ryu():
    L.mat("jade", (40, 140, 100), "Metal")
    L.mat("or", (232, 188, 80), "Metal")
    L.mat("oeil", (255, 60, 40), "Neon")
    L.mat("tsuka", (20, 60, 40), "Fabric")
    grip("or")
    L.wrap("tsuka", -0.45, 0.45, 0.085, 8, loc_z=-0.06, size=0.05)
    caps("or")
    # garde : tête de dragon (museau vers l'avant, cornes)
    L.box("or", (0.2, 0.22, 0.3), loc=(0, 0.62, -0.02), bevel=0.04)
    for sx in (1, -1):
        L.cyl("or", 0.025, 0.28, r2=0.0, loc=(sx * 0.08, 0.55, 0.2), rot=(-35, 0, sx * 15), seg=8)
        L.sphere("oeil", 0.03, loc=(sx * 0.1, 0.68, 0.06), seg=8)
    L.blade("jade", 3.15, 0.22, 0.075, start=0.72, sori=0.12, tip=0.12, loc=(0, 0, 0.04))
    spine_teeth("or", 0.9, 3.3, 10, 0.06, h=0.07)


@weapon("skin_katana_yuki", "Lame de givre", "Epique")
def yuki():
    L.mat("glace", (200, 230, 250), "SmoothPlastic")
    L.mat("givre", (150, 230, 255), "Neon")
    L.mat("tsuka", (240, 246, 250), "Fabric")
    L.mat("argent", (190, 200, 214), "Metal")
    grip("argent")
    L.wrap("tsuka", -0.45, 0.45, 0.085, 8, loc_z=-0.06, size=0.05)
    caps("argent")
    for i in range(6):  # garde en flocon (6 branches)
        L.box("givre", (0.03, 0.04, 0.42), loc=(0, 0.6, -0.06), rot=(i * 30, 0, 0))
    L.cyl("argent", 0.08, 0.06, loc=(0, 0.6, -0.06), seg=12)
    habaki("argent", 0.625)
    L.blade("glace", 3.15, 0.2, 0.07, start=0.65, sori=0.1, tip=0.12, loc=(0, 0, 0.02))
    L.blade("givre", 3.05, 0.025, 0.03, start=0.7, sori=0.1, tip=0.14, loc=(0, 0, -0.17))
    for i in range(5):  # éclats de glace sur le dos
        y = 1.0 + i * 0.5
        L.ico("glace", 0.05, loc=(0, y, 0.04 + 0.1 * ((y - 0.65) / 3.15) ** 2), scale=(0.6, 1.4, 1.0))


def orbit_spheres(key, y0, y1, n, r, size, z=-0.06, seed=1):
    import random
    rnd = random.Random(seed)
    for i in range(n):
        y = y0 + (y1 - y0) * i / max(1, n - 1)
        a = rnd.uniform(0, 2 * math.pi)
        L.sphere(key, size * rnd.uniform(0.7, 1.2), loc=(r * math.sin(a), y, z + r * math.cos(a)), scale=(1, 0.5, 1), seg=8)


# ---------------------------------------------------------------- LÉGENDAIRE
@weapon("skin_katana_taiyo", "Lame du soleil levant", "Legendaire")
def taiyo():
    L.mat("or", (240, 196, 90), "Metal")
    L.mat("soleil", (255, 80, 40), "Neon")
    L.mat("rayon", (255, 200, 90), "Neon")
    L.mat("acier", (250, 236, 210), "Metal")
    L.mat("tsuka", (150, 20, 24), "Fabric")
    grip("or")
    L.wrap("tsuka", -0.45, 0.45, 0.085, 9, loc_z=-0.06, size=0.05)
    caps("or")
    L.cyl("soleil", 0.2, 0.06, loc=(0, 0.62, -0.06), seg=28)
    for i in range(12):
        L.prism("rayon", [(-0.03, 0.2), (0.03, 0.2), (0.0, 0.36 if i % 2 else 0.29)], 0.035, plane="YZ", loc=(0, 0.62, -0.06), rot=(-i * 30, 0, 0))
    habaki("or", 0.65)
    L.blade("acier", 3.15, 0.21, 0.07, start=0.7, sori=0.13, tip=0.12, loc=(0, 0, 0.02))
    L.blade("rayon", 3.05, 0.03, 0.03, start=0.75, sori=0.13, tip=0.15, loc=(0, 0, -0.17))
    zigzag("soleil", 0.85, 3.3, -0.09, 0.02, 14, x=0.028, w=0.016)


@weapon("skin_katana_shinigami", "Lame du shinigami", "Legendaire")
def shinigami():
    L.mat("nuit", (18, 16, 22), "Metal")
    L.mat("ame", (170, 90, 255), "Neon")
    L.mat("os", (226, 220, 200), "SmoothPlastic")
    L.mat("chaine", (80, 80, 90), "Metal")
    grip("nuit")
    for i in range(9):  # chaîne enroulée autour de la poignée
        L.torus("chaine", 0.095, 0.014, loc=(0, -0.45 + i * 0.11, -0.06), axis="Y" if i % 2 else "X", seg=12, mseg=5)
    L.sphere("os", 0.17, loc=(0, 0.66, -0.04), scale=(1, 0.9, 1.1), seg=14)  # garde en crâne
    for sx in (1, -1):
        L.sphere("ame", 0.04, loc=(sx * 0.06, 0.8, 0.0), seg=8)
    L.cyl("os", 0.1, 0.1, loc=(0, -0.6, -0.06), r2=0.06)
    L.blade("nuit", 3.2, 0.26, 0.07, start=0.78, sori=0.22, tip=0.2, taper=0.6, loc=(0, 0, 0.06))
    L.blade("ame", 3.1, 0.035, 0.03, start=0.82, sori=0.22, tip=0.22, taper=0.6, loc=(0, 0, -0.18))
    orbit_spheres("ame", 1.2, 3.3, 6, 0.18, 0.04, z=0.0, seed=4)


@weapon("skin_katana_kaminari", "Nodachi du tonnerre", "Legendaire")
def kaminari():
    L.mat("acier", (210, 220, 240), "Metal")
    L.mat("arc", (130, 190, 255), "Neon")
    L.mat("tsuka", (30, 30, 50), "Fabric")
    L.mat("argent", (200, 206, 220), "Metal")
    grip("argent", y0=-0.8, y1=0.55, r=0.09)
    L.wrap("tsuka", -0.7, 0.45, 0.09, 10, loc_z=-0.06, size=0.05)
    caps("argent", y0=-0.8, y1=0.55, r=0.1)
    tsuba_round("argent", 0.6, r=0.21)
    habaki("argent", 0.625)
    L.blade("acier", 3.6, 0.22, 0.075, start=0.65, sori=0.15, tip=0.1, loc=(0, 0, 0.02))
    for i, y in enumerate((1.2, 2.0, 2.8, 3.5)):  # anneaux d'énergie autour de la lame
        t = (y - 0.65) / 3.6
        L.torus("arc", 0.2 - 0.02 * i, 0.012, loc=(0, y, -0.08 + 0.15 * t * t), seg=24, mseg=6)
    zigzag("arc", 0.8, 3.9, -0.07, 0.03, 12, x=0.03)


@weapon("skin_katana_sakurao", "Reine des cerisiers", "Legendaire")
def sakurao():
    L.mat("acier", (250, 236, 242), "Metal")
    L.mat("petale", (255, 130, 180), "Neon")
    L.mat("bois", (80, 40, 40), "Wood")
    L.mat("or", (236, 196, 110), "Metal")
    L.mat("soie", (240, 160, 190), "Fabric")
    grip("bois")
    L.wrap("soie", -0.45, 0.45, 0.085, 9, loc_z=-0.06, size=0.05)
    caps("or")
    for i in range(5):  # garde en branche fleurie
        a = math.radians(i * 72 + 10)
        L.cyl("bois", 0.025, 0.22, loc=(math.sin(a) * 0.1, 0.6, -0.06 + math.cos(a) * 0.1), rot=(90 - i * 72, 0, 0), seg=6)
        L.sphere("petale", 0.06, loc=(math.sin(a) * 0.21, 0.6, -0.06 + math.cos(a) * 0.21), scale=(1, 0.4, 1), seg=10)
    habaki("or", 0.625)
    L.blade("acier", 3.15, 0.2, 0.07, start=0.65, sori=0.13, tip=0.12, loc=(0, 0, 0.02))
    hamon("petale", 3.15, sori=0.13)
    orbit_spheres("petale", 0.9, 3.5, 9, 0.2, 0.05, z=-0.02, seed=7)


def helix(key, y0, y1, r, turns, n, size, z=-0.06, taper=0.5):
    for i in range(n):
        t = i / (n - 1)
        a = t * turns * 2 * math.pi
        L.sphere(key, size * (1 - taper * t), loc=(r * math.sin(a), y0 + (y1 - y0) * t, z + r * math.cos(a)), seg=8)


# ---------------------------------------------------------------- MYTHIQUE
@weapon("skin_katana_orochi", "Orochi, le serpent à huit têtes", "Mythique")
def orochi():
    L.mat("acier", (40, 30, 34), "Metal")
    L.mat("sang", (255, 40, 50), "Neon")
    L.mat("or", (236, 190, 84), "Metal")
    L.mat("tsuka", (90, 16, 20), "Fabric")
    grip("or")
    L.wrap("tsuka", -0.45, 0.45, 0.085, 9, loc_z=-0.06, size=0.05)
    caps("or")
    for i in range(8):  # huit têtes de serpent autour de la garde
        a = math.radians(i * 45)
        L.cyl("or", 0.035, 0.22, r2=0.015, loc=(0.18 * math.sin(a), 0.62, -0.06 + 0.18 * math.cos(a)), rot=(-90 + 25 * math.cos(a), 0, 25 * math.sin(a)), seg=8)
        L.sphere("sang", 0.022, loc=(0.24 * math.sin(a), 0.72, -0.06 + 0.24 * math.cos(a)), seg=6)
    L.cyl("or", 0.13, 0.08, loc=(0, 0.6, -0.06), seg=16)
    L.blade("acier", 3.2, 0.22, 0.075, start=0.68, sori=0.14, tip=0.12, loc=(0, 0, 0.02))
    L.blade("sang", 3.1, 0.04, 0.03, start=0.72, sori=0.14, tip=0.14, loc=(0, 0, -0.165))
    helix("or", 0.8, 3.6, 0.15, 3.5, 40, 0.045, z=-0.06)


@weapon("skin_katana_gekko", "Gekkō, l'éclat de lune", "Mythique")
def gekko():
    L.mat("verre", (200, 220, 255), "Glass", alpha=0.35)
    L.mat("lune", (210, 230, 255), "Neon")
    L.mat("argent", (220, 226, 240), "Metal")
    L.mat("tsuka", (30, 30, 70), "Fabric")
    grip("argent")
    L.wrap("tsuka", -0.45, 0.45, 0.085, 9, loc_z=-0.06, size=0.05)
    caps("argent")
    L.torus("lune", 0.2, 0.025, loc=(0, 0.6, -0.06), seg=28, mseg=6)
    L.blade("verre", 3.2, 0.22, 0.08, start=0.65, sori=0.12, tip=0.12, loc=(0, 0, 0.02))
    L.blade("lune", 3.0, 0.05, 0.03, start=0.75, sori=0.12, tip=0.14, loc=(0, 0, -0.07))
    for i, y in enumerate((1.3, 2.3, 3.3)):  # croissants de lune en orbite
        a = math.radians(i * 120)
        o = L.torus("argent", 0.1, 0.018, loc=(0.25 * math.sin(a), y, -0.06 + 0.25 * math.cos(a)), seg=16, mseg=5, rot=(0, 90, 0))


@weapon("skin_katana_kokuen", "Kokuen, la flamme noire", "Mythique")
def kokuen():
    L.mat("nuit", (14, 12, 16), "Metal")
    L.mat("flamme", (180, 60, 255), "Neon")
    L.mat("braise", (255, 70, 160), "Neon")
    L.mat("tsuka", (30, 16, 40), "Fabric")
    grip("nuit")
    L.wrap("flamme", -0.45, 0.45, 0.085, 9, loc_z=-0.06, size=0.04)
    caps("nuit")
    tsuba_oval("nuit", 0.6, rx=0.19, rz=0.24)
    L.blade("nuit", 3.2, 0.23, 0.075, start=0.65, sori=0.15, tip=0.14, loc=(0, 0, 0.02))
    for i in range(12):  # flammes noires-violettes qui lèchent le dos
        t = i / 11
        y = 0.9 + 2.7 * t
        z = 0.03 + 0.15 * ((y - 0.65) / 3.2) ** 2
        L.prism("flamme", [(-0.08, 0.0), (0.08, 0.0), (0.02 + 0.03 * (i % 2), 0.22 - 0.08 * t)], 0.03, plane="YZ", loc=(0, y, z))
    zigzag("braise", 0.85, 3.5, -0.12, 0.02, 12, x=0.03, w=0.015)


@weapon("skin_katana_seiten", "Seiten, le ciel fendu", "Mythique")
def seiten():
    L.mat("acier", (230, 236, 250), "Metal")
    L.mat("ciel", (90, 200, 255), "Neon")
    L.mat("or", (240, 200, 100), "Metal")
    L.mat("tsuka", (240, 240, 250), "Fabric")
    grip("or")
    L.wrap("tsuka", -0.45, 0.45, 0.085, 9, loc_z=-0.06, size=0.05)
    caps("or")
    for i in range(10):  # halo d'étoiles à la garde
        a = math.radians(i * 36)
        L.ico("ciel", 0.035, loc=(0.24 * math.sin(a), 0.6, -0.06 + 0.24 * math.cos(a)))
    L.torus("or", 0.17, 0.02, loc=(0, 0.6, -0.06), seg=28, mseg=6)
    L.blade("acier", 3.2, 0.21, 0.07, start=0.65, sori=0.12, tip=0.12, loc=(0, 0, 0.02))
    hamon("ciel", 3.2, sori=0.12)
    for y in (1.1, 1.9, 2.7, 3.4):  # anneaux de runes
        t = (y - 0.65) / 3.2
        L.torus("or", 0.17, 0.01, loc=(0, y, -0.08 + 0.12 * t * t), seg=24, mseg=5)
        L.torus("ciel", 0.2, 0.008, loc=(0, y + 0.04, -0.08 + 0.12 * t * t), seg=24, mseg=5)


def divine_katana(blade_len=3.2, sori=0.12, guard_rays=12, orbit=6, length_back=0.55):
    """Base commune des lames Divines : poignée nacre et or, auréole à la garde, lame lumineuse cerclée d'or."""
    L.divine_mats()
    grip("nacre", y0=-length_back, y1=0.55)
    L.wrap("or_divin", -length_back + 0.1, 0.45, 0.085, 9, loc_z=-0.06, size=0.045)
    caps("or_divin", y0=-length_back, y1=0.55)
    L.halo("or_divin", (0, 0.62, -0.06), 0.24, axis="Y", rays=guard_rays, ray_key="lumiere", ray_len=0.14)
    L.cyl("lumiere", 0.1, 0.07, loc=(0, 0.62, -0.06), seg=20)
    habaki("or_divin", 0.65)
    L.blade("lumiere", blade_len, 0.2, 0.07, start=0.7, sori=sori, tip=0.12, loc=(0, 0, 0.02))
    L.blade("or_divin", blade_len - 0.1, 0.05, 0.075, start=0.72, sori=sori, tip=0.1, loc=(0, 0, 0.035), edge_down=True)
    orbit_spheres("lumiere", 1.0, blade_len, orbit, 0.24, 0.035, z=-0.04, seed=31)


# ---------------------------------------------------------------- DIVIN (Robux uniquement, jamais en caisse)
@weapon("skin_katana_kusanagi", "Kusanagi, l'épée des cieux", "Divin")
def kusanagi():
    divine_katana()
    for i in range(3):  # nuages d'or flottants le long du dos
        y = 1.4 + i * 0.8
        for k in range(3):
            L.sphere("or_divin", 0.06 - 0.01 * k, loc=(0, y + k * 0.08, 0.16 + 0.03 * k), scale=(0.8, 1, 0.7), seg=10)


@weapon("skin_katana_habakiri", "Ame-no-Habakiri", "Divin")
def habakiri():
    divine_katana(blade_len=3.5, sori=0.08, guard_rays=8, length_back=0.75)
    L.mat("serpent", (240, 120, 140), "Neon")
    helix("serpent", 0.8, 3.9, 0.17, 4, 46, 0.04, z=-0.05)


@weapon("skin_katana_totsuka", "Totsuka divine", "Divin")
def totsuka():
    divine_katana(blade_len=3.1, sori=0.0, guard_rays=16)
    for i in range(10):  # dix poignes de lumière (totsuka = « dix poings »)
        y = 0.95 + i * 0.28
        L.torus("or_divin", 0.15, 0.01, loc=(0, y, -0.08), seg=20, mseg=5)


@weapon("skin_katana_izanagi", "Lame d'Izanagi", "Divin")
def izanagi():
    divine_katana(blade_len=3.25, sori=0.16, guard_rays=12)
    L.mat("lance", (170, 220, 255), "Neon")
    for i, y in enumerate((1.5, 2.6)):  # lances célestes croisées en orbite
        L.cyl("lance", 0.012, 0.7, loc=(0.25 if i else -0.25, y, 0.1), rot=(-90, 0, 30 if i else -30), seg=6)
        L.ico("lance", 0.04, loc=(0.25 if i else -0.25, y + 0.35, 0.1))
