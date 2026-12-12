"""Skins de l'arme Ninja (classe Shuriken). Origine = centre de l'étoile (prise entre les doigts).
Étoile à plat dans le plan XY (normale +Z), une pointe vers +Y."""
import math
from mathutils import Vector
from skinlib import *


def sh_equip(n=20):
    return [(0, (0.2, -0.5, -0.5), (-80, 0, -200)), (8, (0.05, -0.1, -0.1), (-20, 0, -40)), (14, (0, 0.02, 0.02), (6, 0, 8)),
            (n, (0, 0, 0), (0, 0, 0))]


def sh_idle(n=60, amp=1.0):
    return osc(None, n, 8, lambda t: ((0, 0, 0.015 * amp * math.sin(TAU * t)), (4 * amp * math.sin(TAU * t), 3 * amp * math.cos(TAU * t), 6 * amp * math.sin(TAU * t))))


def sh_attack(n=24, dist=6.0, spins=3):
    # armé à l'oreille, lancer en rotation vers l'avant, puis la main en reprend un (réapparition)
    keys = [(0, (0, 0, 0), (0, 0, 0)), (5, (0.1, -0.35, 0.2), (-25, 0, 30))]
    fr = [6, 9, 12, 15]
    for i, f in enumerate(fr):
        t = (i + 1) / len(fr)
        keys.append((f, (0.1 * (1 - t), -0.35 + (dist + 0.35) * t, 0.2 * (1 - t)), (-25 * (1 - t), 0, 30 - 360 * spins * t), "LINEAR"))
    keys.append((16, (0, -0.3, -0.25), (-30, 0, 0), "BEZIER"))
    keys.append((n, (0, 0, 0), (0, 0, 0)))
    return keys


def sh_inspect(n=72):
    return [(0, (0, 0, 0), (0, 0, 0)), (14, (0, -0.15, 0.2), (-70, 0, 0)), (30, (0, -0.15, 0.2), (-70, 180, 0)),
            (46, (0, -0.15, 0.2), (-70, 360, 0)), (58, (0, -0.05, 0.05), (-20, 360, 180)), (n, (0, 0, 0), (0, 360, 360))]


def curved_side(p0, p1, bulge, n=8):
    """Bord courbe 2D de p0 à p1 (bulge > 0 : creusé vers la gauche)."""
    p0, p1 = Vector(p0), Vector(p1)
    d = p1 - p0
    nrm = Vector((-d.y, d.x)).normalized()
    return [tuple(p0 + d * (i / n) + nrm * (bulge * math.sin(math.pi * i / n))) for i in range(n + 1)]


def star_blade(r_in, r_tip, a, half, bulge, thick, n=8, hook=0.0):
    """Une pointe d'étoile : deux bords courbes de la base (sur le cercle r_in) à la pointe."""
    tip = (r_tip * math.cos(a + hook), r_tip * math.sin(a + hook))
    b0 = (r_in * math.cos(a - half), r_in * math.sin(a - half))
    b1 = (r_in * math.cos(a + half), r_in * math.sin(a + half))
    A = curved_side(b0, tip, bulge, n)
    B = curved_side(b1, tip, -bulge, n)
    return plate2(A, B, thick)


# ================================================================ RARE : Hira-shuriken d'argent

