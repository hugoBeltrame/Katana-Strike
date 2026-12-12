# outfits_fan.py — OUTFIT-001 : 6 tenues de danseur à l'éventail (classe Fan = Éventail).
import math
from mathutils import Vector, Matrix
from ks_outfit_lib import *  # noqa
from ks_outfit_lib import _register, _mesh_from, _solidify, _fix_normals, _transform
from ks_garments import *  # noqa


def hanging_sleeves(color, length=1.5, part_lower=True, trim=None, transp=0.0, mat="Fabric"):
    """Manches pendantes de kimono (furisode) : grand pan qui pend sous chaque bras et flotte."""
    for s in SIDES:
        ua = side_name(s, "UpperArm")
        c = C(ua)
        hanging_panel(ua, "Furisode", color, c.x, c.y + 0.0, c.z - 0.1, 1.05, length, yaw=90, flare=0.12, curve=0.0, lean=0.0,
                      segs_u=3, segs_v=6, thick=0.04, mat=mat, transp=transp)
        if trim:
            hanging_panel(ua, "FurisodeBord", trim, c.x, c.y, c.z - 0.1 - length + 0.06, 1.2, 0.08, yaw=90, flare=0, curve=0.0,
                          segs_u=3, segs_v=1, thick=0.05, flow=False)


def kanzashi(color, petal, center_color=None, count=3, side=-1):
    c = C("Head")
    for k in range(count):
        base = Vector((sx(side) * (0.45 + 0.05 * k), -0.1 + k * 0.22, c.z + 0.45 + 0.06 * k))
        for p in range(5):
            a = 2 * math.pi * p / 5
            d = Vector((math.cos(a) * 0.3 * sx(side) * 0.2, math.cos(a), math.sin(a)))
            leaf("Head", f"Petale{k}_{p}", petal, tuple(base), (sx(side) * 0.3, math.cos(a), math.sin(a)), 0.18, 0.12,
                 normal=(sx(side), 0, 0), thick=0.015)
        stud("Head", f"Coeur{k}", center_color or color, tuple(base + Vector((sx(side) * 0.05, 0, 0))), r=0.05, depth=0.04,
             facing=(sx(side), 0, 0), mat="Foil")
        ribbon("Head", f"Pampille{k}", color, [tuple(base), tuple(base + Vector((sx(side) * 0.05, 0, -0.45 - 0.1 * k)))], width=0.04,
               thick=0.015, normal=(sx(side), 0, 0), taper=0.0)


def danseur():
    begin("outfit_fan_danseur", "Danseur", "Fan", "Commun")
    teal, cream, sash = "#2f7c7a", "#ece4cf", "#c96b3a"
    kimono_top(teal, collar=cream, sleeves="short")
    hanging_sleeves(teal, length=1.1)
    hakama("#2a3f4a", flare=0.45)
    tabi(cream, sandal=True)
    obi(sash, knot=sash, knot_side=0.45)
    hachimaki(cream, tails=True, tails_len=0.8)
    return finish_outfit()


def maiko():
    begin("outfit_fan_maiko", "Maiko", "Fan", "Rare")
    rose, red, gold, white, black = "#d8738f", "#a8243a", "#d7a943", "#f6f1ea", "#151217"
    kimono_top(rose, collar=red, sleeves="short")
    hanging_sleeves(rose, length=1.8, trim=red)
    for s in SIDES:
        sleeve(side_name(s, "UpperLeg"), "Kimono", rose, "Fabric", z0=-0.5, z1=0.5, pad=0.08, flare=0.12, n=3.0)
        sleeve(side_name(s, "LowerLeg"), "Kimono", rose, "Fabric", z0=-0.4, z1=0.5, pad=0.12, flare=0.25, n=3.0)
    obi(gold, back_bow=True, bow_color=red, knot=gold, tails=2)
    tabi(white)
    for s in SIDES:
        c = C(side_name(s, "Foot"))
        _register(rbox((0.85, 1.0, 0.42), (c.x, c.y - 0.03, c.z - 0.3), n=4), side_name(s, "Foot"), "Okobo", "#3a2418", "Wood")
    # coiffure (nihongami) et ornements
    c = C("Head")
    sleeve("Head", "Coiffure", black, "SmoothPlastic", z0=0.25, z1=0.55, pad=0.05, n=2.2, thick=0.12)
    _register(lathe([(0.001, -0.25), (0.35, -0.18), (0.42, 0.0), (0.3, 0.2), (0.001, 0.26)], (0, 0.1, c.z + 0.75), segs=20, rot=rot_y(90), sy=0.8),
              "Head", "Chignon", black, "SmoothPlastic")
    kanzashi(gold, "#f2b5c6", center_color=gold, count=3, side=-1)
    kanzashi(gold, "#fbe6ec", center_color=red, count=1, side=1)
    return finish_outfit()


