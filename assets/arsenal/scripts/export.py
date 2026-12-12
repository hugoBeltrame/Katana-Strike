"""Exporte chaque skin : un FBX du modèle (rig + maillages, pose de repos) et un FBX par animation.
Rangement : OUT/<Classe>/<n_Rareté>/<ItemId>/
Usage: python export.py --blend F --out DIR"""
import sys, os, json
import bpy
a = sys.argv
src = a[a.index("--blend") + 1]; OUT = a[a.index("--out") + 1]
RAR = {"Rare": "1_Commun-Rare", "Epique": "2_Epique", "Legendaire": "3_Legendaire", "Mythique": "4_Mythique"}
if "--arsenal" in a:
    RAR = {"Commun": "1_Commun", "Rare": "2_Rare", "Épique": "3_Epique", "Légendaire": "4_Legendaire", "Mythique": "5_Mythique",
           "Divin": "6_Divin"}
CLS = {"Katana": "Katana", "Fan": "Eventail", "Blowgun": "Sarbacane", "Shuriken": "Ninja_Shuriken"}
bpy.ops.wm.open_mainfile(filepath=src)
ids = [o["ItemId"] for o in bpy.data.objects if o.type == "ARMATURE"]
report = {}
for sid in ids:
    bpy.ops.wm.open_mainfile(filepath=src)
    rig = next(o for o in bpy.data.objects if o.type == "ARMATURE" and o["ItemId"] == sid)
    keep = {rig} | {o for o in bpy.data.objects if o.parent == rig}
    for o in list(bpy.data.objects):
        if o not in keep:
            bpy.data.objects.remove(o, do_unlink=True)
    for o in keep:
        if o.type == "MESH":
            o.name = o["part"]
            o.data.name = o["part"]
    rig.name = "Rig"
    rig.data.name = "Rig"
    d = os.path.join(OUT, CLS[rig["ClassId"]], RAR[rig["Rarity"]], sid)
    os.makedirs(d, exist_ok=True)
    vl = bpy.context.view_layer
    for o in keep:
        o.select_set(True)
    vl.objects.active = rig
    common = dict(use_selection=True, object_types={"ARMATURE", "MESH"}, axis_forward="-Z", axis_up="Y",
                  apply_unit_scale=True, global_scale=1.0, mesh_smooth_type="FACE", add_leaf_bones=False,
                  primary_bone_axis="Y", secondary_bone_axis="X", use_armature_deform_only=False, path_mode="AUTO")
    rig.animation_data.action = None
    for tr in rig.animation_data.nla_tracks:
        tr.mute = True
    files = []
    p = os.path.join(d, f"{sid}.fbx")
    bpy.ops.export_scene.fbx(filepath=p, bake_anim=False, **common)
    files.append(os.path.basename(p))
    sc = bpy.context.scene
    for an in ("Equip", "Idle", "Attack", "Inspect"):
        act = bpy.data.actions[f"{sid}_{an}"]
        rig.animation_data.action = act
        if rig.animation_data.action_slot is None and len(act.slots):
            rig.animation_data.action_slot = act.slots[0]
        sc.frame_start, sc.frame_end = int(act.frame_range[0]), int(act.frame_range[1])
        p = os.path.join(d, f"{sid}_{an}.fbx")
        bpy.ops.export_scene.fbx(filepath=p, bake_anim=True, bake_anim_use_all_actions=False, bake_anim_use_nla_strips=False,
                                 bake_anim_force_startend_keying=True, bake_anim_step=1.0, bake_anim_simplify_factor=0.0, **common)
        files.append(os.path.basename(p))
    rig.animation_data.action = None
    report[sid] = os.path.relpath(d, OUT)
    print("EXPORTED", sid, d, files)
with open(os.path.join(OUT, "_export_paths.json"), "w") as f:
    json.dump(report, f, indent=1)
