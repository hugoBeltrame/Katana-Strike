# weapons_shuriken.py — ARSENAL-001 · Ninja (classe Shuriken). Armes de LANCER, posées à plat (plan XY), pointe vers +Y,
# origine = centre (point de prise entre les doigts). Gabarit (comme _DefaultShuriken) : rayon ≤ 0.8, épaisseur ≤ 0.2.
# Le modèle sert aussi de projectile (VFXController) : garder une forme lisible en vol et en rotation.
import math
import arsenal_lib as L

WEAPONS = []


def weapon(item_id, name, rarity, long=False):
    """long = arme allongée (kunaï, aiguilles, tantō, saï) : la Handle est tournée de 180° dans le plan pour que la pointe
    sorte des doigts vers l'avant (vérifié en vue FPS) ; une étoile symétrique n'en a pas besoin."""
    def deco(fn):
        w = {"itemId": item_id, "name": name, "classId": "Shuriken", "rarity": rarity, "build": fn}
        if long:
            w["handleRotY"] = 180
        WEAPONS.append(w)
        return fn
    return deco


def kunai_body(blade_key, grip_key, ring_key, length=1.5, blade_len=0.72, width=0.26, ring_r=0.12, wraps=0, wrap_key=None):
    """Kunaï à plat : lame en feuille vers +Y, poignée vers -Y, anneau au bout."""
    y0 = -length / 2
    gl = length - blade_len - ring_r * 2
    L.cyl(grip_key, 0.045, gl, loc=(0, y0 + ring_r * 2 + gl / 2, 0), grip=True)
    L.torus(ring_key, ring_r, 0.022, loc=(0, y0 + ring_r, 0), axis="Z", rot=(0, 0, 0), seg=20)
    leaf = []
    n = 14
    for i in range(n + 1):
        t = i / n
        w = width / 2 * math.sin(math.pi * min(1, t * 1.15)) ** 0.8 * (1 - t) ** 0.35
        leaf.append((w, t))
    outline = [(w, y0 + ring_r * 2 + gl + t * blade_len) for (w, t) in leaf] + \
              [(-w, y0 + ring_r * 2 + gl + t * blade_len) for (w, t) in reversed(leaf[1:-1])]
    L.prism(blade_key, outline, 0.05, plane="XY", edge=0.05)
    if wraps and wrap_key:
        for i in range(wraps):
            y = y0 + ring_r * 2 + gl * (i + 0.5) / wraps
            L.torus(wrap_key, 0.05, 0.012, loc=(0, y, 0), axis="Y", seg=12, mseg=5)


# ---------------------------------------------------------------- COMMUN
@weapon("skin_shuriken_kunai", "Kunaï de fer", "Commun", long=True)
def kunai():
    L.mat("fer", (92, 94, 100), "Metal")
    L.mat("corde", (120, 96, 70), "Fabric")
    L.mat("fer_s", (58, 58, 62), "Metal")
    kunai_body("fer", "corde", "fer_s", wraps=5, wrap_key="fer_s")


@weapon("skin_shuriken_bo", "Bō-shuriken", "Commun", long=True)
def bo():
    L.mat("acier", (150, 154, 160), "Metal")
    L.mat("tissu", (60, 46, 40), "Fabric")
    # trois aiguilles en éventail, liées au centre
    for a in (-14, 0, 14):
        r = math.radians(a)
        L.cyl("acier", 0.03, 1.1, rot=(-90, 0, -a), loc=(math.sin(r) * 0.05, math.cos(r) * 0.05, 0), seg=10)
        L.cyl("acier", 0.03, 0.22, r2=0.0, rot=(-90, 0, -a), loc=(math.sin(r) * 0.71, math.cos(r) * 0.71, 0), seg=10)
    L.cyl("tissu", 0.09, 0.16, loc=(0, -0.1, 0), grip=True)


@weapon("skin_shuriken_juji", "Jūji-shuriken", "Commun")
def juji():
    L.mat("fer", (78, 80, 86), "Metal")
    L.mat("fer_s", (46, 46, 50), "Metal")
    L.star("fer", 4, 0.68, 0.16, 0.06)
    L.box("fer_s", (0.22, 0.22, 0.08), rot=(0, 0, 45), grip=True)
    L.cyl("fer", 0.05, 0.1, axis="Z", rot=(0, 0, 0))


