# build_outfits.py — OUTFIT-001 : construit les tenues, exporte FBX + manifestes JSON, rend la planche de validation.
# Usage : Blender -b --python build_outfits.py -- <dossier_export> <image_planche> [classes=katana,shuriken,...] [vue=front|back]
import bpy, sys, os, math, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from mathutils import Vector, Matrix
import ks_outfit_lib as L
import outfits_katana, outfits_shuriken, outfits_blowgun, outfits_fan, outfits_fondateur

args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
EXPORT = args[0] if len(args) > 0 else "/tmp/ks_out"
BOARD = args[1] if len(args) > 1 else "/tmp/ks_board.png"
CLASSES = (args[2] if len(args) > 2 else "katana,shuriken,blowgun,fan").split(",")
VIEW = args[3] if len(args) > 3 else "front"
DO_EXPORT = (args[4] if len(args) > 4 else "1") == "1"

bpy.ops.wm.read_factory_settings(use_empty=True)
MODS = {"katana": outfits_katana, "shuriken": outfits_shuriken, "blowgun": outfits_blowgun, "fan": outfits_fan,
        "fondateur": outfits_fondateur}
CLASS_LABEL = {"Fondateur": "FONDATEUR", "Katana": "KATANA", "Shuriken": "SHURIKEN", "Blowgun": "SARBACANE", "Fan": "ÉVENTAIL"}
RARITY_COL = {"Commun": "#9ca1ad", "Rare": "#5fa0ff", "Épique": "#b46ef0", "Légendaire": "#f2c14e", "Mythique": "#e63c46", "Divin": "#fff1c2", "Fondateur": "#e8b848"}

rows = []
summary = []
for cls in CLASSES:
    row = []
    for fn in MODS[cls].ALL:
        o = fn()
        if DO_EXPORT:
            L.export_outfit(o, EXPORT)
        tris = sum(p["tris"] for p in o.pieces)
        summary.append(f"{o.item_id}: {len(o.pieces)} pièces, {tris} triangles")
        row.append(o)
    rows.append(row)
print("\n".join(summary))

# ---- planche ----
scene = bpy.context.scene
board = bpy.data.collections.new("Planche")
scene.collection.children.link(board)
DX, DZ = 5.2, 8.4
for r, row in enumerate(rows):
    for c, o in enumerate(row):
        off = Vector((c * DX, 0, -r * DZ))
        for p in o.pieces:
            p["obj"].location += off
        L.build_mannequin(off, board)
        # étiquette
        bpy.ops.object.text_add(location=(off.x, off.y - 1.5, off.z - 3.55))
        t = bpy.context.active_object
        t.data.body = f"{o.name}\n{o.rarity}"
        t.data.align_x = "CENTER"
        t.data.size = 0.42
        t.rotation_euler = (math.radians(90), 0, 0)
        col = L.rgb(RARITY_COL.get(o.rarity, "#ffffff"))
        t.data.materials.append(L.blender_material(col, "Neon" if o.rarity in ("Divin",) else "SmoothPlastic", 0))
        if VIEW == "back":
            t.rotation_euler = (math.radians(90), 0, math.radians(180))
    # titre de ligne
    bpy.ops.object.text_add(location=(-3.6, -1.5, -r * DZ + 0.2))
    t = bpy.context.active_object
    t.data.body = CLASS_LABEL[row[0].class_id]
    t.data.align_x = "RIGHT"
    t.data.size = 0.6
    t.rotation_euler = (math.radians(90), 0, math.radians(180) if VIEW == "back" else 0)
    t.data.materials.append(L.blender_material((235, 228, 214), "SmoothPlastic", 0))

# sol / fond
bpy.ops.mesh.primitive_plane_add(size=400, location=(0, 4, 0), rotation=(math.radians(90), 0, 0))
bg = bpy.context.active_object
bg.data.materials.append(L.blender_material((26, 22, 26), "SmoothPlastic", 0))
if VIEW == "back":
    bg.location.y = -4

ncol = max(len(r) for r in rows)
w = (ncol - 1) * DX
h = (len(rows) - 1) * DZ
cam_data = bpy.data.cameras.new("Cam")
cam_data.type = "ORTHO"
BW, BH = w + 9.5, h + 9.5
cam_data.ortho_scale = max(BW, BH)
cam = bpy.data.objects.new("Cam", cam_data)
scene.collection.objects.link(cam)
cx, cz = w / 2 - 1.5, -h / 2 - 0.1
yaw = 18 if VIEW == "front" else 180 + 18
d = 60
cam.location = (cx + math.sin(math.radians(yaw)) * d, -math.cos(math.radians(yaw)) * d, cz + 6.3)
cam.rotation_euler = (math.radians(84), 0, math.radians(yaw))
scene.camera = cam

sun = bpy.data.lights.new("Sun", "SUN")
sun.energy = 3.2
so = bpy.data.objects.new("Sun", sun)
so.rotation_euler = (math.radians(50), math.radians(-20), math.radians(-30 if VIEW == "front" else 150))
scene.collection.objects.link(so)
fill = bpy.data.lights.new("Fill", "SUN")
fill.energy = 1.0
fo = bpy.data.objects.new("Fill", fill)
fo.rotation_euler = (math.radians(70), 0, math.radians(140 if VIEW == "front" else -40))
scene.collection.objects.link(fo)
world = bpy.data.worlds.new("W")
world.use_nodes = True
next(n for n in world.node_tree.nodes if n.type == "BACKGROUND").inputs[0].default_value = (0.05, 0.045, 0.05, 1)
next(n for n in world.node_tree.nodes if n.type == "BACKGROUND").inputs[1].default_value = 0.8
scene.world = world

try:
    scene.render.engine = "BLENDER_EEVEE"
except Exception:
    scene.render.engine = "BLENDER_EEVEE_NEXT"
try:
    scene.eevee.use_bloom = True
except Exception:
    pass
scene.view_settings.view_transform = "Standard"
scene.render.resolution_x = int(os.environ.get("KS_W", "3000"))
scene.render.resolution_y = int(scene.render.resolution_x * BH / BW)
if scene.render.resolution_y < 600:
    scene.render.resolution_y = 600
scene.render.film_transparent = False
scene.render.filepath = BOARD
bpy.ops.render.render(write_still=True)
print("PLANCHE", BOARD)
if os.environ.get("KS_SAVE_BLEND"):
    bpy.ops.wm.save_as_mainfile(filepath=os.environ["KS_SAVE_BLEND"])
