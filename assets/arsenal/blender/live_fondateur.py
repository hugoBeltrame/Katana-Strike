# live_fondateur.py — FOND-001 : construit les skins Fondateur DANS la scène Blender ouverte (via le module MCP Blender),
# pour que Colin voie l'avancement en direct ; rend aussi un aperçu par arme dans OUT. Ne touche pas aux autres objets.
import bpy, sys, os, math, importlib
from mathutils import Vector
HERE = "/Users/colinjust-cailleux/Documents/katana-strike/Katana-Strike/assets/arsenal/blender"
OUT = "/Users/colinjust-cailleux/Documents/katana-strike/Katana-Strike/docs/screenshots/fondateur"
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import arsenal_lib as L, weapons_katana, weapons_shuriken, weapons_fan, weapons_blowgun, weapons_fondateur
for m in (L, weapons_katana, weapons_shuriken, weapons_fan, weapons_blowgun, weapons_fondateur):
    importlib.reload(m)
ONLY = globals().get("KS_ONLY")  # liste d'ItemId, sinon tout
os.makedirs(OUT, exist_ok=True)
sc = bpy.context.scene
col = bpy.data.collections.get("KS_Fondateur") or bpy.data.collections.new("KS_Fondateur")
if col.name not in sc.collection.children:
    sc.collection.children.link(col)
SLOT = {"Katana": Vector((0, 0, 1.2)), "Blowgun": Vector((0, 0, -0.4)), "Fan": Vector((-3.2, 2.4, 0.4)), "Shuriken": Vector((2.8, 2.4, 0.4))}
for w in weapons_fondateur.WEAPONS:
    if ONLY and w["itemId"] not in ONLY:
        continue
    old = bpy.data.collections.get(w["itemId"])
    if old:
        for o in list(old.objects):
            bpy.data.objects.remove(o, do_unlink=True)
        bpy.data.collections.remove(old)
    L.PIECES.clear(); L.PALETTE.clear()
    w["build"]()
    sub = bpy.data.collections.new(w["itemId"])
    col.children.link(sub)
    # icône / aperçu avant déplacement (repère de l'arme)
    L.render_icon(os.path.join(OUT, w["itemId"] + ".png"), size=1024)
    off = SLOT[w["classId"]]
    for o, _, _ in L.PIECES:
        for c in list(o.users_collection):
            c.objects.unlink(o)
        sub.objects.link(o)
        o.location += off
    bpy.context.view_layer.update()
# cadrer la vue 3D sur la collection
for area in bpy.context.screen.areas if bpy.context.screen else []:
    if area.type == "VIEW_3D":
        for o in bpy.context.view_layer.objects:
            o.select_set(False)
        for o in col.all_objects:
            o.select_set(True)
        region = next(r for r in area.regions if r.type == "WINDOW")
        with bpy.context.temp_override(area=area, region=region):
            bpy.ops.view3d.view_selected()
        area.spaces.active.shading.type = "MATERIAL"
print("Fondateur : construit", [c.name for c in col.children])
