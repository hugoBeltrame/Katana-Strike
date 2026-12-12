# ks_garments.py — OUTFIT-001 : vêtements et armures composés à partir de ks_outfit_lib (repère Blender, droite = -X).
import math
from mathutils import Vector, Matrix
from ks_outfit_lib import *  # noqa
from ks_outfit_lib import _register, _mesh_from, _solidify, _fix_normals, _transform

SIDES = (1, -1)

# ---------------------------------------------------------------------------
# Base textile
# ---------------------------------------------------------------------------
def kimono_top(color, collar=None, sleeve_color=None, sleeves="short", sleeve_flare=0.0, sleeve_len=1.0, belt=None, mat="Fabric"):
    """Haut de kimono : torse + col croisé + manches (short = jusqu'au coude, long = jusqu'au poignet, wide = manches larges)."""
    sleeve("UpperTorso", "Kimono", color, mat, z0=-0.5, z1=0.5, pad=0.05, n=3.4)
    if collar:
        # col croisé (eri) : deux bandes en diagonale sur la poitrine
        for s in SIDES:
            x0 = sx(s) * 0.45
            ribbon("UpperTorso", f"Eri{'R' if s > 0 else 'L'}", collar,
                   [(x0, -0.585, 1.80), (x0 * 0.5, -0.59, 1.35), (-x0 * 0.35, -0.595, 0.85)],
                   width=0.2, thick=0.03, flow=False, taper=0.0)
        sleeve("UpperTorso", "EriBack", collar, "Fabric", z0=0.42, z1=0.5, pad=0.1, n=3.0, thick=0.03)
    sc = sleeve_color or color
    for s in SIDES:
        ua = side_name(s, "UpperArm")
        if sleeves == "wide":
            sleeve(ua, "Sode", sc, mat, z0=-0.55, z1=0.5, pad=0.08, flare=0.25 + sleeve_flare, flare_y=0.5 + sleeve_flare, n=3.0)
            sleeve(side_name(s, "LowerArm"), "Sleeve", sc, mat, z0=-0.1, z1=0.5, pad=0.05, flare=0.3, n=3.0)
        else:
            sleeve(ua, "Sleeve", sc, mat, z0=-0.5, z1=0.5, pad=0.05, flare=0.12 + sleeve_flare, n=3.2)
            if sleeves == "long":
                sleeve(side_name(s, "LowerArm"), "Sleeve", sc, mat, z0=-0.5 + (1 - sleeve_len), z1=0.5, pad=0.05, flare=0.15, n=3.2)
    if belt:
        obi(belt)

def obi(color, knot=None, knot_side=0.0, width=0.75, mat="Fabric", back_bow=False, bow_color=None, tails=0):
    """Ceinture (obi) sur LowerTorso + haut des jambes ; nœud devant ou grand nœud dans le dos."""
    sleeve("LowerTorso", "Obi", color, mat, z0=-0.5, z1=0.5 + 0.25 * width, pad=0.1, n=3.6, thick=0.05)
    sleeve("UpperTorso", "ObiHaut", color, mat, z0=-0.5, z1=-0.5 + 0.12 * width, pad=0.1, n=3.6, thick=0.05)
    kc = knot or color
    if knot_side is not None and not back_bow:
        x = sx(1) * knot_side
        _register(rbox((0.32, 0.14, 0.24), (x, -0.66, 0.02), n=4), "LowerTorso", "Musubi", kc, mat)
        for i, a in enumerate((-12, 14)):
            hanging_panel("LowerTorso", f"ObiTail{i}", kc, x + (i - 0.5) * 0.16, -0.67, -0.04, 0.13, 0.5, yaw=0,
                          flare=0.1, curve=0.0, lean=-0.06, segs_u=2, segs_v=4, thick=0.035)
    if back_bow:
        bc = bow_color or kc
        _register(rbox((0.7, 0.26, 0.44), (0, 0.72, 0.12), n=4), "LowerTorso", "Taiko", bc, mat)
        _register(rbox((0.2, 0.2, 0.32), (0, 0.66, 0.1), n=4), "LowerTorso", "TaikoNoeud", kc, mat)
        for i in range(tails):
            hanging_panel("LowerTorso", f"Darari{i}", bc, (i - (tails - 1) / 2) * 0.42, 0.78, -0.02, 0.38, 1.6,
                          flare=0.05, curve=0.03, lean=0.12, segs_u=3, segs_v=8, thick=0.04)

_LAST = {"obj": None}

def _last():
    import bpy
    return bpy.context.scene.collection.objects[-1]

