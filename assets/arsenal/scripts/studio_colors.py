"""Table COLORS de PrepareWeaponSkin (couleur 0-255 + matière M/W/F/N/S) lue dans le .blend d'une vague.
Usage : python studio_colors.py --blend F --out FICHIER.luau"""
import sys, bpy
a = sys.argv
src = a[a.index("--blend") + 1]; out = a[a.index("--out") + 1]
WOOD = {"oak", "wood", "ash", "bamboo", "reed", "node", "grain", "cork", "cedar", "maple", "ebony", "lacq_wood"}
FABRIC = {"wrap", "cotton", "cord", "cloth", "hemp", "twine", "paper", "straw", "line", "leather", "silk", "diam", "ink",
          "rim", "feather", "fletch", "tassel", "rope", "washi"}
bpy.ops.wm.open_mainfile(filepath=src)
items = {}
for o in bpy.data.objects:
    if o.type != "MESH" or not o.parent:
        continue
    item = o.parent["ItemId"]
    m = o.data.materials[0]
    key = m.name.split(".", 1)[1]
    neon = key.endswith("_Neon")
    base = key.replace("_Neon", "")
    b = m.node_tree.nodes.get("Principled BSDF")
    col = [round(min(1, max(0, c)) * 255) for c in b.inputs["Base Color"].default_value[:3]]
    metal = b.inputs["Metallic"].default_value
    kind = "N" if neon else "M" if metal >= 0.5 else "W" if base in WOOD else "F" if base in FABRIC else "S"
    items.setdefault(item, {})[o["part"]] = (*col, kind)
parts = []
for item in sorted(items):
    inner = ",".join(f'{n}={{{c[0]},{c[1]},{c[2]},"{c[3]}"}}' for n, c in sorted(items[item].items()))
    parts.append(f"{item}={{{inner}}}")
open(out, "w").write("-- généré par studio_colors.py : à fusionner dans la table COLORS de PrepareWeaponSkin\nreturn {" + ",".join(parts) + "}\n")
print("COLORS", len(items))