def tengu():
    begin("outfit_fan_tengu", "Tengu", "Fan", "Épique")
    red, black, white, feather, ochre = "#c2271f", "#141215", "#f1ece2", "#2a2730", "#d59a3a"
    kimono_top(white, collar=ochre, sleeves="short")
    hanging_sleeves(white, length=1.2)
    hakama("#3a3330", flare=0.5)
    tabi(white, sandal=True, sole="#2a1d12")
    obi(black, knot=black, knot_side=0.0)
    # surplis de yamabushi + pompons (bonten)
    sleeve("UpperTorso", "Suzukake", "#4a4246", "Fabric", z0=-0.1, z1=0.5, pad=0.11, n=3.2, thick=0.04)
    for k in range(6):
        p = Vector((-0.8 + k * 0.32, -0.74, 1.15 + 0.1 * math.sin(k)))
        _register(lathe([(0.001, -0.12), (0.11, -0.07), (0.13, 0.0), (0.11, 0.07), (0.001, 0.12)], tuple(p), segs=12),
                  "UpperTorso", f"Bonten{k}", ochre if k % 2 else white, "Fabric")
    # masque de tengu : visage rouge, long nez, sourcils blancs
    c = C("Head")
    menpo(red, kind="full", eyes=ochre)
    horn("Head", "Nez", red, (0, -0.68, c.z + 0.05), (0, -1, 0.08), 0.75, 0.13, 0.05, mat="SmoothPlastic", sides=12)
    for s in SIDES:
        leaf("Head", f"Sourcil{'R' if s > 0 else 'L'}", white, (sx(s) * 0.08, -0.7, c.z + 0.28), (sx(s), 0, 0.3), 0.36, 0.12, normal=(0, -1, 0), thick=0.03)
    ribbon("Head", "Barbe", white, [(0, -0.66, c.z - 0.45), (0, -0.7, c.z - 0.8), (0, -0.65, c.z - 1.05)], width=0.4, normal=(0, -1, 0), thick=0.04)
    # tokin (petit bonnet noir)
    _register(lathe([(0.24, 0), (0.22, 0.08), (0.12, 0.22), (0.001, 0.26)], (0, -0.2, c.z + 0.6), segs=12, n=4), "Head", "Tokin", black, "SmoothPlastic")
    # ailes de plumes noires
    wings_feathers("UpperTorso", "Aile", feather, black, (0, 0.75, 1.55), count=5, length=1.25, spread=55)
    # cape de plumes
    cape("UpperTorso", "CapePlumes", feather, 1.76, 1.8, 1.6, back_y=0.66, flare=0.4, curve=0.2, lean=0.2, wave=0.03, tatter=0.25)
    return finish_outfit()


