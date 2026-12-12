"""Vague 1 de l'arsenal : 16 armes Communes (4 par classe). Sobres : bois, fer, papier, corde ; peu de pièces mobiles.
Conventions identiques à COS-004 (voir skinlib.py et class_*.py)."""
import math
from mathutils import Vector
from skinlib import *
from skinlib import _plane
from class_katana import blade_rings, blade_point, wrap_handle, root_equip, root_idle, root_attack, root_inspect, TSUKA, Y_BLADE
from class_fan import PIV, rot_about_piv, fan_root_equip, fan_root_idle, fan_root_attack, fan_root_inspect, ribs_keys
from class_blowgun import Y0, Y1, bg_equip, bg_idle, bg_attack, bg_inspect, dart_shot, add_dart
from class_shuriken import sh_equip, sh_idle, sh_attack, sh_inspect, star_blade, curved_side

R_ = "Commun"


def meta(item, name, cls, concept):
    return dict(ItemId=item, DisplayName=name, ClassId=cls, Rarity=R_, Concept=concept)


def star_slab(poly, thick, plane="XY", z=0.0, c=(0.0, 0.0)):
    """Plaque à bords droits pour un contour étoilé autour de c (triangles en éventail : sûr pour les contours concaves)."""
    poly = [tuple(p) for p in poly]
    if area2(poly) < 0:
        poly = poly[::-1]
    n = len(poly)
    V = [(u, v, thick / 2) for u, v in poly] + [(u, v, -thick / 2) for u, v in poly] + [(c[0], c[1], thick / 2), (c[0], c[1], -thick / 2)]
    F = []
    for i in range(n):
        j = (i + 1) % n
        F.append((2 * n, i, j))
        F.append((2 * n + 1, n + j, n + i))
        F.append((n + i, n + j, j, i))
    return _plane((V, F), plane, z)


def std_anims(equip, idle, attack, inspect, extra=None, lens=(24, 60, 22, 72)):
    a = dict(Equip=(lens[0], {"Root": equip}, False), Idle=(lens[1], {"Root": idle}, True),
             Attack=(lens[2], {"Root": attack}, False), Inspect=(lens[3], {"Root": inspect}, False))
    for an, keys in (extra or {}).items():
        a[an][1].update(keys)
    return a


# ================================================================ SAMOURAÏ (Katana)

def katana_bokken():
    s = Skin(meta("skin_katana_bokken", "Bokken de Chêne", "Katana",
                  "Sabre d'entraînement taillé d'une seule pièce dans le chêne blanc : lame ovale sans fil, garde en cuir "
                  "cousu, pommeau arrondi, veines du bois marquées par des bandes plus sombres."))
    s.material("oak", (0.72, 0.55, 0.34), 0.0, 0.55)
    s.material("grain", (0.6, 0.43, 0.25), 0.0, 0.6)
    s.material("leather", (0.2, 0.1, 0.05), 0.0, 0.75)
    L = 3.15
    path = []
    for i in range(31):
        t = i / 30
        y, zc, w = blade_point(L, Y_BLADE - 0.05, lambda t: 0.2, 0.1, t)
        path.append((0, y, zc))
    s.add(sweep(path, lambda t: 0.1 * (1 - 0.25 * t) * (1 if t < 0.93 else max(0.25, 1 - (t - 0.93) / 0.07 * 0.75)), 16,
                up=(1, 0, 0), rscale=(0.36, 1.0)), "oak", name="Blade")
    for k in range(5):
        t0 = 0.08 + 0.17 * k
        band = [(0, *blade_point(L, Y_BLADE - 0.05, lambda t: 0.2, 0.1, t0 + 0.03 * j)[:2]) for j in range(4)]
        s.add(sweep(band, 0.101 * (1 - 0.25 * t0), 16, up=(1, 0, 0), rscale=(0.37, 1.005)), "grain")
    s.add(lathe([(0.0, -0.66), (0.07, -0.64), (0.088, -0.55), (0.09, 0.0), (0.085, 0.55), (0.09, 0.6)], 18, rz_scale=1.25),
          "oak", name="Handle")
    s.add(xf(disc_ring(0.16, 0.06, 0.05, 24, "XZ"), T(0, TSUKA / 2 + 0.05, 0) @ S(1, 1, 1.15)), "leather")
    for k in range(8):
        a = TAU * k / 8
        s.add(sphere(0.012, (0.13 * math.cos(a), TSUKA / 2 + 0.08, 0.15 * math.sin(a)), 6, 4), "grain")
    return s, std_anims(root_equip(), root_idle(amp=0.8), [(0, (0, 0, 0), (0, 0, 0)), (6, (0.05, -0.2, 0.2), (40, 0, 10)),
                                                         (11, (0, 0.25, -0.15), (-45, 0, -5)), (22, (0, 0, 0), (0, 0, 0))],
                        root_inspect())


