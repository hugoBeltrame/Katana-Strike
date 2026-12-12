"""Skins de la classe Katana. Poignée centrée sur l'origine (-0,58..+0,58), lame vers +Y, tranchant vers -Z."""
import math
from mathutils import Vector
from skinlib import *

TSUKA = 1.15
Y_BLADE = TSUKA / 2 + 0.16


def blade_rings(L, y0, w_fn, th_fn, curve=0.12, t0=0.0, t1=1.0, N=40, tip0=0.9, top_fn=None, jag0=None, jag1=None,
                xoff=0.0):
    """Anneaux d'une lame shinogi (6 points). top_fn(t) ajoute du relief au dos (dents)."""
    rings = []
    for i in range(N + 1):
        t = t0 + (t1 - t0) * i / N
        y = y0 + t * L
        zc = curve * t * t
        w = w_fn(t)
        th = th_fn(t)
        tip = ((t - tip0) / (1 - tip0)) ** 1.4 if t > tip0 else 0.0
        top = zc + w * 0.5 + (top_fn(t) if top_fn else 0.0)
        edge = zc - w * 0.5 + tip * w * 0.95
        shin = top - (top - edge) * 0.32 if not top_fn else zc + w * 0.5 - w * 0.32
        thx = th * (1 - tip * 0.85)
        pts = [(0, y, top), (thx * 0.8, y, shin + (top - shin) * 0.6), (thx, y, shin), (0.002, y, edge),
               (-thx, y, shin), (-thx * 0.8, y, shin + (top - shin) * 0.6)]
        jag = jag0 if i == 0 else (jag1 if i == N else None)
        if jag:
            pts = [(p[0], p[1] + j, p[2]) for p, j in zip(pts, jag)]
        rings.append([(p[0] + xoff, p[1], p[2]) for p in pts])
    return rings


def blade_point(L, y0, w_fn, curve, t):
    y = y0 + t * L
    zc = curve * t * t
    return y, zc, w_fn(t)


def wrap_handle(s, mk_wrap, mk_diam, mk_metal, y0=-TSUKA / 2, y1=TSUKA / 2, rx=0.075, rz=0.105, n=9, diamonds=True):
    s.add(lathe([(rx, y0 + 0.08), (rx * 0.95, y1 - 0.06)], 20, rz_scale=rz / rx), mk_wrap, name="Handle")
    s.add(lathe([(rx + 0.006, y1 - 0.07), (rx + 0.006, y1 + 0.01)], 20, rz_scale=rz / rx), mk_metal)
    if diamonds:
        for side in (1, -1):
            for k in range(n):
                yc = y0 + 0.14 + k * (y1 - y0 - 0.28) / (n - 1)
                h, w = 0.045, 0.06
                x = (rx + 0.0008) * side
                V = [(x, yc - h, 0), (x, yc, w), (x, yc + h, 0), (x, yc, -w)]
                s.add((V, [(0, 1, 2, 3) if side > 0 else (3, 2, 1, 0)]), mk_diam)


# --------------------------------------------------------------- animations communes (os Root)

def root_equip(len_=24):
    return [(0, (0.1, -0.9, -0.5), (-70, -20, -30)), (8, (0.05, -0.3, -0.1), (-20, -8, -10)),
            (15, (0, 0.04, 0.03), (6, 0, 4)), (len_, (0, 0, 0), (0, 0, 0))]


def root_idle(len_=60, amp=1.0):
    return osc(None, len_, 8, lambda t: ((0, 0, 0.02 * amp * math.sin(TAU * t)),
                                         (1.5 * amp * math.sin(TAU * t + 0.6), 0, 0.8 * amp * math.sin(TAU * t))))


def root_attack(len_=22):
    return [(0, (0, 0, 0), (0, 0, 0)), (5, (0.12, -0.15, 0.12), (28, -10, 38)),
            (10, (-0.18, 0.25, -0.12), (-38, 15, -55)), (14, (-0.2, 0.2, -0.15), (-42, 18, -60)),
            (len_, (0, 0, 0), (0, 0, 0))]


