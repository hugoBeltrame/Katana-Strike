# outfits_katana.py — OUTFIT-001 : 6 tenues de samouraï (classe Katana).
import math
from mathutils import Vector, Matrix
from ks_outfit_lib import *  # noqa
from ks_outfit_lib import _register, _mesh_from, _solidify, _fix_normals, _transform
from ks_garments import *  # noqa


def ashigaru():
    begin("outfit_katana_ashigaru", "Ashigaru", "Katana", "Commun")
    leather, dark, indigo, straw = "#7a5232", "#4b3220", "#2c3550", "#c9a86a"
    kimono_top(indigo, collar="#d8d0bc", sleeves="short")
    hakama("#3a3f52", flare=0.4)
    tabi("#e6e0d0", sandal=True)
    # plastron de cuir d'une pièce + dos
    plate_front("UpperTorso", "DoCuir", leather, -0.48, 0.3, width=0.95, pad=0.1, mat="Leather", thick=0.08, n=3.2)
    plate_front("UpperTorso", "DoCuirDos", leather, -0.48, 0.3, width=0.95, pad=0.1, mat="Leather", thick=0.08, n=3.2, back=True)
    for i in range(3):
        plate_front("UpperTorso", f"Couture{i}", dark, -0.4 + i * 0.25, -0.37 + i * 0.25, width=0.97, pad=0.13, mat="Leather", thick=0.06, n=3.2)
    for s in SIDES:
        _register(rbox((0.3, 1.18, 0.08), (sx(s) * 0.55, 0, 1.83), n=4), "UpperTorso", f"Bretelle{'R' if s > 0 else 'L'}", dark, "Leather")
    obi("#5d4a32", knot=dark, knot_side=0.45)
    kusazuri(leather, lace=None, panels=4, rows=1, mat="Leather", length=0.7)
    arm_guard(leather, mat="Leather", length=0.7)
    jingasa(straw, trim="#7a5a2c", mat="SmoothPlastic", width=1.1, peak=0.35)
    pouch("LowerTorso", "Sacoche", dark, (0.85, 0.35, -0.05), (0.32, 0.2, 0.3), flap=leather)
    return finish_outfit()


def hatamoto():
    begin("outfit_katana_hatamoto", "Hatamoto", "Katana", "Rare")
    blue, lace, white, black = "#22508f", "#e9e4d4", "#f1ede2", "#1d1e26"
    kimono_top("#1f2a44", collar=white, sleeves="short")
    hakama("#253252", flare=0.45)
    tabi(white, sandal=True)
    do_armor(blue, lace, rows=4, trim=None, mune=black)
    sode(blue, lace="#b23a3a", plates=3, mat="SmoothPlastic")
    kusazuri(blue, lace=lace, panels=5, rows=2, length=0.85)
    arm_guard("#1d2236", trim=None, mat="Fabric", plates=2, plate_color=black)
    hachimaki(white, plate="#9aa3ad", tails=True, tails_len=0.7)
    # sashimono : petite bannière dans le dos
    c = C("UpperTorso")
    horn("UpperTorso", "SashimonoMat", "#3b2a1a", (0.3, 0.75, 0.6), (0, 0, 1), 2.6, 0.04, 0.035, mat="Wood", sides=8)
    hanging_panel("UpperTorso", "Sashimono", white, 0.62, 0.76, 3.15, 0.6, 1.25, flare=0, curve=0.0, lean=0.0, yaw=0, flow=True,
                  segs_u=3, segs_v=5, thick=0.03)
    disc("UpperTorso", "SashimonoMon", blue, (0.62, 0.725, 2.55), 0.2, depth=0.02, mat="SmoothPlastic", facing=(0, -1, 0))
    return finish_outfit()