def katana_garnison():
    s = Skin(meta("skin_katana_garnison", "Uchigatana de Garnison", "Katana",
                  "Lame d'acier sans ornement des gardes de château : garde carrée en fer noir, tresse noire unie, "
                  "virole et pommeau de fer brut, bohi simple."))
    s.material("steel", (0.72, 0.73, 0.76), 1.0, 0.28)
    s.material("iron", (0.1, 0.1, 0.11), 0.85, 0.5)
    s.material("wrap", (0.06, 0.06, 0.07), 0.0, 0.85)
    s.material("diam", (0.2, 0.2, 0.22), 0.0, 0.7)
    L = 3.1
    wf = lambda t: 0.2 - 0.05 * t
    thf = lambda t: 0.034 * (1 - 0.4 * t)
    s.add(loft(blade_rings(L, Y_BLADE, wf, thf, curve=0.11, N=40)), "steel", name="Blade")
    wrap_handle(s, "wrap", "diam", "iron")
    s.add(lathe([(0.078, -0.575), (0.084, -0.6), (0.06, -0.64), (0.0, -0.65)], 16, rz_scale=1.35), "iron")
    sq = [(-0.2, -0.22), (0.2, -0.22), (0.24, -0.18), (0.24, 0.18), (0.2, 0.22), (-0.2, 0.22), (-0.24, 0.18), (-0.24, -0.18)]
    s.add(xf(slab(sq, 0.04, "XZ"), T(0, TSUKA / 2 + 0.035, 0)), "iron")
    s.add(lathe([(0.04, TSUKA / 2 + 0.055), (0.05, TSUKA / 2 + 0.07), (0.045, TSUKA / 2 + 0.2)], 6, rz_scale=2.5), "iron")
    return s, std_anims(root_equip(), root_idle(), root_attack(), root_inspect())


def katana_nodachi():
    s = Skin(meta("skin_katana_nodachi", "Nodachi du Conscrit", "Katana",
                  "Grand sabre de campagne : poignée longue à deux mains enveloppée de coton brun, garde ronde épaisse, "
                  "lame plus large et plus droite, collier de cuivre."))
    s.material("steel", (0.68, 0.69, 0.72), 1.0, 0.32)
    s.material("cotton", (0.32, 0.22, 0.14), 0.0, 0.9)
    s.material("diam", (0.18, 0.12, 0.08), 0.0, 0.85)
    s.material("iron", (0.14, 0.13, 0.12), 0.85, 0.45)
    s.material("copper", (0.72, 0.42, 0.25), 1.0, 0.35)
    L = 3.35
    y0 = Y_BLADE + 0.02
    wf = lambda t: 0.23 - 0.05 * t
    thf = lambda t: 0.038 * (1 - 0.4 * t)
    s.add(loft(blade_rings(L, y0, wf, thf, curve=0.07, N=40, tip0=0.92)), "steel", name="Blade")
    wrap_handle(s, "cotton", "diam", "copper", y0=-1.0, y1=TSUKA / 2, n=14)
    s.add(lathe([(0.078, -1.0), (0.084, -1.03), (0.05, -1.07), (0.0, -1.08)], 16, rz_scale=1.35), "iron")
    s.add(xf(disc_ring(0.3, 0.06, 0.06, 40, "XZ"), T(0, TSUKA / 2 + 0.04, 0)), "iron")
    s.add(xf(torus(0.3, 0.012, 40, 6), T(0, TSUKA / 2 + 0.04, 0)), "copper")
    s.add(lathe([(0.045, y0 - 0.06), (0.055, y0 - 0.04), (0.05, y0 + 0.12)], 6, rz_scale=2.6), "copper")
    heavy = [(0, (0, 0, 0), (0, 0, 0)), (8, (0.1, -0.3, 0.3), (55, 0, 20)), (13, (-0.1, 0.3, -0.25), (-60, 5, -15)),
             (17, (-0.12, 0.25, -0.28), (-62, 5, -18)), (26, (0, 0, 0), (0, 0, 0))]
    return s, std_anims(root_equip(28), root_idle(amp=1.2), heavy, root_inspect(), lens=(28, 60, 26, 72))


