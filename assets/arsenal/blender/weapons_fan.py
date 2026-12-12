# weapons_fan.py — ARSENAL-001 · Éventail (classe Fan). Rivet à l'origine, éventail ouvert à plat (plan XY) vers +Y,
# symétrique autour de l'axe Y. Gabarit (comme _DefaultFan) : rayon ≈ 1.5 à 1.9, ouverture ≤ 150°, épaisseur ≤ 0.2.
import math
import arsenal_lib as L

WEAPONS = []


def weapon(item_id, name, rarity):
    def deco(fn):
        WEAPONS.append({"itemId": item_id, "name": name, "classId": "Fan", "rarity": rarity, "build": fn})
        return fn
    return deco


def folding_fan(rib_key, leaf_key, guard_key, rivet_key, radius=1.6, span=140, ribs=11, leaf_r0=0.55,
                rib_w=0.06, guard_w=0.09, pleats=True, leaf_thick=0.015):
    """Éventail pliant classique : baleines + feuille plissée + 2 baleines de garde + rivet."""
    half = span / 2
    for i in range(ribs):
        a = -half + span * i / (ribs - 1)
        if i in (0, ribs - 1):
            L.rib(guard_key, radius + 0.04, guard_w, 0.05, a, r0=-0.12, loc_z=0.03 if i == 0 else -0.03, taper=0.75)
        else:
            L.rib(rib_key, radius * 0.98, rib_w, 0.025, a, r0=-0.1, taper=0.7)
    L.sector(leaf_key, leaf_r0, radius * 0.97, -half, half, thick=leaf_thick, seg=(ribs - 1) * 2,
             pleats=1 if pleats else 0, pleat_h=0.018)
    L.cyl(rivet_key, 0.07, 0.12, rot=(0, 0, 0), seg=16)
    # poignée : les baleines serrées sous le rivet
    L.box(guard_key, (0.16, 0.36, 0.1), loc=(0, -0.08, 0), bevel=0.02, grip=True)


# ---------------------------------------------------------------- COMMUN
@weapon("skin_fan_bambou", "Éventail de bambou", "Commun")
def bambou():
    L.mat("bambou", (196, 168, 104), "Wood")
    L.mat("washi", (232, 222, 196), "Fabric")
    L.mat("bambou_f", (150, 120, 70), "Wood")
    L.mat("rivet", (60, 56, 50), "Metal")
    folding_fan("bambou", "washi", "bambou_f", "rivet")


@weapon("skin_fan_uchiwa", "Uchiwa de chanvre", "Commun")
def uchiwa():
    L.mat("chanvre", (204, 186, 140), "Fabric")
    L.mat("bambou", (170, 140, 86), "Wood")
    L.mat("bord", (90, 60, 36), "Wood")
    # palette ronde rigide sur un manche ; nervures rayonnantes
    L.cyl("chanvre", 0.78, 0.03, loc=(0, 1.0, 0), rot=(0, 0, 0), seg=32)
    L.torus("bord", 0.78, 0.03, loc=(0, 1.0, 0), axis="Z", rot=(0, 0, 0), seg=32)
    for a in range(-60, 61, 20):
        L.rib("bambou", 0.78, 0.035, 0.04, a, r0=0.0)
    L.cyl("bambou", 0.06, 0.6, loc=(0, -0.05, 0), grip=True)
    L.cyl("bord", 0.07, 0.06, loc=(0, -0.37, 0))


@weapon("skin_fan_gunsen", "Gunsen de fer", "Commun")
def gunsen():
    L.mat("fer", (70, 72, 78), "Metal")
    L.mat("papier", (36, 34, 36), "Fabric")
    L.mat("fer_s", (44, 44, 48), "Metal")
    L.mat("soleil", (176, 40, 34), "Fabric")
    folding_fan("fer", "papier", "fer_s", "fer_s", radius=1.55, span=130, ribs=9)
    L.sector("soleil", 1.0, 1.25, -18, 18, thick=0.03, seg=8)


@weapon("skin_fan_washi", "Éventail de papier huilé", "Commun")
def washi():
    L.mat("baleine", (120, 76, 44), "Wood")
    L.mat("papier", (214, 160, 72), "Fabric")
    L.mat("bande", (120, 40, 30), "Fabric")
    L.mat("rivet", (170, 140, 80), "Metal")
    folding_fan("baleine", "papier", "baleine", "rivet", radius=1.65, span=150, ribs=13)
    L.sector("bande", 1.45, 1.55, -73, 73, thick=0.03, seg=24)
    L.sector("bande", 0.62, 0.68, -73, 73, thick=0.03, seg=24)