def hakama(color, flare=0.55, mat="Fabric", pleat_color=None):
    """Hakama : pantalon large plissé (cuisses + tibias, très évasé en bas)."""
    for s in SIDES:
        sleeve(side_name(s, "UpperLeg"), "Hakama", color, mat, z0=-0.5, z1=0.5, pad=0.1, flare=0.25, n=3.0)
        sleeve(side_name(s, "LowerLeg"), "Hakama", color, mat, z0=-0.42, z1=0.5, pad=0.2, flare=flare, n=2.8)
    if pleat_color:
        hanging_panel("LowerTorso", "Koshiita", pleat_color, 0, 0.62, 0.22, 0.9, 0.42, flare=0.0, curve=0.06, flow=False,
                      segs_u=3, segs_v=2, thick=0.06)

def pants(color, mat="Fabric", shin="wrap", wrap_color=None, flare=0.12):
    """Pantalon serré + bandes aux tibias (kyahan)."""
    for s in SIDES:
        sleeve(side_name(s, "UpperLeg"), "Pantalon", color, mat, z0=-0.5, z1=0.5, pad=0.06, flare=flare, n=3.0)
        if shin == "wrap":
            sleeve(side_name(s, "LowerLeg"), "Kyahan", wrap_color or color, mat, z0=-0.45, z1=0.5, pad=0.05, n=3.0)
            for i in range(4):
                band(side_name(s, "LowerLeg"), f"Lien{i}", (wrap_color and darker(wrap_color, 0.7)) or darker(color, 0.7),
                     0.3 - i * 0.22, h=0.05, pad=0.08)
        elif shin == "pant":
            sleeve(side_name(s, "LowerLeg"), "Pantalon", color, mat, z0=-0.45, z1=0.5, pad=0.07, flare=0.1, n=3.0)

def tabi(color, sole=None, mat="Fabric", sandal=False):
    for s in SIDES:
        sleeve(side_name(s, "Foot"), "Tabi", color, mat, z0=-0.45, z1=0.6, pad=0.04, n=3.6, thick=0.04)
        if sandal:
            c = C(side_name(s, "Foot"))
            _register(rbox((0.95, 1.12, 0.08), (c.x, c.y - 0.04, c.z - 0.17), n=5), side_name(s, "Foot"), "Zori", sole or "#b8955a", "Wood")

def darker(c, k):
    if isinstance(c, str):
        c = rgb(c)
    return tuple(max(0, min(255, int(v * k))) for v in c)

def lighter(c, k):
    if isinstance(c, str):
        c = rgb(c)
    return tuple(max(0, min(255, int(v + (255 - v) * k))) for v in c)

def hand_wraps(color, mat="Fabric"):
    for s in SIDES:
        sleeve(side_name(s, "Hand"), "Bande", color, mat, z0=-0.1, z1=0.5, pad=0.03, n=3.6, thick=0.03)

def arm_guard(color, trim=None, mat="Leather", plates=0, plate_color=None, length=0.8):
    """Protège-avant-bras (brassard) avec plaques optionnelles."""
    for s in SIDES:
        la = side_name(s, "LowerArm")
        sleeve(la, "Brassard", color, mat, z0=-0.5, z1=-0.5 + length, pad=0.06, flare=-0.06, n=3.0)
        if trim:
            band(la, "BrassardBord", trim, -0.47, h=0.06, pad=0.1, mat="Metal")
            band(la, "BrassardBordHaut", trim, -0.5 + length - 0.03, h=0.05, pad=0.1, mat="Metal")
        c = C(la)
        for i in range(plates):
            z = c.z + 0.28 - i * 0.24
            plate_front(la, f"Kote{i}", plate_color or trim or color, (z - c.z - 0.09) / 1.05, (z - c.z + 0.09) / 1.05,
                        width=0.55, pad=0.13, mat="Metal", thick=0.04)