def katana_naginata():
    s = Skin(meta("skin_katana_naginata", "Naginata de Garde", "Katana",
                  "Hallebarde courte des gardes : hampe de frêne laqué brun prise à deux mains, lame courbe large au bout, "
                  "collier de fer, sabot de fer au talon."))
    s.material("ash", (0.36, 0.2, 0.1), 0.1, 0.4)
    s.material("steel", (0.7, 0.71, 0.74), 1.0, 0.3)
    s.material("iron", (0.12, 0.12, 0.13), 0.85, 0.45)
    s.material("cord", (0.55, 0.1, 0.08), 0.0, 0.8)
    s.add(lathe([(0.0, -1.55), (0.06, -1.52), (0.062, 0.0), (0.06, 1.65)], 16, rz_scale=1.2), "ash", name="Handle")
    s.add(lathe([(0.0, -1.62), (0.05, -1.6), (0.07, -1.5), (0.068, -1.35)], 12, rz_scale=1.2), "iron")
    s.add(lathe([(0.066, 1.5), (0.075, 1.55), (0.075, 1.72), (0.06, 1.76)], 12, rz_scale=1.2), "iron")
    for k in range(4):
        s.add(xf(torus(0.064, 0.012, 16, 5), T(0, 1.2 + 0.05 * k, 0) @ S(1, 1, 1.2)), "cord")
    L = 1.55
    wf = lambda t: 0.26 - 0.04 * t
    thf = lambda t: 0.036 * (1 - 0.4 * t)
    s.add(loft(blade_rings(L, 1.72, wf, thf, curve=0.3, N=30, tip0=0.82)), "steel", name="Blade")
    spin = [(0, (0, 0, 0), (0, 0, 0)), (6, (0.1, -0.2, 0.1), (20, 40, 25)), (12, (-0.15, 0.35, 0.0), (-30, 0, -55)),
            (16, (-0.18, 0.3, -0.05), (-32, -5, -62)), (24, (0, 0, 0), (0, 0, 0))]
    insp = [(0, (0, 0, 0), (0, 0, 0)), (20, (0, -0.4, 0.3), (0, 180, 10)), (40, (0, -0.4, 0.3), (0, 360, 10)),
            (56, (0, -0.2, 0.1), (20, 360, 0)), (72, (0, 0, 0), (0, 360, 0))]
    return s, std_anims(root_equip(26), root_idle(amp=0.9), spin, insp, lens=(26, 60, 24, 72))


# ================================================================ NINJA (Shuriken) — armes de lancer, à plat dans XY, pointe vers +Y

def ninja_kunai():
    s = Skin(meta("skin_shuriken_kunai", "Kunai de Fer", "Shuriken",
                  "Kunai forgé : lame en feuille à arête centrale, poignée enroulée de corde, anneau de pommeau."))
    s.material("iron", (0.3, 0.31, 0.33), 0.9, 0.38)
    s.material("edge", (0.7, 0.71, 0.74), 1.0, 0.2)
    s.material("cord", (0.15, 0.12, 0.1), 0.0, 0.85)
    A, B = [], []
    for i in range(13):
        t = i / 12
        w = 0.17 * math.sin(math.pi * min(1, 0.25 + t * 0.9)) ** 0.9 * (1 - t) + 0.01
        A.append((w, 0.05 + 0.72 * t))
        B.append((-w, 0.05 + 0.72 * t))
    s.add(plate2(A, B, 0.035), "iron", name="Blade")
    s.add(sweep([(x, y, 0) for x, y in A[2:]], 0.006, 4), "edge")
    s.add(sweep([(x, y, 0) for x, y in B[2:]], 0.006, 4), "edge")
    s.add(lathe([(0.03, -0.42), (0.035, -0.4), (0.035, 0.0), (0.05, 0.03), (0.045, 0.06)], 10, rz_scale=0.6), "iron", name="Handle")
    for k in range(9):
        s.add(xf(torus(0.04, 0.009, 12, 5), T(0, -0.36 + 0.042 * k, 0) @ S(1, 1, 0.65)), "cord")
    s.add(torus(0.08, 0.016, 24, 6, c=(0, -0.5, 0), axis="Z"), "iron")
    return s, std_anims(sh_equip(), sh_idle(), sh_attack(24, 6.5, 2), sh_inspect())