def dots(key, r1, r2, a0, a1, n, size=0.06, z=0.03, seed=3):
    """Motifs ronds (fleurs, étoiles) semés sur la feuille."""
    import random
    rnd = random.Random(seed)
    for _ in range(n):
        a = math.radians(rnd.uniform(a0, a1))
        r = rnd.uniform(r1, r2)
        L.cyl(key, size * rnd.uniform(0.7, 1.2), 0.03, loc=(r * math.sin(a), r * math.cos(a), z), rot=(0, 0, 0), seg=10)


# ---------------------------------------------------------------- RARE
@weapon("skin_fan_sakura", "Éventail des cerisiers", "Rare")
def sakura():
    L.mat("laque", (40, 20, 24), "SmoothPlastic")
    L.mat("feuille", (248, 214, 222), "Fabric")
    L.mat("fleur", (232, 120, 150), "Fabric")
    L.mat("or", (226, 182, 86), "Metal")
    folding_fan("laque", "feuille", "laque", "or", radius=1.65, span=150, ribs=13)
    dots("fleur", 0.75, 1.5, -68, 68, 16, size=0.07)
    L.sector("or", 1.56, 1.6, -75, 75, thick=0.03, seg=26)


@weapon("skin_fan_nami", "Éventail des vagues", "Rare")
def nami():
    L.mat("baleine", (30, 34, 50), "SmoothPlastic")
    L.mat("feuille", (36, 80, 150), "Fabric")
    L.mat("ecume", (236, 244, 250), "Fabric")
    L.mat("argent", (200, 206, 214), "Metal")
    folding_fan("baleine", "feuille", "baleine", "argent", radius=1.62, span=145, ribs=13)
    for k, r in enumerate((0.85, 1.12, 1.38)):
        for j in range(5):
            a0 = -70 + j * 28 + (k % 2) * 14
            L.sector("ecume", r, r + 0.05, a0, a0 + 18, thick=0.03, seg=6)


@weapon("skin_fan_tetsu", "Tessen de fer gravé", "Rare")
def tetsu():
    L.mat("fer", (64, 66, 72), "Metal")
    L.mat("grav", (170, 176, 186), "Metal")
    L.mat("or", (214, 172, 80), "Metal")
    L.mat("cuir", (60, 32, 24), "Fabric")
    # éventail de guerre rigide : plaque de fer en secteur, gravures en rayons, rivet d'or
    L.sector("fer", 0.15, 1.55, -62, 62, thick=0.05, seg=24)
    for a in range(-55, 56, 11):
        L.rib("grav", 1.3, 0.025, 0.065, a, r0=0.25, taper=0.5)
    L.sector("or", 1.48, 1.55, -62, 62, thick=0.07, seg=24)
    L.cyl("or", 0.08, 0.1, rot=(0, 0, 0), seg=16)
    L.box("cuir", (0.16, 0.36, 0.1), loc=(0, -0.08, 0), bevel=0.02, grip=True)


@weapon("skin_fan_tsuru", "Éventail de la grue", "Rare")
def tsuru():
    L.mat("baleine", (120, 80, 50), "Wood")
    L.mat("feuille", (244, 240, 230), "Fabric")
    L.mat("soleil", (200, 36, 40), "Fabric")
    L.mat("encre", (26, 26, 30), "Fabric")
    L.mat("rivet", (180, 150, 90), "Metal")
    folding_fan("baleine", "feuille", "baleine", "rivet", radius=1.6, span=140, ribs=13)
    L.cyl("soleil", 0.32, 0.03, loc=(0.35, 1.05, 0.03), rot=(0, 0, 0), seg=28)
    # grue en vol (silhouette)
    L.prism("encre", [(-0.55, 1.0), (-0.15, 1.12), (0.0, 1.35), (0.05, 1.12), (0.45, 0.95), (0.05, 1.02), (-0.1, 0.9)],
            0.03, plane="XY", loc=(0, 0, 0.035))


