"""Katana Strike — CRATE-001 : exporte la caisse vers Roblox.
Usage : python crate_export.py --blend OUT/ks_caisses.blend --out DIR
Sortie :
  DIR/Caisse_Ronin.fbx           caisse + effets en pose de repos (une MeshPart par objet), à importer avec Import 3D
  DIR/crate_anim.json            animations cuites image par image, repère Roblox (voir README)
  DIR/luau/CrateAnimData/*.luau  mêmes données en ModuleScripts (un par rareté + init) pour Assets/VFX/CrateReveal
Repère : Roblox X = X Blender, Y = Z Blender, Z = -Y Blender. Pièces de la caisse relatives à CrateRoot, le reste
relatif à la scène (pied de la caisse au centre). Quaternions (x, y, z, w), continus d'une image à l'autre."""
import bpy, json, math, os, sys
from mathutils import Matrix
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from cratelib import *

a = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else sys.argv[1:]
arg = lambda k, d=None: a[a.index(k) + 1] if k in a else d
OUT = arg("--out", "export"); os.makedirs(os.path.join(OUT, "luau", "CrateAnimData"), exist_ok=True)
bpy.ops.wm.open_mainfile(filepath=arg("--blend"))
sc = bpy.context.scene
timeline = json.loads(bpy.data.texts["KS_CRATE_TIMELINE.json"].as_string())
O = bpy.data.objects
EXPORT = CRATE_PIECES + FX_PIECES + ["Stage", "StageRing"]


def rest_matrix(ob):
    v = list(ob["ks_rest"])
    return Matrix([v[0:4], v[4:8], v[8:12], v[12:16]])


# ---------------------------------------------------------------- FBX (pose de repos)
for ob in O:
    if ob.animation_data:
        ob.animation_data.action = None
O["CrateRoot"].matrix_basis = Matrix.Identity(4)
for n in EXPORT:
    O[n].matrix_basis = rest_matrix(O[n])
bpy.context.view_layer.update()
bpy.ops.object.select_all(action="DESELECT")
for n in EXPORT:
    O[n].select_set(True)
bpy.context.view_layer.objects.active = O["Body"]
bpy.ops.export_scene.fbx(filepath=os.path.join(OUT, "Caisse_Ronin.fbx"), use_selection=True, object_types={"MESH"},
                         axis_forward="-Z", axis_up="Y", apply_unit_scale=True, global_scale=1.0, mesh_smooth_type="FACE",
                         bake_anim=False, path_mode="AUTO")


def r4(x, n=4):
    return round(x, n)


def pose(m):
    p, q, s = to_roblox(m)
    return [r4(p[0], 3), r4(p[1], 3), r4(p[2], 3), r4(q[0]), r4(q[1]), r4(q[2]), r4(q[3])], s


rest = {}
for n in EXPORT:
    m = rest_matrix(O[n])
    rest[n] = pose(m)[0]


def color_of(ob):
    m = ob.data.materials[0]
    rgb = tuple(m.diffuse_color[:3])
    lin2s = lambda x: 12.92 * x if x <= 0.0031308 else 1.055 * x ** (1 / 2.4) - 0.055
    is_fx = "ks_color" in ob.keys()
    mat = "Neon" if is_fx else ("Metal" if "Or" in m.name else "Fabric" if m.name in ("Velours", "Washi") else
                                "Wood" if m.name == "BoisSombre" else "Slate" if m.name == "PierreScene" else "SmoothPlastic")
    return {"rgb": [round(lin2s(c) * 255) for c in rgb], "material": mat, "fx": is_fx, "material_name": m.name}


looks = {n: color_of(O[n]) for n in EXPORT}