def shuriken_rare():
    s = Skin(dict(ItemId="skin_shuriken_hira", DisplayName="Hira-Shuriken d'Argent", ClassId="Shuriken", Rarity="Rare",
                  Concept="Étoile à quatre pointes en argent poli aux flancs creusés, gouttières bleuies, moyeu de laiton "
                          "gravé d'un cercle et percé, petit ruban de soie."))
    s.material("silver", (0.86, 0.87, 0.9), 1.0, 0.12)
    s.material("blued", (0.12, 0.16, 0.3), 1.0, 0.25)
    s.material("brass", (0.85, 0.65, 0.3), 1.0, 0.25)
    s.material("silk", (0.1, 0.12, 0.35), 0.0, 0.8)
    for k in range(4):
        a = math.pi / 2 + TAU * k / 4
        s.add(star_blade(0.14, 0.55, a, 0.55, 0.05, 0.03), "silver", name="Handle" if k == 0 else None)
        # gouttière bleuie le long de chaque pointe
        d = Vector((math.cos(a), math.sin(a), 0))
        nrm = Vector((-d.y, d.x, 0))
        for zz in (0.031, -0.031):
            poly = [tuple(d * 0.17 + nrm * 0.018), tuple(d * 0.42), tuple(d * 0.17 - nrm * 0.018)]
            s.add(slab([(p[0], p[1]) for p in poly], 0.006, "XY", zz * 0.92), "blued")
    s.add(disc_ring(0.15, 0.045, 0.05, 40), "brass")
    s.add(torus(0.105, 0.008, 40, 5, axis="Z"), "blued")
    s.bone("Ribbon", (0, -0.15, 0))
    rib = [(0, -0.15, 0), (0.02, -0.3, -0.01), (-0.02, -0.45, -0.02), (0.0, -0.58, -0.03)]
    s.add(sweep(rib, 0.022, 6, rscale=(1.0, 0.25)), "silk", bone="Ribbon")
    rib_idle = osc(None, 60, 8, lambda t: (None, (8 * math.sin(TAU * t), 0, 12 * math.sin(TAU * t + 1))))
    return s, dict(
        Equip=(20, {"Root": sh_equip(), "Ribbon": [(0, None, (0, 0, 60)), (12, None, (0, 0, -30)), (20, None, (0, 0, 0))]}, False),
        Idle=(60, {"Root": sh_idle(), "Ribbon": rib_idle}, True),
        Attack=(24, {"Root": sh_attack(), "Ribbon": [(0, None, (0, 0, 0)), (6, None, (20, 0, 0)), (16, None, (0, 0, 0)), (24, None, (0, 0, 0))]}, False),
        Inspect=(72, {"Root": sh_inspect(), "Ribbon": rib_idle[:4] + [(72, None, (0, 0, 0))]}, False))


# ================================================================ ÉPIQUE : Fūma démoniaque

