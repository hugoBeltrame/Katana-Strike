"""Skins de la classe Sarbacane (Blowgun). Origine = main arrière. Embout buccal vers -Y, bouche du tube vers +Y."""
import math
from mathutils import Vector
from skinlib import *

Y0, Y1 = -0.55, 2.75  # embout, bouche


def bg_equip(n=24):
    return [(0, (0.3, -0.7, -0.6), (-50, 30, 50)), (9, (0.1, -0.2, -0.15), (-12, 60, 12)), (16, (0, 0.04, 0.02), (4, 5, -2)),
            (n, (0, 0, 0), (0, 0, 0))]


def bg_idle(n=60, amp=1.0):
    return osc(None, n, 8, lambda t: ((0.01 * amp * math.sin(TAU * t), 0, 0.02 * amp * math.sin(TAU * t + 0.8)),
                                      (1.2 * amp * math.sin(TAU * t), 0, 1.0 * amp * math.cos(TAU * t))))


def bg_attack(n=20):
    # inspiration (recul vers la bouche), souffle sec, retour
    return [(0, (0, 0, 0), (0, 0, 0)), (5, (0, -0.12, 0.02), (2, 0, 0)), (7, (0, 0.06, -0.01), (-3, 0, 0)),
            (10, (0, -0.05, 0.01), (4, 0, 0)), (n, (0, 0, 0), (0, 0, 0))]


def bg_inspect(n=72):
    return [(0, (0, 0, 0), (0, 0, 0)), (14, (0.15, -0.3, 0.2), (10, 0, 35)), (30, (0.15, -0.3, 0.2), (10, 180, 35)),
            (46, (0.15, -0.3, 0.2), (10, 360, 35)), (60, (0, -0.1, 0.05), (0, 360, 5)), (n, (0, 0, 0), (0, 360, 0))]


def dart_shot(n=20, fire=7):
    return [(0, (0, 0, 0), None, "CONSTANT"), (fire, (0, 0, 0), None, "LINEAR"), (fire + 5, (0, 4.0, 0.05), None, "CONSTANT"),
            (fire + 6, (0, -0.35, 0), None, "BEZIER"), (n, (0, 0, 0), None)]


def add_dart(s, mk_shaft, mk_fletch, y=Y1 - 0.25):
    s.bone("Dart", (0, y, 0))
    s.add(lathe([(0.0, y - 0.3), (0.012, y - 0.28), (0.01, y + 0.2), (0.0, y + 0.32)], 8), mk_shaft, bone="Dart")
    s.add(lathe([(0.0, y - 0.38), (0.035, y - 0.3), (0.02, y - 0.22), (0.0, y - 0.2)], 10), mk_fletch, bone="Dart")


# ================================================================ RARE : Fukiya de bambou noble