def edge_teeth(key, radius, a0, a1, n, h=0.18, w=8, z=0.0):
    """Flammes / dents triangulaires sur le bord de la feuille."""
    for i in range(n):
        a = a0 + (a1 - a0) * (i + 0.5) / n
        r = math.radians(a)
        d = math.radians(w / 2)
        pts = [(radius * math.sin(r - d), radius * math.cos(r - d)), ((radius + h) * math.sin(r), (radius + h) * math.cos(r)),
               (radius * math.sin(r + d), radius * math.cos(r + d))]
        L.prism(key, pts, 0.03, plane="XY", loc=(0, 0, z))


# ---------------------------------------------------------------- ÉPIQUE
@weapon("skin_fan_hono", "Éventail des flammes", "Epique")
def hono():
    L.mat("baleine", (20, 16, 16), "SmoothPlastic")
    L.mat("feuille", (200, 50, 20), "Fabric")
    L.mat("flamme", (255, 150, 40), "Neon")
    L.mat("or", (226, 176, 70), "Metal")
    folding_fan("baleine", "feuille", "baleine", "or", radius=1.5, span=140, ribs=13)
    edge_teeth("flamme", 1.45, -68, 68, 11, h=0.3, w=11)
    L.sector("flamme", 0.9, 1.0, -60, 60, thick=0.03, seg=20)


@weapon("skin_fan_tsuki", "Éventail lunaire", "Epique")
def tsuki():
    L.mat("baleine", (24, 26, 40), "SmoothPlastic")
    L.mat("nuit", (20, 24, 60), "Fabric")
    L.mat("lune", (230, 236, 255), "Neon")
    L.mat("argent", (200, 206, 220), "Metal")
    folding_fan("baleine", "nuit", "argent", "argent", radius=1.62, span=150, ribs=15)
    # croissant de lune : disque lumineux mordu par un disque sombre
    L.cyl("lune", 0.36, 0.03, loc=(0.0, 1.05, 0.03), rot=(0, 0, 0), seg=28)
    L.cyl("nuit", 0.32, 0.035, loc=(0.16, 1.12, 0.035), rot=(0, 0, 0), seg=28)
    dots("lune", 0.7, 1.5, -70, 70, 14, size=0.03, seed=9)
    L.sector("argent", 1.56, 1.62, -75, 75, thick=0.03, seg=26)


@weapon("skin_fan_kujaku", "Éventail du paon", "Epique")
def kujaku():
    L.mat("plume", (30, 110, 90), "Fabric")
    L.mat("oeil", (40, 220, 200), "Neon")
    L.mat("bleu", (30, 60, 150), "Fabric")
    L.mat("or", (226, 180, 80), "Metal")
    span, n = 150, 11
    for i in range(n):  # plumes : baleine + palette au bout avec un œil
        a = -span / 2 + span * i / (n - 1)
        r = math.radians(a)
        L.rib("or", 1.25, 0.03, 0.03, a, r0=-0.05, taper=0.8)
        L.prism("plume", [(-0.16, 0.6), (0.16, 0.6), (0.22, 1.35), (0.0, 1.7), (-0.22, 1.35)], 0.025, plane="XY", rot=(0, 0, -a))
        L.cyl("bleu", 0.11, 0.03, loc=(1.38 * math.sin(r), 1.38 * math.cos(r), 0.02), rot=(0, 0, 0), seg=14)
        L.cyl("oeil", 0.055, 0.035, loc=(1.38 * math.sin(r), 1.38 * math.cos(r), 0.03), rot=(0, 0, 0), seg=12)
    L.cyl("or", 0.08, 0.12, rot=(0, 0, 0), seg=16)
    L.box("or", (0.16, 0.36, 0.1), loc=(0, -0.08, 0), bevel=0.02, grip=True)


@weapon("skin_fan_hagane", "Lames d'acier", "Epique")
def hagane():
    L.mat("acier", (186, 192, 204), "Metal")
    L.mat("fil", (255, 60, 60), "Neon")
    L.mat("feuille", (40, 20, 24), "Fabric")
    L.mat("fer", (50, 50, 56), "Metal")
    span, n = 130, 9
    for i in range(n):  # baleines-lames qui dépassent de la feuille
        a = -span / 2 + span * i / (n - 1)
        L.prism("acier", [(-0.05, 0.0), (0.05, 0.0), (0.07, 1.5), (0.0, 1.85), (-0.07, 1.5)], 0.03, plane="XY", rot=(0, 0, -a))
        L.prism("fil", [(0.055, 1.45), (0.075, 1.5), (0.006, 1.83), (0.0, 1.8)], 0.035, plane="XY", rot=(0, 0, -a))
    L.sector("feuille", 0.5, 1.35, -span / 2, span / 2, thick=0.015, seg=16, pleats=1)
    L.cyl("fer", 0.09, 0.12, rot=(0, 0, 0), seg=16)
    L.box("fer", (0.16, 0.36, 0.1), loc=(0, -0.08, 0), bevel=0.02, grip=True)