# ---------------------------------------------------------------------------
# Armure de samouraï
# ---------------------------------------------------------------------------
def do_armor(color, lace, rows=4, trim=None, mat="SmoothPlastic", back=True, mune=None, plate_w=1.0):
    """Dô : lames horizontales devant (et dans le dos), laçage entre les lames, plaque de poitrine (mune-ita)."""
    for i in range(rows):
        z0 = -0.48 + i * (0.72 / rows)
        z1 = z0 + 0.72 / rows - 0.015
        plate_front("UpperTorso", f"Do{i}", color, z0, z1, width=0.98 * plate_w, pad=0.1 + 0.012 * (rows - i), mat=mat, thick=0.07, n=3.3)
        if back:
            plate_front("UpperTorso", f"DoDos{i}", color, z0, z1, width=0.98 * plate_w, pad=0.1 + 0.012 * (rows - i), mat=mat, thick=0.07, back=True, n=3.3)
        if lace:
            plate_front("UpperTorso", f"Lacet{i}", lace, z0 - 0.012, z0 + 0.02, width=1.0 * plate_w, pad=0.115 + 0.012 * (rows - i),
                        mat="Fabric", thick=0.07, n=3.3)
    mc = mune or trim or color
    plate_front("UpperTorso", "MuneIta", mc, 0.27, 0.46, width=0.62, pad=0.11, mat="Metal" if trim else mat, thick=0.06, n=3.0)
    if trim:
        plate_front("UpperTorso", "MuneBord", trim, 0.24, 0.28, width=0.64, pad=0.13, mat="Metal", thick=0.05, n=3.0)
    # bretelles (watagami)
    for s in SIDES:
        c = C("UpperTorso")
        _register(rbox((0.34, 1.2, 0.09), (sx(s) * 0.55, 0, 1.83), n=4), "UpperTorso", f"Watagami{'R' if s > 0 else 'L'}", trim or darker(color, 0.6), "Metal" if trim else mat)

def sode(color, lace=None, plates=4, trim=None, mat="SmoothPlastic", width=1.0, flare=1.0, spikes=0, spike_color=None):
    """Épaulières (sode) : grandes plaques légèrement bombées pendues à l'extérieur du haut du bras, qui s'écartent vers le bas."""
    for s in SIDES:
        ua = side_name(s, "UpperArm")
        c = C(ua)
        ox = sx(s)
        step = 0.2 * (4 / max(plates, 4))
        for i in range(plates):
            zt = c.z + 0.66 - i * step
            h = 0.25
            out = 0.56 + i * 0.045 * flare
            d = 1.2 * width + i * 0.05
            tiltd = (10 + i * 4) * flare
            def f(u, v, out=out, d=d, zt=zt, h=h):
                y = (u - 0.5) * d
                x = ox * (out + 0.1 * (1 - (2 * u - 1) ** 2))
                return (c.x + x, c.y + y, zt - h * v)
            obj = surface(f, 6, 2, thick=0.06)
            place(obj, about((c.x + ox * 0.5, c.y, zt), Matrix.Rotation(math.radians(-ox * tiltd), 4, "Y")))
            _register(obj, ua, f"Sode{i}", color, mat)
            if trim:
                def g(u, v, out=out, d=d, zt=zt, h=h):
                    y = (u - 0.5) * (d + 0.03)
                    x = ox * (out + 0.025 + 0.1 * (1 - (2 * u - 1) ** 2))
                    return (c.x + x, c.y + y, zt - h + 0.035 - 0.05 * v)
                t = surface(g, 6, 1, thick=0.05)
                place(t, about((c.x + ox * 0.5, c.y, zt), Matrix.Rotation(math.radians(-ox * tiltd), 4, "Y")))
                _register(t, ua, f"SodeBord{i}", trim, "Metal")
        if lace:
            _register(rbox((0.12, 0.8, 0.1), (c.x + ox * 0.6, c.y, c.z + 0.68), n=3), ua, "SodeLien", lace, "Fabric")
        for k in range(spikes):
            horn(ua, f"Pointe{k}", spike_color or trim or color, (c.x + ox * 0.72, c.y + (k - (spikes - 1) / 2) * 0.32, c.z + 0.6),
                 (ox * 0.6, 0, 1), 0.45, 0.07, 0.008, curl=(ox * 0.1, 0, 0.05), mat="Metal")

def kusazuri(color, lace=None, panels=5, rows=2, trim=None, mat="SmoothPlastic", length=0.9, flow=True):
    """Tassettes (kusazuri) : panneaux suspendus tout autour des hanches (pivot en haut = flottent)."""
    for k in range(panels):
        ang = -math.pi / 2 + (k / panels) * 2 * math.pi + (math.pi / panels if panels % 2 == 0 else 0)
        r = 1.18
        x, y = math.cos(ang) * r, math.sin(ang) * 0.78
        yaw = math.degrees(ang) + 90
        w = 2 * math.pi * 1.0 / panels * 0.95
        hanging_panel("LowerTorso", f"Kusazuri{k}", color, x, y, 0.16, w, length, flare=0.18, curve=-0.05, lean=0.0,
                      yaw=yaw, flow=flow, segs_u=3, segs_v=4, thick=0.06, mat=mat)
        if trim:
            hanging_panel("LowerTorso", f"KusazuriBord{k}", trim, x * 1.035, y * 1.05, 0.16 - length + 0.06, w * 1.12, 0.06,
                          flare=0, curve=-0.05, yaw=yaw, flow=False, segs_u=3, segs_v=1, thick=0.07, mat="Metal")
        if lace:
            for j in range(1, rows):
                hanging_panel("LowerTorso", f"KusazuriLacet{k}_{j}", lace, x * 1.03, y * 1.04, 0.16 - length * j / rows + 0.02,
                              w * (1 + 0.18 * j / rows) * 1.02, 0.04, flare=0, curve=-0.05, yaw=yaw, flow=False, segs_u=3, segs_v=1,
                              thick=0.07)