def root_inspect(len_=72):
    return [(0, (0, 0, 0), (0, 0, 0)), (14, (0, -0.25, 0.25), (15, 90, 20)), (30, (0, -0.3, 0.3), (20, 180, 25)),
            (46, (0, -0.3, 0.3), (-10, 200, 30)), (60, (0, -0.1, 0.1), (0, 330, 5)), (len_, (0, 0, 0), (0, 360, 0))]


def rest_keys(frames):
    return [(f, (0, 0, 0), (0, 0, 0)) for f in frames]


# ================================================================ RARE : Shirasaya de cerisier

def katana_rare():
    s = Skin(dict(ItemId="skin_katana_shirasaya", DisplayName="Shirasaya de Cerisier", ClassId="Katana",
                  Rarity="Rare", Concept="Monture shirasaya sans garde : bois de cerisier poli, lame miroir à gorge (bohi), "
                                        "fleurs de sakura incrustées en nacre, viroles d'argent."))
    s.material("wood", (0.55, 0.32, 0.17), 0.0, 0.35)
    s.material("blade", (0.88, 0.89, 0.92), 1.0, 0.08)
    s.material("bohi", (0.25, 0.26, 0.3), 1.0, 0.3)
    s.material("silver", (0.82, 0.82, 0.85), 1.0, 0.2)
    s.material("nacre", (0.98, 0.86, 0.9), 0.2, 0.25)
    s.material("horn", (0.08, 0.06, 0.05), 0.0, 0.3)
    L = 3.25
    wf = lambda t: 0.19 - 0.045 * t
    thf = lambda t: 0.033 * (1 - 0.4 * t)
    s.add(loft(blade_rings(L, Y_BLADE - 0.1, wf, thf, curve=0.07, N=50, tip0=0.92)), "blade", name="Blade")
    # gorge (bohi) : bande sombre sur les deux faces, côté dos
    for side in (1, -1):
        rings = []
        for i in range(31):
            t = 0.04 + 0.66 * i / 30
            y, zc, w = blade_point(L, Y_BLADE - 0.1, wf, 0.07, t)
            top = zc + w * 0.5 - 0.025
            x = (thf(t) * 0.92 + 0.002) * side
            rings.append([(x, y, top - 0.05), (x, y, top)])
        V, F = loft(rings, closed=False)
        s.add((V, [f if side > 0 else f[::-1] for f in F]), "bohi")
    # poignée bois (ovale, légèrement renflée) + kashira en corne
    prof = [(0.07, -0.62), (0.083, -0.5), (0.088, -0.1), (0.084, 0.35), (0.08, 0.6)]
    s.add(lathe(prof, 24, rz_scale=1.3), "wood", name="Handle")
    s.add(lathe([(0.0, -0.69), (0.05, -0.68), (0.074, -0.64), (0.072, -0.61)], 24, rz_scale=1.3), "horn")
    # virole d'argent (koiguchi) + habaki
    s.add(lathe([(0.084, 0.56), (0.09, 0.58), (0.09, 0.64), (0.084, 0.66)], 24, rz_scale=1.3), "silver")
    s.add(lathe([(0.04, 0.64), (0.05, 0.66), (0.045, 0.82)], 6, rz_scale=2.6), "silver")
    # cheville mekugi + fleurs incrustées
    s.add(xf(lathe([(0.018, -0.1), (0.018, 0.1)], 10), R(0, 0, 90) @ T(0, 0, 0)), "horn")
    petal = [(0.0, 0.0), (0.025, 0.02), (0.03, 0.045), (0.012, 0.055), (0.0, 0.045), (-0.012, 0.055), (-0.03, 0.045), (-0.025, 0.02)]
    for yc, sz in ((-0.32, 1.0), (0.18, 0.8), (-0.05, 0.6)):
        for side in (1, -1):
            for k in range(5):
                p = xf(slab(petal, 0.008, "YZ"), R(90 * 0 + 72 * k, 0, 0) @ S(1, sz, sz))
                s.add(xf(p, T(0.089 * side, yc, 0.0)), "nacre")
    # style iaijutsu : dégainé horizontal, coup de poignet (chiburi), coupe horizontale
    anims = dict(
        Equip=(24, {"Root": [(0, (-0.3, -1.0, -0.4), (0, 90, 80)), (6, (-0.1, -0.4, -0.2), (0, 80, 40)), (10, (0.2, 0.2, 0.0), (0, 20, -30)),
                             (16, (0.05, 0.0, -0.05), (-15, 0, 10)), (24, (0, 0, 0), (0, 0, 0))]}, False),
        Idle=(60, {"Root": root_idle(0.7)}, True),
        Attack=(22, {"Root": [(0, (0, 0, 0), (0, 0, 0)), (4, (0.25, -0.1, 0.0), (0, 70, 50)), (9, (-0.25, 0.25, 0.0), (0, 70, -70)),
                              (13, (-0.28, 0.2, 0.0), (0, 72, -78)), (22, (0, 0, 0), (0, 0, 0))]}, False),
        Inspect=(72, {"Root": [(0, (0, 0, 0), (0, 0, 0)), (16, (0, -0.4, 0.3), (70, 0, 0)), (32, (0, -0.4, 0.3), (70, 0, 180)),
                               (48, (0, -0.3, 0.2), (10, 180, 20)), (60, (0, -0.1, 0.05), (0, 330, 0)), (72, (0, 0, 0), (0, 360, 0))]}, False),
    )
    return s, anims