# ---------------------------------------------------------------- LÉGENDAIRE
@weapon("skin_fan_hoo", "Ailes du phénix", "Legendaire")
def hoo():
    L.mat("plume", (220, 80, 30), "Fabric")
    L.mat("or", (240, 190, 80), "Metal")
    L.mat("flamme", (255, 170, 40), "Neon")
    L.mat("braise", (255, 70, 30), "Neon")
    span, n = 170, 15
    for i in range(n):
        a = -span / 2 + span * i / (n - 1)
        long = 1.75 - 0.25 * abs(i - (n - 1) / 2) / ((n - 1) / 2)
        L.prism("plume", [(-0.1, 0.25), (0.1, 0.25), (0.12, long - 0.3), (0.0, long), (-0.12, long - 0.3)], 0.02, plane="XY", rot=(0, 0, -a))
        L.prism("flamme", [(-0.05, long - 0.32), (0.05, long - 0.32), (0.0, long + 0.12)], 0.03, plane="XY", rot=(0, 0, -a))
        L.rib("or", long - 0.2, 0.03, 0.03, a, r0=-0.05, taper=0.8)
    L.sector("braise", 0.5, 0.58, -span / 2, span / 2, thick=0.035, seg=24)
    L.cyl("or", 0.09, 0.12, rot=(0, 0, 0), seg=16)
    L.box("or", (0.16, 0.36, 0.1), loc=(0, -0.08, 0), bevel=0.02, grip=True)


@weapon("skin_fan_shiryu", "Dragon de jade", "Legendaire")
def shiryu():
    L.mat("jade", (30, 130, 96), "Fabric")
    L.mat("baleine", (20, 50, 40), "SmoothPlastic")
    L.mat("or", (236, 190, 84), "Metal")
    L.mat("oeil", (255, 40, 40), "Neon")
    folding_fan("baleine", "jade", "or", "or", radius=1.65, span=150, ribs=15)
    for i in range(22):  # dragon d'or qui serpente sur la feuille
        t = i / 21
        a = math.radians(-65 + 130 * t)
        r = 1.15 + 0.25 * math.sin(t * math.pi * 3)
        L.sphere("or", 0.07 * (1.2 - 0.6 * t), loc=(r * math.sin(a), r * math.cos(a), 0.04), scale=(1, 1, 0.4), seg=10)
    a = math.radians(-65)
    L.sphere("oeil", 0.04, loc=(1.15 * math.sin(a), 1.15 * math.cos(a), 0.07), seg=8)
    L.sector("or", 1.6, 1.66, -75, 75, thick=0.03, seg=26)


@weapon("skin_fan_kinkaku", "Pavillon d'or", "Legendaire")
def kinkaku():
    L.mat("or", (242, 196, 80), "Metal")
    L.mat("fond", (60, 20, 20), "SmoothPlastic")
    L.mat("lumiere", (255, 240, 190), "Neon")
    L.mat("cuir", (50, 26, 20), "Fabric")
    L.sector("fond", 0.2, 1.55, -65, 65, thick=0.03, seg=24)
    for r in (0.5, 0.85, 1.2, 1.55):  # treillis d'or : arcs + rayons
        L.sector("or", r - 0.04, r, -65, 65, thick=0.06, seg=24)
    for a in range(-65, 66, 13):
        L.rib("or", 1.4, 0.035, 0.06, a, r0=0.15, taper=0.8)
    for a in range(-52, 53, 26):
        r = math.radians(a)
        L.ico("lumiere", 0.06, loc=(1.02 * math.sin(r), 1.02 * math.cos(r), 0.04), sub=1)
    L.cyl("or", 0.1, 0.12, rot=(0, 0, 0), seg=16)
    L.box("cuir", (0.16, 0.36, 0.1), loc=(0, -0.08, 0), bevel=0.02, grip=True)


