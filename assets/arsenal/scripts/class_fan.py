"""Skins de la classe Éventail (Fan). Origine = point de prise. L'éventail s'ouvre dans le plan XY
(normale +Z), symétrique autour de +Y. Les baleines pivotent autour de Z."""
import math
from mathutils import Vector
from skinlib import *

PIV = (0.0, -0.3, 0.0)  # rivet des baleines (sous la main)


def rot_about_piv(part, deg, piv=PIV):
    return xf(part, T(*piv) @ R(0, 0, deg) @ T(*(-c for c in piv)))


def fan_root_equip(n=24):
    return [(0, (0.1, -0.8, -0.5), (-60, 0, 40)), (9, (0.03, -0.2, -0.1), (-15, 0, 10)), (16, (0, 0.03, 0.03), (5, 0, -3)),
            (n, (0, 0, 0), (0, 0, 0))]


def fan_root_idle(n=60, amp=1.0):
    return osc(None, n, 8, lambda t: ((0, 0, 0.025 * amp * math.sin(TAU * t)), (5 * amp * math.sin(TAU * t), 1.5 * amp * math.cos(TAU * t), 0)))


def fan_root_attack(n=22):
    # coup de vent : armé à droite puis balayage vers la gauche, face vers l'avant
    return [(0, (0, 0, 0), (0, 0, 0)), (6, (0.25, -0.15, 0.1), (-20, 25, 45)), (11, (-0.2, 0.25, 0.0), (-35, -20, -50)),
            (15, (-0.25, 0.2, -0.05), (-30, -25, -60)), (n, (0, 0, 0), (0, 0, 0))]


def fan_root_inspect(n=72):
    return [(0, (0, 0, 0), (0, 0, 0)), (16, (0, -0.2, 0.25), (-60, 0, 0)), (34, (0, -0.2, 0.3), (-60, 180, 0)),
            (52, (0, -0.2, 0.3), (-60, 360, 0)), (n, (0, 0, 0), (0, 360, 0))]


def ribs_keys(angles, frames_states):
    """frames_states = [(frame, ouverture 0..1 ou liste par baleine, interp)]. Fermé = toutes les baleines sur +Y."""
    out = {}
    for i, a in enumerate(angles):
        ks = []
        for fs in frames_states:
            f, op = fs[0], fs[1]
            o = op[i] if isinstance(op, (list, tuple)) else op
            ks.append((f, None, (0, 0, -a * (1 - o))))
        out[f"Rib{i}"] = ks
    return out


# ================================================================ RARE : Tessen laqué