# ================================================================ ÉPIQUE : Kiba de l'Oni

def katana_epic():
    s = Skin(dict(ItemId="skin_katana_oni", DisplayName="Kiba de l'Oni", ClassId="Katana", Rarity="Epique",
                  Concept="Sabre démoniaque : lame large au dos en dents de scie, pointe en biseau, veines gravées rouge "
                          "sang, garde en tête d'oni à cornes mobiles et crocs, pommeau en corne."))
    s.material("blade", (0.16, 0.16, 0.18), 1.0, 0.3)
    s.material("vein", (0.85, 0.06, 0.04), 0.0, 0.4, emit=1.6)
    s.material("iron", (0.07, 0.065, 0.06), 0.9, 0.45)
    s.material("bone", (0.86, 0.8, 0.68), 0.0, 0.45)
    s.material("wrap", (0.05, 0.02, 0.02), 0.0, 0.85)
    s.material("diam", (0.55, 0.03, 0.03), 0.0, 0.6)
    s.material("eye", (1.0, 0.25, 0.05), 0.0, 0.3, emit=4)
    L = 3.0
    wf = lambda t: 0.29 - 0.08 * t
    thf = lambda t: 0.042 * (1 - 0.35 * t)

    def teeth(t):
        if 0.12 < t < 0.78:
            ph = ((t - 0.12) / 0.055) % 1.0
            return 0.075 * (ph if ph < 0.75 else (1 - ph) * 3)
        return 0.0
    s.add(loft(blade_rings(L, Y_BLADE, wf, thf, curve=0.16, N=160, tip0=0.86, top_fn=teeth)), "blade", name="Blade")
    # veines gravées en zigzag sur les deux faces
    for side in (1, -1):
        pts = []
        for i in range(41):
            t = 0.05 + 0.75 * i / 40
            y, zc, w = blade_point(L, Y_BLADE, wf, 0.16, t)
            zz = zc + w * (0.05 + 0.13 * (1 if i % 4 < 2 else -1) * (i % 2))
            pts.append((y, zz))
        rings = []
        for i, (y, z) in enumerate(pts):
            t = 0.05 + 0.75 * i / 40
            x = (thf(t) * 0.86 + 0.004) * side
            rings.append([(x, y, z - 0.014), (x, y, z + 0.014)])
        V, F = loft(rings, closed=False)
        s.add((V, [f if side > 0 else f[::-1] for f in F]), "vein")
    # poignée tressée, pommeau corne recourbée
    wrap_handle(s, "wrap", "diam", "iron", rx=0.08, rz=0.112)
    s.add(lathe([(0.083, -0.575), (0.09, -0.62), (0.07, -0.66)], 20, rz_scale=1.35), "iron")
    s.add(spike(0.065, 0.42, 10, base=(0, -0.63, 0), direction=(0, -1, 0.15), bend=1.3, bend_axis=(1, 0, 0)), "bone")
    # garde tête d'oni : disque épais à arêtes, sourcils, crocs, yeux
    yT = TSUKA / 2 + 0.04
    face = []
    for k in range(14):
        a = TAU * k / 14
        r = 0.31 if k % 2 == 0 else 0.25
        face.append((r * math.cos(a), r * 1.1 * math.sin(a)))
    s.add(xf(plate(face, 0.035, 0.03, "XZ"), T(0, yT, 0)), "iron")
    for side in (1, -1):
        brow = [(0.03 * side, 0.08), (0.24 * side, 0.18), (0.22 * side, 0.09), (0.05 * side, 0.03)]
        s.add(xf(slab(brow, 0.06, "XZ"), T(0, yT + 0.03, 0.02)), "iron")
        s.add(sphere(0.035, (0.12 * side, yT + 0.045, 0.05), 10, 6), "eye")
        for k in range(2):
            x = (0.05 + 0.09 * k) * side
            s.add(spike(0.03, 0.17 - 0.04 * k, 6, base=(x, yT + 0.02, -0.17), direction=(0, 0.25, -1)), "bone")
    # cornes mobiles
    for side, nm in ((1, "HornR"), (-1, "HornL")):
        base = (0.2 * side, yT + 0.02, 0.19)
        s.bone(nm, base)
        s.add(spike(0.06, 0.62, 10, base=base, direction=(0.55 * side, 0.55, 0.6), bend=-1.4 * side,
                    bend_axis=(0, 0, 1), steps=10), "bone", bone=nm)
        s.add(xf(torus(0.062, 0.016, 16, 6), T(*base) @ R(30, 0, 40 * side)), "iron", bone=nm)
    s.add(lathe([(0.065, yT + 0.03), (0.075, yT + 0.08), (0.05, yT + 0.18)], 6, rz_scale=2.4), "iron")

    def horns(sign_open):
        return lambda t: None
    horn_equip = lambda side: [(0, None, (0, 0, -55 * side)), (12, None, (0, 0, -55 * side)), (17, None, (0, 0, 12 * side)),
                               (24, None, (0, 0, 0))]
    horn_idle = lambda side: osc(None, 60, 6, lambda t: (None, (4 * math.sin(TAU * t), 0, 5 * side * math.sin(TAU * t + 1))))
    horn_atk = lambda side: [(0, None, (0, 0, 0)), (5, None, (0, 0, -10 * side)), (10, None, (0, 0, 14 * side)), (22, None, (0, 0, 0))]
    anims = dict(
        Equip=(24, {"Root": root_equip(), "HornR": horn_equip(1), "HornL": horn_equip(-1)}, False),
        Idle=(60, {"Root": root_idle(1.3), "HornR": horn_idle(1), "HornL": horn_idle(-1)}, True),
        Attack=(22, {"Root": [(0, (0, 0, 0), (0, 0, 0)), (6, (0.15, -0.2, 0.2), (40, -12, 45)),
                              (11, (-0.22, 0.3, -0.15), (-48, 18, -65)), (15, (-0.25, 0.25, -0.18), (-52, 22, -70)),
                              (22, (0, 0, 0), (0, 0, 0))], "HornR": horn_atk(1), "HornL": horn_atk(-1)}, False),
        Inspect=(72, {"Root": root_inspect(), "HornR": [(0, None, (0, 0, 0)), (30, None, (0, 0, -30)), (40, None, (0, 0, 15)), (72, None, (0, 0, 0))],
                      "HornL": [(0, None, (0, 0, 0)), (30, None, (0, 0, 30)), (40, None, (0, 0, -15)), (72, None, (0, 0, 0))]}, False),
    )
    return s, anims