@weapon("skin_fan_yurei", "Brume du yūrei", "Legendaire")
def yurei():
    L.mat("baleine", (220, 226, 236), "SmoothPlastic")
    L.mat("voile", (220, 236, 255), "Glass", alpha=0.45)
    L.mat("feu", (130, 200, 255), "Neon")
    L.mat("argent", (190, 200, 214), "Metal")
    folding_fan("baleine", "voile", "argent", "argent", radius=1.65, span=150, ribs=13, leaf_thick=0.02)
    for i in range(5):  # feux follets
        a = math.radians(-50 + i * 25)
        r = 1.1 + 0.2 * (i % 2)
        L.sphere("feu", 0.07, loc=(r * math.sin(a), r * math.cos(a), 0.06), scale=(1, 1.5, 1), seg=10)
        L.cyl("feu", 0.03, 0.18, r2=0.0, loc=(r * math.sin(a), r * math.cos(a) + 0.15, 0.06), seg=8)


# ---------------------------------------------------------------- MYTHIQUE
@weapon("skin_fan_amanogawa", "Voie lactée", "Mythique")
def amanogawa():
    L.mat("nuit", (14, 14, 40), "Fabric")
    L.mat("baleine", (40, 40, 80), "Metal")
    L.mat("etoile", (240, 236, 255), "Neon")
    L.mat("nebuleuse", (180, 120, 255), "Neon")
    L.mat("or", (236, 196, 100), "Metal")
    folding_fan("baleine", "nuit", "or", "or", radius=1.72, span=160, ribs=17)
    L.sector("nebuleuse", 1.05, 1.18, -78, 78, thick=0.035, seg=30)
    dots("etoile", 0.7, 1.65, -78, 78, 30, size=0.025, z=0.035, seed=11)
    for k, (r, a) in enumerate(((1.45, -40), (0.9, 30), (1.35, 60))):
        ra = math.radians(a)
        L.sphere("etoile" if k % 2 else "nebuleuse", 0.07, loc=(r * math.sin(ra), r * math.cos(ra), 0.06), seg=10)


@weapon("skin_fan_kirin", "Kirin", "Mythique")
def kirin():
    L.mat("or", (242, 200, 90), "Metal")
    L.mat("feuille", (240, 236, 220), "Fabric")
    L.mat("criniere", (120, 255, 200), "Neon")
    L.mat("bois", (240, 230, 200), "SmoothPlastic")
    folding_fan("or", "feuille", "or", "or", radius=1.65, span=150, ribs=15)
    edge_teeth("criniere", 1.6, -72, 72, 16, h=0.22, w=8)
    for sx in (1, -1):  # bois de kirin sur les baleines de garde
        a = math.radians(sx * 75)
        base = (1.2 * math.sin(a), 1.2 * math.cos(a))
        L.cyl("bois", 0.03, 0.4, r2=0.0, loc=(base[0] + sx * 0.12, base[1] + 0.12, 0.02), rot=(-90, 0, -sx * 40), seg=8)
        L.cyl("bois", 0.025, 0.25, r2=0.0, loc=(base[0] + sx * 0.05, base[1] + 0.18, 0.02), rot=(-90, 0, sx * 10), seg=8)
    L.sector("criniere", 0.52, 0.6, -75, 75, thick=0.035, seg=24)


@weapon("skin_fan_shinkai", "Abysses", "Mythique")
def shinkai():
    L.mat("abysse", (10, 24, 60), "Fabric")
    L.mat("baleine", (20, 40, 70), "Metal")
    L.mat("lueur", (60, 240, 255), "Neon")
    L.mat("rose", (255, 100, 220), "Neon")
    folding_fan("baleine", "abysse", "baleine", "lueur", radius=1.68, span=150, ribs=15)
    for k in range(5):  # méduses lumineuses
        a = math.radians(-60 + k * 30)
        r = 1.0 + 0.3 * (k % 2)
        L.sphere("rose" if k % 2 else "lueur", 0.1, loc=(r * math.sin(a), r * math.cos(a), 0.05), scale=(1, 1, 0.4), seg=12)
        for t in (-0.04, 0.0, 0.04):
            L.cyl("lueur", 0.008, 0.18, loc=(r * math.sin(a) + t, r * math.cos(a) - 0.14, 0.05), seg=5)
    for sx in (1, -1):  # tentacules sous le rivet
        L.cyl("lueur", 0.012, 0.5, loc=(sx * 0.05, -0.45, -0.02), seg=6)


