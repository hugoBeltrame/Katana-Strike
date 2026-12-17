# outfits_fondateur.py — FOND-002 : 4 tenues « Fondateur » (une par classe), au-dessus des tenues Divines.
# Palette Fondateur (comme les armes FOND-001) : noir laqué, or royal, rouge impérial (Neon), rehauts d'or pâle.
# Même format que les autres tenues (ks_outfit_lib : pièces par partie R15, Part / Offset / Flow).
import math
from mathutils import Vector, Matrix
from ks_outfit_lib import *  # noqa
from ks_outfit_lib import _register
from ks_garments import *  # noqa
from outfits_fan import hanging_sleeves
from outfits_blowgun import quiver

BLACK, GOLD, PALE, RED, GLOW, JADE = "#141114", "#e8b848", "#f6d896", "#8e0d16", "#ff2a35", "#1f9a6a"


def founder_crest(part="UpperTorso", center=(0, 0.88, 1.15), r=0.42):
    """Blason du Fondateur dans le dos : disque laqué, anneau d'or, cœur rouge lumineux, 12 rayons d'or."""
    disc(part, "BlasonFond", BLACK, center, r, depth=0.04, facing=(0, 1, 0), mat="SmoothPlastic", segs=40)
    disc(part, "BlasonAnneau", GOLD, (center[0], center[1] + 0.01, center[2]), r + 0.05, depth=0.05, facing=(0, 1, 0),
         mat="Foil", ring=0.05, segs=40)
    disc(part, "BlasonCoeur", GLOW, (center[0], center[1] + 0.03, center[2]), r * 0.35, depth=0.03, facing=(0, 1, 0), mat="Neon")
    halo_rays(part, "BlasonRayons", GOLD, (center[0], center[1] + 0.02, center[2]), r * 0.62, rays=12, ray_len=r * 0.3,
              facing=(0, 1, 0), mat="Foil")


