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