# ================================================================ LÉGENDAIRE : Homura, la lame brisée

def katana_legendary():
    s = Skin(dict(ItemId="skin_katana_homura", DisplayName="Homura, la Lame Brisée", ClassId="Katana",
                  Rarity="Legendaire", Concept="Lame brisée en quatre éclats qui flottent en ligne, tenus par des flammes ; "
                                              "tranchant chauffé à blanc, garde soleil noir à rayons ondulés, braises en orbite."))
    s.material("char", (0.11, 0.09, 0.085), 1.0, 0.5)
    s.material("hot", (1.0, 0.42, 0.06), 0.0, 0.3, emit=3)
    s.material("flame", (1.0, 0.33, 0.04), 0.0, 0.5, emit=3)
    s.material("core", (1.0, 0.75, 0.25), 0.0, 0.3, emit=4)
    s.material("wrap", (0.3, 0.04, 0.02), 0.0, 0.8)
    s.material("gold", (0.85, 0.55, 0.2), 1.0, 0.3)
    L = 3.2
    wf = lambda t: 0.23 - 0.06 * t
    thf = lambda t: 0.04 * (1 - 0.35 * t)
    jagA = [0.05, -0.03, 0.02, -0.06, 0.03, -0.01]
    jagB = [-0.04, 0.03, -0.05, 0.02, -0.02, 0.04]
    pieces = [(0.0, 0.28, None), (0.33, 0.53, "Shard1"), (0.58, 0.77, "Shard2"), (0.82, 1.0, "Shard3")]
    for t0, t1, bn in pieces:
        bone = bn or "Root"
        if bn:
            y, zc, w = blade_point(L, Y_BLADE, wf, 0.12, (t0 + t1) / 2)
            s.bone(bn, (0, y, zc))
        rings = blade_rings(L, Y_BLADE, wf, thf, 0.12, t0, t1, N=14, tip0=0.88,
                            jag0=jagB if t0 > 0 else None, jag1=jagA if t1 < 1 else None)
        s.add(loft(rings), "char", bone=bone, name="Blade" if not bn else bn.replace("Shard", "Blade"))
        # tranchant chauffé à blanc (bande incandescente le long du fil)
        for side in (1, -1):
            band = []
            for i in range(9):
                t = t0 + 0.01 + (t1 - t0 - 0.02) * i / 8
                y, zc, w = blade_point(L, Y_BLADE, wf, 0.12, t)
                tip = ((t - 0.88) / 0.12) ** 1.4 if t > 0.88 else 0
                edge = zc - w * 0.5 + tip * w * 0.95
                x = side * 0.012
                band.append([(x, y, edge + 0.004), (x * 1.8, y, edge + 0.05 * (1 - tip))])
            V, F = loft(band, closed=False)
            s.add((V, [f if side > 0 else f[::-1] for f in F]), "hot", bone=bone)
        # flammes qui sortent des cassures
        if bn:
            y0, zc0, w0 = blade_point(L, Y_BLADE, wf, 0.12, t0)
            for k in range(3):
                s.add(flame(0.28 + 0.08 * k, 0.05, base=(0.0, y0 - 0.02 + 0.03 * k, zc0 - w0 * 0.3 + w0 * 0.3 * k),
                            lean=-0.12, phase=k * 1.7, axis=(0.15 * (k - 1), -0.25, 1)), "flame", bone=bn)
    # flammes de la base et du dos
    for k in range(5):
        y = Y_BLADE + 0.15 + 0.18 * k
        s.add(flame(0.32 + 0.06 * (k % 2), 0.06, base=(0, y, 0.09), lean=-0.15, phase=k, axis=(0.1 * (k % 3 - 1), -0.3, 1)),
              "flame", bone="Flames")
    s.bone("Flames", (0, Y_BLADE + 0.4, 0.1))
    # garde : soleil noir à rayons ondulés + cœur incandescent
    yT = TSUKA / 2 + 0.04
    sun = []
    for k in range(72):
        a = TAU * k / 72
        r = 0.27 + 0.07 * max(0, math.sin(a * 9)) ** 3
        sun.append((r * math.cos(a), r * math.sin(a)))
    s.add(xf(plate(sun, 0.03, 0.02, "XZ"), T(0, yT, 0)), "char")
    s.add(xf(disc_ring(0.13, 0.09, 0.05, 32, "XZ"), T(0, yT + 0.01, 0)), "core")
    s.add(lathe([(0.06, yT + 0.02), (0.075, yT + 0.06), (0.05, yT + 0.17)], 6, rz_scale=2.4), "gold")
    wrap_handle(s, "wrap", "char", "gold", rx=0.075, rz=0.105)
    s.add(lathe([(0.078, -0.575), (0.085, -0.61), (0.06, -0.65), (0.0, -0.66)], 20, rz_scale=1.35), "gold")
    # braises en orbite
    s.bone("Embers", (0, 1.5, 0.0))
    for k in range(7):
        a = TAU * k / 7
        c = (0.35 * math.cos(a), 1.5 + 0.9 * math.sin(a * 2) * 0.5 + (k - 3) * 0.22, 0.35 * math.sin(a))
        s.add(xf(sphere(0.03, (0, 0, 0), 6, 4, sy=1.8), T(*c) @ R(k * 40, k * 25, 0)), "core", bone="Embers")

    shard_names = ["Shard1", "Shard2", "Shard3"]
    scatter = {"Shard1": ((0.6, 0.2, 0.5), (60, 40, 90)), "Shard2": ((-0.7, 0.5, -0.3), (-80, 20, -120)),
               "Shard3": ((0.3, 1.0, 0.8), (120, -40, 60))}
    eq = {}
    for i, n in enumerate(shard_names):
        off, rot = scatter[n]
        eq[n] = [(0, off, rot), (6 + 3 * i, off, rot), (14 + 3 * i, (0, -0.02, 0), (0, 0, -4)), (24, (0, 0, 0), (0, 0, 0))]
    eq["Flames"] = [(0, (0, -0.4, -0.2), (-60, 0, 0)), (10, (0, -0.1, 0), (-15, 0, 0)), (24, (0, 0, 0), (0, 0, 0))]
    eq["Embers"] = spin_keys(24, "Y", 0.5)
    eq["Root"] = root_equip()
    idle = {"Root": root_idle(0.8), "Embers": spin_keys(60, "Y", 1.0)}
    for i, n in enumerate(shard_names):
        ph = i * 1.9
        idle[n] = osc(None, 60, 8, lambda t, ph=ph: ((0, 0, 0.035 * math.sin(TAU * t + ph)),
                                                     (3 * math.sin(TAU * t + ph), 2 * math.cos(TAU * t + ph), 0)))
    idle["Flames"] = osc(None, 60, 10, lambda t: (None, (6 * math.sin(TAU * 2 * t), 4 * math.sin(TAU * 3 * t), 0)))
    atk = {"Root": root_attack(), "Embers": spin_keys(22, "Y", 0.75)}
    for i, n in enumerate(shard_names):
        lag = 1 + i
        atk[n] = [(0, (0, 0, 0), (0, 0, 0)), (5 + lag, (0.05 * lag, -0.05, 0.06 * lag), (8 * lag, 0, 10 * lag)),
                  (11 + lag, (-0.08 * lag, 0.05, -0.05 * lag), (-10 * lag, 0, -12 * lag)), (22, (0, 0, 0), (0, 0, 0))]
    insp = {"Root": root_inspect(), "Embers": spin_keys(72, "Y", 1.5)}
    for i, n in enumerate(shard_names):
        d = 0.18 * (i + 1)
        insp[n] = [(0, (0, 0, 0), (0, 0, 0)), (16, (0, d, 0.05), (0, 25 * (i - 1), 0)), (40, (0, d, 0.05), (0, -25 * (i - 1), 0)),
                   (58, (0, 0, 0), (0, 0, 0)), (72, (0, 0, 0), (0, 0, 0))]
    anims = dict(Equip=(24, eq, False), Idle=(60, idle, True), Attack=(22, atk, False), Inspect=(72, insp, False))
    return s, anims


