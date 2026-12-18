# live_fondateur_tenues.py — FOND-002 : construit les 4 tenues Fondateur DANS la scène Blender ouverte (module MCP Blender),
# chacune sur un mannequin R15, côte à côte (collection KS_Fondateur_Tenues), pour que Colin suive en direct.
import bpy, sys, importlib
from mathutils import Vector
HERE = "/Users/colinjust-cailleux/Documents/katana-strike/Katana-Strike/assets/tenues/blender"
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import ks_outfit_lib as L, ks_garments, outfits_fan, outfits_blowgun, outfits_shuriken, outfits_fondateur
for m in (L, ks_garments, outfits_fan, outfits_blowgun, outfits_shuriken, outfits_fondateur):
    importlib.reload(m)
sc = bpy.context.scene
root = bpy.data.collections.get("KS_Fondateur_Tenues") or bpy.data.collections.new("KS_Fondateur_Tenues")
if root.name not in sc.collection.children:
    sc.collection.children.link(root)
for c in list(root.children):  # on repart de zéro (seulement nos collections)
    for o in list(c.all_objects):
        bpy.data.objects.remove(o, do_unlink=True)
    bpy.data.collections.remove(c)
ONLY = globals().get("KS_ONLY")
for i, fn in enumerate(outfits_fondateur.ALL):
    if ONLY and fn.__name__ not in ONLY:
        continue
    o = fn()
    sc.collection.children.unlink(o.collection)
    root.children.link(o.collection)
    off = Vector((i * 5.2 - 7.8, 12.0, 0))
    for p in o.pieces:
        p["obj"].location += off
    L.build_mannequin(off, o.collection)
bpy.context.view_layer.update()
for area in (bpy.context.screen.areas if bpy.context.screen else []):
    if area.type == "VIEW_3D":
        for ob in bpy.context.view_layer.objects:
            ob.select_set(False)
        for ob in root.all_objects:
            ob.select_set(True)
        region = next(r for r in area.regions if r.type == "WINDOW")
        with bpy.context.temp_override(area=area, region=region):
            bpy.ops.view3d.view_selected()
        area.spaces.active.shading.type = "MATERIAL"
print("Tenues Fondateur :", [c.name for c in root.children])