def blowgun_rare():
    s = Skin(dict(ItemId="skin_blowgun_bambou", DisplayName="Fukiya de Bambou Noble", ClassId="Blowgun", Rarity="Rare",
                  Concept="Bambou doré à nœuds marqués, ligatures de rotin laqué noir, embout et bouche en laiton ciselé, "
                          "petit carquois à fléchettes suspendu par un cordon."))
    s.material("bamboo", (0.78, 0.62, 0.3), 0.0, 0.4)
    s.material("node", (0.6, 0.45, 0.18), 0.0, 0.45)
    s.material("rattan", (0.05, 0.03, 0.02), 0.1, 0.35)
    s.material("brass", (0.85, 0.65, 0.3), 1.0, 0.25)
    s.material("cord", (0.55, 0.08, 0.08), 0.0, 0.8)
    s.material("fletch", (0.95, 0.92, 0.85), 0.0, 0.8)
    prof = []
    nodes = [Y0 + 0.2 + 0.62 * k for k in range(6)]
    for i in range(61):
        y = Y0 + 0.12 + (Y1 - Y0 - 0.2) * i / 60
        r = 0.068 - 0.012 * (y - Y0) / (Y1 - Y0)
        bump = max(0.0, 1 - min(abs(y - n_) for n_ in nodes) / 0.035) * 0.012
        prof.append((r + bump, y))
    s.add(lathe(prof, 20), "bamboo", name="Handle")
    for n_ in nodes:
        s.add(xf(torus(0.07 - 0.012 * (n_ - Y0) / (Y1 - Y0), 0.008, 24, 6), T(0, n_, 0)), "node")
    # ligatures de rotin
    for yc in (Y0 + 0.5, Y0 + 1.75, Y1 - 0.45):
        for k in range(5):
            s.add(xf(torus(0.07, 0.011, 24, 6), T(0, yc + 0.026 * k, 0)), "rattan")
    # embout et bouche
    s.add(lathe([(0.03, Y0 - 0.1), (0.05, Y0 - 0.08), (0.075, Y0 + 0.02), (0.07, Y0 + 0.14)], 20), "brass")
    s.add(lathe([(0.058, Y1 - 0.12), (0.07, Y1 - 0.1), (0.075, Y1), (0.045, Y1 + 0.01)], 20), "brass")
    # carquois suspendu
    s.bone("Quiver", (0, Y0 + 0.55, -0.08))
    cord = [(0, Y0 + 0.55, -0.07), (0.03, Y0 + 0.62, -0.2), (0.06, Y0 + 0.7, -0.33)]
    s.add(sweep(cord, 0.009, 6), "cord", bone="Quiver")
    s.add(xf(lathe([(0.04, 0), (0.045, 0.05), (0.045, 0.38), (0.035, 0.42)], 12), T(0.06, Y0 + 0.55, -0.35) @ R(0, 0, -10)),
          "node", bone="Quiver")
    for k in range(3):
        s.add(xf(lathe([(0.0, 0.38), (0.015, 0.42), (0.0, 0.5)], 6), T(0.06 + 0.015 * (k - 1), Y0 + 0.55, -0.35) @ R(0, 0, -10)),
              "fletch", bone="Quiver")
    add_dart(s, "brass", "fletch")
    q_idle = osc(None, 60, 8, lambda t: (None, (0, 6 * math.sin(TAU * t), 4 * math.sin(TAU * t + 1))))
    anims = dict(
        Equip=(24, {"Root": bg_equip(), "Quiver": [(0, None, (0, 40, 0)), (14, None, (0, -25, 0)), (24, None, (0, 0, 0))]}, False),
        Idle=(60, {"Root": bg_idle(), "Quiver": q_idle}, True),
        Attack=(20, {"Root": bg_attack(), "Dart": dart_shot(),
                     "Quiver": [(0, None, (0, 0, 0)), (7, None, (12, 0, 0)), (20, None, (0, 0, 0))]}, False),
        Inspect=(72, {"Root": bg_inspect(), "Quiver": q_idle[:5] + [(72, None, (0, 0, 0))]}, False),
    )
    return s, anims


# ================================================================ ÉPIQUE : Crochet de la Vipère