def fujin():
    begin("outfit_fan_fujin", "Fūjin", "Fan", "Légendaire")
    green, sky, white, gold, cloud = "#2f8a6e", "#6ec7d8", "#f2f6f4", "#dcb04a", "#e8f4f6"
    kimono_top(green, collar=gold, sleeves="short")
    hanging_sleeves(green, length=1.4, trim=gold)
    hakama("#1f4f45", flare=0.6)
    tabi(white, sandal=True, sole=gold)
    obi(gold, knot=gold, knot_side=0.45)
    # sac à vent : grand tube qui forme une arche au-dessus des épaules (rattaché au torse)
    pts = []
    for i in range(25):
        a = math.radians(-100 + 200 * i / 24)
        pts.append((math.sin(a) * 1.75, 0.95 + 0.15 * math.cos(a), 1.4 + math.cos(a) * 1.55))
    radii = [0.16 + 0.12 * math.sin(math.pi * i / 24) for i in range(25)]
    _register(tube(pts, radii, sides=14), "UpperTorso", "SacAVent", sky, "Fabric")
    for e in (pts[0], pts[-1]):
        _register(lathe([(0.001, -0.15), (0.22, -0.08), (0.24, 0.05), (0.12, 0.16), (0.001, 0.2)], e, segs=14), "UpperTorso", "Noeud", gold, "Foil")
    # nuages autour de la taille
    for k in range(6):
        a = 2 * math.pi * k / 6
        p = (math.cos(a) * 1.25, math.sin(a) * 0.85, -0.05)
        _register(lathe([(0.001, -0.14), (0.2, -0.1), (0.24, 0.0), (0.18, 0.1), (0.001, 0.14)], p, segs=14, sy=0.7), "LowerTorso", f"Nuage{k}", cloud, "SmoothPlastic")
    # écharpe céleste
    for s in SIDES:
        ox = sx(s)
        ribbon("UpperTorso", f"Tennyo{'R' if s > 0 else 'L'}", white, [(ox * 0.8, 0.55, 1.78), (ox * 1.3, 0.75, 1.0), (ox * 1.45, 0.95, 0.1), (ox * 1.35, 1.1, -0.8)],
               width=0.24, normal=(0, 1, 0), thick=0.03)
    # cheveux en mèches au vent
    c = C("Head")
    sleeve("Head", "Cheveux", "#e8eef0", "SmoothPlastic", z0=0.2, z1=0.55, pad=0.04, n=2.2, thick=0.1)
    for k in range(5):
        a = math.radians(-60 + k * 30)
        horn("Head", f"Meche{k}", "#e8eef0", (math.sin(a) * 0.45, 0.35, c.z + 0.5), (math.sin(a) * 0.6, 0.8, 0.5), 0.75, 0.14, 0.01, curl=(0, 0.2, -0.2), sides=8)
    hachimaki(gold, tails=False)
    sode(gold, plates=2, trim=green, width=0.9, mat="Foil")
    return finish_outfit()


def kitsune():
    begin("outfit_fan_kitsune", "Kitsune", "Fan", "Mythique")
    white, red, blue, black, gold = "#f7f3ec", "#c7262e", "#4fb6ff", "#18161a", "#d9ab45"
    kimono_top(white, collar=red, sleeves="short")
    hanging_sleeves(white, length=1.6, trim=red)
    hakama(red, flare=0.6)
    tabi(white, sandal=True, sole=black)
    obi(black, knot=gold, knot_side=0.45)
    fox_ears(white, red, size=0.5)
    fox_mask(white, red, accent=black)
    # neuf queues en éventail dans le dos
    for k in range(9):
        a = math.radians(-80 + 160 * k / 8)
        d = Vector((math.sin(a), 0.6, math.cos(a)))
        base = (math.sin(a) * 0.15, 0.62, -0.05)
        pts = [(0, 0, 0)]
        for i in range(1, 6):
            t = i / 5
            pts.append(tuple(d * (2.0 * t) + Vector((0, 0.25 * t * t, -0.3 * math.sin(math.pi * t)))))
        tail("LowerTorso", f"Queue{k}", white, base, pts, 0.26, 0.04, tip=red if k % 2 == 0 else gold, tip_len=0.28)
    # kitsune-bi : flammes bleues
    for i, (x, y, z) in enumerate(((-1.5, 0.3, 2.2), (1.5, 0.25, 2.0), (-1.7, 0.8, 0.6), (1.7, 0.8, 0.8))):
        _register(lathe([(0.001, -0.14), (0.13, -0.1), (0.15, 0.0), (0.1, 0.13), (0.03, 0.28), (0.001, 0.36)], (x, y, z), segs=14),
                  "UpperTorso", f"Kitsunebi{i}", blue, "Neon")
    # cordelette à grelot
    _register(tube([(-0.6, -0.72, 1.75), (-0.2, -0.75, 1.2), (0.3, -0.74, 0.9)], 0.04, sides=6), "UpperTorso", "Cordon", red, "Fabric")
    _register(lathe([(0.001, -0.1), (0.1, -0.06), (0.11, 0.02), (0.06, 0.1), (0.001, 0.12)], (0.3, -0.8, 0.78), segs=14), "UpperTorso", "Grelot", gold, "Foil")
    return finish_outfit()