@weapon("skin_fan_hagoromo", "Hagoromo céleste", "Mythique")
def hagoromo():
    L.mat("voile", (240, 230, 255), "Glass", alpha=0.4)
    L.mat("baleine", (250, 246, 236), "SmoothPlastic")
    L.mat("ruban", (255, 200, 240), "Neon")
    L.mat("or", (240, 204, 110), "Metal")
    folding_fan("baleine", "voile", "or", "or", radius=1.7, span=160, ribs=17, leaf_thick=0.02)
    for k, (r, a0, a1) in enumerate(((1.25, -70, 10), (1.45, -10, 70), (0.85, -50, 50))):
        L.sector("ruban", r, r + 0.05, a0, a1, thick=0.03, seg=14, loc=(0, 0, 0.05 + 0.03 * k))
    dots("or", 0.7, 1.6, -75, 75, 12, size=0.03, z=0.04, seed=21)


# ---------------------------------------------------------------- DIVIN (Robux uniquement, jamais en caisse)
def divine_fan(leaf_key="nacre", span=160, ribs=17, radius=1.72):
    L.divine_mats()
    folding_fan("or_divin", leaf_key, "or_divin", "lumiere", radius=radius, span=span, ribs=ribs)
    L.sector("lumiere", radius * 0.95, radius * 0.99, -span / 2, span / 2, thick=0.035, seg=32)


@weapon("skin_fan_kannon", "Mille bras de Kannon", "Divin")
def kannon():
    divine_fan()
    for i in range(13):  # bras de lumière en éventail derrière la feuille
        a = -72 + i * 12
        L.rib("lumiere", 0.45, 0.04, 0.03, a, r0=1.7, taper=0.4)
    L.halo("or_divin", (0, 0, 0.02), 0.45, axis="Z", rays=12, ray_key="lumiere", ray_len=0.1)


@weapon("skin_fan_hachiman", "Éventail d'Hachiman", "Divin")
def hachiman():
    divine_fan(span=150, ribs=15)
    L.mat("arc", (255, 200, 120), "Neon")
    for k in range(3):  # flèches d'or en rayons
        a = math.radians(-40 + k * 40)
        L.rib("or_divin", 1.4, 0.03, 0.05, -40 + k * 40, r0=0.3, taper=1.0)
        L.cyl("arc", 0.04, 0.14, r2=0.0, loc=(1.75 * math.sin(a), 1.75 * math.cos(a), 0.03), rot=(-90, 0, -(-40 + k * 40)), seg=8)
    L.sector("arc", 0.6, 0.68, -75, 75, thick=0.04, seg=24)


@weapon("skin_fan_ryugu", "Palais de Ryūgū", "Divin")
def ryugu():
    L.mat("mer", (60, 170, 220), "Fabric")
    divine_fan(leaf_key="mer")
    L.mat("perle_divine", (200, 246, 255), "Neon")
    for k in range(7):  # perles et vagues d'or
        a = math.radians(-66 + k * 22)
        L.sphere("perle_divine", 0.06, loc=(1.2 * math.sin(a), 1.2 * math.cos(a), 0.05), seg=10)
    for r in (0.85, 1.45):
        L.sector("or_divin", r, r + 0.04, -78, 78, thick=0.035, seg=28)


@weapon("skin_fan_tenjin", "Tenjin céleste", "Divin")
def tenjin():
    divine_fan()
    L.mat("prune", (255, 140, 200), "Neon")
    import random
    rnd = random.Random(42)
    for _ in range(12):  # fleurs de prunier (emblème de Tenjin)
        a = math.radians(rnd.uniform(-70, 70))
        r = rnd.uniform(0.75, 1.55)
        cx, cy = r * math.sin(a), r * math.cos(a)
        for k in range(5):
            b = math.radians(k * 72)
            L.cyl("prune", 0.025, 0.03, loc=(cx + 0.04 * math.sin(b), cy + 0.04 * math.cos(b), 0.04), rot=(0, 0, 0), seg=8)
    L.halo("or_divin", (0, 0, 0.02), 0.3, axis="Z", rays=10, ray_key="lumiere", ray_len=0.08)