def haidate(color, lace=None, mat="SmoothPlastic", rows=3):
    """Jambières de cuisse (haidate) : tablier de plaques devant chaque cuisse."""
    for s in SIDES:
        ul = side_name(s, "UpperLeg")
        for i in range(rows):
            z1 = 0.32 - i * 0.26
            plate_front(ul, f"Haidate{i}", color, z1 - 0.22, z1, width=0.8, pad=0.2 + i * 0.02, mat=mat, thick=0.05)
            if lace:
                plate_front(ul, f"HaidateLacet{i}", lace, z1 - 0.025, z1 + 0.01, width=0.82, pad=0.215 + i * 0.02, mat="Fabric", thick=0.05)

def suneate(color, cloth=None, trim=None, mat="Metal", splints=3):
    """Jambières de tibia (suneate) : attelles métalliques sur un fond de tissu."""
    for s in SIDES:
        ll = side_name(s, "LowerLeg")
        if cloth:
            sleeve(ll, "SuneateTissu", cloth, "Fabric", z0=-0.42, z1=0.42, pad=0.06, n=3.0)
        for i in range(splints):
            w = 0.55 / splints
            off = (i - (splints - 1) / 2) * 0.3
            c = C(ll)
            obj = loft([{"z": c.z - 0.42, "a": 0.13, "b": 0.06, "n": 3.0}, {"z": c.z + 0.4, "a": 0.13, "b": 0.06, "n": 3.0}],
                       segs=12, cap_top=True, cap_bottom=True)
            place(obj, Matrix.Translation(Vector((c.x + off * 0.85, c.y - 0.6 + abs(off) * 0.25, 0))))
            _register(obj, ll, f"Suneate{i}", color, mat)
        if trim:
            band(ll, "SuneateLien", trim, 0.32, h=0.06, pad=0.14)
            band(ll, "SuneateLienBas", trim, -0.3, h=0.06, pad=0.14)