# ================================================================ MYTHIQUE : Tenkū, la lame céleste

def katana_mythic():
    s = Skin(dict(ItemId="skin_katana_tenku", DisplayName="Tenkū, la Lame Céleste", ClassId="Katana", Rarity="Mythique",
                  Concept="Lame ajourée en cadre d'or blanc avec un cristal d'étoile flottant en guise de fil, garde lune et "
                          "soleil, halo d'étoiles tournant, deux anneaux orbitaux, gemme de pommeau en lévitation."))
    s.material("frame", (0.95, 0.88, 0.7), 1.0, 0.18)
    s.material("crystal", (0.45, 0.75, 1.0), 0.0, 0.05, emit=2.5)
    s.material("star", (1.0, 0.97, 0.85), 0.0, 0.2, emit=4)
    s.material("moon", (0.85, 0.88, 0.95), 1.0, 0.12)
    s.material("gold", (0.95, 0.72, 0.3), 1.0, 0.2)
    s.material("wrap", (0.92, 0.92, 0.95), 0.0, 0.7)
    s.material("navy", (0.05, 0.07, 0.2), 0.3, 0.4)
    L = 3.25
    wf = lambda t: 0.3 - 0.1 * t
    curve = 0.14
    y0 = Y_BLADE + 0.02

    def rail(edge_side, r0, r1):
        path = []
        for i in range(41):
            t = i / 40 * 0.985
            y, zc, w = blade_point(L, y0, wf, curve, t)
            tip = ((t - 0.85) / 0.15) ** 1.3 if t > 0.85 else 0
            z = zc + w * 0.5 if edge_side > 0 else zc - w * 0.5 + tip * w * 0.98
            path.append((0, y, z))
        return sweep(path, lambda t: r0 + (r1 - r0) * t, 8, up=(1, 0, 0), rscale=(1.0, 0.55))
    s.add(rail(1, 0.04, 0.018), "frame", name="Blade")
    s.add(rail(-1, 0.03, 0.012), "frame")
    yt, zt, wt = blade_point(L, y0, wf, curve, 1.0)
    s.add(spike(0.035, 0.18, 8, base=(0, yt - 0.06, zt + 0.06), direction=(0, 1, 0.1)), "frame")
    # barrettes et petites étoiles serties
    for k in range(6):
        t = 0.08 + 0.14 * k
        y, zc, w = blade_point(L, y0, wf, curve, t)
        s.add(sweep([(0, y, zc - w * 0.5), (0, y + 0.06, zc), (0, y, zc + w * 0.5)], 0.012, 6, up=(1, 0, 0)), "frame")
        if k % 2 == 0:
            s.add(xf(plate(star2d(4, 0.05, 0.015), 0.01, 0.008, "YZ"), T(0, y + 0.06, zc)), "star")
    # cristal flottant (os Core) : long losange facetté
    s.bone("Core", (0, y0 + L * 0.45, curve * 0.2))
    prof = []
    for i in range(21):
        t = i / 20
        prof.append((0.055 * math.sin(math.pi * min(1, t * 1.15)) ** 0.6 + 0.0005, t))
    cry = []
    for i in range(21):
        t = 0.06 + 0.86 * i / 20
        y, zc, w = blade_point(L, y0, wf, curve, t)
        cry.append((0, y, zc - 0.005))
    s.add(sweep(cry, lambda t: 0.06 * math.sin(math.pi * t) ** 0.7 + 0.002, 4, up=(1, 0, 0), rscale=(0.5, 1.0)), "crystal",
          bone="Core")
    # garde lune + soleil
    yT = TSUKA / 2 + 0.05
    s.add(xf(plate2(*split_loop(ring2d(0.36, 0.24, 24, math.radians(200), math.radians(520), 0.0, -0.03)), 0.03, "XZ"), T(0, yT, 0)),
          "moon")
    s.add(xf(disc_ring(0.2, 0.05, 0.05, 40, "XZ"), T(0, yT + 0.03, 0)), "gold")
    for k in range(12):
        a = TAU * k / 12
        s.add(spike(0.025, 0.09 if k % 2 else 0.15, 5, base=(0.2 * math.cos(a), yT + 0.03, 0.2 * math.sin(a)),
                    direction=(math.cos(a), 0, math.sin(a))), "gold")
    s.add(lathe([(0.07, yT + 0.02), (0.08, yT + 0.07), (0.05, yT + 0.16)], 6, rz_scale=2.4), "gold")
    wrap_handle(s, "wrap", "navy", "gold", rx=0.075, rz=0.1)
    s.add(lathe([(0.078, -0.575), (0.085, -0.6), (0.04, -0.64)], 20, rz_scale=1.3), "gold")
    # gemme de pommeau flottante
    s.bone("Gem", (0, -0.78, 0))
    s.add(lathe([(0.0, -0.9), (0.07, -0.78), (0.0, -0.66)], 4), "crystal", bone="Gem")
    s.add(xf(torus(0.1, 0.008, 32, 6), T(0, -0.78, 0)), "gold", bone="Gem")
    # halo d'étoiles (anneau autour de la base de la lame)
    s.bone("Halo", (0, Y_BLADE + 0.15, 0))
    s.add(xf(torus(0.46, 0.012, 64, 6), T(0, Y_BLADE + 0.15, 0)), "gold", bone="Halo")
    for k in range(8):
        a = TAU * k / 8
        c = (0.46 * math.cos(a), Y_BLADE + 0.15, 0.46 * math.sin(a))
        s.add(xf(plate(star2d(4, 0.08 if k % 2 == 0 else 0.05, 0.022), 0.012, 0.01, "XZ"), T(*c) @ R(0, -math.degrees(a), 0)),
              "star", bone="Halo")
    # anneaux orbitaux autour de la lame
    for nm, tilt, yy, rr in (("OrbitA", 28, 1.75, 0.3), ("OrbitB", -34, 2.55, 0.24)):
        s.bone(nm, (0, yy, 0.08))
        s.add(xf(torus(rr, 0.01, 48, 6), T(0, yy, 0.08) @ R(tilt, 0, 0)), "moon", bone=nm)
        for k in range(2):
            a = math.pi * k + 0.4
            p = R(tilt, 0, 0) @ Vector((rr * math.cos(a), 0, rr * math.sin(a)))
            s.add(sphere(0.035, (p.x, yy + p.y, 0.08 + p.z), 10, 6), "star", bone=nm)

    eq = {"Root": root_equip(28),
          "Core": [(0, (0, -1.4, 0), (0, 0, 0)), (14, (0, -1.4, 0), (0, 0, 0)), (22, (0, 0.06, 0), (0, 0, 0)), (28, (0, 0, 0), (0, 0, 0))],
          "Halo": spin_keys(28, "Y", 1.0, loc=None),
          "OrbitA": [(0, (0, -1.0, 0), (0, 0, 0)), (16, (0, -0.2, 0), (0, 200, 0)), (28, (0, 0, 0), (0, 360, 0))],
          "OrbitB": [(0, (0, -1.8, 0), (0, 0, 0)), (18, (0, -0.3, 0), (0, -200, 0)), (28, (0, 0, 0), (0, -360, 0))],
          "Gem": [(0, (0, 0.3, 0), (0, 0, 0)), (20, (0, -0.05, 0), (0, 180, 0)), (28, (0, 0, 0), (0, 360, 0))]}
    idle = {"Root": root_idle(0.7), "Halo": spin_keys(90, "Y", 1.0), "OrbitA": spin_keys(90, "Y", 1.0),
            "OrbitB": spin_keys(90, "Y", -1.0),
            "Core": osc(None, 90, 6, lambda t: ((0, 0.03 * math.sin(TAU * t), 0.015 * math.sin(TAU * 2 * t)), (0, 0, 0))),
            "Gem": [(f, (0, 0, 0.03 * math.sin(TAU * f / 90)), (0, 360 * f / 90, 0), "LINEAR") for f in range(0, 91, 15)]}
    atk = {"Root": root_attack(24), "Halo": spin_keys(24, "Y", 1.0), "OrbitA": spin_keys(24, "Y", 0.5),
           "OrbitB": spin_keys(24, "Y", -0.5),
           "Core": [(0, (0, 0, 0), None), (6, (0, -0.1, 0), None), (11, (0, 0.18, 0), None), (24, (0, 0, 0), None)]}
    insp = {"Root": root_inspect(), "Halo": [(0, (0, 0, 0), (0, 0, 0)), (20, (0, 1.2, 0), (0, 180, 0)), (50, (0, 1.2, 0), (0, 540, 0)),
                                              (72, (0, 0, 0), (0, 720, 0))],
            "OrbitA": spin_keys(72, "Y", 1.0), "OrbitB": spin_keys(72, "Y", -1.0),
            "Gem": [(0, (0, 0, 0), (0, 0, 0)), (30, (0, -0.2, 0), (0, 360, 0)), (72, (0, 0, 0), (0, 720, 0))]}
    anims = dict(Equip=(28, eq, False), Idle=(90, idle, True), Attack=(24, atk, False), Inspect=(72, insp, False))
    return s, anims


SKINS = [katana_rare, katana_epic, katana_legendary, katana_mythic]