def shuriken_epic():
    s = Skin(dict(ItemId="skin_shuriken_fuma", DisplayName="Fūma Démoniaque", ClassId="Shuriken", Rarity="Epique",
                  Concept="Grand fūma-shuriken pliant : quatre lames-crochets courbes au fil intérieur dentelé, montées sur "
                          "charnières autour d'un anneau de prise clouté, sceau d'oni gravé rouge au centre."))
    s.material("steel", (0.2, 0.2, 0.23), 1.0, 0.3)
    s.material("edge", (0.75, 0.76, 0.8), 1.0, 0.12)
    s.material("iron", (0.06, 0.06, 0.07), 0.8, 0.4)
    s.material("seal", (0.85, 0.08, 0.05), 0.0, 0.4, emit=1.8)
    s.material("wrap", (0.3, 0.05, 0.05), 0.0, 0.8)
    R_ = 0.18
    for k in range(4):
        a = math.pi / 2 + TAU * k / 4
        bn = f"Blade{k}"
        piv = (R_ * math.cos(a), R_ * math.sin(a), 0.0)
        s.bone(bn, piv)
        # lame crochet : bord extérieur convexe, bord intérieur dentelé
        N = 12
        A, B = [], []
        for i in range(N + 1):
            t = i / N
            ang = a + 0.95 * t ** 1.3
            r = R_ + 0.78 * t
            w = 0.16 * math.sin(math.pi * min(1, 0.15 + t)) * (1 - t * 0.6)
            tooth = 0.035 if (i % 2 == 1 and 0.15 < t < 0.85) else 0.0
            A.append((r * math.cos(ang - 0.25 * (1 - t)), r * math.sin(ang - 0.25 * (1 - t))))
            rr = r - w - tooth
            B.append((rr * math.cos(ang + 0.05), rr * math.sin(ang + 0.05)))
        z = 0.02 * (1 if k % 2 else -1)
        s.add(plate2(A, B, 0.035, "XY", z), "steel", bone=bn)
        s.add(sweep([(x, y, z) for x, y in A[1:]], lambda t: 0.012 * (1 - t) + 0.003, 5), "edge", bone=bn)
        s.add(xf(lathe([(0.04, -0.05), (0.045, 0.05)], 12), T(*piv) @ R(90, 0, 0)), "iron", bone=bn)
    # anneau de prise
    s.add(disc_ring(0.2, 0.09, 0.07, 40), "iron", name="Handle")
    s.add(torus(0.14, 0.03, 40, 8, axis="Z"), "wrap")
    for k in range(8):
        a = TAU * k / 8 + 0.4
        s.add(sphere(0.022, (0.185 * math.cos(a), 0.185 * math.sin(a), 0.04), 8, 4), "edge")
    # sceau d'oni (deux cornes + croc stylisés) sur les deux faces
    for zz in (0.037, -0.037):
        for side in (1, -1):
            horn = [(0.02 * side, 0.03), (0.075 * side, 0.12), (0.05 * side, 0.03)]
            s.add(slab(horn, 0.008, "XY", zz), "seal")
        s.add(slab([(-0.03, -0.02), (0.03, -0.02), (0.0, -0.08)], 0.008, "XY", zz), "seal")

    def fold(pairs):
        return {f"Blade{k}": [(f, None, (0, 0, -v)) for f, v in pairs] for k in range(4)}
    eq = {"Root": sh_equip(26)}
    eq.update(fold([(0, 150), (10, 150), (18, -10), (22, 4), (26, 0)]))
    idle = {"Root": sh_idle(60, 1.2)}
    idle.update({f"Blade{k}": osc(None, 60, 6, lambda t, k=k: (None, (0, 0, 2.5 * math.sin(TAU * t + k)))) for k in range(4)})
    atk = {"Root": sh_attack(26, 7.0, 2)}
    atk.update(fold([(0, 0), (5, 60), (7, 0), (16, 0), (17, 150), (21, 150), (26, 0)]))
    insp = {"Root": sh_inspect()}
    insp.update(fold([(0, 0), (16, 150), (36, 150), (46, -12), (52, 0), (72, 0)]))
    return s, dict(Equip=(26, eq, False), Idle=(60, idle, True), Attack=(26, atk, False), Inspect=(72, insp, False))


# ================================================================ LÉGENDAIRE : Lotus tournoyant