def ninja_bo():
    s = Skin(meta("skin_shuriken_bo", "Bo-Shuriken", "Shuriken",
                  "Pique de lancer à section carrée, pointe effilée, ligature de chanvre et petit ruban de tissu à l'arrière."))
    s.material("iron", (0.24, 0.24, 0.26), 0.9, 0.4)
    s.material("hemp", (0.55, 0.45, 0.3), 0.0, 0.9)
    s.material("cloth", (0.45, 0.06, 0.05), 0.0, 0.9)
    s.add(lathe([(0.0, -0.5), (0.03, -0.48), (0.04, -0.1), (0.04, 0.25), (0.0, 0.7)], 4, phase=math.pi / 4), "iron", name="Handle")
    for k in range(6):
        s.add(xf(torus(0.045, 0.01, 12, 5), T(0, -0.35 + 0.035 * k, 0)), "hemp")
    s.bone("Tassel", (0, -0.5, 0))
    s.add(sweep([(0, -0.5, 0), (0.03, -0.62, 0), (-0.02, -0.75, 0)], 0.028, 6, rscale=(1.0, 0.2)), "cloth", bone="Tassel")
    t_idle = osc(None, 60, 8, lambda t: (None, (0, 0, 14 * math.sin(TAU * t))))
    return s, std_anims(sh_equip(), sh_idle(), sh_attack(24, 7.0, 1), sh_inspect(),
                        extra={"Idle": {"Tassel": t_idle}, "Inspect": {"Tassel": t_idle[:5] + [(72, None, (0, 0, 0))]}})


def ninja_senban():
    s = Skin(meta("skin_shuriken_senban", "Senban de Forge", "Shuriken",
                  "Plaque de fer carrée aux flancs creusés et aux coins pointus, percée au centre, rebord martelé."))
    s.material("iron", (0.2, 0.2, 0.22), 0.9, 0.45)
    s.material("edge", (0.62, 0.63, 0.66), 1.0, 0.25)
    s.material("hole", (0.01, 0.01, 0.012), 0.0, 0.9)
    poly = []
    for k in range(4):
        c0 = math.pi / 2 + TAU * k / 4
        c1 = c0 + TAU / 4
        p0 = (0.44 * math.cos(c0), 0.44 * math.sin(c0))
        p1 = (0.44 * math.cos(c1), 0.44 * math.sin(c1))
        poly += curved_side(p0, p1, 0.09, 10)[:-1]
    s.add(star_slab(poly, 0.04), "iron", name="Handle")
    for zz in (0.02, -0.02):
        s.add(sweep([(0.93 * x, 0.93 * y, zz) for x, y in poly] + [(0.93 * poly[0][0], 0.93 * poly[0][1], zz)], 0.012, 6), "edge")
    s.add(disc_ring(0.1, 0.05, 0.06, 32), "edge")
    s.add(disc_ring(0.0501, 0.001, 0.058, 24), "hole")
    for k in range(4):
        a = math.pi / 4 + TAU * k / 4
        s.add(sphere(0.02, (0.2 * math.cos(a), 0.2 * math.sin(a), 0.0), 8, 5, sz=1.6), "edge")
    return s, std_anims(sh_equip(), sh_idle(), sh_attack(24, 6.0, 3), sh_inspect())


def ninja_tanto():
    s = Skin(meta("skin_shuriken_tanto", "Tanto de Lancer", "Shuriken",
                  "Poignard de lancer sans garde : lame droite à pointe en ciseau, petite bague de cuivre, manche de bois tressé."))
    s.material("steel", (0.66, 0.67, 0.7), 1.0, 0.3)
    s.material("wood", (0.32, 0.2, 0.12), 0.0, 0.6)
    s.material("copper", (0.7, 0.42, 0.25), 1.0, 0.35)
    A = [(0.06, 0.05), (0.06, 0.55), (0.055, 0.65), (0.0, 0.78)]
    B = [(-0.07, 0.05), (-0.07, 0.62), (-0.04, 0.7), (0.0, 0.78)]
    s.add(plate2(A, B, 0.03), "steel", name="Blade")
    s.add(lathe([(0.075, 0.0), (0.08, 0.02), (0.075, 0.06)], 10, rz_scale=0.55), "copper")
    s.add(lathe([(0.0, -0.45), (0.06, -0.44), (0.065, -0.2), (0.06, 0.0)], 12, rz_scale=0.65), "wood", name="Handle")
    for k in range(5):
        s.add(xf(torus(0.064, 0.008, 12, 5), T(0, -0.38 + 0.07 * k, 0) @ S(1, 1, 0.65)), "copper")
    return s, std_anims(sh_equip(), sh_idle(amp=0.8), sh_attack(24, 6.5, 2), sh_inspect())


# ================================================================ ÉVENTAIL (Fan) — plan XY, rivet en PIV