@weapon("skin_shuriken_happo", "Hachi-hō de fer", "Commun")
def happo():
    L.mat("acier", (120, 124, 130), "Metal")
    L.mat("fer_s", (50, 50, 54), "Metal")
    L.star("acier", 8, 0.62, 0.24, 0.05)
    L.cyl("fer_s", 0.14, 0.08, rot=(0, 0, 0), seg=20, grip=True)
    L.torus("acier", 0.07, 0.015, axis="Z", rot=(0, 0, 0), seg=16)


def tanto_flat(blade_key, grip_key, guard_key, length=1.5, blade_len=0.85, width=0.2, pommel_key=None):
    """Tantō de lancer à plat : lame à un tranchant (dos droit) vers +Y, garde ovale, poignée."""
    y0 = -length / 2
    gl = length - blade_len - 0.06
    L.cyl(grip_key, 0.055, gl, loc=(0, y0 + gl / 2, 0), grip=True)
    o = L.cyl(guard_key, 1, 0.06, loc=(0, y0 + gl + 0.03, 0), seg=20)
    o.scale = (0.13, 1, 0.05)
    L.blade(blade_key, blade_len, width, 0.05, start=y0 + gl + 0.06, sori=0.02, tip=0.22, flat=True, loc=(width / 2, 0, 0))
    if pommel_key:
        L.sphere(pommel_key, 0.07, loc=(0, y0 - 0.02, 0), scale=(1, 0.8, 0.7), seg=12)


# ---------------------------------------------------------------- RARE
@weapon("skin_shuriken_tsubame", "Kunaï d'hirondelle", "Rare", long=True)
def tsubame():
    L.mat("acier", (186, 192, 204), "Metal")
    L.mat("bleu", (40, 66, 130), "Metal")
    L.mat("soie", (30, 40, 90), "Fabric")
    L.mat("argent", (220, 224, 232), "Metal")
    kunai_body("acier", "soie", "argent", wraps=6, wrap_key="argent")
    # ailes d'hirondelle de part et d'autre de la garde
    for sx in (1, -1):
        L.prism("bleu", [(0, -0.02), (sx * 0.24, -0.16), (sx * 0.08, 0.02)], 0.035, plane="XY", loc=(0, -0.02, 0))


@weapon("skin_shuriken_sai", "Saï de lancer", "Rare", long=True)
def sai():
    L.mat("acier", (170, 176, 186), "Metal")
    L.mat("laiton", (196, 156, 78), "Metal")
    L.mat("cuir", (90, 30, 26), "Fabric")
    L.cyl("acier", 0.035, 1.0, loc=(0, 0.25, 0), seg=8)               # pointe centrale
    L.cyl("acier", 0.035, 0.18, r2=0.0, loc=(0, 0.84, 0), seg=8)
    for sx in (1, -1):                                               # deux crocs latéraux
        L.cyl("acier", 0.028, 0.22, loc=(sx * 0.1, -0.2, 0), rot=(0, 0, sx * 90), seg=8)
        L.cyl("acier", 0.028, 0.3, loc=(sx * 0.2, -0.05, 0), rot=(-90, 0, 0), seg=8)
        L.cyl("acier", 0.028, 0.08, r2=0.0, loc=(sx * 0.2, 0.14, 0), rot=(-90, 0, 0), seg=8)
    L.cyl("cuir", 0.05, 0.45, loc=(0, -0.47, 0), grip=True)
    L.sphere("laiton", 0.065, loc=(0, -0.72, 0), seg=12)
    L.cyl("laiton", 0.05, 0.05, loc=(0, -0.22, 0))