def founder_halo(r=1.0, rays=16):
    """Auréole impériale derrière la tête : anneau d'or + rayons rouges lumineux alternés."""
    c = C("Head")
    halo_rays("Head", "HaloOr", GOLD, (0, 0.95, c.z + 0.3), r, rays=rays, ray_len=0.42, facing=(0, 1, 0), mat="Foil")
    halo_rays("Head", "HaloRouge", GLOW, (0, 0.97, c.z + 0.3), r * 0.8, rays=rays // 2, ray_len=0.28, facing=(0, 1, 0))


def gold_studs(part, prefix, z_list, x_list, y=-0.78):
    for i, z in enumerate(z_list):
        for j, x in enumerate(x_list):
            stud(part, f"{prefix}{i}{j}", GOLD, (x, y, z), r=0.05)


def imperial_ribbons(color=RED, width=0.24):
    for s in SIDES:
        ox = sx(s)
        ribbon("UpperTorso", f"RubanImperial{'R' if s > 0 else 'L'}", color,
               [(ox * 0.85, 0.55, 1.78), (ox * 1.3, 0.85, 1.0), (ox * 1.45, 1.05, 0.0), (ox * 1.35, 1.2, -1.0)],
               width=width, normal=(0, 1, 0), thick=0.03, taper=0.25)


def open_hood(color, trim):
    """Capuche de shinobi SANS masque : couvre le crâne, les côtés et la nuque, le visage reste visible."""
    c = C("Head")
    obj = loft([{"z": c.z + 0.22, "a": 0.68, "b": 0.68, "n": 2.3}, {"z": c.z + 0.42, "a": 0.67, "b": 0.67, "n": 2.3},
                {"z": c.z + 0.6, "a": 0.5, "b": 0.52, "n": 2.2}, {"z": c.z + 0.66, "a": 0.18, "b": 0.2, "n": 2.0}], segs=24, cap_top=True)
    _register(obj, "Head", "Capuche", color, "Fabric")
    obj = loft([{"z": c.z - 0.62, "a": 0.7, "b": 0.7, "n": 2.3}, {"z": c.z + 0.26, "a": 0.69, "b": 0.69, "n": 2.3}],
               segs=24, arc=(-math.pi / 2 + 1.05, 3 * math.pi / 2 - 1.05), thick=0.04)
    _register(obj, "Head", "CapucheNuque", color, "Fabric")
    sleeve("Head", "CapucheBord", trim, "Foil", z0=0.2, z1=0.27, pad=0.07, n=2.2, thick=0.03)


# ---------------------------------------------------------------- SAMOURAÏ
def samourai():
    begin("outfit_katana_fondateur", "Shōgun Fondateur", "Katana", "Fondateur")
    kimono_top(BLACK, collar=GOLD, sleeves="short")
    hakama("#1b0f12", flare=0.7, pleat_color=GOLD)
    tabi(BLACK, sandal=True, sole=GOLD)
    do_armor(BLACK, RED, rows=6, trim=GOLD, mune=GOLD)
    disc("UpperTorso", "MonPoitrine", GOLD, (0, -0.76, 0.85), 0.3, depth=0.04, mat="Foil", ring=0.05)
    disc("UpperTorso", "CoeurPoitrine", GLOW, (0, -0.78, 0.85), 0.13, depth=0.03, mat="Neon")
    for i in range(3):  # coutures rouges lumineuses du plastron
        plate_front("UpperTorso", f"Veine{i}", GLOW, -0.38 + i * 0.24, -0.365 + i * 0.24, width=0.62 - i * 0.12, pad=0.2,
                    mat="Neon", thick=0.03)
    sode(BLACK, lace=RED, plates=6, trim=GOLD, width=1.2, flare=1.35, spikes=2, spike_color=GOLD)
    kusazuri(BLACK, lace=RED, panels=8, rows=4, trim=GOLD, length=1.1)
    haidate(BLACK, lace=GOLD, rows=4)
    suneate(GOLD, cloth=BLACK, trim=RED, splints=4)
    arm_guard(BLACK, trim=GOLD, mat="Fabric", plates=3, plate_color=GOLD)
    kabuto(BLACK, shikoro=BLACK, rows=5, crest=GOLD, crest_kind="kuwagata", trim=GOLD, horns_len=1.5, finial=GLOW)
    disc("Head", "Maedate", GLOW, (0, -0.82, C("Head").z + 0.62), 0.2, depth=0.05, mat="Neon")
    # pas de menpo : le visage reste visible (demande de Colin)
    founder_halo(1.05, rays=16)
    cape("UpperTorso", "JinbaoriImperial", "#2a0a0e", 1.82, 2.0, 2.5, back_y=0.66, flare=0.45, curve=0.2, lean=0.2, wave=0.03)
    founder_crest()
    imperial_ribbons()
    return finish_outfit()


# ---------------------------------------------------------------- NINJA
def ninja():
    begin("outfit_shuriken_fondateur", "Ombre du Fondateur", "Shuriken", "Fondateur")
    # base shinobi sans masque : la capuche laisse le visage visible (demande de Colin)
    kimono_top(BLACK, collar="#0b0a0c", sleeves="long", sleeve_len=0.75)
    pants(BLACK, shin="wrap", wrap_color=GOLD)
    tabi(BLACK)
    hand_wraps(GOLD)
    open_hood(BLACK, GOLD)
    obi(RED, knot=RED, knot_side=0.5)
    plate_front("UpperTorso", "PlastronOr", GOLD, -0.3, 0.45, width=0.8, pad=0.1, mat="Foil", thick=0.06)
    plate_front("UpperTorso", "PlastronNoir", BLACK, -0.25, 0.4, width=0.66, pad=0.13, mat="SmoothPlastic", thick=0.05)
    disc("UpperTorso", "Sceau", GLOW, (0, -0.8, 1.05), 0.16, depth=0.03, mat="Neon")
    star4("UpperTorso", "SceauEtoile", GOLD, (0, -0.82, 1.05), 0.24, blades=8)
    sash_cross(RED, mat="Fabric", stars=GOLD)
    for k in range(4):  # ceinture de kunaïs d'or
        a = -0.6 + k * 0.4
        horn("LowerTorso", f"Kunai{k}", GOLD, (a, -0.62, 0.05), (0, -0.1, -1), 0.42, 0.06, 0.005, mat="Foil", sides=6, flat=0.35)
    sode(BLACK, plates=3, trim=GOLD, width=0.95, mat="SmoothPlastic")
    arm_guard(BLACK, trim=GOLD, mat="Fabric", plates=3, plate_color=GOLD)
    for s in SIDES:  # lames de poignet lumineuses
        la = side_name(s, "LowerArm")
        cc = C(la)
        horn(la, "LamePoignet", GLOW, (cc.x + sx(s) * 0.5, -0.1, cc.z + 0.1), (0.2 * sx(s), -0.2, 1), 0.55, 0.05, 0.004,
             mat="Neon", sides=6, flat=0.3)
    scarf(RED, tails=2, length=2.8, wide=True)
    founder_halo(0.9, rays=12)
    cape("UpperTorso", "ManteauNuit", "#0d0b10", 1.84, 2.0, 2.6, back_y=0.66, flare=0.6, curve=0.2, lean=0.25, wave=0.05, tatter=0.25)
    founder_crest()
    return finish_outfit()


# ---------------------------------------------------------------- ÉVENTAIL
def eventail():
    begin("outfit_fan_fondateur", "Impératrice du Fondateur", "Fan", "Fondateur")
    kimono_top(BLACK, collar=GOLD, sleeves="short")
    hanging_sleeves(BLACK, length=1.9, trim=GOLD)
    hakama("#1a0c10", flare=0.75, pleat_color=GOLD)
    tabi(BLACK, sandal=True, sole=GOLD)
    obi(RED, knot=GOLD, knot_side=0.0, width=0.85, back_bow=True, bow_color=GOLD, tails=2)
    plate_front("UpperTorso", "Brocart", GOLD, -0.2, 0.42, width=0.6, pad=0.1, mat="Foil", thick=0.04)
    for k in range(5):  # nuages d'or brodés sur le devant
        disc("UpperTorso", f"Nuage{k}", PALE, (-0.5 + k * 0.25, -0.76, 0.35 + 0.12 * (k % 2)), 0.1, depth=0.02, mat="Foil", ring=0.03)
    # grand éventail impérial ouvert dans le dos (lames d'or, bord rouge lumineux)
    c = Vector((0, 0.9, 1.2))
    for k in range(11):
        a = math.radians(-75 + 15 * k)
        tip = c + Vector((math.sin(a) * 1.55, 0.02, math.cos(a) * 1.55))
        mid = c.lerp(tip, 0.5)
        _register(tube([c, mid, tip], [0.06, 0.05, 0.035], sides=6, flat=0.35), "UpperTorso", f"Baleine{k}", GOLD if k % 2 else BLACK, "Foil")
        horn("UpperTorso", f"BordFeu{k}", GLOW, (tip.x, tip.y, tip.z), (math.sin(a), 0, math.cos(a)), 0.22, 0.05, 0.004,
             mat="Neon", sides=6, flat=0.3)
    # feuille de l'éventail entre les baleines (laque rouge sombre), en éventail de 150°
    def leaf_pt(u, v):
        a = math.radians(-75 + 150 * u)
        r = 0.55 + 0.95 * v
        return (c.x + math.sin(a) * r, c.y + 0.0, c.z + math.cos(a) * r)
    _register(surface(leaf_pt, 14, 3, thick=0.02), "UpperTorso", "FeuilleEventail", "#3a0a10", "SmoothPlastic", smooth=0)
    founder_crest(center=(0, 0.95, 1.2), r=0.32)
    sleeve("Head", "Diademe", GOLD, "Foil", z0=0.18, z1=0.32, pad=0.05, n=2.2, thick=0.04)
    disc("Head", "Joyau", GLOW, (0, -0.64, C("Head").z + 0.3), 0.09, depth=0.03, mat="Neon")
    founder_halo(1.1, rays=16)
    imperial_ribbons(color=GOLD, width=0.2)
    sode(GOLD, plates=3, trim=BLACK, width=1.0, mat="Foil", flare=1.3)
    return finish_outfit()


# ---------------------------------------------------------------- SARBACANE
def sarbacane():
    begin("outfit_blowgun_fondateur", "Prêtre-dragon du Fondateur", "Blowgun", "Fondateur")
    kimono_top(BLACK, collar=RED, sleeves="wide", sleeve_flare=0.2)
    hakama("#140d0f", flare=0.65, pleat_color=GOLD)
    tabi(BLACK, sandal=True, sole=GOLD)
    obi(GOLD, knot=RED, knot_side=0.45)
    # mantelet d'écailles de dragon : épaulières d'or à plaques
    sode(BLACK, lace=GOLD, plates=5, trim=GOLD, width=1.15, flare=1.25)
    do_armor(BLACK, GOLD, rows=4, trim=RED, mune=GOLD, plate_w=0.85)
    # chapelet de jade et d'or en travers du torse
    pts = [(-1.0, -0.66, 1.75), (-0.4, -0.74, 1.3), (0.3, -0.75, 0.85), (0.95, -0.68, 0.5)]
    for i in range(14):
        p = Vector(pts[0]).lerp(Vector(pts[-1]), i / 13)
        stud("UpperTorso", f"Perle{i}", JADE if i % 3 == 0 else GOLD, (p.x, -0.78, p.z), r=0.06)
    _register(lathe([(0.001, -0.15), (0.13, -0.08), (0.15, 0.02), (0.07, 0.13), (0.001, 0.2)], (0.6, -0.74, 0.38), segs=16),
              "UpperTorso", "JoyauDragon", GLOW, "Neon")
    # cornes de dragon sur la tête (pas de casque : visage visible)
    sleeve("Head", "Bandeau", RED, "Fabric", z0=0.2, z1=0.34, pad=0.05, n=2.2, thick=0.04)
    for s in SIDES:
        ox = sx(s)
        horn("Head", f"Corne{'R' if s > 0 else 'L'}", GOLD, (ox * 0.4, 0.05, C("Head").z + 0.55), (ox * 0.5, 0.6, 0.9), 0.9, 0.1, 0.01,
             curl=(0, 0.3, 0.1), mat="Foil", sides=10)
    founder_halo(0.95, rays=12)
    quiver(BLACK, GOLD, tilt=-25, pos=(0.55, 0.78, 1.0))
    arm_guard(BLACK, trim=GOLD, mat="Fabric", plates=3, plate_color=GOLD)
    cape("UpperTorso", "MantelDragon", "#1c0a0c", 1.8, 1.95, 2.45, back_y=0.66, flare=0.5, curve=0.2, lean=0.22, wave=0.04, tatter=0.15)
    founder_crest(center=(0, 0.9, 0.95), r=0.36)
    imperial_ribbons()
    return finish_outfit()


ALL = [samourai, ninja, eventail, sarbacane]
