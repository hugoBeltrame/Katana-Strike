# combine_wave.py — ARSENAL-001 : réunit les FBX d'une vague en UN seul FBX (un seul envoi Open Cloud par vague).
# Usage : Blender -b --python combine_wave.py -- <export> <sortie.fbx> <ItemId,ItemId,...>
# Chaque objet est renommé « <ItemId>__<pièce> » ; WeaponImporter retrouve les pièces de chaque arme par ce préfixe.
import bpy, sys, os
args = sys.argv[sys.argv.index("--") + 1:]
EXPORT, OUT, IDS = args[0], args[1], args[2].split(",")
bpy.ops.wm.read_factory_settings(use_empty=True)
for item in IDS:
    before = set(bpy.data.objects)
    bpy.ops.import_scene.fbx(filepath=os.path.join(EXPORT, item + ".fbx"))
    for o in set(bpy.data.objects) - before:
        base = o.name.split(".")[0]
        o.name = f"{item}__{base}"
        if o.data:
            o.data.name = o.name
bpy.ops.object.select_all(action="SELECT")
bpy.ops.export_scene.fbx(filepath=OUT, use_selection=True, apply_unit_scale=True, apply_scale_options="FBX_SCALE_ALL",
                         axis_forward="-Z", axis_up="Y", object_types={"MESH"}, mesh_smooth_type="FACE",
                         add_leaf_bones=False, bake_anim=False)
print("objets :", len(bpy.data.objects))