@weapon("skin_shuriken_shippo", "Shippō étoilé", "Rare")
def shippo():
    L.mat("acier", (200, 204, 214), "Metal")
    L.mat("noir", (30, 30, 36), "Metal")
    L.mat("bleu", (60, 100, 190), "Metal")
    L.star("acier", 6, 0.66, 0.26, 0.05)
    L.torus("noir", 0.3, 0.03, axis="Z", rot=(0, 0, 0), seg=32)
    L.cyl("bleu", 0.13, 0.08, rot=(0, 0, 0), seg=24, grip=True)
    for i in range(6):
        a = math.radians(30 + i * 60)
        L.cyl("noir", 0.03, 0.07, loc=(math.sin(a) * 0.3, math.cos(a) * 0.3, 0), rot=(0, 0, 0), seg=8)


@weapon("skin_shuriken_tanto", "Tantō de lancer", "Rare", long=True)
def tanto():
    L.mat("acier", (206, 210, 218), "Metal")
    L.mat("tsuka", (110, 30, 36), "Fabric")
    L.mat("garde", (60, 52, 46), "Metal")
    L.mat("or", (210, 170, 80), "Metal")
    tanto_flat("acier", "tsuka", "garde", pommel_key="or")


# ---------------------------------------------------------------- ÉPIQUE
@weapon("skin_shuriken_kama", "Faucille de lancer", "Epique", long=True)
def kama():
    L.mat("acier", (190, 196, 206), "Metal")
    L.mat("tranchant", (255, 70, 70), "Neon")
    L.mat("bois", (70, 40, 26), "Wood")
    L.mat("chaine", (90, 92, 100), "Metal")
    L.cyl("bois", 0.05, 0.9, loc=(0, -0.2, 0), grip=True)
    # lame de faucille courbe partant du haut du manche
    pts = []
    for i in range(13):
        t = i / 12
        a = math.radians(-10 + 150 * t)
        r = 0.42
        pts.append((r * math.cos(a) - 0.42, 0.25 + r * math.sin(a)))
    inner = [(x * 0.82 - 0.42 * 0.18, 0.25 + (y - 0.25) * 0.82) for (x, y) in reversed(pts)]
    L.prism("acier", pts + inner, 0.04, plane="XY")
    L.prism("tranchant", [(x, y) for (x, y) in inner] + [(x * 0.97 - 0.01, y * 0.99) for (x, y) in reversed(inner)], 0.05, plane="XY")
    for i in range(4):  # chaîne
        L.torus("chaine", 0.04, 0.012, loc=(0, -0.7 - i * 0.065, 0), rot=(0, 90 * (i % 2), 0), seg=12, mseg=5)


@weapon("skin_shuriken_inazuma", "Étoile d'Inazuma", "Epique")
def inazuma():
    L.mat("acier", (60, 62, 76), "Metal")
    L.mat("foudre", (255, 230, 80), "Neon")
    L.mat("argent", (210, 214, 226), "Metal")
    L.star("acier", 4, 0.7, 0.2, 0.06)
    L.star("foudre", 4, 0.42, 0.1, 0.075, rot=(0, 0, 45))
    L.cyl("argent", 0.1, 0.1, rot=(0, 0, 0), seg=16, grip=True)
    for i in range(4):
        a = math.radians(i * 90)
        L.box("foudre", (0.025, 0.28, 0.08), loc=(math.sin(a) * 0.34, math.cos(a) * 0.34, 0), rot=(0, 0, -i * 90 + 20))


@weapon("skin_shuriken_kage", "Kunaï de l'ombre", "Epique", long=True)
def kage():
    L.mat("ombre", (24, 22, 30), "Metal")
    L.mat("violet", (170, 80, 255), "Neon")
    L.mat("tissu", (40, 30, 54), "Fabric")
    kunai_body("ombre", "tissu", "violet", wraps=6, wrap_key="ombre", width=0.3)
    L.prism("violet", [(0, 0.05), (0.07, 0.2), (0, 0.72), (-0.07, 0.2)], 0.06, plane="XY")


