# outfits_blowgun.py — OUTFIT-001 : 6 tenues de chasseur à la sarbacane (classe Blowgun).
import math
from mathutils import Vector, Matrix
from ks_outfit_lib import *  # noqa
from ks_outfit_lib import _register, _mesh_from, _solidify, _fix_normals, _transform
from ks_garments import *  # noqa


def mino(color, length=1.1, rows=2, part="UpperTorso"):
    """Cape de paille (mino) : franges de paille sur les épaules et le dos."""
    for r in range(rows):
        for k in range(7):
            ang = math.pi * (-0.15 + 1.3 * k / 6)  # du côté droit au côté gauche en passant par le dos
            x = -math.cos(ang) * 1.12
            y = math.sin(ang) * 0.72 + 0.04
            hanging_panel(part, f"Mino{r}_{k}", darker(color, 1.0 - 0.12 * r), x, y, 1.84 - r * 0.42, 0.62, length - 0.25 * r,
                          yaw=-math.degrees(ang) - 90 + 180, flare=0.35, curve=-0.05, segs_u=3, segs_v=3, thick=0.05, notch=0.12)


def quiver(color, darts, pos=(-0.55, 0.78, 1.0), tilt=25):
    """Carquois de fléchettes dans le dos (UpperTorso)."""
    p = Vector(pos)
    m = about(p, Matrix.Rotation(math.radians(tilt), 4, "Y"))
    obj = lathe([(0.17, -0.55), (0.19, -0.5), (0.19, 0.45), (0.21, 0.5), (0.2, 0.55)], tuple(p), segs=16)
    place(obj, m)
    _register(obj, "UpperTorso", "Carquois", color, "Leather")
    for k in range(4):
        q = p + Vector(((k % 2 - 0.5) * 0.12, (k // 2 - 0.5) * 0.12, 0.55))
        o2 = tube([tuple(q), tuple(q + Vector((0, 0, 0.35)))], 0.018, sides=6)
        place(o2, m)
        _register(o2, "UpperTorso", f"Flechette{k}", "#b9a37a", "Wood")
        o3 = leaf("UpperTorso", f"Empenne{k}", darts, tuple(q + Vector((0, 0, 0.28))), (0, 0, 1), 0.16, 0.08, normal=(1, 0, 0), thick=0.01)
        place(o3, m)


def straw_belt_gourd(color="#c28a3a"):
    _register(lathe([(0.001, -0.22), (0.14, -0.18), (0.16, -0.08), (0.09, 0.02), (0.11, 0.1), (0.07, 0.19), (0.05, 0.24), (0.001, 0.25)],
                    (0.9, -0.2, -0.25), segs=14), "LowerTorso", "Gourde", color, "SmoothPlastic")


def chasseur():
    begin("outfit_blowgun_chasseur", "Chasseur des marais", "Blowgun", "Commun")
    moss, brown, straw, wrap = "#4f5a3a", "#5d4630", "#b99b5b", "#8a7d62"
    kimono_top(moss, collar="#3a4029", sleeves="short")
    pants("#3f4630", shin="wrap", wrap_color=wrap)
    tabi("#3a3026", sandal=True)
    obi(brown, knot=brown, knot_side=0.4)
    jingasa(straw, trim="#6d5a30", width=1.35, peak=0.25)
    mino(straw, length=0.95, rows=1)
    straw_belt_gourd()
    quiver(brown, "#7a8f4c")
    arm_guard(brown, mat="Leather", length=0.55)
    return finish_outfit()


def herboriste():
    begin("outfit_blowgun_herboriste", "Herboriste", "Blowgun", "Rare")
    teal, apron, leather, leafc, glass = "#2f5d5a", "#d8cfae", "#6b4a2e", "#5c9a3c", "#8fd7c9"
    kimono_top(teal, collar="#e9e2c7", sleeves="long", sleeve_len=0.6)
    pants("#2a3b3a", shin="wrap", wrap_color="#a99d7b")
    tabi("#2a2620", sandal=True)
    obi(leather, knot=leather, knot_side=0.0)
    # tablier
    hanging_panel("LowerTorso", "Tablier", apron, 0, -0.66, 0.2, 1.6, 1.45, flare=0.1, curve=0.06, lean=-0.04, segs_u=4, segs_v=5, thick=0.03)
    plate_front("UpperTorso", "Bavette", apron, -0.5, 0.15, width=0.55, pad=0.07, mat="Fabric", thick=0.03)
    # sacoches de plantes
    for i, (x, y) in enumerate(((-1.0, -0.15), (1.0, -0.15), (0.0, 0.7))):
        pouch("LowerTorso", f"Sacoche{i}", leather, (x * 1.0, y, -0.12), (0.34 if i < 2 else 0.5, 0.24, 0.34), flap=darker(leather, 0.8))
        for k in range(3):
            leaf("LowerTorso", f"Feuille{i}_{k}", leafc, (x + (k - 1) * 0.08, y, 0.06), ((k - 1) * 0.4, 0.1, 1), 0.3, 0.12,
                 normal=(0, -1, 0), thick=0.015)
    # fioles
    for k in range(3):
        _register(lathe([(0.001, -0.1), (0.06, -0.09), (0.065, 0.02), (0.03, 0.06), (0.03, 0.12), (0.001, 0.12)],
                        (-0.55 + k * 0.18, -0.72, 0.85), segs=10), "UpperTorso", f"Fiole{k}", glass, "Glass", transp=0.3)
    sash_cross(leather)
    # chapeau à feuilles
    jingasa("#8c7a4a", trim="#5a4a2a", width=1.0, peak=0.5)
    for k in range(4):
        a = math.radians(40 + k * 35)
        leaf("Head", f"FeuilleChapeau{k}", leafc, (math.cos(a) * 0.4, math.sin(a) * 0.4, C("Head").z + 0.62), (math.cos(a), math.sin(a), 0.5), 0.45, 0.16,
             normal=(0, 0, 1), thick=0.015)
    return finish_outfit()


def vipere():
    begin("outfit_blowgun_vipere", "Vipère de jade", "Blowgun", "Épique")
    jade, black, gold, scale = "#1f8a5c", "#121614", "#c9a646", "#2bb07a"
    kimono_top(black, collar=jade, sleeves="long", sleeve_len=0.7)
    hakama("#163a2a", flare=0.35)
    tabi(black)
    obi(jade, knot=gold, knot_side=0.45)
    # écailles d'épaule (plaques en rangs)
    sode(jade, plates=4, trim=gold, width=0.95, mat="SmoothPlastic")
    for i in range(4):
        plate_front("UpperTorso", f"Ecaille{i}", scale if i % 2 else jade, 0.05 + i * 0.1, 0.17 + i * 0.1, width=0.8 - i * 0.12, pad=0.09 + 0.01 * i,
                    mat="SmoothPlastic", thick=0.05, n=2.6)
    # capuche de serpent (cobra) et masque de jade
    c = C("Head")
    hood(black, mask=jade, open_face=0.55)
    # capuchon de cobra : coquille évasée derrière la tête, les côtés reviennent vers l'avant
    def hood_f(u, v):
        w = 0.75 + 0.55 * math.sin(math.pi * min(v * 1.15, 1.0))
        x = (u - 0.5) * 2.0 * w
        y = 0.5 - 0.62 * (2 * u - 1) ** 2 + 0.1 * v
        return (x, y, c.z - 0.55 + 1.3 * v)
    _register(surface(hood_f, 10, 8, thick=0.05), "Head", "CapuchonCobra", jade, "SmoothPlastic")
    def stripe_f(u, v):
        w = 0.22 * math.sin(math.pi * min(v * 1.1, 1.0)) + 0.04
        return ((u - 0.5) * 2.0 * w, 0.565 + 0.1 * v, c.z - 0.45 + 1.15 * v)
    _register(surface(stripe_f, 2, 8, thick=0.03), "Head", "CapuchonMotif", black, "SmoothPlastic")
    for s in SIDES:
        horn("Head", f"Croc{'R' if s > 0 else 'L'}", "#f1ece0", (sx(s) * 0.16, -0.7, c.z - 0.25), (0, -0.2, -1), 0.22, 0.04, 0.004, mat="SmoothPlastic", sides=6)
        leaf("Head", f"OeilSerpent{'R' if s > 0 else 'L'}", gold, (sx(s) * 0.12, -0.69, c.z + 0.05), (sx(s), 0, 0.2), 0.2, 0.08, normal=(0, -1, 0), mat="Neon", thick=0.015)
    arm_guard(black, trim=gold, mat="Leather", plates=2, plate_color=jade)
    quiver(black, jade, tilt=-25, pos=(0.55, 0.78, 1.0))
    # serpent enroulé sur l'avant-bras gauche
    la = C("LeftLowerArm")
    pts = [(la.x + 0.58 * math.cos(t), 0.58 * math.sin(t), la.z - 0.4 + 0.12 * t) for t in [i * 0.5 for i in range(14)]]
    _register(tube(pts, [0.07 - 0.003 * i for i in range(14)], sides=8), "LeftLowerArm", "Serpent", jade, "SmoothPlastic")
    return finish_outfit()


def mamushi():
    begin("outfit_blowgun_mamushi", "Mamushi", "Blowgun", "Légendaire")
    copper, bronze, dark, gold, olive = "#a8662f", "#6e4422", "#1c1612", "#e0b04a", "#5a5a2a"
    kimono_top(dark, collar=copper, sleeves="long", sleeve_len=0.7)
    hakama("#2c2014", flare=0.4)
    tabi(dark)
    obi(copper, knot=gold, knot_side=0.45)
    # armure d'écailles : rangées de plaques en quinconce
    for i in range(6):
        plate_front("UpperTorso", f"Ecailles{i}", copper if i % 2 == 0 else bronze, -0.45 + i * 0.15, -0.3 + i * 0.15, width=0.98, pad=0.1 + 0.008 * (6 - i),
                    mat="Metal", thick=0.05, n=3.2)
        plate_front("UpperTorso", f"EcaillesDos{i}", copper if i % 2 == 0 else bronze, -0.45 + i * 0.15, -0.3 + i * 0.15, width=0.98,
                    pad=0.1 + 0.008 * (6 - i), mat="Metal", thick=0.05, n=3.2, back=True)
    sode(copper, plates=5, trim=gold, width=1.0, mat="Metal")
    kusazuri(bronze, panels=6, rows=2, lace=gold, length=0.85, mat="Metal")
    suneate(copper, cloth=dark, trim=gold, splints=2)
    arm_guard(dark, trim=gold, mat="Leather", plates=3, plate_color=copper)
    # casque tête de vipère
    c = C("Head")
    obj = lathe([(0.66, c.z + 0.15), (0.69, c.z + 0.3), (0.62, c.z + 0.55), (0.4, c.z + 0.75), (0.001, c.z + 0.82)], (0, 0, 0), segs=24)
    _register(obj, "Head", "CasqueVipere", copper, "Metal")
    snout = loft([{"z": 0, "a": 0.4, "b": 0.16, "n": 2.4}, {"z": 0.4, "a": 0.32, "b": 0.12, "n": 2.4}, {"z": 0.62, "a": 0.12, "b": 0.06, "n": 2.0}],
                 segs=14, cap_bottom=True, cap_top=True)
    place(snout, Matrix.Translation(Vector((0, -0.45, c.z + 0.62))) @ rot_x(80))
    _register(snout, "Head", "Museau", copper, "Metal")
    for s in SIDES:
        horn("Head", f"Crochet{'R' if s > 0 else 'L'}", "#f4efe3", (sx(s) * 0.22, -0.95, c.z + 0.5), (0, -0.25, -1), 0.4, 0.05, 0.004, curl=(0, 0.1, 0), mat="SmoothPlastic", sides=6)
        leaf("Head", f"Oeil{'R' if s > 0 else 'L'}", gold, (sx(s) * 0.3, -0.62, c.z + 0.72), (sx(s), -0.3, 0.1), 0.2, 0.09, normal=(sx(s), -0.5, 0.4), mat="Neon", thick=0.02)
    menpo(bronze, kind="half")
    quiver(bronze, gold, tilt=25)
    # queue de serpent qui pend dans le dos
    _register(tube([(0.2, 0.62, 1.7), (0.5, 0.85, 1.1), (0.1, 0.9, 0.4), (-0.35, 0.8, -0.1)], [0.14, 0.12, 0.08, 0.02], sides=10), "UpperTorso", "QueueVipere", olive, "SmoothPlastic")
    return finish_outfit()


def jorogumo():
    begin("outfit_blowgun_jorogumo", "Jorōgumo", "Blowgun", "Mythique")
    black, gold, purple, glow, silk = "#141018", "#d5a93e", "#4a1f63", "#c45bff", "#e9e1f0"
    kimono_top(purple, collar=gold, sleeves="wide", sleeve_flare=0.1)
    hakama(black, flare=0.5)
    tabi(black)
    obi(gold, back_bow=True, bow_color=black, knot=gold, tails=0)
    # abdomen d'araignée dans le dos
    _register(lathe([(0.001, -0.55), (0.35, -0.48), (0.5, -0.2), (0.52, 0.15), (0.38, 0.45), (0.001, 0.55)], (0, 1.05, 1.15), segs=20,
                    rot=rot_x(70)), "UpperTorso", "Abdomen", black, "SmoothPlastic")
    for k in range(3):
        disc("UpperTorso", f"Marque{k}", gold, (0, 1.55 - k * 0.05, 1.45 - k * 0.32), 0.12 - k * 0.025, depth=0.03, facing=(0, 0.6, 0.8), mat="Foil")
    # 8 pattes dorsales articulées
    for s in SIDES:
        ox = sx(s)
        for k in range(4):
            base = Vector((ox * 0.35, 0.7, 1.55 - k * 0.22))
            spread = math.radians(-30 + k * 22)
            knee = base + Vector((ox * 1.0 * math.cos(spread), 0.55, 0.8 * math.cos(spread) + 0.2 - k * 0.15))
            foot = knee + Vector((ox * 0.7, 0.25, -1.4 + k * 0.1))
            pts = [base, base.lerp(knee, 0.5) + Vector((0, 0, 0.1)), knee, knee.lerp(foot, 0.5), foot]
            _register(tube(pts, [0.07, 0.06, 0.05, 0.035, 0.01], sides=8), "UpperTorso", f"Patte{'R' if s > 0 else 'L'}{k}",
                      black if k % 2 == 0 else "#2a1d33", "SmoothPlastic")
            _register(lathe([(0.001, -0.07), (0.075, 0), (0.001, 0.07)], tuple(knee), segs=10), "UpperTorso", f"Genou{'R' if s > 0 else 'L'}{k}", gold, "Foil")
    # yeux d'araignée lumineux sur un demi-masque
    c = C("Head")
    menpo(black, kind="half")
    for i, (x, z, r) in enumerate(((-0.12, 0.22, 0.06), (0.12, 0.22, 0.06), (-0.3, 0.3, 0.045), (0.3, 0.3, 0.045), (-0.06, 0.36, 0.035), (0.06, 0.36, 0.035))):
        stud("Head", f"OeilAraignee{i}", glow, (x, -0.64, c.z + z), r=r, depth=0.04, mat="Neon")
    # coiffe à épingles dorées
    sleeve("Head", "Chignon", black, "SmoothPlastic", z0=0.38, z1=0.62, pad=-0.1, n=2.0, thick=0.15)
    for s in SIDES:
        horn("Head", f"Kanzashi{'R' if s > 0 else 'L'}", gold, (sx(s) * 0.15, 0.1, c.z + 0.62), (sx(s), 0.1, 0.6), 0.6, 0.03, 0.01, mat="Foil", sides=6)
    # fils de soie
    for k in range(3):
        ribbon("UpperTorso", f"Soie{k}", silk, [((k - 1) * 0.5, 0.6, 1.6), ((k - 1) * 0.7, 0.9, 0.6), ((k - 1) * 0.8, 1.0, -0.8)], width=0.04,
               thick=0.01, normal=(0, 1, 0), transp=0.3)
    arm_guard(black, trim=gold, mat="SmoothPlastic", plates=2, plate_color=purple)
    return finish_outfit()


def inari():
    begin("outfit_blowgun_inari", "Inari", "Blowgun", "Divin")
    white, gold, vermil, cream, straw = "#f8f6f0", "#e3b84f", "#d6452f", "#fff8e8", "#e3cf8e"
    kimono_top(white, collar=vermil, sleeves="wide", sleeve_flare=0.15)
    hakama(white, flare=0.6, pleat_color=gold)
    tabi(cream, sandal=True, sole=gold)
    obi(gold, knot=vermil, knot_side=0.0)
    fox_ears(white, vermil, size=0.48)
    fox_mask(white, vermil, accent=gold)
    # shimenawa : corde de paille tressée en travers du torse + shide (papiers en zigzag)
    pts = [(-1.05, -0.62, 1.75), (-0.5, -0.7, 1.35), (0.2, -0.72, 0.95), (0.95, -0.66, 0.55)]
    _register(tube(pts, 0.09, sides=10), "UpperTorso", "Shimenawa", straw, "Fabric")
    _register(tube([(p[0], -p[1], p[2]) for p in pts], 0.09, sides=10), "UpperTorso", "ShimenawaDos", straw, "Fabric")
    for k in range(3):
        p = Vector(pts[0]).lerp(Vector(pts[-1]), 0.25 + 0.25 * k)
        obj = surface(lambda u, v, p=p: (p.x + (u - 0.5) * 0.14 + 0.08 * (1 if int(v * 4) % 2 else -1) * 0.5, p.y - 0.06, p.z - 0.05 - 0.45 * v), 1, 4, thick=0.01)
        _register(obj, "UpperTorso", f"Shide{k}", white, "SmoothPlastic", smooth=0)
    # joyau et clé (attributs des renards d'Inari)
    _register(lathe([(0.001, -0.14), (0.12, -0.08), (0.14, 0.02), (0.07, 0.12), (0.001, 0.18)], (0.6, -0.72, 0.42), segs=16), "UpperTorso", "Hoshi", gold, "Neon")
    # deux queues de renard blanches à pointe dorée
    for s in SIDES:
        ox = sx(s)
        tail("LowerTorso", f"Queue{'R' if s > 0 else 'L'}", white, (ox * 0.25, 0.62, -0.05),
             [(0, 0, 0), (ox * 0.3, 0.45, -0.15), (ox * 0.7, 0.85, 0.1), (ox * 0.95, 1.05, 0.6), (ox * 1.05, 1.0, 1.15), (ox * 0.95, 0.9, 1.5)],
             0.32, 0.05, tip=gold, tip_len=0.3)
    # halo doré
    halo_rays("Head", "Halo", gold, (0, 0.95, C("Head").z + 0.3), 0.9, rays=9, ray_len=0.3, facing=(0, 1, 0))
    quiver(white, gold, tilt=-25, pos=(0.55, 0.78, 1.0))
    arm_guard(white, trim=gold, mat="SmoothPlastic", plates=2, plate_color=gold)
    return finish_outfit()


ALL = [chasseur, herboriste, vipere, mamushi, jorogumo, inari]