def fan_rare():
    s = Skin(dict(ItemId="skin_fan_tessen", DisplayName="Tessen Laqué", ClassId="Fan", Rarity="Rare",
                  Concept="Éventail de guerre classique : 11 baleines de bois laqué noir, baleines de garde en fer incrusté "
                          "d'or, feuille de washi plissée avec soleil rouge, rivet doré et gland de soie."))
    s.material("lacquer", (0.03, 0.025, 0.025), 0.2, 0.25)
    s.material("iron", (0.18, 0.18, 0.2), 0.9, 0.35)
    s.material("gold", (0.9, 0.68, 0.28), 1.0, 0.25)
    s.material("paper", (0.93, 0.89, 0.8), 0.0, 0.8)
    s.material("sun", (0.75, 0.06, 0.05), 0.0, 0.6)
    s.material("silk", (0.6, 0.05, 0.06), 0.0, 0.7)
    n = 11
    spread = 75
    angles = [spread - 2 * spread * i / (n - 1) for i in range(n)]
    L = 1.75
    for i, a in enumerate(angles):
        bn = f"Rib{i}"
        s.bone(bn, PIV)
        guard = i in (0, n - 1)
        w0, w1 = (0.09, 0.06) if guard else (0.05, 0.035)
        rib = [(-w0 / 2, PIV[1] - 0.05), (w0 / 2, PIV[1] - 0.05), (w1 / 2, PIV[1] + L), (0, PIV[1] + L + 0.04), (-w1 / 2, PIV[1] + L)]
        z = 0.022 * (i - (n - 1) / 2) / ((n - 1) / 2)
        s.add(rot_about_piv(slab(rib, 0.035 if guard else 0.012, "XY", z), a), "iron" if guard else "lacquer", bone=bn,
              name="Handle" if i == n // 2 else None)
        if guard:
            for k in range(4):
                yy = PIV[1] + 0.25 + 0.38 * k
                s.add(rot_about_piv(xf(slab(star2d(4, 0.03, 0.01, math.pi / 4), 0.045, "XY", z), T(0, yy, 0)), a), "gold", bone=bn)
        # panneau de papier entre la baleine i et i+1 (attaché à la baleine i)
        if i < n - 1:
            a2 = angles[i + 1]
            da = a2 - a
            pts = []
            r0, r1 = 0.75, L - 0.03
            for k in range(5):
                th = math.radians(90 + da * k / 4)
                pts.append((r1 * math.cos(th), r1 * math.sin(th)))
            for k in range(4, -1, -1):
                th = math.radians(90 + da * k / 4)
                pts.append((r0 * math.cos(th), r0 * math.sin(th)))
            pz = 0.012 if i % 2 else -0.012
            panel = xf(slab(pts, 0.006, "XY", z + pz), T(*PIV))
            s.add(rot_about_piv(panel, a), "paper", bone=bn)
            # soleil rouge : arc imprimé sur les panneaux centraux
            mid = (n - 1) / 2
            if abs(i + 0.5 - mid) < 2.5:
                sun = []
                rs0, rs1 = 1.05, 1.45
                for k in range(5):
                    th = math.radians(90 + da * k / 4)
                    sun.append((rs1 * math.cos(th), rs1 * math.sin(th)))
                for k in range(4, -1, -1):
                    th = math.radians(90 + da * k / 4)
                    sun.append((rs0 * math.cos(th), rs0 * math.sin(th)))
                s.add(rot_about_piv(xf(slab(sun, 0.008, "XY", z + pz + 0.001), T(*PIV)), a), "sun", bone=bn)
    # rivet et gland
    s.add(xf(lathe([(0.0, -0.06), (0.06, -0.05), (0.07, 0.0), (0.06, 0.05), (0.0, 0.06)], 16), T(*PIV) @ R(90, 0, 0)), "gold")
    s.bone("Tassel", (PIV[0], PIV[1] - 0.05, 0))
    cord = [(0, PIV[1] - 0.05, 0), (0.02, PIV[1] - 0.2, -0.02), (0.0, PIV[1] - 0.35, -0.05)]
    s.add(sweep(cord, 0.012, 6), "silk", bone="Tassel")
    s.add(lathe([(0.02, PIV[1] - 0.33), (0.035, PIV[1] - 0.38), (0.05, PIV[1] - 0.55), (0.0, PIV[1] - 0.56)], 12), "silk",
          bone="Tassel")
    s.add(xf(sphere(0.035, (0, PIV[1] - 0.34, -0.05)), T()), "gold", bone="Tassel")

    tassel_idle = osc(None, 60, 8, lambda t: (None, (10 * math.sin(TAU * t + 1), 0, 8 * math.sin(TAU * t))))
    eq = {"Root": fan_root_equip()}
    eq.update(ribs_keys(angles, [(0, 0.0), (10, 0.0), (16, 1.08), (20, 0.97), (24, 1.0)]))
    eq["Tassel"] = [(0, None, (40, 0, 0)), (16, None, (-25, 0, 10)), (24, None, (0, 0, 0))]
    idle = {"Root": fan_root_idle(), "Tassel": tassel_idle}
    idle.update(ribs_keys(angles, [(0, 1.0), (30, 0.97), (60, 1.0)]))
    atk = {"Root": fan_root_attack(), "Tassel": [(0, None, (0, 0, 0)), (8, None, (0, 0, 35)), (14, None, (0, 0, -40)), (22, None, (0, 0, 0))]}
    atk.update(ribs_keys(angles, [(0, 1.0), (5, 0.85), (10, 1.05), (22, 1.0)]))
    insp = {"Root": fan_root_inspect(), "Tassel": tassel_idle}
    insp.update(ribs_keys(angles, [(0, 1.0), (12, 0.0), (40, 0.0), (52, [min(1, max(0, (k + 1) / n * 1.4)) for k in range(n)]),
                                   (60, 1.0), (72, 1.0)]))
    return s, dict(Equip=(24, eq, False), Idle=(60, idle, True), Attack=(22, atk, False), Inspect=(72, insp, False))


# ================================================================ ÉPIQUE : Aile du Tengu corbeau

def feather_poly(L, W, notches=5, seed=0):
    """Plume d'acier : pointe effilée, bord de fuite cranté."""
    A, B = [], []
    N = 14
    for i in range(N + 1):
        t = i / N
        w = W * math.sin(math.pi * min(1, t * 1.05)) ** 0.7 * (1 - 0.25 * t) + 0.02
        A.append((w * 0.45, t * L))  # bord d'attaque (+X)
        notch = 0.4 if (i % 3 == 1 and 0.2 < t < 0.9) else 0.0
        B.append((-w * (1 - notch), t * L + (0.05 if notch else 0)))  # bord de fuite cranté (-X)
    A.append((0.0, L + 0.14))
    B.append((0.0, L + 0.14))
    return A, B


def fan_epic():
    s = Skin(dict(ItemId="skin_fan_karasu", DisplayName="Aile du Tengu Corbeau", ClassId="Fan", Rarity="Epique",
                  Concept="Sept plumes d'acier noirci aux bords crantés, nervures gravées d'or, montées sur une garde en fer "
                          "forgé ; pommeau en bec de corbeau, griffes autour du rivet."))
    s.material("steel", (0.08, 0.085, 0.1), 1.0, 0.28)
    s.material("edge", (0.55, 0.57, 0.62), 1.0, 0.15)
    s.material("gold", (0.85, 0.62, 0.22), 1.0, 0.3)
    s.material("leather", (0.12, 0.05, 0.04), 0.0, 0.7)
    s.material("beak", (0.1, 0.1, 0.11), 0.6, 0.35)
    s.material("eye", (0.9, 0.7, 0.1), 0.0, 0.3, emit=2.5)
    n = 7
    angles = [66 - 132 * i / (n - 1) for i in range(n)]
    lens = [1.55, 1.75, 1.9, 2.0, 1.9, 1.75, 1.55]
    for i, a in enumerate(angles):
        bn = f"Rib{i}"
        s.bone(bn, PIV)
        L = lens[i]
        z = 0.03 * (i - 3) / 3
        fp = feather_poly(L - 0.3, 0.3 + 0.03 * (3 - abs(i - 3)))
        A, B = fp
        f = xf(plate2(A, B, 0.025, "XY", z), T(PIV[0], PIV[1] + 0.3, 0))
        s.add(rot_about_piv(f, a), "steel", bone=bn, name=f"Feather{i}")
        # tige (rachis) + nervure dorée
        stem = [(-0.03, PIV[1] - 0.04), (0.03, PIV[1] - 0.04), (0.02, PIV[1] + 0.35), (-0.02, PIV[1] + 0.35)]
        s.add(rot_about_piv(slab(stem, 0.03, "XY", z), a), "beak", bone=bn)
        vein = [(-0.008, PIV[1] + 0.35), (0.008, PIV[1] + 0.35), (0.004, PIV[1] + L - 0.1), (-0.004, PIV[1] + L - 0.1)]
        s.add(rot_about_piv(slab(vein, 0.05, "XY", z), a), "gold", bone=bn)
        # liseré de tranchant (bord d'attaque)
        lead = [(p[0] + 0.004, p[1]) for p in A[3:14]]
        rings = [[(x, y + PIV[1] + 0.3, z - 0.004), (x, y + PIV[1] + 0.3, z + 0.004)] for x, y in lead]
        s.add(rot_about_piv(loft([[r[0], r[1], (r[1][0] - 0.02, r[1][1], r[1][2])] for r in rings], closed=False), a), "edge",
              bone=bn)
    # garde : poignée cuir + bec de corbeau + griffes
    s.add(lathe([(0.06, PIV[1] - 0.05), (0.07, PIV[1] - 0.25), (0.065, PIV[1] - 0.55)], 14, rz_scale=0.8), "leather",
          name="Handle")
    beak = [(0.0, PIV[1] - 0.55, 0.0), (0.0, PIV[1] - 0.72, -0.02), (0.0, PIV[1] - 0.9, -0.08)]
    s.add(sweep(beak, lambda t: 0.08 * (1 - t) + 0.004, 10, up=(1, 0, 0), rscale=(1.0, 0.6), cap0=True, cap1=False), "beak")
    for side in (1, -1):
        s.add(sphere(0.018, (0.045 * side, PIV[1] - 0.6, 0.035)), "eye")
        for k in range(3):
            a = math.radians(-35 - 30 * k) * side
            base = (0.08 * math.sin(a), PIV[1] + 0.02 + 0.08 * math.cos(a) - 0.05, 0.0)
            s.add(spike(0.022, 0.16, 6, base=base, direction=(math.sin(a) * side * side, -0.5, 0.25), bend=0.8,
                        bend_axis=(0, 0, side)), "gold")
    s.add(xf(lathe([(0.0, -0.07), (0.08, -0.05), (0.09, 0.0), (0.08, 0.05), (0.0, 0.07)], 6), T(*PIV) @ R(90, 0, 0)), "gold")

    def ruffle(n_, amp, freq=1):
        d = {}
        for i in range(n):
            ph = i * 0.9
            d[f"Rib{i}"] = osc(None, n_, 10, lambda t, ph=ph, i=i: (None, (amp * math.sin(TAU * freq * t + ph), 0,
                                                                            amp * 0.6 * math.sin(TAU * freq * t + ph * 1.3))))
        return d
    eq = {"Root": fan_root_equip()}
    # dépliage en cascade : chaque plume s'ouvre 2 images après la précédente
    for i, a in enumerate(angles):
        f0 = 8 + 2 * i
        eq[f"Rib{i}"] = [(0, None, (0, 0, -a)), (f0, None, (0, 0, -a)), (f0 + 5, None, (0, 0, a * 0.08)), (min(f0 + 9, 26), None, (0, 0, 0)),
                         (26, None, (0, 0, 0))]
    eq["Root"] = fan_root_equip(26)
    idle = {"Root": fan_root_idle(60, 1.2)}
    idle.update(ruffle(60, 4))
    atk = {"Root": fan_root_attack()}
    for i in range(n):
        lag = abs(i - 3)
        atk[f"Rib{i}"] = [(0, None, (0, 0, 0)), (6 + lag, None, (6, 0, 4 + 2 * lag)), (12 + lag, None, (-8, 0, -6 - 2 * lag)), (22, None, (0, 0, 0))]
    insp = {"Root": fan_root_inspect()}
    for i, a in enumerate(angles):
        f0 = 36 + 3 * i
        insp[f"Rib{i}"] = [(0, None, (0, 0, 0)), (14, None, (0, 0, -a)), (f0, None, (0, 0, -a)), (f0 + 6, None, (0, 0, a * 0.08)),
                           (min(f0 + 10, 72), None, (0, 0, 0)), (72, None, (0, 0, 0))]
    return s, dict(Equip=(26, eq, False), Idle=(60, idle, True), Attack=(22, atk, False), Inspect=(72, insp, False))


# ================================================================ LÉGENDAIRE : Roue du Raijin

def fan_legendary():
    s = Skin(dict(ItemId="skin_fan_raijin", DisplayName="Roue du Raijin", ClassId="Fan", Rarity="Legendaire",
                  Concept="Éventail de guerre rigide en forme de tambour de tonnerre : anneau clouté, turbine de six pales "
                          "courbes qui tourne, tomoe central en contre-rotation, éclairs flottants autour du cadre."))
    s.material("frame", (0.12, 0.1, 0.09), 0.8, 0.35)
    s.material("lacq", (0.45, 0.05, 0.05), 0.2, 0.3)
    s.material("gold", (0.9, 0.7, 0.25), 1.0, 0.25)
    s.material("vane", (0.75, 0.78, 0.85), 1.0, 0.18)
    s.material("bolt", (0.55, 0.75, 1.0), 0.0, 0.3, emit=3.5)
    s.material("wrap", (0.1, 0.1, 0.18), 0.0, 0.8)
    C = (0.0, 1.05, 0.0)
    Rr = 0.68
    # manche + garde
    s.add(lathe([(0.055, -0.55), (0.065, -0.45), (0.06, 0.25), (0.05, 0.35)], 14), "wrap", name="Handle")
    s.add(lathe([(0.0, -0.7), (0.09, -0.62), (0.075, -0.55)], 14), "gold")
    for k in range(5):
        y = -0.4 + 0.15 * k
        s.add(xf(torus(0.064, 0.012, 16, 6), T(0, y, 0)), "gold")
    s.add(lathe([(0.05, 0.3), (0.09, 0.36), (0.05, C[1] - Rr - 0.02)], 12), "frame")
    # anneau tambour (plan XY) clouté
    s.add(xf(disc_ring(Rr + 0.08, Rr - 0.04, 0.12, 64, "XY"), T(*C)), "lacq")
    s.add(xf(disc_ring(Rr + 0.1, Rr + 0.07, 0.15, 64, "XY"), T(*C)), "gold")
    for k in range(16):
        a = TAU * k / 16
        for zz in (0.065, -0.065):
            s.add(sphere(0.025, (C[0] + (Rr + 0.02) * math.cos(a), C[1] + (Rr + 0.02) * math.sin(a), zz), 8, 4), "gold")
    # turbine (os Wheel)
    s.bone("Wheel", C)
    for k in range(6):
        a0 = TAU * k / 6
        pts = []
        for i in range(9):
            t = i / 8
            r = 0.12 + (Rr - 0.16) * t
            a = a0 + 0.9 * t * t
            pts.append((r * math.cos(a + 0.18 * (1 - t)), r * math.sin(a + 0.18 * (1 - t))))
        for i in range(8, -1, -1):
            t = i / 8
            r = 0.12 + (Rr - 0.16) * t
            a = a0 + 0.9 * t * t - 0.42 * math.sin(math.pi * min(1, t * 1.2)) - 0.05
            pts.append((r * math.cos(a), r * math.sin(a)))
        s.add(xf(plate2(*split_loop(pts), 0.02), T(*C)), "vane", bone="Wheel")
    s.add(xf(disc_ring(0.16, 0.0005, 0.06, 32, "XY"), T(*C)), "frame", bone="Wheel")
    # tomoe central (os Tomoe), contre-rotation
    s.bone("Tomoe", C)
    for k in range(3):
        a0 = TAU * k / 3
        com = []
        for i in range(13):
            t = i / 12
            a = a0 + 2.3 * t
            r = 0.04 + 0.075 * t
            com.append((r * math.cos(a), r * math.sin(a)))
        for i in range(12, -1, -1):
            t = i / 12
            a = a0 + 2.3 * t
            r = 0.04 + 0.075 * t - 0.035 * math.sin(math.pi * t) - 0.004
            com.append((r * math.cos(a), r * math.sin(a)))
        s.add(xf(slab(com, 0.09, "XY"), T(*C)), "gold", bone="Tomoe")
    # éclairs flottants (os Bolts)
    s.bone("Bolts", C)
    for k in range(4):
        a = TAU * k / 4 + TAU / 8
        d = Vector((math.cos(a), math.sin(a), 0))
        tvec = Vector((-d.y, d.x, 0))
        base = Vector(C) + d * (Rr + 0.14)
        zig = [base + d * 0.0, base + d * 0.12 + tvec * 0.06, base + d * 0.16 - tvec * 0.05, base + d * 0.3 + tvec * 0.04,
               base + d * 0.34 - tvec * 0.03, base + d * 0.46]
        s.add(sweep([tuple(p) for p in zig], lambda t: 0.035 * (1 - t) + 0.006, 5, up=(0, 0, 1)), "bolt", bone="Bolts")

    eq = {"Root": fan_root_equip(), "Wheel": spin_keys(24, "Z", -2.5), "Tomoe": spin_keys(24, "Z", 1.5),
          "Bolts": [(0, (0, 0, 0), (0, 0, -90)), (14, None, (0, 0, -90)), (20, None, (0, 0, 8)), (24, None, (0, 0, 0))]}
    idle = {"Root": fan_root_idle(), "Wheel": spin_keys(60, "Z", -1.0), "Tomoe": spin_keys(60, "Z", 1.0),
            "Bolts": [(f, None, (0, 0, (5 if (f // 6) % 2 else -5)), "LINEAR") for f in range(0, 61, 6)][:-1] + [(60, None, (0, 0, 0))]}
    idle["Bolts"][0] = (0, None, (0, 0, 0), "LINEAR")
    atk = {"Root": fan_root_attack(), "Wheel": spin_keys(22, "Z", -3.0), "Tomoe": spin_keys(22, "Z", 1.0),
           "Bolts": [(0, None, (0, 0, 0)), (9, None, (0, 0, 45)), (14, None, (0, 0, 90)), (22, None, (0, 0, 90))]}
    insp = {"Root": [(0, (0, 0, 0), (0, 0, 0)), (16, (0, -0.2, 0.25), (-50, 0, 0)), (40, (0, -0.2, 0.3), (-50, 180, 0)),
                     (58, (0, -0.2, 0.3), (-50, 360, 0)), (72, (0, 0, 0), (0, 360, 0))],
            "Wheel": spin_keys(72, "Z", -2.0), "Tomoe": spin_keys(72, "Z", 2.0), "Bolts": spin_keys(72, "Z", 0.25)}
    return s, dict(Equip=(24, eq, False), Idle=(60, idle, True), Attack=(22, atk, False), Inspect=(72, insp, False))


# ================================================================ MYTHIQUE : Fūjin, l'Œil du Typhon

def fan_mythic():
    s = Skin(dict(ItemId="skin_fan_fujin", DisplayName="Fūjin, l'Œil du Typhon", ClassId="Fan", Rarity="Mythique",
                  Concept="Deux demi-éventails de lames-faux en spirale qui se referment en un vortex complet autour d'un œil "
                          "de tempête flottant ; deux anneaux d'orbite, manche en double hélice, pommeau nuage."))
    s.material("blade", (0.82, 0.92, 0.95), 1.0, 0.12)
    s.material("jade", (0.15, 0.65, 0.55), 0.3, 0.2)
    s.material("wind", (0.55, 1.0, 0.92), 0.0, 0.2, emit=3)
    s.material("eye", (0.95, 0.97, 1.0), 0.0, 0.15)
    s.material("iris", (0.2, 0.9, 1.0), 0.0, 0.2, emit=4)
    s.material("dark", (0.03, 0.04, 0.06), 0.5, 0.3)
    s.material("gold", (0.92, 0.75, 0.35), 1.0, 0.2)
    C = (0.0, 1.0, 0.0)
    # manche double hélice + pommeau nuage
    for ph in (0, math.pi):
        path = [(0.045 * math.cos(ph + 4 * math.pi * i / 30), -0.6 + 1.05 * i / 30, 0.045 * math.sin(ph + 4 * math.pi * i / 30))
                for i in range(31)]
        s.add(sweep(path, 0.032, 8), "jade", name="Handle" if ph == 0 else None)
    s.add(lathe([(0.02, -0.6), (0.02, 0.45)], 8), "dark")
    for k, (dx, dz, r) in enumerate(((0, 0, 0.1), (0.08, 0.02, 0.07), (-0.08, 0.02, 0.07), (0.0, -0.06, 0.06))):
        s.add(sphere(r, (dx, -0.66 - 0.02 * k, dz), 12, 8), "gold")
    s.add(lathe([(0.05, 0.42), (0.1, 0.5), (0.04, C[1] - 0.36)], 12), "gold")
    # deux demi-vortex de 9 lames-faux chacun
    for half, base_a in (("HalfA", 0.0), ("HalfB", math.pi)):
        s.bone(half, C)
        for k in range(9):
            a0 = base_a + math.pi * k / 9
            pts = []
            N = 10
            for i in range(N + 1):
                t = i / N
                r = 0.3 + 0.95 * t
                a = a0 + 1.1 * t ** 1.5
                pts.append((r * math.cos(a), r * math.sin(a)))
            for i in range(N, -1, -1):
                t = i / N
                r = 0.3 + 0.95 * t
                w = 0.22 * math.sin(math.pi * min(1, t * 1.1)) ** 0.8
                a = a0 + 1.1 * t ** 1.5 - w
                pts.append((r * math.cos(a), r * math.sin(a)))
            z = 0.012 * (k - 4) / 4 + (0.03 if half == "HalfB" else -0.03)
            s.add(xf(plate2(*split_loop(pts), 0.018, "XY", z), T(*C)), "blade", bone=half)
            # fil de vent lumineux sur le dos de chaque lame
            wl = [(C[0] + (0.35 + 0.85 * t) * math.cos(a0 + 1.1 * t ** 1.5), C[1] + (0.35 + 0.85 * t) * math.sin(a0 + 1.1 * t ** 1.5), z)
                  for t in [i / 8 for i in range(9)]]
            s.add(sweep(wl, lambda t: 0.012 * (1 - t) + 0.003, 5), "wind", bone=half)
        s.add(xf(torus(0.3, 0.025, 32, 6, axis="Z", arc=0.5), T(*C) @ R(0, 0, math.degrees(base_a))), "gold", bone=half)
    # œil de tempête flottant
    s.bone("Eye", C)
    s.add(sphere(0.17, C, 20, 12), "eye", bone="Eye")
    s.add(xf(disc_ring(0.1, 0.045, 0.02, 32, "XZ"), T(C[0], C[1] + 0.162, C[2])), "iris", bone="Eye")
    s.add(xf(lathe([(0.046, 0.0), (0.046, 0.012)], 20), T(C[0], C[1] + 0.158, C[2])), "dark", bone="Eye")
    # anneaux d'orbite
    for nm, rot in (("RingA", R(90, 0, 0)), ("RingB", R(90, 0, 90) @ R(0, 0, 0))):
        s.bone(nm, C)
        s.add(xf(torus(0.24, 0.008, 48, 6), T(*C) @ rot @ R(25 if nm == "RingA" else -25, 0, 0)), "gold", bone=nm)
        s.add(sphere(0.025, (C[0] + 0.24, C[1], C[2]), 8, 6), "wind", bone=nm)

    eq = {"Root": fan_root_equip(28),
          "HalfB": [(0, None, (0, 0, -180)), (10, None, (0, 0, -180)), (20, None, (0, 0, 12)), (24, None, (0, 0, -4)), (28, None, (0, 0, 0))],
          "HalfA": [(0, None, (0, 0, 0)), (10, None, (0, 0, 0)), (20, None, (0, 0, -12)), (28, None, (0, 0, 0))],
          "Eye": [(0, (0, -0.8, 0), (0, 0, 0)), (16, (0, -0.8, 0), None), (22, (0, 0.05, 0), None), (28, (0, 0, 0), (0, 0, 0))],
          "RingA": spin_keys(28, "Y", 1.0), "RingB": spin_keys(28, "Y", -1.0)}
    spin = lambda n_, turns: spin_keys(n_, "Z", turns)
    idle = {"Root": fan_root_idle(90, 0.8), "HalfA": spin(90, -0.5), "HalfB": spin(90, -0.5),
            "RingA": spin_keys(90, "Y", 1.0), "RingB": spin_keys(90, "Y", -1.0),
            "Eye": [(0, (0, 0, 0), (0, 0, 0)), (20, (0, 0, 0.02), (0, 0, 25)), (35, (0, 0, 0.02), (0, 0, 25)), (50, (0, 0, -0.01), (15, 0, -20)),
                    (70, (0, 0, -0.01), (15, 0, -20)), (90, (0, 0, 0), (0, 0, 0))]}
    atk = {"Root": fan_root_attack(24), "HalfA": spin(24, -1.0), "HalfB": spin(24, -1.0), "RingA": spin_keys(24, "Y", 1.0),
           "RingB": spin_keys(24, "Y", -1.0),
           "Eye": [(0, (0, 0, 0), (0, 0, 0)), (6, (0, -0.05, 0), (-20, 0, 0)), (11, (0, 0.12, 0), (-20, 0, 0)), (24, (0, 0, 0), (0, 0, 0))]}
    insp = {"Root": fan_root_inspect(),
            "HalfA": [(0, None, (0, 0, 0)), (14, None, (0, 0, 0)), (30, None, (0, 0, 180)), (44, None, (0, 0, 180)), (60, None, (0, 0, 360)), (72, None, (0, 0, 360))],
            "HalfB": [(0, None, (0, 0, 0)), (14, None, (0, 0, -180)), (30, None, (0, 0, -180)), (44, None, (0, 0, 0)), (60, None, (0, 0, 0)), (72, None, (0, 0, 0))],
            "RingA": spin_keys(72, "Y", 2.0), "RingB": spin_keys(72, "Y", -2.0),
            "Eye": [(0, (0, 0, 0), (0, 0, 0)), (36, (0, 0, 0.15), (0, 0, 360)), (72, (0, 0, 0), (0, 0, 720))]}
    return s, dict(Equip=(28, eq, False), Idle=(90, idle, True), Attack=(24, atk, False), Inspect=(72, insp, False))


SKINS = [fan_rare, fan_epic, fan_legendary, fan_mythic]