@weapon("skin_shuriken_ryusei", "Étoile filante", "Epique")
def ryusei():
    L.mat("acier", (220, 224, 236), "Metal")
    L.mat("trainee", (120, 220, 255), "Neon")
    L.mat("bleu", (30, 50, 110), "Metal")
    L.star("acier", 5, 0.66, 0.22, 0.05, twist=0.25)
    for i in range(5):  # ailettes courbes lumineuses entre les pointes
        a = math.radians(i * 72 + 36)
        L.prism("trainee", [(0.0, 0.3), (0.06, 0.52), (-0.04, 0.4)], 0.03, plane="XY", rot=(0, 0, -i * 72 - 36))
    L.cyl("bleu", 0.12, 0.09, rot=(0, 0, 0), seg=20, grip=True)
    L.sphere("trainee", 0.06, scale=(1, 1, 0.8), seg=12)


# ---------------------------------------------------------------- LÉGENDAIRE
@weapon("skin_shuriken_tomoe", "Tomoe solaire", "Legendaire")
def tomoe():
    L.mat("or", (236, 190, 80), "Metal")
    L.mat("braise", (255, 80, 40), "Neon")
    L.mat("noir", (30, 24, 24), "Metal")
    L.cyl("noir", 0.32, 0.06, rot=(0, 0, 0), seg=32, grip=True)
    for i in range(3):  # trois lames en virgule
        base = i * 120
        pts = []
        for k in range(10):
            t = k / 9
            a = math.radians(base + t * 110)
            r = 0.28 + t * 0.42
            pts.append((r * math.sin(a), r * math.cos(a)))
        inner = []
        for k in range(10):
            t = 1 - k / 9
            a = math.radians(base + 20 + t * 85)
            r = 0.28 + t * 0.3
            inner.append((r * math.sin(a), r * math.cos(a)))
        L.prism("or", pts + inner, 0.05, plane="XY", edge=0.03)
        L.sphere("braise", 0.07, loc=(0.18 * math.sin(math.radians(base)), 0.18 * math.cos(math.radians(base)), 0.03), scale=(1, 1, 0.5), seg=10)
    L.torus("braise", 0.32, 0.018, axis="Z", rot=(0, 0, 0), seg=32)


@weapon("skin_shuriken_kaze", "Moulin du vent", "Legendaire")
def kaze():
    L.mat("acier", (220, 230, 240), "Metal")
    L.mat("vent", (120, 240, 230), "Neon")
    L.mat("jade", (40, 140, 120), "Metal")
    for i in range(4):  # quatre lames larges en crochet (moulin)
        L.prism("acier", [(0.0, 0.1), (0.14, 0.12), (0.2, 0.45), (0.05, 0.7), (0.07, 0.4)], 0.045, plane="XY", edge=0.03, rot=(0, 0, -i * 90))
        L.prism("vent", [(0.15, 0.4), (0.2, 0.45), (0.05, 0.7), (0.1, 0.5)], 0.055, plane="XY", rot=(0, 0, -i * 90))
    L.cyl("jade", 0.14, 0.1, rot=(0, 0, 0), seg=20, grip=True)
    L.sphere("vent", 0.07, scale=(1, 1, 0.8), seg=12)


@weapon("skin_shuriken_oni", "Kunaï de l'oni", "Legendaire", long=True)
def oni():
    L.mat("rouge", (150, 20, 24), "Metal")
    L.mat("feu", (255, 110, 30), "Neon")
    L.mat("corne", (230, 220, 196), "SmoothPlastic")
    L.mat("noir", (24, 20, 20), "Fabric")
    kunai_body("rouge", "noir", "corne", wraps=7, wrap_key="rouge", width=0.32, blade_len=0.8)
    L.prism("feu", [(0, 0.08), (0.08, 0.25), (0, 0.76), (-0.08, 0.25)], 0.06, plane="XY")
    for sx in (1, -1):  # cornes de part et d'autre de la garde
        L.cyl("corne", 0.035, 0.24, r2=0.0, loc=(sx * 0.12, -0.03, 0), rot=(0, 0, sx * 60), seg=8)


