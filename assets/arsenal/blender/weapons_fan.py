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