def kabuto(color, shikoro=None, rows=3, crest=None, crest_kind=None, trim=None, mat="Metal", fuki=True, horns_len=1.1, finial=None):
    """Casque (kabuto) : bol à côtes, couvre-nuque (shikoro) en lames, fukigaeshi, cimier (maedate)."""
    c = C("Head")
    top = c.z + 0.6
    bowl = lathe([(0.66, c.z + 0.18), (0.69, c.z + 0.3), (0.66, c.z + 0.48), (0.55, c.z + 0.66), (0.36, c.z + 0.78),
                  (0.12, c.z + 0.84), (0.001, c.z + 0.85)], (0, 0, 0), segs=28, sy=1.0)
    _register(bowl, "Head", "Hachi", color, mat)
    # visière (mabizashi)
    vis = loft([{"z": c.z + 0.22, "a": 0.72, "b": 0.74, "n": 2.0}, {"z": c.z + 0.26, "a": 0.82, "b": 0.86, "n": 2.0}],
               segs=16, arc=(-math.pi / 2 - 1.0, -math.pi / 2 + 1.0), thick=0.04)
    _register(vis, "Head", "Mabizashi", trim or darker(color, 0.8), "Metal")
    # côtes du bol
    for k in range(8):
        a = k / 8 * 2 * math.pi
        pts = []
        for t in range(6):
            f = t / 5
            ang = f * math.pi / 2 * 0.95
            r = 0.69 * math.cos(ang) + 0.005
            pts.append((math.cos(a) * r, math.sin(a) * r, c.z + 0.3 + 0.55 * math.sin(ang)))
        obj = tube(pts, 0.022, sides=6)
        _register(obj, "Head", f"Cote{k}", trim or lighter(color, 0.25), "Metal")
    # couvre-nuque
    sc = shikoro or color
    for i in range(rows):
        zt = c.z + 0.2 - i * 0.16
        obj = loft([{"z": zt - 0.17, "a": 0.82 + i * 0.1, "b": 0.82 + i * 0.1, "n": 2.0},
                    {"z": zt, "a": 0.72 + i * 0.1, "b": 0.72 + i * 0.1, "n": 2.0}], segs=20,
                   arc=(-math.pi / 2 + 1.1, 3 * math.pi / 2 - 1.1), thick=0.05)
        _register(obj, "Head", f"Shikoro{i}", sc, "SmoothPlastic")
        if trim:
            obj = loft([{"z": zt - 0.175, "a": 0.84 + i * 0.1, "b": 0.84 + i * 0.1, "n": 2.0},
                        {"z": zt - 0.14, "a": 0.835 + i * 0.1, "b": 0.835 + i * 0.1, "n": 2.0}], segs=20,
                       arc=(-math.pi / 2 + 1.1, 3 * math.pi / 2 - 1.1), thick=0.05)
            _register(obj, "Head", f"ShikoroBord{i}", trim, "Metal")
    if fuki:
        for s in SIDES:
            ox = sx(s)
            obj = surface(lambda u, v, ox=ox: (ox * (0.72 + 0.28 * u), -0.55 + 0.25 * u - 0.05 * v, c.z + 0.28 - 0.3 * v + 0.12 * u), 3, 3, thick=0.05)
            _register(obj, "Head", f"Fukigaeshi{'R' if s > 0 else 'L'}", sc, "SmoothPlastic")
    if crest_kind == "kuwagata":
        for s in SIDES:
            ox = sx(s)
            horn("Head", f"Kuwagata{'R' if s > 0 else 'L'}", crest, (ox * 0.18, -0.7, c.z + 0.42), (ox * 0.35, -0.15, 1.0),
                 horns_len, 0.07, 0.035, curl=(ox * 0.45, -0.05, -0.1), mat="Foil", flat=0.35, sides=10)
    elif crest_kind == "crescent":
        pts = []
        for i in range(13):
            a = math.radians(-70 + 140 * i / 12)
            pts.append((math.sin(a) * 0.62, -0.74, c.z + 0.5 + math.cos(a) * 0.25 - 0.05))
        obj = tube(pts, [0.03 + 0.05 * math.sin(math.pi * i / 12) for i in range(13)], sides=8, flat=0.35)
        _register(obj, "Head", "Maedate", crest, "Foil")
    elif crest_kind == "sun":
        disc("Head", "Maedate", crest, (0, -0.76, c.z + 0.62), 0.28, depth=0.05, mat="Foil")
    if finial:
        stud("Head", "Tehen", finial, (0, 0, c.z + 0.84), r=0.1, depth=0.07, facing=(0, 0, 1))

def menpo(color, kind="oni", accent=None, teeth=None, mat="SmoothPlastic", eyes=None):
    """Masque de visage (menpo) : bas du visage ; 'oni' = crocs + moustache, 'full' = masque complet avec yeux lumineux."""
    c = C("Head")
    z0 = c.z - 0.58
    z1 = c.z - 0.02 if kind != "full" else c.z + 0.34
    obj = loft([{"z": z0, "a": 0.42, "b": 0.5, "n": 2.2, "cy": -0.08}, {"z": (z0 + z1) / 2, "a": 0.6, "b": 0.62, "n": 2.4},
                {"z": z1, "a": 0.62, "b": 0.63, "n": 2.4}], segs=16, arc=(-math.pi / 2 - 1.15, -math.pi / 2 + 1.15), thick=0.06)
    _register(obj, "Head", "Menpo", color, mat)
    # nez
    _register(rbox((0.16, 0.16, 0.24), (0, -0.69, c.z - 0.1), n=3), "Head", "MenpoNez", color, mat)
    if teeth:
        for k in range(5):
            x = (k - 2) * 0.09
            horn("Head", f"Dent{k}", teeth, (x, -0.66, c.z - 0.3), (0, -0.2, -1), 0.12 if abs(k - 2) != 2 else 0.2, 0.035, 0.005, mat="SmoothPlastic", sides=6)
    if accent:
        for s in SIDES:
            ox = sx(s)
            horn("Head", f"Moustache{'R' if s > 0 else 'L'}", accent, (ox * 0.1, -0.7, c.z - 0.2), (ox, -0.2, -0.3), 0.32, 0.03, 0.006,
                 curl=(0, 0.05, -0.1), mat="Fabric", sides=6)
    if eyes:
        for s in SIDES:
            ox = sx(s)
            leaf("Head", f"Oeil{'R' if s > 0 else 'L'}", eyes, (ox * 0.08, -0.64, c.z + 0.12), (ox, 0, 0.12), 0.22, 0.09,
                 normal=(0, -1, 0), mat="Neon", thick=0.02)