def blowgun_epic():
    s = Skin(dict(ItemId="skin_blowgun_vipere", DisplayName="Crochet de la Vipère", ClassId="Blowgun", Rarity="Epique",
                  Concept="Tube écaillé en serpent : rangs d'écailles gravées, tête de vipère à la bouche avec mâchoire "
                          "articulée et crochets, capuchon de cobra dépliable, queue enroulée autour de la poignée."))
    s.material("scale", (0.12, 0.3, 0.12), 0.4, 0.35)
    s.material("belly", (0.75, 0.68, 0.35), 0.3, 0.4)
    s.material("dark", (0.04, 0.07, 0.04), 0.4, 0.4)
    s.material("fang", (0.95, 0.93, 0.85), 0.0, 0.3)
    s.material("eye", (1.0, 0.85, 0.1), 0.0, 0.2, emit=3)
    s.material("venom", (0.5, 1.0, 0.2), 0.0, 0.2, emit=2.5)
    s.material("mouth", (0.5, 0.08, 0.1), 0.0, 0.6)
    yH = Y1 - 0.25
    s.add(lathe([(0.065, Y0 + 0.15), (0.072, 0.4), (0.066, yH)], 20), "belly", name="Handle")
    # écailles : rangs d'écailles en losange (plaques bombées) décalés
    for row in range(28):
        y = Y0 + 0.3 + row * (yH - Y0 - 0.35) / 28
        for k in range(8):
            a = TAU * (k + 0.5 * (row % 2)) / 8
            if math.sin(a) < -0.55:
                continue  # ventre lisse
            sc = [(-0.035, 0.0), (0.0, -0.05), (0.035, 0.0), (0.0, 0.07)]
            p = xf(plate(sc, 0.012, 0.012, "XY"), T(0.074 * math.cos(a), y, 0.074 * math.sin(a)) @ R(0, 90 - math.degrees(a), 0)
                   @ R(0, 0, 0))
            s.add(p, "scale" if row % 4 else "dark")
    # tête de vipère (crâne fixe + mâchoire os Jaw)
    head = []
    for i in range(13):
        t = i / 12
        y = yH + 0.5 * t
        w = 0.09 + 0.07 * math.sin(math.pi * min(1, t * 1.4)) - 0.08 * t * t
        head.append((y, w))
    rings = [[(w * math.cos(TAU * k / 12) * 1.15, y, 0.02 + w * 0.55 * max(0.2, math.sin(TAU * k / 12)) + 0.01)
              for k in range(12)] for y, w in head]
    s.add(loft(rings), "scale", name="Head")
    for side in (1, -1):
        s.add(sphere(0.03, (0.105 * side, yH + 0.18, 0.07), 10, 6), "eye")
        s.add(spike(0.03, 0.12, 6, base=(0.08 * side, yH + 0.14, 0.09), direction=(0.4 * side, -0.6, 0.6), bend=0.5,
                    bend_axis=(1, 0, 0)), "dark")
        s.add(spike(0.016, 0.13, 6, base=(0.05 * side, yH + 0.42, 0.0), direction=(0, 0.25, -1), bend=-0.5, bend_axis=(1, 0, 0)),
              "fang")
    s.bone("Jaw", (0, yH + 0.05, -0.03))
    jaw = [[(w * math.cos(TAU * k / 10) * 1.05, y, -0.035 - w * 0.35 * max(0.15, -math.sin(TAU * k / 10 + 0.0001)))
            for k in range(10)] for y, w in head[:11]]
    s.add(loft(jaw), "belly", bone="Jaw")
    s.add(xf(slab([(-0.08, 0.0), (0.08, 0.0), (0.04, 0.35), (-0.04, 0.35)], 0.01, "XY", -0.035), T(0, yH + 0.05, 0)), "mouth", bone="Jaw")
    s.add(sphere(0.02, (0, yH + 0.47, -0.01), 8, 6), "venom", bone="Jaw")
    # capuchon de cobra (deux plaques qui se déplient)
    for side, nm in ((1, "HoodR"), (-1, "HoodL")):
        piv = (0.06 * side, yH - 0.1, 0.03)
        s.bone(nm, piv)
        hood = [(0.0, -0.45), (0.12 * side, -0.35), (0.24 * side, -0.12), (0.2 * side, 0.08), (0.0, 0.12)]
        s.add(xf(plate(hood, 0.012, 0.015, "XY"), T(*piv) @ R(0, -20 * side, 0)), "scale", bone=nm)
        for k in range(3):
            s.add(xf(sphere(0.022, (0.1 * side, -0.25 + 0.12 * k, 0.012), 8, 4), T(*piv) @ R(0, -20 * side, 0)), "belly", bone=nm)
    # queue enroulée autour de la poignée (fixe) + bout de queue (os Tail)
    path = []
    for i in range(41):
        t = i / 40
        a = t * TAU * 2.2
        path.append((0.1 * math.cos(a), Y0 + 0.2 + 0.7 * t, 0.1 * math.sin(a)))
    s.add(sweep(path, lambda t: 0.028 * (1 - 0.6 * t), 8), "scale")
    s.bone("Tail", (0, Y0 + 0.2, 0.0))
    tail = [(0.1, Y0 + 0.2, 0.0), (0.12, Y0 + 0.05, -0.06), (0.08, Y0 - 0.1, -0.15), (0.0, Y0 - 0.18, -0.2)]
    s.add(sweep(tail, lambda t: 0.028 * (1 - t) + 0.003, 8, cap1=False), "dark", bone="Tail")
    add_dart(s, "dark", "venom", y=yH - 0.25)
    hood = lambda side, a_closed: [(0, None, (0, 0, a_closed * side))]

    def hood_keys(side, pairs):
        return [(f, None, (0, 0, -side * v)) for f, v in pairs]
    anims = dict(
        Equip=(26, {"Root": bg_equip(26),
                    "HoodR": hood_keys(1, [(0, 60), (12, 60), (18, -8), (26, 0)]), "HoodL": hood_keys(-1, [(0, 60), (12, 60), (18, -8), (26, 0)]),
                    "Jaw": [(0, None, (0, 0, 0)), (14, None, (0, 0, 0)), (18, None, (-35, 0, 0)), (26, None, (0, 0, 0))],
                    "Tail": [(0, None, (0, 0, 0)), (10, None, (30, 0, 20)), (26, None, (0, 0, 0))]}, False),
        Idle=(60, {"Root": bg_idle(), "Tail": osc(None, 60, 8, lambda t: (None, (12 * math.sin(TAU * t), 0, 10 * math.sin(TAU * 2 * t)))),
                   "Jaw": [(0, None, (0, 0, 0)), (40, None, (0, 0, 0)), (44, None, (-12, 0, 0)), (48, None, (0, 0, 0)), (60, None, (0, 0, 0))],
                   "HoodR": osc(None, 60, 6, lambda t: (None, (0, 0, -3 * math.sin(TAU * t)))),
                   "HoodL": osc(None, 60, 6, lambda t: (None, (0, 0, 3 * math.sin(TAU * t))))}, True),
        Attack=(20, {"Root": bg_attack(), "Dart": dart_shot(),
                     "Jaw": [(0, None, (0, 0, 0)), (5, None, (-40, 0, 0)), (12, None, (-40, 0, 0)), (20, None, (0, 0, 0))],
                     "HoodR": hood_keys(1, [(0, 0), (5, -15), (14, -15), (20, 0)]), "HoodL": hood_keys(-1, [(0, 0), (5, -15), (14, -15), (20, 0)])},
                False),
        Inspect=(72, {"Root": bg_inspect(), "HoodR": hood_keys(1, [(0, 0), (20, 55), (40, 55), (50, -10), (60, 0), (72, 0)]),
                      "HoodL": hood_keys(-1, [(0, 0), (20, 55), (40, 55), (50, -10), (60, 0), (72, 0)]),
                      "Jaw": [(0, None, (0, 0, 0)), (48, None, (0, 0, 0)), (52, None, (-45, 0, 0)), (60, None, (0, 0, 0)), (72, None, (0, 0, 0))]},
                 False),
    )
    return s, anims