def akazonae():
    begin("outfit_katana_akazonae", "Akazonae", "Katana", "Épique")
    red, gold, black, lace = "#a3151c", "#d4a33b", "#1a1416", "#e7c46a"
    kimono_top("#2a1416", collar=gold, sleeves="short")
    hakama("#3a1518", flare=0.5)
    tabi("#e8e0cc", sandal=True, sole="#3a2a1a")
    do_armor(red, lace, rows=5, trim=gold, mune=black)
    sode(red, lace=gold, plates=5, trim=gold)
    kusazuri(red, lace=lace, panels=6, rows=3, trim=gold, length=0.95)
    haidate(red, lace=lace)
    suneate(black, cloth="#2a1416", trim=gold, splints=3)
    arm_guard(black, trim=gold, mat="Fabric", plates=3, plate_color=red)
    kabuto(red, shikoro=red, rows=3, crest=gold, crest_kind="crescent", trim=gold)
    return finish_outfit()


def shogun():
    begin("outfit_katana_shogun", "Shōgun d'or", "Katana", "Légendaire")
    black, gold, purple, lace = "#141217", "#e2b53f", "#3b1f4f", "#c99a2e"
    kimono_top("#1c1622", collar=gold, sleeves="short")
    hakama(purple, flare=0.55)
    tabi("#ede6d2", sandal=True, sole="#2a1d10")
    do_armor(black, lace, rows=5, trim=gold, mune=gold)
    disc("UpperTorso", "MonPoitrine", gold, (0, -0.73, 0.8), 0.22, depth=0.04, mat="Foil")
    sode(black, lace=gold, plates=5, trim=gold, width=1.1)
    kusazuri(black, lace=lace, panels=7, rows=3, trim=gold, length=1.0)
    haidate(black, lace=gold)
    suneate(gold, cloth="#1c1622", trim=purple, splints=3)
    arm_guard(black, trim=gold, mat="Fabric", plates=3, plate_color=gold)
    kabuto(black, shikoro=black, rows=4, crest=gold, crest_kind="kuwagata", trim=gold, horns_len=1.35, finial=gold)
    disc("Head", "Soleil", gold, (0, -0.79, C("Head").z + 0.55), 0.2, depth=0.05, mat="Foil")
    menpo(gold, kind="half", accent="#e9e6dc")
    # jinbaori : surcot sans manches dans le dos, mon doré
    cape("UpperTorso", "Jinbaori", purple, 1.82, 1.9, 2.25, back_y=0.66, flare=0.25, curve=0.18, lean=0.18, wave=0.02)
    disc("UpperTorso", "JinbaoriMon", gold, (0, 0.82, 1.0), 0.3, depth=0.03, mat="Foil", facing=(0, 1, 0))
    return finish_outfit()


def oni():
    begin("outfit_katana_oni", "Oni", "Katana", "Mythique")
    black, red, glow, iron = "#121013", "#6b0f14", "#ff2a1f", "#2b2a30"
    kimono_top("#0d0c0f", collar=red, sleeves="short")
    hakama("#1a1214", flare=0.55)
    tabi("#1b1a1f", sandal=True, sole="#0e0d10")
    do_armor(black, red, rows=5, trim=iron, mune=iron)
    # coutures lumineuses
    for i in range(3):
        plate_front("UpperTorso", f"Fissure{i}", glow, -0.36 + i * 0.24, -0.345 + i * 0.24, width=0.5 - i * 0.1, pad=0.2, mat="Neon", thick=0.03)
    disc("UpperTorso", "Coeur", glow, (0, -0.74, 1.2), 0.12, depth=0.03, mat="Neon")
    sode(black, lace=red, plates=5, trim=glow, width=1.1, flare=1.3, spikes=2, spike_color=iron)
    kusazuri(black, lace=red, panels=7, rows=3, trim=glow, length=1.0)
    haidate(black, lace=red)
    suneate(iron, cloth="#0d0c0f", trim=red, splints=3)
    arm_guard(black, trim=glow, mat="Fabric", plates=3, plate_color=iron)
    for s in SIDES:
        c = C(side_name(s, "LowerArm"))
        for k in range(3):
            horn(side_name(s, "LowerArm"), f"Epine{k}", iron, (c.x + sx(s) * 0.45, c.y + 0.1, c.z - 0.25 + k * 0.22), (sx(s), 0.4, 0.3), 0.3, 0.06, 0.006, mat="Metal", sides=6)
    kabuto(black, shikoro=black, rows=4, trim=red, crest_kind=None, fuki=True)
    for s in SIDES:
        ox = sx(s)
        horn("Head", f"Corne{'R' if s > 0 else 'L'}", "#d8cfc0", (ox * 0.42, -0.25, C("Head").z + 0.62), (ox * 0.8, 0.1, 1.0), 0.95, 0.12, 0.012,
             curl=(ox * 0.1, 0.25, 0.15), mat="SmoothPlastic", sides=12)
    menpo(red, kind="oni", accent="#e8e2d6", teeth="#efe8d8", eyes=glow)
    cape("UpperTorso", "CapeLambeaux", "#0b0a0c", 1.78, 1.8, 2.4, back_y=0.66, flare=0.55, curve=0.2, lean=0.25, wave=0.06, tatter=0.35)
    for i in range(3):
        hanging_panel("UpperTorso", f"Ofuda{i}", "#e9dfc5", -0.55 + i * 0.55, -0.78, 0.55 - 0.05 * (i % 2), 0.16, 0.45, flare=0, curve=0,
                      lean=-0.05, segs_u=1, segs_v=3, thick=0.012)
    return finish_outfit()