def jingasa(color, trim=None, mat="SmoothPlastic", width=1.05, peak=0.4, mon=None):
    """Chapeau conique plat (jingasa) / grand chapeau de paille (kasa)."""
    c = C("Head")
    prof = [(width * 1.0, c.z + 0.35), (width * 0.98, c.z + 0.38), (width * 0.55, c.z + 0.5 + peak * 0.4),
            (0.18, c.z + 0.55 + peak * 0.75), (0.001, c.z + 0.56 + peak * 0.8)]
    obj = lathe(prof, (0, 0, 0), segs=32)
    # épaisseur : dessous
    _register(obj, "Head", "Kasa", color, mat)
    under = lathe([(width * 0.97, c.z + 0.345), (0.62, c.z + 0.47)], (0, 0, 0), segs=32)
    _register(under, "Head", "KasaDessous", darker(color, 0.75), mat)
    sleeve("Head", "KasaCoiffe", darker(color, 0.7), "Fabric", z0=0.18, z1=0.38, pad=0.02, n=2.0, thick=0.04)
    if trim:
        disc("Head", "KasaBord", trim, (0, 0, c.z + 0.355), width * 0.995, depth=0.035, facing=(0, 0, 1), mat="Fabric", ring=0.03)
    if mon:
        disc("Head", "KasaMon", mon, (0, -width * 0.4, c.z + 0.47 + peak * 0.15), 0.14, depth=0.03, facing=(0, -0.55, 0.85), mat="Foil")

def hachimaki(color, plate=None, tails=True, mat="Fabric", tails_len=0.9):
    c = C("Head")
    sleeve("Head", "Hachimaki", color, mat, z0=0.05, z1=0.2, pad=0.03, n=2.2, thick=0.04)
    if plate:
        plate_front("Head", "Hachigane", plate, 0.04, 0.22, width=0.42, pad=0.075, mat="Metal", thick=0.04, n=2.2)
    _register(rbox((0.18, 0.12, 0.16), (0, 0.66, c.z + 0.15), n=3), "Head", "HachimakiNoeud", color, mat)
    if tails:
        for i, a in enumerate((-1, 1)):
            ribbon("Head", f"HachimakiPan{i}", color, [(a * 0.05, 0.68, c.z + 0.13), (a * 0.14, 0.82, c.z - 0.2), (a * 0.2, 0.9, c.z - 0.2 - tails_len * 0.6)],
                   width=0.13, normal=(0, 1, 0.2), thick=0.03)

def hood(color, mat="Fabric", mask=None, open_face=0.55, top=0.62, tail=None):
    """Capuche de ninja (zukin) : couvre la tête sauf la bande des yeux ; masque du bas du visage séparé."""
    c = C("Head")
    # dessus et côtés : arc ouvert à l'avant sur la bande des yeux
    obj = loft([{"z": c.z + 0.06, "a": 0.66, "b": 0.66, "n": 2.3}, {"z": c.z + 0.4, "a": 0.66, "b": 0.66, "n": 2.3},
                {"z": c.z + 0.58, "a": 0.5, "b": 0.52, "n": 2.2}, {"z": c.z + top + 0.04, "a": 0.18, "b": 0.2, "n": 2.0}],
               segs=24, cap_top=True)
    _register(obj, "Head", "Zukin", color, mat)
    # arrière / côtés sous la bande des yeux
    obj = loft([{"z": c.z - 0.62, "a": 0.68, "b": 0.68, "n": 2.3}, {"z": c.z + 0.08, "a": 0.67, "b": 0.67, "n": 2.3}],
               segs=24, arc=(-math.pi / 2 + open_face, 3 * math.pi / 2 - open_face), thick=0.04)
    _register(obj, "Head", "ZukinNuque", color, mat)
    mc = mask or color
    obj = loft([{"z": c.z - 0.58, "a": 0.6, "b": 0.62, "n": 2.3, "cy": -0.02}, {"z": c.z - 0.05, "a": 0.66, "b": 0.68, "n": 2.3}],
               segs=16, arc=(-math.pi / 2 - open_face - 0.05, -math.pi / 2 + open_face + 0.05), thick=0.045)
    _register(obj, "Head", "Masque", mc, mat)
    if tail:
        ribbon("Head", "ZukinPan", tail, [(0, 0.68, c.z + 0.1), (0.05, 0.85, c.z - 0.3), (0.1, 0.95, c.z - 0.9)], width=0.22, normal=(0, 1, 0.1))