# ---------------------------------------------------------------- animations cuites
PARENT = {n: ("CrateRoot" if n in CRATE_PIECES else None) for n in EXPORT}
PARENT["CrateRoot"] = None
PARENT["WeaponAnchor"] = None
MOVING = ["CrateRoot", "Lid", "LidTrim", "Lock", "SealTop", "SealBottom", "Glow", "Core", "Ring", "Rays", "WeaponAnchor"]
cam = O["RevealCam"]
clips = {}
for r in RARITIES:
    activate(r)
    tl = timeline[r]
    N = tl["frames"]
    tracks = {n: [] for n in MOVING}
    scales = {n: [] for n in ["Core", "Ring", "Rays", "WeaponAnchor", "Glow"]}
    fx = {n: [] for n in FX_ANIMATED}
    camtrack, lights = [], {"CrateLight": [], "RevealLight": []}
    prevq = {}
    for f in range(1, N + 1):
        sc.frame_set(f)
        root_inv = O["CrateRoot"].matrix_world.inverted()
        for n in MOVING:
            mw = O[n].matrix_world
            m = root_inv @ mw if PARENT.get(n) == "CrateRoot" else mw
            pz, s = pose(m)
            q = pz[3:7]
            if n in prevq and sum(a * b for a, b in zip(q, prevq[n])) < 0:
                q = [-x for x in q]; pz[3:7] = q
            prevq[n] = q
            tracks[n].extend(pz)
            if n in scales:
                scales[n].append(r4(s, 3))
        for n in FX_ANIMATED:
            ob = O[n]
            c = list(ob["ks_color"])
            fx[n].extend([r4(c[0], 3), r4(c[1], 3), r4(c[2], 3), r4(float(ob["ks_power"]), 2), r4(float(ob["ks_alpha"]), 3)])
        pz, _ = pose(cam.matrix_world)
        q = pz[3:7]
        if "cam" in prevq and sum(a * b for a, b in zip(q, prevq["cam"])) < 0:
            q = [-x for x in q]; pz[3:7] = q
        prevq["cam"] = q
        camtrack.extend(pz + [r4(math.degrees(cam.data.angle), 2)])
        for ln in lights:
            ld = O[ln].data
            lights[ln].extend([r4(ld.color[0], 3), r4(ld.color[1], 3), r4(ld.color[2], 3), r4(ld.energy, 1)])

    def compact(arr, stride):  # piste constante -> une seule image
        first = arr[:stride]
        return first if all(arr[i:i + stride] == first for i in range(0, len(arr), stride)) else arr

    clips[r] = {
        "frames": N, "duration": round((N - 1) / FPS, 4), "climax": round(tl["climax"], 3),
        "revealStart": round(tl["revealStart"], 3), "holdStart": round(tl["holdStart"], 3),
        "events": tl["events"],
        "tracks": {n: compact(v, 7) for n, v in tracks.items()},
        "scales": {n: compact(v, 1) for n, v in scales.items()},
        "fx": {n: compact(v, 5) for n, v in fx.items()},
        "camera": camtrack,
        "lights": lights,
    }
    print(r, N, "images")

data = {"version": 1, "fps": FPS, "revealSize": REVEAL_SIZE, "rest": rest, "parents": {n: PARENT.get(n) for n in EXPORT},
        "looks": looks, "tierColors": {k: list(v) for k, v in TIER_RGB.items()}, "clips": clips}
json.dump(data, open(os.path.join(OUT, "crate_anim.json"), "w"), separators=(",", ":"))


# ---------------------------------------------------------------- Luau
def lua(v, ind=0):
    t = "\t" * ind
    if v is None:
        return "nil"
    if isinstance(v, bool):
        return "true" if v else "false"
    if isinstance(v, (int, float)):
        return repr(v) if isinstance(v, float) else str(v)
    if isinstance(v, str):
        return '"' + v.replace("\\", "\\\\").replace('"', '\\"') + '"'
    if isinstance(v, list):
        if all(isinstance(x, (int, float)) for x in v):
            return "{" + ",".join(lua(x) for x in v) + "}"
        return "{\n" + "".join(t + "\t" + lua(x, ind + 1) + ",\n" for x in v) + t + "}"
    if isinstance(v, dict):
        items = []
        for k, x in v.items():
            key = k if k.isidentifier() else "[" + lua(k) + "]"
            items.append(t + "\t" + key + " = " + lua(x, ind + 1) + ",\n")
        return "{\n" + "".join(items) + t + "}"
    raise TypeError(type(v))


HEAD = "-- FICHIER GÉNÉRÉ par assets/caisses/blender/crate_export.py depuis ks_caisses.blend (Blender). Ne pas modifier à la main.\n"
base = {k: v for k, v in data.items() if k != "clips"}
src = "--!strict\n" + HEAD + "-- ReplicatedStorage/Assets/VFX/CrateReveal/CrateAnimData (Colin). Une rareté par ModuleScript enfant.\n"
src += "local data = " + lua(base) + "\n"
src += "local clips = {}\nfor _, child in script:GetChildren() do\n\tif child:IsA(\"ModuleScript\") then\n\t\tclips[child.Name] = require(child) :: any\n\tend\nend\n"
src += "data.clips = clips\nreturn data :: any\n"
open(os.path.join(OUT, "luau", "CrateAnimData", "init.luau"), "w").write(src)
for r in RARITIES:
    s = "--!strict\n" + HEAD + f"-- Animation d'ouverture : {LABELS[r]} (enfant de CrateAnimData)\nreturn " + lua(clips[r]) + " :: any\n"
    open(os.path.join(OUT, "luau", "CrateAnimData", f"{r}.luau"), "w").write(s)
print("OK", OUT)