def shuriken_legendary():
    s = Skin(dict(ItemId="skin_shuriken_lotus", DisplayName="Lotus Tournoyant", ClassId="Shuriken", Rarity="Legendaire",
                  Concept="Deux couronnes de lames-pétales superposées qui tournent en sens inverse autour d'un cœur de lotus "
                          "lumineux en lévitation ; liserés d'or, pétales de nacre rose."))
    s.material("petal", (0.95, 0.75, 0.82), 0.5, 0.2)
    s.material("petal2", (0.8, 0.3, 0.5), 0.6, 0.25)
    s.material("gold", (0.95, 0.75, 0.3), 1.0, 0.2)
    s.material("core", (1.0, 0.45, 0.75), 0.0, 0.2, emit=4)
    s.material("hub", (0.15, 0.1, 0.12), 0.6, 0.3)
    s.add(disc_ring(0.1, 0.03, 0.05, 32), "hub", name="Handle")
    for layer, (n, r_in, r_tip, mk, z, off) in (("LayerA", (4, 0.08, 0.62, "petal", 0.03, 0.0)),
                                                 ("LayerB", (4, 0.08, 0.42, "petal2", -0.03, math.pi / 4))):
        s.bone(layer, (0, 0, 0))
        for k in range(n):
            a = math.pi / 2 + TAU * k / n + off
            # pétale : large au milieu, pointe en lame
            N = 10
            A, B = [], []
            for i in range(N + 1):
                t = i / N
                r = r_in + (r_tip - r_in) * t
                w = 0.32 * math.sin(math.pi * t) ** 0.8 * (1 - 0.5 * t)
                A.append((r * math.cos(a - w), r * math.sin(a - w)))
                B.append((r * math.cos(a + w * 0.7), r * math.sin(a + w * 0.7)))
            s.add(plate2(A, B, 0.025, "XY", z), mk, bone=layer)
            s.add(sweep([(x, y, z + 0.004) for x, y in A], 0.008, 5), "gold", bone=layer)
        s.add(xf(torus(r_in + 0.04, 0.012, 32, 5, axis="Z"), T(0, 0, z)), "gold", bone=layer)
    s.bone("Core", (0, 0, 0))
    for k in range(6):
        a = TAU * k / 6
        pet = [(-0.025, 0.0), (0.025, 0.0), (0.035, 0.05), (0.0, 0.1), (-0.035, 0.05)]
        s.add(xf(plate(pet, 0.006, 0.008, "XY"), R(0, 0, math.degrees(a)) @ R(55, 0, 0)), "core", bone="Core")
    s.add(sphere(0.04, (0, 0, 0.02), 10, 6), "gold", bone="Core")
    eq = {"Root": sh_equip(24), "LayerA": spin_keys(24, "Z", 1.0), "LayerB": spin_keys(24, "Z", -1.5),
          "Core": [(0, (0, 0, -0.4), (0, 0, 0)), (12, (0, 0, -0.1), (0, 0, 180)), (24, (0, 0, 0), (0, 0, 360))]}
    idle = {"Root": sh_idle(), "LayerA": spin_keys(60, "Z", 0.25), "LayerB": spin_keys(60, "Z", -0.5),
            "Core": osc(None, 60, 8, lambda t: ((0, 0, 0.06 + 0.03 * math.sin(TAU * t)), (0, 0, 360 * t)))}
    idle["Core"] = [(k[0], k[1], k[2], "LINEAR") for k in idle["Core"]]
    atk = {"Root": sh_attack(24, 6.5, 2), "LayerA": spin_keys(24, "Z", 2.0), "LayerB": spin_keys(24, "Z", -3.0),
           "Core": [(0, (0, 0, 0.06), None), (6, (0, 0, 0.0), None), (16, (0, 0, 0.0), None), (24, (0, 0, 0.06), None)]}
    insp = {"Root": sh_inspect(), "LayerA": [(0, (0, 0, 0), (0, 0, 0)), (20, (0, 0, 0.12), (0, 0, 90)), (50, (0, 0, 0.12), (0, 0, 270)), (72, (0, 0, 0), (0, 0, 360))],
            "LayerB": [(0, (0, 0, 0), (0, 0, 0)), (20, (0, 0, -0.12), (0, 0, -90)), (50, (0, 0, -0.12), (0, 0, -270)), (72, (0, 0, 0), (0, 0, -360))],
            "Core": spin_keys(72, "Z", 2.0)}
    return s, dict(Equip=(24, eq, False), Idle=(60, idle, True), Attack=(24, atk, False), Inspect=(72, insp, False))


# ================================================================ MYTHIQUE : Éclipse noire