def scarf(color, tails=2, length=1.2, mat="Fabric", wide=False, transp=0.0):
    """Écharpe / foulard autour du cou (haut de UpperTorso) + pans qui flottent dans le dos."""
    c = C("UpperTorso")
    sleeve("UpperTorso", "Echarpe", color, mat, z0=0.38, z1=0.56, pad=0.12, n=2.6, thick=0.08, transp=transp)
    sleeve("UpperTorso", "EcharpeRoule", color, mat, z0=0.5, z1=0.62, pad=0.02, flare=0.2, n=2.2, thick=0.08, transp=transp)
    for i in range(tails):
        off = (i - (tails - 1) / 2) * 0.28
        L = length * (1 - 0.12 * i)
        ribbon("UpperTorso", f"EcharpePan{i}", color, [(off + 0.2, 0.6, 1.72), (off + 0.28, 0.82, 1.3), (off + 0.36, 1.0, 1.72 - L * 0.7),
                                                         (off + 0.42, 1.1, 1.72 - L)],
               width=0.3 if wide else 0.22, normal=(0, 1, 0.3), thick=0.035, transp=transp, taper=0.15)

def sash_cross(color, mat="Leather", stars=None):
    """Bandoulière en diagonale (avec étoiles de lancer)."""
    pts = [(-0.85, -0.6, 1.72), (0.0, -0.66, 1.0), (0.85, -0.62, 0.3)]
    ribbon("UpperTorso", "Bandouliere", color, pts, width=0.22, flow=False, thick=0.05, taper=0.0, normal=(0, -1, 0))
    ribbon("UpperTorso", "BandouliereDos", color, [(-0.85, 0.6, 1.72), (0.0, 0.66, 1.0), (0.85, 0.62, 0.3)], width=0.22, flow=False,
           thick=0.05, taper=0.0, normal=(0, 1, 0))
    if stars:
        for k, t in enumerate((0.25, 0.5, 0.75)):
            p = Vector(pts[0]).lerp(Vector(pts[2]), t)
            star4("UpperTorso", f"Etoile{k}", stars, (p.x, -0.73, p.z), 0.16)

def star4(part, name, color, pos, r, facing=(0, -1, 0), blades=4, mat="Metal"):
    """Shuriken à branches (étoile plate)."""
    verts, faces = [], []
    n = blades * 2
    for i in range(n):
        a = math.pi * 2 * i / n
        rr = r if i % 2 == 0 else r * 0.32
        verts.append(Vector((math.cos(a) * rr, math.sin(a) * rr, 0)))
    verts.append(Vector((0, 0, 0)))
    for i in range(n):
        faces.append((n, i, (i + 1) % n))
    obj = _mesh_from(verts, faces)
    _solidify(obj, r * 0.12, 0)
    _fix_normals(obj)
    fv = Vector(facing).normalized()
    q = Vector((0, 0, 1)).rotation_difference(fv).to_matrix().to_4x4()
    place(obj, Matrix.Translation(Vector(pos)) @ q)
    return _register(obj, part, name, color, mat, smooth=0)

def pouch(part, name, color, pos, size=(0.3, 0.16, 0.26), mat="Leather", flap=None):
    _register(rbox(size, pos, n=4), part, name, color, mat)
    if flap:
        p = Vector(pos)
        _register(rbox((size[0] * 1.04, size[1] * 1.08, size[2] * 0.4), (p.x, p.y, p.z + size[2] * 0.32), n=4), part, name + "Rabat", flap, mat)

def halo_rays(part, name, color, center, r, rays=12, ray_len=0.35, facing=(0, -1, 0), mat="Neon", thick=0.05):
    """Halo : anneau + rayons (soleil) derrière la tête."""
    disc(part, name, color, center, r, depth=thick, facing=facing, mat=mat, ring=0.045, segs=40)
    fv = Vector(facing).normalized()
    q = Vector((0, 0, 1)).rotation_difference(fv).to_matrix()
    for k in range(rays):
        a = 2 * math.pi * k / rays
        d = q @ Vector((math.cos(a), math.sin(a), 0))
        base = Vector(center) + d * (r + 0.05)
        L = ray_len * (1.0 if k % 2 == 0 else 0.6)
        horn(part, f"{name}Rayon{k}", color, tuple(base), tuple(d), L, 0.05, 0.005, mat=mat, flat=0.4, sides=6)

def tail(part, name, color, base, pts_rel, r0, r1=0.04, tip=None, tip_len=0.25, mat="Fabric", sides=10):
    """Queue (renard) : tube épais qui s'affine, pointe d'une autre couleur."""
    b = Vector(base)
    pts = [b + Vector(p) for p in pts_rel]
    n = len(pts)
    radii = []
    for i in range(n):
        t = i / (n - 1)
        radii.append(r0 * (0.55 + 0.9 * math.sin(math.pi * min(t * 1.15, 1.0))) * (1 - t) + r1 * t)
    if tip:
        k = max(1, int(n * (1 - tip_len)))
        main = tube(pts[:k + 1], radii[:k + 1], sides=sides)
        _register(main, part, name, color, mat)
        t2 = tube(pts[k:], radii[k:], sides=sides)
        return _register(t2, part, name + "Pointe", tip, mat)
    return _register(tube(pts, radii, sides=sides), part, name, color, mat)