# ================================================================ LÉGENDAIRE : Souffle de Jade

def blowgun_legendary():
    s = Skin(dict(ItemId="skin_blowgun_jade", DisplayName="Souffle de Jade", ClassId="Blowgun", Rarity="Legendaire",
                  Concept="Tube sans corps : six anneaux de jade sculptés qui lévitent autour d'un fil de poison lumineux, "
                          "poignée d'or ajourée, couronne de quatre pétales mobiles à la bouche, lotus flottant à l'arrière."))
    s.material("jade", (0.12, 0.6, 0.42), 0.1, 0.15)
    s.material("jadeD", (0.05, 0.32, 0.22), 0.1, 0.2)
    s.material("gold", (0.92, 0.72, 0.3), 1.0, 0.22)
    s.material("poison", (0.45, 1.0, 0.35), 0.0, 0.2, emit=3.5)
    s.material("petal", (0.85, 0.95, 0.88), 0.2, 0.2)
    # poignée d'or ajourée (cage de 6 barreaux) + embout
    s.add(lathe([(0.03, Y0 - 0.12), (0.06, Y0 - 0.06), (0.08, Y0 + 0.05), (0.075, Y0 + 0.12)], 18), "gold")
    s.add(lathe([(0.075, Y0 + 0.75), (0.085, Y0 + 0.8), (0.07, Y0 + 0.88)], 18), "gold")
    for k in range(6):
        a = TAU * k / 6
        path = [(0.075 * math.cos(a + 0.6 * t), Y0 + 0.1 + 0.68 * t, 0.075 * math.sin(a + 0.6 * t)) for t in [i / 10 for i in range(11)]]
        s.add(sweep(path, 0.013, 6), "gold", name="Handle" if k == 0 else None)
    s.add(lathe([(0.035, Y0 + 0.1), (0.035, Y0 + 0.8)], 10), "jadeD")
    # fil de poison (os Core)
    s.bone("Core", (0, 1.2, 0))
    s.add(lathe([(0.0, Y0 + 0.85), (0.022, Y0 + 0.95), (0.018, Y1 - 0.15), (0.0, Y1 - 0.05)], 8), "poison", bone="Core")
    # anneaux de jade flottants
    nR = 6
    for k in range(nR):
        y = Y0 + 1.05 + k * (Y1 - Y0 - 1.35) / (nR - 1)
        bn = f"Ring{k}"
        s.bone(bn, (0, y, 0))
        r = 0.085 - 0.006 * k
        prof = [(r - 0.03, y - 0.1), (r, y - 0.09), (r + 0.012, y - 0.03), (r + 0.012, y + 0.03), (r, y + 0.09), (r - 0.03, y + 0.1)]
        s.add(lathe_loop(prof, 16), "jade", bone=bn)
        for j in range(4):
            a = TAU * j / 4 + k * 0.4
            s.add(sphere(0.02, ((r + 0.012) * math.cos(a), y, (r + 0.012) * math.sin(a)), 8, 4), "gold", bone=bn)
    # couronne de pétales (bouche)
    yM = Y1 - 0.12
    s.add(xf(torus(0.07, 0.016, 24, 6), T(0, yM, 0)), "gold")
    for k in range(4):
        a = TAU * k / 4
        bn = f"Petal{k}"
        piv = (0.07 * math.cos(a), yM, 0.07 * math.sin(a))
        s.bone(bn, piv)
        pet = [(-0.06, 0.0), (0.06, 0.0), (0.075, 0.12), (0.0, 0.3), (-0.075, 0.12)]
        p = xf(plate(pet, 0.01, 0.015, "XY"), T(*piv) @ R(0, -math.degrees(a) + 90, 0) @ R(-15, 0, 0) @ R(0, 0, 0))
        s.add(p, "petal", bone=bn)
    # lotus flottant à l'arrière
    s.bone("Lotus", (0, Y0 - 0.3, 0.0))
    for k in range(8):
        a = TAU * k / 8
        pet = [(-0.03, 0.0), (0.03, 0.0), (0.04, 0.07), (0.0, 0.13), (-0.04, 0.07)]
        s.add(xf(plate(pet, 0.006, 0.008, "XY"), T(0, Y0 - 0.3, 0) @ R(0, math.degrees(a), 0) @ R(-55, 0, 0) @ R(-90, 0, 0)), "petal",
              bone="Lotus")
    s.add(sphere(0.035, (0, Y0 - 0.3, 0), 10, 6), "poison", bone="Lotus")

    def ring_wave(n_, amp, phase_step, freq=1.0):
        d = {}
        for k in range(nR):
            ph = k * phase_step
            d[f"Ring{k}"] = osc(None, n_, 8, lambda t, ph=ph: ((0, 0.0, amp * math.sin(TAU * freq * t + ph)),
                                                                (0, 25 * math.sin(TAU * freq * t + ph), 0)))
        return d

    def petals(pairs):
        d = {}
        for k in range(4):
            d[f"Petal{k}"] = [(f, None, (v, 0, 0)) for f, v in pairs]
        return d
    eq = {"Root": bg_equip(26), "Lotus": spin_keys(26, "Y", 1.0, loc=None), "Core": [(0, (0, -1.2, 0), None), (14, (0, -0.2, 0), None), (26, (0, 0, 0), None)]}
    for k in range(nR):
        off = (0.25 * math.cos(k * 1.3), -0.6 - 0.1 * k, 0.25 * math.sin(k * 1.3))
        eq[f"Ring{k}"] = [(0, off, (0, 180, 0)), (8 + k, off, (0, 180, 0)), (16 + k, (0, 0, 0), (0, 0, 0)), (26, (0, 0, 0), (0, 0, 0))]
    eq.update(petals([(0, 70), (18, 70), (23, -10), (26, 0)]))
    idle = {"Root": bg_idle(), "Lotus": spin_keys(60, "Y", 1.0)}
    idle.update(ring_wave(60, 0.02, 0.9))
    idle.update(petals([(0, 0), (30, -12), (60, 0)]))
    atk = {"Root": bg_attack(), "Dart": None}
    atk.pop("Dart")
    for k in range(nR):
        f = 6 + k
        atk[f"Ring{k}"] = [(0, (0, 0, 0), (0, 0, 0)), (f, (0, 0, 0), (0, 0, 0)), (f + 2, (0, 0.08, 0), (0, 90, 0)), (f + 6, (0, 0, 0), (0, 120, 0)),
                           (20, (0, 0, 0), (0, 120, 0))]
    atk.update(petals([(0, 0), (8, 0), (11, -40), (20, 0)]))
    atk["Core"] = [(0, (0, 0, 0), None), (6, (0, -0.06, 0), None), (9, (0, 0.12, 0), None), (20, (0, 0, 0), None)]
    insp = {"Root": bg_inspect(), "Lotus": spin_keys(72, "Y", 1.5)}
    for k in range(nR):
        d = (k - 2.5) * 0.06
        insp[f"Ring{k}"] = [(0, (0, 0, 0), (0, 0, 0)), (20, (0, d, 0), (0, 180, 0)), (50, (0, d, 0), (0, 360, 0)), (72, (0, 0, 0), (0, 360, 0))]
    insp.update(petals([(0, 0), (20, 60), (50, 60), (60, -8), (72, 0)]))
    return s, dict(Equip=(26, eq, False), Idle=(60, idle, True), Attack=(20, atk, False), Inspect=(72, insp, False))


