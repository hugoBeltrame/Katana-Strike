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