@weapon("skin_shuriken_hoshi", "Constellation", "Legendaire")
def hoshi():
    L.mat("nuit", (24, 30, 70), "Metal")
    L.mat("etoile", (255, 246, 200), "Neon")
    L.mat("argent", (210, 216, 230), "Metal")
    L.star("nuit", 6, 0.64, 0.26, 0.055)
    L.star("argent", 6, 0.66, 0.6, 0.03)  # liseré
    L.cyl("argent", 0.12, 0.09, rot=(0, 0, 0), seg=20, grip=True)
    L.star("etoile", 5, 0.1, 0.045, 0.1)
    for i in range(6):  # petites étoiles en orbite
        a = math.radians(i * 60 + 30)
        L.star("etoile", 4, 0.07, 0.025, 0.04, loc=(0.42 * math.sin(a), 0.42 * math.cos(a), 0.04))


# ---------------------------------------------------------------- MYTHIQUE
@weapon("skin_shuriken_ginga", "Galaxie", "Mythique")
def ginga():
    L.mat("nuit", (20, 16, 44), "Metal")
    L.mat("bras", (200, 140, 255), "Neon")
    L.mat("coeur", (255, 240, 200), "Neon")
    L.mat("planete", (90, 200, 255), "Neon")
    L.cyl("nuit", 0.6, 0.05, rot=(0, 0, 0), seg=40, grip=True)
    for arm in range(3):  # bras spiraux
        for k in range(14):
            t = k / 13
            a = math.radians(arm * 120 + t * 260)
            r = 0.08 + 0.48 * t
            L.sphere("bras", 0.045 * (1 - 0.6 * t), loc=(r * math.sin(a), r * math.cos(a), 0.03), scale=(1, 1, 0.5), seg=8)
    L.sphere("coeur", 0.09, scale=(1, 1, 0.7), seg=12)
    for k, r in enumerate((0.7, 0.78)):
        a = math.radians(40 + k * 170)
        L.sphere("planete", 0.05, loc=(r * math.sin(a), r * math.cos(a), 0), seg=10)
    L.star("nuit", 8, 0.72, 0.6, 0.04)


@weapon("skin_shuriken_shuten", "Shuten-dōji", "Mythique")
def shuten():
    L.mat("rouge", (140, 16, 20), "Metal")
    L.mat("oeil", (255, 220, 60), "Neon")
    L.mat("corne", (236, 226, 200), "SmoothPlastic")
    L.mat("or", (230, 180, 70), "Metal")
    L.star("rouge", 4, 0.74, 0.24, 0.06, twist=0.35)
    L.cyl("or", 0.22, 0.09, rot=(0, 0, 0), seg=24, grip=True)  # masque
    for sx in (1, -1):
        L.sphere("oeil", 0.04, loc=(sx * 0.08, 0.05, 0.05), scale=(1, 0.6, 0.5), seg=8)
        L.cyl("corne", 0.035, 0.2, r2=0.0, loc=(sx * 0.12, 0.24, 0.02), rot=(-90, 0, sx * 25), seg=8)
    L.box("oeil", (0.14, 0.02, 0.02), loc=(0, -0.09, 0.05))
    L.torus("oeil", 0.5, 0.012, axis="Z", rot=(0, 0, 0), seg=40, mseg=5)


@weapon("skin_shuriken_raiu", "Tempête de foudre", "Mythique")
def raiu():
    L.mat("acier", (50, 56, 76), "Metal")
    L.mat("foudre", (140, 220, 255), "Neon")
    L.mat("or", (236, 196, 90), "Metal")
    L.star("acier", 8, 0.74, 0.28, 0.06)
    L.star("foudre", 8, 0.5, 0.2, 0.075, rot=(0, 0, 22.5))
    L.cyl("or", 0.13, 0.1, rot=(0, 0, 0), seg=20, grip=True)
    L.torus("foudre", 0.62, 0.014, axis="Z", rot=(0, 0, 0), seg=40, mseg=5)
    for i in range(8):  # étincelles sur l'anneau
        a = math.radians(i * 45 + 22.5)
        L.ico("foudre", 0.03, loc=(0.62 * math.sin(a), 0.62 * math.cos(a), 0))