def _folding(s, n, spread, L, mk_rib, mk_leaf, rib_w=(0.05, 0.035), leaf=(0.75, None), guard_mk=None, leaf_mk2=None, stripes=()):
    angles = [spread - 2 * spread * i / (n - 1) for i in range(n)]
    for i, a in enumerate(angles):
        bn = f"Rib{i}"
        s.bone(bn, PIV)
        guard = i in (0, n - 1)
        w0, w1 = (rib_w[0] * 1.6, rib_w[1] * 1.6) if guard else rib_w
        rib = [(-w0 / 2, PIV[1] - 0.05), (w0 / 2, PIV[1] - 0.05), (w1 / 2, PIV[1] + L), (-w1 / 2, PIV[1] + L)]
        z = 0.02 * (i - (n - 1) / 2) / ((n - 1) / 2)
        s.add(rot_about_piv(slab(rib, 0.03 if guard else 0.012, "XY", z), a), (guard_mk or mk_rib) if guard else mk_rib, bone=bn,
              name="Handle" if i == n // 2 else None)
        if mk_leaf and i < n - 1:
            da = angles[i + 1] - a
            r0, r1 = leaf[0], (leaf[1] or L - 0.03)
            pts = [(r1 * math.cos(math.radians(90 + da * k / 4)), r1 * math.sin(math.radians(90 + da * k / 4))) for k in range(5)]
            pts += [(r0 * math.cos(math.radians(90 + da * k / 4)), r0 * math.sin(math.radians(90 + da * k / 4))) for k in range(4, -1, -1)]
            pz = 0.011 if i % 2 else -0.011
            mk = leaf_mk2 if (leaf_mk2 and i in stripes) else mk_leaf
            s.add(rot_about_piv(xf(slab(pts, 0.006, "XY", z + pz), T(*PIV)), a), mk, bone=bn)
    return angles


def fan_washi():
    s = Skin(meta("skin_fan_washi", "Éventail de Washi", "Fan",
                  "Éventail pliant de tous les jours : 8 brins de bambou clair, feuille de washi crème et un unique trait "
                  "d'encre, rivet de corne."))
    s.material("bamboo", (0.78, 0.66, 0.42), 0.0, 0.5)
    s.material("paper", (0.94, 0.91, 0.84), 0.0, 0.85)
    s.material("ink", (0.08, 0.08, 0.1), 0.0, 0.7)
    s.material("horn", (0.12, 0.08, 0.06), 0.0, 0.35)
    angles = _folding(s, 8, 62, 1.6, "bamboo", "paper", leaf=(0.72, None), leaf_mk2="ink", stripes=(3,))
    s.add(xf(lathe([(0.0, -0.05), (0.05, -0.04), (0.055, 0.0), (0.05, 0.04), (0.0, 0.05)], 12), T(*PIV) @ R(90, 0, 0)), "horn")
    eq = {"Root": fan_root_equip()}
    eq.update(ribs_keys(angles, [(0, 0.0), (10, 0.0), (17, 1.05), (24, 1.0)]))
    idle = {"Root": fan_root_idle(60, 1.2)}
    idle.update(ribs_keys(angles, [(0, 1.0), (30, 0.96), (60, 1.0)]))
    atk = {"Root": fan_root_attack()}
    atk.update(ribs_keys(angles, [(0, 1.0), (6, 0.9), (11, 1.04), (22, 1.0)]))
    insp = {"Root": fan_root_inspect()}
    insp.update(ribs_keys(angles, [(0, 1.0), (14, 0.0), (40, 0.0), (54, 1.0), (72, 1.0)]))
    return s, dict(Equip=(24, eq, False), Idle=(60, idle, True), Attack=(22, atk, False), Inspect=(72, insp, False))


def fan_uchiwa():
    s = Skin(meta("skin_fan_uchiwa", "Uchiwa de Paille", "Fan",
                  "Éventail rigide rond : rayons de bambou fendu qui partent du manche, feuille de paille tressée, "
                  "bordure roulée, manche rond."))
    s.material("bamboo", (0.7, 0.56, 0.32), 0.0, 0.55)
    s.material("straw", (0.86, 0.75, 0.48), 0.0, 0.9)
    s.material("rim", (0.42, 0.28, 0.14), 0.0, 0.7)
    C = (0, 0.95, 0)
    Rr = 0.62
    s.add(lathe([(0.0, -0.6), (0.045, -0.58), (0.05, 0.0), (0.04, C[1] - Rr + 0.05)], 14), "bamboo", name="Handle")
    pts = [(C[0] + Rr * math.cos(TAU * k / 40), C[1] + Rr * 0.92 * math.sin(TAU * k / 40)) for k in range(40)]
    s.add(slab(pts, 0.01), "straw")
    s.add(xf(torus(Rr, 0.014, 48, 6, axis="Z"), T(*C) @ S(1, 0.92, 1)), "rim")
    for k in range(17):
        a = math.radians(-80 + 160 * k / 16) + math.pi / 2
        end = (C[0] + Rr * 0.97 * math.cos(a), C[1] + Rr * 0.9 * math.sin(a), 0.008)
        s.add(sweep([(0, C[1] - Rr + 0.05, 0.008), end], 0.006, 4), "bamboo")
    for k in range(6):
        y = C[1] - Rr * 0.8 + k * Rr * 0.32
        hw = math.sqrt(max(0, Rr ** 2 - ((y - C[1]) / 0.92) ** 2)) * 0.97
        s.add(sweep([(-hw, y, -0.007), (hw, y, -0.007)], 0.004, 4), "rim")
    swing = [(0, (0, 0, 0), (0, 0, 0)), (6, (0.2, -0.1, 0.1), (0, 35, 40)), (11, (-0.2, 0.2, 0), (0, -30, -45)),
             (22, (0, 0, 0), (0, 0, 0))]
    return s, std_anims(fan_root_equip(), fan_root_idle(60, 1.5), swing, fan_root_inspect())


def fan_gunsen():
    s = Skin(meta("skin_fan_gunsen", "Gunsen de Fer", "Fan",
                  "Éventail de guerre en plaques de fer : 9 lames plates rivetées sans feuille, garde plus épaisse, "
                  "pivot à gros rivet carré."))
    s.material("iron", (0.18, 0.18, 0.2), 0.9, 0.42)
    s.material("rivet", (0.55, 0.55, 0.58), 1.0, 0.3)
    n = 9
    spread = 70
    angles = [spread - 2 * spread * i / (n - 1) for i in range(n)]
    for i, a in enumerate(angles):
        bn = f"Rib{i}"
        s.bone(bn, PIV)
        z = 0.025 * (i - 4) / 4
        plate_ = [(-0.03, PIV[1] - 0.05), (0.03, PIV[1] - 0.05), (0.075, PIV[1] + 0.6), (0.08, PIV[1] + 1.65),
                  (0.0, PIV[1] + 1.72), (-0.08, PIV[1] + 1.65), (-0.075, PIV[1] + 0.6)]
        s.add(rot_about_piv(slab(plate_, 0.016, "XY", z), a), "iron", bone=bn, name="Handle" if i == 4 else None)
        for k in range(3):
            s.add(rot_about_piv(sphere(0.014, (0, PIV[1] + 0.7 + 0.35 * k, z + 0.01), 6, 4), a), "rivet", bone=bn)
    s.add(xf(box(0.11, 0.11, 0.09), T(*PIV)), "rivet")
    eq = {"Root": fan_root_equip()}
    eq.update(ribs_keys(angles, [(0, 0.0), (9, 0.0), (15, 1.06), (24, 1.0)]))
    idle = {"Root": fan_root_idle(60, 0.8)}
    idle.update(ribs_keys(angles, [(0, 1.0), (60, 1.0)]))
    atk = {"Root": [(0, (0, 0, 0), (0, 0, 0)), (6, (0.2, -0.2, 0.2), (30, 20, 50)), (11, (-0.25, 0.3, -0.1), (-40, -15, -60)),
                    (22, (0, 0, 0), (0, 0, 0))]}
    atk.update(ribs_keys(angles, [(0, 1.0), (5, 0.6), (9, 1.0), (22, 1.0)]))
    insp = {"Root": fan_root_inspect()}
    insp.update(ribs_keys(angles, [(0, 1.0), (12, 0.0), (36, 0.0), (44, 1.06), (50, 1.0), (72, 1.0)]))
    return s, dict(Equip=(24, eq, False), Idle=(60, idle, True), Attack=(22, atk, False), Inspect=(72, insp, False))


def fan_gunbai():
    s = Skin(meta("skin_fan_gunbai", "Gunbai de Chêne", "Fan",
                  "Éventail de commandement rigide en forme de gourde : planche de chêne cerclée de fer, soleil peint, "
                  "long manche avec cordon."))
    s.material("oak", (0.5, 0.33, 0.18), 0.0, 0.5)
    s.material("iron", (0.14, 0.14, 0.15), 0.85, 0.45)
    s.material("sun", (0.75, 0.1, 0.08), 0.0, 0.6)
    s.material("cord", (0.85, 0.72, 0.3), 0.0, 0.8)
    s.add(lathe([(0.0, -0.62), (0.05, -0.6), (0.05, 0.75)], 12), "oak", name="Handle")
    s.add(lathe([(0.055, 0.25), (0.06, 0.3), (0.06, 0.4)], 12), "iron")
    out = []
    for k in range(60):
        a = TAU * k / 60
        sa = math.sin(a)
        out.append((0.55 * math.cos(a) * (1 + 0.45 * min(0.0, sa)), 1.25 + 0.62 * sa))
    s.add(slab(out, 0.04), "oak")
    s.add(sweep([(x, y, 0) for x, y in out] + [(out[0][0], out[0][1], 0)], 0.022, 6), "iron")
    s.add(xf(disc_ring(0.2, 0.0005, 0.044, 32, "XY"), T(0, 1.3, 0)), "sun")
    s.bone("Cord", (0, -0.62, 0))
    s.add(sweep([(0, -0.62, 0), (0.02, -0.75, -0.02), (0, -0.88, -0.04)], 0.01, 6), "cord", bone="Cord")
    s.add(lathe([(0.0, -0.84), (0.03, -0.88), (0.04, -1.0), (0.0, -1.01)], 10), "cord", bone="Cord")
    c_idle = osc(None, 60, 8, lambda t: (None, (12 * math.sin(TAU * t), 0, 6 * math.sin(TAU * t + 1))))
    wave = [(0, (0, 0, 0), (0, 0, 0)), (6, (0.15, -0.1, 0.15), (-25, 0, 40)), (12, (-0.15, 0.2, 0), (-25, 0, -45)),
            (22, (0, 0, 0), (0, 0, 0))]
    return s, std_anims(fan_root_equip(), fan_root_idle(), wave, fan_root_inspect(),
                        extra={"Idle": {"Cord": c_idle}, "Attack": {"Cord": [(0, None, (0, 0, 0)), (12, None, (30, 0, 20)), (22, None, (0, 0, 0))]}})


# ================================================================ SARBACANE (Blowgun) — origine main arrière

def blowgun_roseau():
    s = Skin(meta("skin_blowgun_roseau", "Roseau du Marais", "Blowgun",
                  "Long roseau fin à nœuds rapprochés, trois ligatures de ficelle, embout taillé en biseau."))
    s.material("reed", (0.66, 0.62, 0.38), 0.0, 0.55)
    s.material("node", (0.48, 0.44, 0.24), 0.0, 0.6)
    s.material("twine", (0.6, 0.5, 0.35), 0.0, 0.9)
    s.add(lathe([(0.03, Y0 - 0.05), (0.048, Y0 + 0.05), (0.044, Y1 - 0.1), (0.036, Y1)], 14), "reed", name="Handle")
    for k in range(8):
        y = Y0 + 0.2 + k * 0.42
        s.add(xf(torus(0.047, 0.006, 16, 5), T(0, y, 0)), "node")
    for yc in (Y0 + 0.35, Y0 + 1.6, Y1 - 0.4):
        for k in range(4):
            s.add(xf(torus(0.049, 0.006, 16, 5), T(0, yc + 0.014 * k, 0)), "twine")
    add_dart(s, "node", "twine")
    return s, std_anims(bg_equip(), bg_idle(amp=1.2), bg_attack(), bg_inspect(), extra={"Attack": {"Dart": dart_shot()}}, lens=(24, 60, 20, 72))


def blowgun_chene():
    s = Skin(meta("skin_blowgun_chene", "Fût de Chêne", "Blowgun",
                  "Tube de chêne tourné à huit pans, trois bagues sombres, embout conique, bouche légèrement évasée."))
    s.material("oak", (0.56, 0.38, 0.2), 0.0, 0.5)
    s.material("dark", (0.18, 0.11, 0.06), 0.0, 0.55)
    prof = [(0.03, Y0 - 0.12), (0.055, Y0 - 0.05), (0.068, Y0 + 0.1), (0.064, Y1 - 0.15), (0.075, Y1)]
    s.add(lathe(prof, 8, phase=math.pi / 8), "oak", name="Handle")
    for y in (Y0 + 0.3, 1.1, Y1 - 0.35):
        s.add(lathe([(0.074, y - 0.04), (0.08, y - 0.02), (0.08, y + 0.02), (0.074, y + 0.04)], 8, phase=math.pi / 8), "dark")
    add_dart(s, "dark", "oak")
    return s, std_anims(bg_equip(), bg_idle(), bg_attack(), bg_inspect(), extra={"Attack": {"Dart": dart_shot()}}, lens=(24, 60, 20, 72))


def blowgun_fer():
    s = Skin(meta("skin_blowgun_fer", "Tube de Fer", "Blowgun",
                  "Tuyau de fer martelé, rangées de rivets, prise gainée de cuir à l'arrière, bouche en pavillon."))
    s.material("iron", (0.26, 0.26, 0.28), 0.9, 0.4)
    s.material("rivet", (0.5, 0.5, 0.52), 1.0, 0.3)
    s.material("leather", (0.28, 0.15, 0.08), 0.0, 0.75)
    s.add(lathe([(0.035, Y0 - 0.06), (0.055, Y0), (0.055, Y1 - 0.15), (0.08, Y1)], 16), "iron", name="Handle")
    s.add(lathe([(0.062, Y0 + 0.05), (0.066, Y0 + 0.1), (0.066, Y0 + 0.75), (0.062, Y0 + 0.8)], 16), "leather")
    for k in range(4):
        y = Y0 + 1.1 + k * 0.45
        s.add(xf(torus(0.058, 0.01, 16, 5), T(0, y, 0)), "iron")
        for j in range(6):
            a = TAU * j / 6
            s.add(sphere(0.011, (0.062 * math.cos(a), y, 0.062 * math.sin(a)), 6, 4), "rivet")
    add_dart(s, "iron", "leather")
    return s, std_anims(bg_equip(), bg_idle(amp=0.8), bg_attack(), bg_inspect(), extra={"Attack": {"Dart": dart_shot()}}, lens=(24, 60, 20, 72))


def blowgun_pecheur():
    s = Skin(meta("skin_blowgun_pecheur", "Sarbacane du Pêcheur", "Blowgun",
                  "Bambou de pêcheur : embout en liège, ligne enroulée autour du tube et petit flotteur rouge et blanc qui pend."))
    s.material("bamboo", (0.72, 0.6, 0.32), 0.0, 0.5)
    s.material("cork", (0.68, 0.5, 0.32), 0.0, 0.9)
    s.material("line", (0.9, 0.9, 0.85), 0.0, 0.6)
    s.material("red", (0.8, 0.12, 0.1), 0.0, 0.4)
    s.material("white", (0.95, 0.95, 0.92), 0.0, 0.4)
    s.add(lathe([(0.06, Y0 + 0.1), (0.062, Y1 - 0.05), (0.058, Y1)], 16), "bamboo", name="Handle")
    for k in range(5):
        s.add(xf(torus(0.064, 0.007, 16, 5), T(0, Y0 + 0.5 + k * 0.6, 0)), "cork")
    s.add(lathe([(0.03, Y0 - 0.1), (0.055, Y0 - 0.05), (0.065, Y0 + 0.1), (0.06, Y0 + 0.14)], 14), "cork")
    coil = [(0.068 * math.cos(TAU * 5 * t), 0.9 + 0.35 * t, 0.068 * math.sin(TAU * 5 * t)) for t in [i / 80 for i in range(81)]]
    s.add(sweep(coil, 0.006, 4), "line")
    s.bone("Float", (0, 1.25, -0.06))
    s.add(sweep([(0, 1.25, -0.06), (0.02, 1.3, -0.3)], 0.004, 4), "line", bone="Float")
    top = [(0.045 * math.cos(math.pi / 2 * k / 4), 0.045 * math.sin(math.pi / 2 * k / 4)) for k in range(5)]
    s.add(xf(lathe(top, 12), T(0.02, 1.3, -0.33) @ R(-90, 0, 0)), "red", bone="Float")
    s.add(xf(lathe(top, 12), T(0.02, 1.3, -0.33) @ R(90, 0, 0)), "white", bone="Float")
    s.add(lathe([(0.004, 0.0), (0.004, 0.06)], 6), "line", bone="Float")
    add_dart(s, "bamboo", "white")
    f_idle = osc(None, 60, 8, lambda t: (None, (10 * math.sin(TAU * t), 0, 8 * math.sin(TAU * t + 1.3))))
    return s, std_anims(bg_equip(), bg_idle(), bg_attack(), bg_inspect(),
                        extra={"Idle": {"Float": f_idle}, "Attack": {"Dart": dart_shot(), "Float": [(0, None, (0, 0, 0)), (8, None, (25, 0, 0)), (20, None, (0, 0, 0))]},
                               "Inspect": {"Float": f_idle[:5] + [(72, None, (0, 0, 0))]}}, lens=(24, 60, 20, 72))


SKINS = [katana_bokken, katana_garnison, katana_nodachi, katana_naginata,
         ninja_kunai, ninja_bo, ninja_senban, ninja_tanto,
         fan_washi, fan_uchiwa, fan_gunsen, fan_gunbai,
         blowgun_roseau, blowgun_chene, blowgun_fer, blowgun_pecheur]
