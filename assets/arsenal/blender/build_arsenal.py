# build_arsenal.py — ARSENAL-001 : construit les armes, exporte FBX + manifeste JSON, rend une planche par classe.
# Usage : /Applications/Blender.app/Contents/MacOS/Blender -b --python build_arsenal.py -- <export> [raretés] [classes] [ids]
#   raretés : Commun,Rare,Epique,Legendaire,Mythique,Divin (défaut : toutes) ; classes : katana,shuriken,fan,blowgun
#   ids : liste d'ItemId (optionnel) pour ne refaire que certaines armes.
import bpy, sys, os, math, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from mathutils import Vector
import arsenal_lib as L
import weapons_katana, weapons_shuriken, weapons_fan, weapons_blowgun, weapons_fondateur

args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
EXPORT = args[0] if len(args) > 0 else "/tmp/ks_arsenal"
RARITIES = (args[1] if len(args) > 1 and args[1] else "Commun,Rare,Epique,Legendaire,Mythique,Divin,Fondateur").split(",")
CLASSES = (args[2] if len(args) > 2 and args[2] else "katana,shuriken,fan,blowgun,fondateur").split(",")
IDS = set(args[3].split(",")) if len(args) > 3 and args[3] else None
ICONS = args[4] if len(args) > 4 and args[4] else None  # dossier : rend aussi une icône 512 px par arme
MODS = {"katana": weapons_katana, "shuriken": weapons_shuriken, "fan": weapons_fan, "blowgun": weapons_blowgun,
        "fondateur": weapons_fondateur}

bpy.ops.wm.read_factory_settings(use_empty=True)
os.makedirs(EXPORT, exist_ok=True)
summary = []
for cls in CLASSES:
    for w in MODS[cls].WEAPONS:
        if w["rarity"] not in RARITIES or (IDS and w["itemId"] not in IDS):
            continue
        L.reset()
        w["build"]()
        if ICONS:
            L.render_icon(os.path.join(ICONS, w["itemId"] + ".png"))
        meta = {k: v for k, v in w.items() if k != "build"}
        meta = L.export(meta, EXPORT)
        summary.append(f'{meta["itemId"]} [{meta["rarity"]}] {len(meta["pieces"])} pièces, {meta["tris"]} triangles, '
                       f'boîte {meta["boxMin"]} → {meta["boxMax"]}')
print("\n".join(summary))
with open(os.path.join(EXPORT, "_build_summary.txt"), "w") as f:
    f.write("\n".join(summary))