def shuriken_mythic():
    s = Skin(dict(ItemId="skin_shuriken_eclipse", DisplayName="Éclipse Noire", ClassId="Shuriken", Rarity="Mythique",
                  Concept="Anneau-lame en couronne solaire (24 rayons de longueurs inégales) autour d'un astre noir cerclé de "
                          "lumière ; trois éclats en croissant de lune gravitent autour, halo de cristaux en contre-rotation."))
    s.material("obsidian", (0.03, 0.03, 0.04), 0.7, 0.15)
    s.material("corona", (0.95, 0.72, 0.3), 1.0, 0.2)
    s.material("rim", (1.0, 0.85, 0.5), 0.0, 0.2, emit=5)
    s.material("void", (0.0, 0.0, 0.0), 0.0, 0.6)
    s.material("moon", (0.75, 0.8, 0.95), 1.0, 0.1)
    s.material("crys", (0.6, 0.5, 1.0), 0.0, 0.1, emit=2.5)
    s.bone("Corona", (0, 0, 0))
    s.add(disc_ring(0.4, 0.31, 0.04, 64), "obsidian", bone="Corona")
    for k in range(24):
        a = TAU * k / 24
        L = 0.2 if k % 3 == 0 else (0.13 if k % 3 == 1 else 0.08)
        s.add(star_blade(0.38, 0.38 + L, a, 0.07, 0.01, 0.02, 4, hook=0.08), "corona", bone="Corona")
    s.add(torus(0.33, 0.012, 64, 5, axis="Z"), "corona", bone="Corona")
    # astre noir + anneau de lumière (fixe, prise)
    s.add(sphere(0.17, (0, 0, 0), 20, 12, sz=0.6), "void", name="Handle")
    s.add(torus(0.18, 0.014, 48, 6, axis="Z"), "rim")
    for k in range(3):
        a = TAU * k / 3
        s.add(spike(0.02, 0.1, 5, base=(0.17 * math.cos(a), 0.17 * math.sin(a), 0), direction=(math.cos(a), math.sin(a), 0)), "obsidian")
        # rayons de liaison vers l'anneau
        s.add(sweep([(0.17 * math.cos(a + 0.5), 0.17 * math.sin(a + 0.5), 0), (0.27 * math.cos(a + 0.3), 0.27 * math.sin(a + 0.3), 0)],
                    0.018, 6), "obsidian")
    # trois croissants en orbite
    for k in range(3):
        bn = f"Moon{k}"
        s.bone(bn, (0, 0, 0))
        a = TAU * k / 3 + 0.5
        c = Vector((0.68 * math.cos(a), 0.68 * math.sin(a), 0.06 * (k - 1)))
        A, B = [], []
        for i in range(17):
            t = i / 16
            th = -2.4 + 4.8 * t
            p = Vector((0.12 * math.cos(th), 0.12 * math.sin(th)))
            A.append(tuple(p))
            B.append(tuple(p * (1 - 0.45 * math.sin(math.pi * t))))
        s.add(xf(plate2(A, B, 0.016), T(*c) @ R(0, 0, math.degrees(a) + 180)), "moon", bone=bn)
    # halo de cristaux
    s.bone("Halo", (0, 0, 0))
    for k in range(6):
        a = TAU * k / 6
        c = (0.56 * math.cos(a), 0.56 * math.sin(a), 0)
        s.add(xf(lathe([(0.0, -0.05), (0.025, 0.0), (0.0, 0.05)], 4), T(*c) @ R(0, 0, math.degrees(a) - 90)), "crys", bone="Halo")
    moons_spin = lambda n_, turns: {f"Moon{k}": spin_keys(n_, "Z", turns * (1 + 0.25 * k)) for k in range(3)}
    eq = {"Root": sh_equip(28), "Corona": spin_keys(28, "Z", -1.0), "Halo": spin_keys(28, "Z", 1.0)}
    for k in range(3):
        eq[f"Moon{k}"] = [(0, (0, 0, 0.8), (0, 0, -180)), (10 + 3 * k, (0, 0, 0.3), (0, 0, -60)), (28, (0, 0, 0), (0, 0, 0))]
    idle = {"Root": sh_idle(90, 0.8), "Corona": spin_keys(90, "Z", -0.5), "Halo": spin_keys(90, "Z", 1.0)}
    idle.update({f"Moon{k}": spin_keys(90, "Z", 1.0) for k in range(3)})
    atk = {"Root": sh_attack(26, 7.0, 3), "Corona": spin_keys(26, "Z", -2.0), "Halo": spin_keys(26, "Z", 2.0)}
    atk.update(moons_spin(26, 1.0))
    insp = {"Root": sh_inspect(), "Corona": spin_keys(72, "Z", -1.0), "Halo": spin_keys(72, "Z", 1.0)}
    for k in range(3):
        insp[f"Moon{k}"] = [(0, (0, 0, 0), (0, 0, 0)), (24, (0, 0, 0.15 * (k - 1)), (0, 0, 240)), (48, (0, 0, -0.15 * (k - 1)), (0, 0, 480)),
                            (72, (0, 0, 0), (0, 0, 720))]
    return s, dict(Equip=(28, eq, False), Idle=(90, idle, True), Attack=(26, atk, False), Inspect=(72, insp, False))


SKINS = [shuriken_rare, shuriken_epic, shuriken_legendary, shuriken_mythic]