def fox_ears(color, inner, mat="Fabric", size=0.42):
    c = C("Head")
    for s in SIDES:
        ox = sx(s)
        base = Vector((ox * 0.36, 0.0, c.z + 0.52))
        obj = loft([{"z": 0, "a": 0.17 * size / 0.42, "b": 0.07, "n": 2.0}, {"z": size * 0.6, "a": 0.1 * size / 0.42, "b": 0.05, "n": 2.0},
                    {"z": size, "a": 0.01, "b": 0.01, "n": 2.0}], segs=12, cap_bottom=True, cap_top=True)
        place(obj, Matrix.Translation(base) @ Matrix.Rotation(math.radians(-ox * 18), 4, "Y"))
        _register(obj, "Head", f"Oreille{'R' if s > 0 else 'L'}", color, mat)
        obj = loft([{"z": 0.04, "a": 0.1 * size / 0.42, "b": 0.02, "n": 2.0}, {"z": size * 0.75, "a": 0.02, "b": 0.01, "n": 2.0}],
                   segs=10, cap_bottom=True, cap_top=True)
        place(obj, Matrix.Translation(base + Vector((0, -0.055, 0))) @ Matrix.Rotation(math.radians(-ox * 18), 4, "Y"))
        _register(obj, "Head", f"OreilleInt{'R' if s > 0 else 'L'}", inner, "Fabric")

def fox_mask(color, marks, mat="SmoothPlastic", accent=None):
    """Masque de renard (kitsune-men) : museau pointu, sourcils et marques peintes."""
    c = C("Head")
    obj = loft([{"z": c.z - 0.5, "a": 0.35, "b": 0.45, "n": 2.2, "cy": -0.1}, {"z": c.z - 0.1, "a": 0.6, "b": 0.62, "n": 2.3},
                {"z": c.z + 0.42, "a": 0.58, "b": 0.6, "n": 2.3}], segs=16, arc=(-math.pi / 2 - 1.2, -math.pi / 2 + 1.2), thick=0.05)
    _register(obj, "Head", "MasqueRenard", color, mat)
    muz = loft([{"z": 0, "a": 0.22, "b": 0.2, "n": 2.0}, {"z": 0.25, "a": 0.13, "b": 0.12, "n": 2.0}, {"z": 0.42, "a": 0.04, "b": 0.04, "n": 2.0}],
               segs=12, cap_bottom=True, cap_top=True)
    place(muz, Matrix.Translation(Vector((0, -0.62, c.z - 0.18))) @ rot_x(80))
    _register(muz, "Head", "Museau", color, mat)
    stud("Head", "Truffe", (20, 18, 22), (0, -1.03, c.z - 0.11), r=0.05, depth=0.04, mat="SmoothPlastic", facing=(0, -1, 0.15))
    for s in SIDES:
        ox = sx(s)
        leaf("Head", f"Marque{'R' if s > 0 else 'L'}", marks, (ox * 0.1, -0.665, c.z + 0.1), (ox, 0, 0.35), 0.38, 0.12, normal=(0, -1, 0),
             mat="SmoothPlastic", thick=0.015)
        leaf("Head", f"Sourcil{'R' if s > 0 else 'L'}", accent or marks, (ox * 0.12, -0.645, c.z + 0.3), (ox, 0, 0.5), 0.26, 0.06,
             normal=(0, -1, 0), mat="SmoothPlastic", thick=0.015)
    stud("Head", "MarqueFront", marks, (0, -0.64, c.z + 0.34), r=0.07, depth=0.02, mat="SmoothPlastic")

def wings_feathers(part, prefix, color, tip_color, base_center, count=5, length=1.2, spread=50, s_list=SIDES, mat="SmoothPlastic", width=0.28):
    """Petites ailes de plumes dans le dos (tengu)."""
    for s in s_list:
        ox = sx(s)
        for k in range(count):
            a = math.radians(15 + spread * k / max(count - 1, 1))
            d = Vector((ox * math.cos(a), 0.35, math.sin(a)))
            b = Vector(base_center) + Vector((ox * 0.12, 0, -0.05 * k))
            L = length * (1.0 - 0.1 * k)
            leaf(part, f"{prefix}{'R' if s > 0 else 'L'}{k}", color if k % 2 == 0 else tip_color, tuple(b), tuple(d), L, width,
                 normal=(0, 1, 0), bend=0.08, mat=mat, thick=0.03)