def amaterasu():
    begin("outfit_katana_amaterasu", "Amaterasu", "Katana", "Divin")
    pearl, gold, sun, cream, rose = "#f4f1ea", "#e6be55", "#ffcf4a", "#fffaf0", "#f2d9c4"
    kimono_top(cream, collar=gold, sleeves="short")
    hakama(pearl, flare=0.65, pleat_color=gold)
    tabi(cream, sandal=True, sole=gold)
    do_armor(pearl, gold, rows=5, trim=gold, mune=gold)
    disc("UpperTorso", "DisqueSolaire", sun, (0, -0.75, 0.85), 0.26, depth=0.04, mat="Neon")
    disc("UpperTorso", "DisqueBord", gold, (0, -0.74, 0.85), 0.31, depth=0.04, mat="Foil", ring=0.04)
    sode(pearl, lace=gold, plates=5, trim=gold, width=1.15, flare=1.2)
    kusazuri(pearl, lace=gold, panels=8, rows=3, trim=gold, length=1.05)
    haidate(pearl, lace=gold)
    suneate(gold, cloth=cream, trim=pearl, splints=3)
    arm_guard(pearl, trim=gold, mat="SmoothPlastic", plates=3, plate_color=gold)
    kabuto(pearl, shikoro=pearl, rows=4, crest=gold, crest_kind="kuwagata", trim=gold, horns_len=1.2, finial=sun)
    disc("Head", "Maedate", sun, (0, -0.8, C("Head").z + 0.6), 0.2, depth=0.05, mat="Neon")
    # halo solaire derrière la tête (rattaché à la tête)
    halo_rays("Head", "Halo", sun, (0, 0.95, C("Head").z + 0.25), 0.95, rays=16, ray_len=0.4, facing=(0, 1, 0))
    # rubans célestes qui flottent depuis les épaules
    for s in SIDES:
        ox = sx(s)
        ribbon("UpperTorso", f"Hagoromo{'R' if s > 0 else 'L'}", rose, [(ox * 0.85, 0.55, 1.78), (ox * 1.25, 0.8, 1.1), (ox * 1.35, 0.95, 0.2),
                                                                        (ox * 1.3, 1.1, -0.9)], width=0.26, normal=(0, 1, 0), thick=0.03, taper=0.2)
    cape("UpperTorso", "Manteau", cream, 1.8, 1.85, 2.4, back_y=0.66, flare=0.35, curve=0.2, lean=0.2, wave=0.03)
    disc("UpperTorso", "ManteauSoleil", gold, (0, 0.85, 1.0), 0.32, depth=0.03, mat="Foil", facing=(0, 1, 0))
    return finish_outfit()


ALL = [ashigaru, hatamoto, akazonae, shogun, oni, amaterasu]