def susanoo():
    begin("outfit_fan_susanoo", "Susanoo", "Fan", "Divin")
    white, gold, storm, bolt, pearl = "#f6f6f2", "#e3b64c", "#5d6f8a", "#fff27a", "#eef0f4"
    kimono_top(white, collar=gold, sleeves="short")
    hanging_sleeves(white, length=1.7, trim=gold)
    hakama(pearl, flare=0.65, pleat_color=gold)
    tabi(white, sandal=True, sole=gold)
    obi(gold, knot=storm, knot_side=0.45)
    do_armor(white, gold, rows=3, trim=gold, mune=gold, plate_w=0.8)
    sode(gold, plates=3, trim=white, width=1.0, mat="Foil", flare=1.3)
    # tomoe (disque tourbillon) dans le dos
    disc("UpperTorso", "Tomoe", gold, (0, 0.9, 1.25), 0.85, depth=0.05, facing=(0, 1, 0), mat="Foil", ring=0.07, segs=40)
    for k in range(3):
        a = 2 * math.pi * k / 3
        p = Vector((math.cos(a) * 0.35, 0.92, 1.25 + math.sin(a) * 0.35))
        pts = [p + Vector((math.cos(a + 1.6 * t) * 0.32 * t, 0, math.sin(a + 1.6 * t) * 0.32 * t)) for t in [i / 6 for i in range(7)]]
        _register(tube(pts, [0.18 * (1 - i / 7) + 0.02 for i in range(7)], sides=10, flat=0.3), "UpperTorso", f"Magatama{k}", storm, "SmoothPlastic")
    # couronne d'éclairs
    c = C("Head")
    sleeve("Head", "Diademe", gold, "Foil", z0=0.18, z1=0.32, pad=0.05, n=2.2, thick=0.04)
    for k in range(5):
        a = math.radians(-70 + 35 * k)
        b = Vector((math.sin(a) * 0.62, -math.cos(a) * 0.62, c.z + 0.4))
        z1 = b + Vector((math.sin(a) * 0.1, -math.cos(a) * 0.1, 0.35 + 0.1 * (k == 2)))
        z2 = z1 + Vector((math.sin(a) * 0.15 + 0.12, -math.cos(a) * 0.05, -0.08))
        z3 = z2 + Vector((math.sin(a) * 0.1, -math.cos(a) * 0.1, 0.4))
        _register(tube([b, z1, z2, z3], [0.06, 0.05, 0.05, 0.005], sides=6, flat=0.4), "Head", f"Eclair{k}", bolt, "Neon")
    # éclairs sur les avant-bras
    for s in SIDES:
        la = side_name(s, "LowerArm")
        cc = C(la)
        _register(tube([(cc.x + sx(s) * 0.58, -0.2, cc.z + 0.4), (cc.x + sx(s) * 0.6, 0.0, cc.z + 0.1), (cc.x + sx(s) * 0.58, -0.15, cc.z - 0.05),
                        (cc.x + sx(s) * 0.6, 0.1, cc.z - 0.4)], [0.05, 0.045, 0.04, 0.005], sides=6, flat=0.4), la, "Eclair", bolt, "Neon")
    # rubans de nuages d'orage
    for s in SIDES:
        ox = sx(s)
        ribbon("UpperTorso", f"Ruban{'R' if s > 0 else 'L'}", storm, [(ox * 0.85, 0.55, 1.78), (ox * 1.35, 0.85, 0.9), (ox * 1.5, 1.05, -0.1), (ox * 1.3, 1.2, -1.0)],
               width=0.26, normal=(0, 1, 0), thick=0.03)
    halo_rays("Head", "Halo", bolt, (0, 0.95, c.z + 0.3), 0.85, rays=8, ray_len=0.45, facing=(0, 1, 0))
    return finish_outfit()


ALL = [danseur, maiko, tengu, fujin, kitsune, susanoo]
