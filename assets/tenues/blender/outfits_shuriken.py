# outfits_shuriken.py — OUTFIT-001 : 6 tenues de ninja (classe Shuriken).
import math
from mathutils import Vector, Matrix
from ks_outfit_lib import *  # noqa
from ks_outfit_lib import _register, _mesh_from, _solidify, _fix_normals, _transform
from ks_garments import *  # noqa


def ninja_base(main, dark, wrap, hood_color=None, mask=None, belt=None, tabi_color=None):
    kimono_top(main, collar=dark, sleeves="long", sleeve_len=0.75)
    pants(main, shin="wrap", wrap_color=wrap)
    tabi(tabi_color or dark)
    hand_wraps(wrap)
    hood(hood_color or main, mask=mask or main)
    obi(belt or dark, knot=belt or dark, knot_side=0.5)


def genin():
    begin("outfit_shuriken_genin", "Genin", "Shuriken", "Commun")
    navy, dark, wrap = "#232a3d", "#151a26", "#5c6170"
    ninja_base(navy, dark, wrap)
    pouch("LowerTorso", "Sacoche", "#3d3428", (-0.8, 0.32, -0.04), (0.3, 0.2, 0.28), flap="#2c251c")
    arm_guard("#2c3142", mat="Fabric", length=0.6)
    return finish_outfit()


def kage():
    begin("outfit_shuriken_kage", "Kage", "Shuriken", "Rare")
    smoke, dark, wrap, steel = "#4a4d55", "#2a2c31", "#8b8e96", "#a7adb7"
    ninja_base(smoke, dark, wrap, mask=dark)
    scarf("#33363d", tails=2, length=1.5)
    arm_guard(dark, trim=steel, mat="Leather", plates=2, plate_color=steel)
    # épaulière gauche + étui de kunai
    c = C("LeftUpperArm")
    plate_front("LeftUpperArm", "Kata", steel, 0.1, 0.48, width=1.6, pad=0.08, mat="Metal", thick=0.05)
    for k in range(3):
        horn("RightUpperLeg", f"Kunai{k}", steel, (-0.98, -0.1 + k * 0.14, -0.5), (0, 0, -1), 0.42, 0.04, 0.005, mat="Metal", flat=0.3, sides=6)
    sleeve("RightUpperLeg", "Etui", "#2b2620", "Leather", z0=0.05, z1=0.25, pad=0.09, n=3.0, thick=0.04)
    return finish_outfit()


def kunoichi():
    begin("outfit_shuriken_kunoichi", "Kunoichi", "Shuriken", "Épique")
    violet, dark, wrap, gold, pink = "#4b2466", "#24132f", "#c7b9d4", "#d2a743", "#c95a8e"
    kimono_top(violet, collar=gold, sleeves="long", sleeve_len=0.6)
    pants(dark, shin="wrap", wrap_color=wrap)
    tabi(dark)
    hand_wraps(wrap)
    hood(violet, mask=dark, open_face=0.6)
    obi(pink, back_bow=True, bow_color=pink, knot=gold, tails=2)
    # jupe courte en pans
    for k in range(6):
        ang = -math.pi / 2 + k / 6 * 2 * math.pi
        hanging_panel("LowerTorso", f"Jupe{k}", violet, math.cos(ang) * 1.16, math.sin(ang) * 0.72, 0.1, 1.08, 0.7, yaw=math.degrees(ang) + 90,
                      flare=0.3, curve=-0.04, segs_u=3, segs_v=3, thick=0.04)
    # long foulard
    scarf(pink, tails=2, length=2.4, wide=True)
    arm_guard(dark, trim=gold, mat="Leather", plates=2, plate_color=gold)
    star4("UpperTorso", "Broche", gold, (0.45, -0.73, 1.45), 0.13)
    return finish_outfit()


def fuma():
    begin("outfit_shuriken_fuma", "Fūma", "Shuriken", "Légendaire")
    black, crimson, steel, bone = "#16161b", "#7d1420", "#9aa1ab", "#ddd4c2"
    ninja_base("#1c1c22", black, "#3e3e46", mask=black, belt=crimson)
    cape("UpperTorso", "Cape", crimson, 1.84, 2.0, 2.7, back_y=0.66, flare=0.6, curve=0.2, lean=0.3, wave=0.05)
    sleeve("UpperTorso", "Col", "#100f13", "Fabric", z0=0.42, z1=0.6, pad=0.14, flare=0.3, n=2.6, thick=0.07)
    # masque de clan (demi-masque d'os, cornes courtes)
    menpo(bone, kind="full", eyes=crimson)
    for s in SIDES:
        horn("Head", f"Corne{'R' if s > 0 else 'L'}", bone, (sx(s) * 0.3, -0.5, C("Head").z + 0.42), (sx(s) * 0.4, 0.2, 1), 0.35, 0.07, 0.01, mat="SmoothPlastic")
    plate_front("UpperTorso", "Plastron", "#2a2a31", -0.2, 0.42, width=0.7, pad=0.1, mat="Metal", thick=0.06)
    sode("#2a2a31", plates=2, trim=crimson, width=0.9, mat="Metal")
    sash_cross("#2b2420", stars=steel)
    arm_guard(black, trim=crimson, mat="Leather", plates=3, plate_color=steel)
    # grand fūma shuriken dans le dos
    star4("UpperTorso", "FumaShuriken", steel, (0, 0.82, 1.15), 0.75, facing=(0, 1, 0))
    disc("UpperTorso", "FumaCentre", crimson, (0, 0.88, 1.15), 0.16, depth=0.08, facing=(0, 1, 0), mat="Metal")
    return finish_outfit()