@weapon("skin_shuriken_ryuga", "Croc du dragon céleste", "Mythique", long=True)
def ryuga():
    L.mat("jade", (40, 160, 120), "Metal")
    L.mat("or", (236, 192, 84), "Metal")
    L.mat("souffle", (120, 255, 210), "Neon")
    L.mat("noir", (20, 30, 26), "Fabric")
    kunai_body("jade", "noir", "or", wraps=7, wrap_key="or", width=0.34, blade_len=0.85)
    L.prism("souffle", [(0, 0.05), (0.09, 0.25), (0, 0.78), (-0.09, 0.25)], 0.065, plane="XY")
    for i in range(6):  # écailles dorées sur la lame
        y = 0.12 + i * 0.09
        L.box("or", (0.06, 0.04, 0.075), loc=(0, y, 0), rot=(0, 0, 45))
    for i in range(3):  # orbes en orbite
        a = math.radians(i * 120)
        L.sphere("souffle", 0.04, loc=(0.25 * math.sin(a), 0.1 + 0.25 * math.cos(a), 0.05), seg=8)


# ---------------------------------------------------------------- DIVIN (Robux uniquement, jamais en caisse)
@weapon("skin_shuriken_yata", "Miroir Yata", "Divin")
def yata():
    L.divine_mats()
    L.cyl("nacre", 0.42, 0.05, rot=(0, 0, 0), seg=40, grip=True)
    L.cyl("lumiere", 0.32, 0.06, rot=(0, 0, 0), seg=40)  # miroir lumineux
    L.star("or_divin", 8, 0.76, 0.42, 0.05)
    L.halo("or_divin", (0, 0, 0), 0.56, axis="Z", rays=16, ray_key="lumiere", ray_len=0.1)


@weapon("skin_shuriken_kagutsuchi", "Étoile de Kagutsuchi", "Divin")
def kagutsuchi():
    L.divine_mats()
    L.mat("feu_divin", (255, 170, 70), "Neon")
    L.star("nacre", 6, 0.74, 0.3, 0.06, twist=0.3)
    L.star("feu_divin", 6, 0.48, 0.2, 0.075, twist=0.3, rot=(0, 0, 30))
    L.cyl("or_divin", 0.14, 0.1, rot=(0, 0, 0), seg=20, grip=True)
    L.sphere("lumiere", 0.08, scale=(1, 1, 0.8), seg=12)
    L.halo("or_divin", (0, 0, 0), 0.66, axis="Z")


@weapon("skin_shuriken_benzaiten", "Roue de Benzaiten", "Divin")
def benzaiten():
    L.divine_mats()
    L.mat("eau", (140, 220, 255), "Neon")
    for i in range(8):  # roue de pétales-lames
        L.prism("nacre", [(0.0, 0.18), (0.1, 0.35), (0.0, 0.74), (-0.1, 0.35)], 0.05, plane="XY", edge=0.03, rot=(0, 0, -i * 45))
        L.prism("eau", [(0.0, 0.4), (0.04, 0.5), (0.0, 0.7), (-0.04, 0.5)], 0.06, plane="XY", rot=(0, 0, -i * 45))
    L.cyl("or_divin", 0.18, 0.1, rot=(0, 0, 0), seg=24, grip=True)
    L.sphere("lumiere", 0.09, scale=(1, 1, 0.7), seg=12)
    L.torus("or_divin", 0.3, 0.02, axis="Z", rot=(0, 0, 0), seg=32)


@weapon("skin_shuriken_bishamon", "Kunaï de Bishamon", "Divin", long=True)
def bishamon():
    L.divine_mats()
    kunai_body("nacre", "or_divin", "lumiere", wraps=8, wrap_key="or_divin", width=0.36, blade_len=0.85)
    L.prism("lumiere", [(0, 0.05), (0.1, 0.25), (0, 0.8), (-0.1, 0.25)], 0.065, plane="XY")
    for sx in (1, -1):  # ailes d'or de la garde
        L.prism("or_divin", [(0, 0.0), (sx * 0.32, -0.12), (sx * 0.22, 0.04), (sx * 0.1, 0.05)], 0.035, plane="XY")
    L.halo("or_divin", (0, -0.62, 0), 0.16, axis="Z", rays=8, ray_key="lumiere", ray_len=0.07)