# ================================================================ MYTHIQUE : Ōmukade, le mille-pattes céleste

def blowgun_mythic():
    s = Skin(dict(ItemId="skin_blowgun_mukade", DisplayName="Ōmukade, le Mille-Pattes Céleste", ClassId="Blowgun",
                  Rarity="Mythique",
                  Concept="Sarbacane vivante : carapace segmentée de mille-pattes géant en laque noire et or, 18 paires de "
                          "pattes qui ondulent, tête à mandibules articulées et antennes, veine de venin violet lumineuse."))
    s.material("shell", (0.05, 0.04, 0.06), 0.6, 0.2)
    s.material("gold", (0.95, 0.68, 0.22), 1.0, 0.25)
    s.material("leg", (0.55, 0.12, 0.08), 0.3, 0.35)
    s.material("venom", (0.75, 0.3, 1.0), 0.0, 0.2, emit=3.5)
    s.material("eye", (1.0, 0.3, 0.9), 0.0, 0.2, emit=4)
    s.material("wrap", (0.15, 0.06, 0.2), 0.0, 0.8)
    # poignée gainée + embout en queue fourchue (fixe)
    s.add(lathe([(0.03, Y0 - 0.05), (0.07, Y0 + 0.05), (0.07, Y0 + 0.7), (0.06, Y0 + 0.78)], 16), "wrap", name="Handle")
    for side in (1, -1):
        s.add(spike(0.03, 0.3, 6, base=(0.03 * side, Y0, 0), direction=(0.5 * side, -1, 0.1), bend=-0.7 * side, bend_axis=(0, 0, 1)), "leg")
    s.add(lathe([(0.025, Y0 + 0.8), (0.025, Y1 - 0.2)], 8), "venom")
    nS = 9
    yS0 = Y0 + 0.8
    segL = (Y1 - 0.35 - yS0) / nS
    for k in range(nS):
        y = yS0 + k * segL
        bn = f"Seg{k}"
        s.bone(bn, (0, y, 0), parent=f"Seg{k - 1}" if k else "Root")
        r = 0.095 - 0.003 * k
        # carapace : dôme bombé (plus haut que large), bord d'or, plaque ventrale
        prof = [(r * 0.75, y + 0.01), (r, y + 0.05), (r * 1.05, y + segL * 0.55), (r * 0.85, y + segL - 0.01)]
        s.add(lathe(prof, 14, rz_scale=0.85), "shell", bone=bn)
        s.add(xf(torus(r * 1.02, 0.012, 20, 5, rz=0.012), T(0, y + segL * 0.62, 0) @ S(1, 1, 0.85)), "gold", bone=bn)
        s.add(sphere(0.022, (0, y + segL * 0.5, r * 0.88 + 0.01), 8, 5, sy=1.6), "venom", bone=bn)
        # deux paires de pattes articulées (fémur + tibia, coude vers le haut puis pointe vers le bas)
        for side in (1, -1):
            for j, dy in enumerate((0.25, 0.7)):
                base = Vector((r * 0.9 * side, y + segL * dy, -0.02))
                knee = base + Vector((0.13 * side, 0.03 + 0.02 * j, 0.06))
                foot = knee + Vector((0.07 * side, 0.06, -0.17))
                s.add(sweep([tuple(base), tuple(knee)], lambda t: 0.018 * (1 - 0.3 * t), 6), "leg", bone=bn)
                s.add(sweep([tuple(knee), tuple(foot)], lambda t: 0.014 * (1 - t) + 0.002, 6, cap1=False), "gold", bone=bn)
    # tête (enfant du dernier segment)
    yH = yS0 + nS * segL
    s.bone("Head", (0, yH, 0), parent=f"Seg{nS - 1}")
    s.add(sphere(0.12, (0, yH + 0.08, 0.0), 16, 10, sy=0.9, sz=0.7), "shell", bone="Head")
    s.add(xf(disc_ring(0.12, 0.03, 0.03, 24, "XZ"), T(0, yH + 0.17, 0)), "gold", bone="Head")
    for side in (1, -1):
        s.add(sphere(0.026, (0.07 * side, yH + 0.12, 0.06), 8, 5), "eye", bone="Head")
        s.add(spike(0.012, 0.55, 5, base=(0.05 * side, yH + 0.14, 0.07), direction=(0.35 * side, 0.6, 0.7), bend=-1.2,
                    bend_axis=(1, 0, 0), steps=10), "gold", bone="Head")
        nm = "MandR" if side > 0 else "MandL"
        piv = (0.06 * side, yH + 0.16, -0.02)
        s.bone(nm, piv, parent="Head")
        s.add(spike(0.03, 0.26, 8, base=piv, direction=(0.25 * side, 1, -0.1), bend=1.3 * side, bend_axis=(0, 0, 1), steps=8), "gold", bone=nm)

    def wave(n_, amp_z, amp_x, freq=1.0, base=0.0):
        d = {}
        for k in range(nS):
            ph = k * 0.7
            d[f"Seg{k}"] = osc(None, n_, 8, lambda t, ph=ph: (None, (amp_x * math.sin(TAU * freq * t - ph), 0, amp_z * math.sin(TAU * freq * t - ph) + base)))
        return d

    def mand(pairs):
        return {"MandR": [(f, None, (0, 0, -v)) for f, v in pairs], "MandL": [(f, None, (0, 0, v)) for f, v in pairs]}
    eq = {"Root": bg_equip(30)}
    for k in range(nS):
        f0 = 4 + 2 * k
        eq[f"Seg{k}"] = [(0, None, (0, 0, 40)), (f0, None, (0, 0, 40)), (f0 + 6, None, (0, 0, -8)), (min(f0 + 10, 30), None, (0, 0, 0)), (30, None, (0, 0, 0))]
    eq.update(mand([(0, 0), (22, 0), (25, 35), (30, 0)]))
    eq["Head"] = [(0, None, (0, 0, 0)), (22, None, (15, 0, 0)), (30, None, (0, 0, 0))]
    idle = {"Root": bg_idle(90, 0.8)}
    idle.update(wave(90, 2.2, 1.2, 2.0))
    idle.update(mand([(0, 0), (30, 12), (36, 0), (60, 12), (66, 0), (90, 0)]))
    idle["Head"] = osc(None, 90, 6, lambda t: (None, (6 * math.sin(TAU * t), 0, 8 * math.sin(TAU * t + 1))))
    atk = {"Root": bg_attack(22)}
    for k in range(nS):
        f = 5 + k // 2
        atk[f"Seg{k}"] = [(0, None, (0, 0, 0)), (f, None, (-2, 0, 0)), (f + 3, None, (2.5, 0, 0)), (22, None, (0, 0, 0))]
    atk.update(mand([(0, 0), (4, 40), (9, -10), (14, 0), (22, 0)]))
    atk["Head"] = [(0, None, (0, 0, 0)), (5, None, (-10, 0, 0)), (9, None, (6, 0, 0)), (22, None, (0, 0, 0))]
    insp = {"Root": bg_inspect()}
    insp.update(wave(72, 6, 3, 1.0))
    insp.update(mand([(0, 0), (30, 45), (36, -5), (42, 45), (48, 0), (72, 0)]))
    insp["Head"] = [(0, None, (0, 0, 0)), (30, None, (25, 0, 20)), (50, None, (25, 0, -20)), (72, None, (0, 0, 0))]
    return s, dict(Equip=(30, eq, False), Idle=(90, idle, True), Attack=(22, atk, False), Inspect=(72, insp, False))


SKINS = [blowgun_rare, blowgun_epic, blowgun_legendary, blowgun_mythic]