def yurei():
    begin("outfit_shuriken_yurei", "Yūrei", "Shuriken", "Mythique")
    pale, ghost, cyan, white, ink = "#dfe9ee", "#9fd8ea", "#5fe8ff", "#f6f8fa", "#2a3640"
    kimono_top(white, collar=pale, sleeves="wide", sleeve_flare=0.2)
    pants(pale, shin="pant")
    tabi(white)
    hood(pale, mask=white, open_face=0.6)
    # hitaikakushi : triangle blanc sur le front
    c = C("Head")
    obj = surface(lambda u, v: ((u - 0.5) * 0.4 * (1 - v), -0.7, c.z + 0.18 + 0.28 * v), 3, 3, thick=0.02)
    _register(obj, "Head", "Hitaikakushi", white, "SmoothPlastic")
    obi(ink, knot=ink, knot_side=0.0)
    # voiles spectraux translucides qui flottent
    for s in SIDES:
        la = side_name(s, "LowerArm")
        cc = C(la)
        for k in range(3):
            hanging_panel(la, f"Voile{k}", ghost, cc.x + sx(s) * 0.15, cc.y + (k - 1) * 0.3, cc.z + 0.45, 0.4, 1.3 - k * 0.2, flare=0.6,
                          curve=0.05, segs_u=2, segs_v=6, thick=0.02, mat="ForceField", taper=0.3, notch=0.12)
    cape("UpperTorso", "Linceul", ghost, 1.82, 2.0, 3.0, back_y=0.66, flare=0.7, curve=0.2, lean=0.3, wave=0.08, tatter=0.5, mat="ForceField")
    for k in range(5):
        ang = -math.pi / 2 + k / 5 * 2 * math.pi
        hanging_panel("LowerTorso", f"Lambeau{k}", white, math.cos(ang) * 1.16, math.sin(ang) * 0.74, 0.1, 1.2, 1.6, yaw=math.degrees(ang) + 90,
                      flare=0.25, curve=-0.04, segs_u=3, segs_v=6, thick=0.025, notch=0.3, transp=0.25)
    # hitodama : feux follets autour des épaules
    for i, (x, y, z) in enumerate(((-1.25, 0.5, 2.25), (1.3, 0.35, 2.0), (0.0, 1.0, 2.6))):
        _register(lathe([(0.001, -0.14), (0.12, -0.1), (0.14, 0.0), (0.09, 0.12), (0.03, 0.26), (0.001, 0.32)], (x, y, z), segs=14),
                  "UpperTorso", f"Hitodama{i}", cyan, "Neon")
    return finish_outfit()


def tsukuyomi():
    begin("outfit_shuriken_tsukuyomi", "Tsukuyomi", "Shuriken", "Divin")
    white, silver, moon, night, pearl = "#f5f6fa", "#c9d1de", "#bfe2ff", "#1b2240", "#eef1f8"
    kimono_top(white, collar=silver, sleeves="long", sleeve_len=0.8)
    pants(pearl, shin="wrap", wrap_color=silver)
    tabi(white)
    hand_wraps(silver)
    hood(white, mask=pearl, open_face=0.6)
    obi(night, knot=silver, knot_side=0.45)
    plate_front("UpperTorso", "Plastron", silver, -0.25, 0.44, width=0.75, pad=0.1, mat="Metal", thick=0.06)
    # croissant de lune sur la poitrine et en halo
    def crescent(part, name, center, r, facing, mat, color):
        pts = []
        for i in range(17):
            a = math.radians(-120 + 240 * i / 16)
            pts.append((math.sin(a) * r, 0, math.cos(a) * r))
        radii = [r * 0.03 + r * 0.17 * math.sin(math.pi * i / 16) for i in range(17)]
        obj = tube(pts, radii, sides=8, flat=0.3)
        fv = Vector(facing).normalized()
        q = Vector((0, -1, 0)).rotation_difference(fv).to_matrix().to_4x4()
        place(obj, Matrix.Translation(Vector(center)) @ q @ rot_y(90))
        return _register(obj, part, name, color, mat)
    crescent("UpperTorso", "LunePoitrine", (0, -0.75, 1.05), 0.26, (0, -1, 0), "Neon", moon)
    crescent("Head", "HaloLune", (0, 0.9, C("Head").z + 0.35), 1.0, (0, 1, 0), "Neon", moon)
    for k in range(5):
        a = math.radians(-60 + 30 * k)
        star4("Head", f"Etoile{k}", silver, (math.sin(a) * 1.35, 0.95, C("Head").z + 0.35 + math.cos(a) * 1.35), 0.12, facing=(0, 1, 0), blades=4)
    scarf(white, tails=2, length=2.4, wide=True)
    cape("UpperTorso", "Manteau", night, 1.84, 2.0, 2.6, back_y=0.66, flare=0.55, curve=0.2, lean=0.25, wave=0.04)
    disc("UpperTorso", "MonLune", silver, (0, 0.86, 1.1), 0.3, depth=0.03, facing=(0, 1, 0), mat="Foil", ring=0.04)
    sode(silver, plates=3, trim=moon, width=0.95, mat="Metal")
    arm_guard(white, trim=silver, mat="SmoothPlastic", plates=2, plate_color=silver)
    return finish_outfit()


ALL = [genin, kage, kunoichi, fuma, yurei, tsukuyomi]
