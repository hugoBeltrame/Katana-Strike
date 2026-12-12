"""Fusionne build_meta.json + _export_paths.json -> skins_meta.json, skins_meta.csv, WeaponSkinsStock.luau, tableau markdown."""
import json, csv, sys, os
D = sys.argv[1]
meta = json.load(open(os.path.join(D, "build_meta.json"), encoding="utf-8"))
paths = json.load(open(os.path.join(D, "_export_paths.json")))
order = {"Katana": 0, "Fan": 1, "Blowgun": 2, "Shuriken": 3}
meta.sort(key=lambda m: (order[m["ClassId"]], m["RarityRank"]))
for m in meta:
    p = paths[m["ItemId"]]
    m["Folder"] = p
    m["ModelFbx"] = f"{p}/{m['ItemId']}.fbx"
    for an, a in m["Animations"].items():
        a["Fbx"] = f"{p}/{m['ItemId']}_{an}.fbx"
    m["Preview"] = f"{p}/apercu.jpg"
json.dump(meta, open(os.path.join(D, "skins_meta.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
with open(os.path.join(D, "skins_meta.csv"), "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f, delimiter=";")
    w.writerow(["ItemId", "Nom", "Classe", "ClassId", "Rareté", "Rang", "Concept", "Os animés", "Triangles", "Equip (s)", "Idle (s, boucle)",
                "Attack (s)", "Inspect (s)", "Dossier"])
    for m in meta:
        A = m["Animations"]
        w.writerow([m["ItemId"], m["DisplayName"], m["ClassName"], m["ClassId"], m["RarityName"], m["RarityRank"], m["Concept"],
                    ", ".join(b for b in m["Bones"] if b != "Root"), m["Triangles"], A["Equip"]["seconds"], A["Idle"]["seconds"],
                    A["Attack"]["seconds"], A["Inspect"]["seconds"], m["Folder"]])
def lq(s):
    return '"' + s.replace("\\", "\\\\").replace('"', '\\"') + '"'
L = ["--!strict", "-- Stock des skins d'armes (Blender, non branchés). Généré par make_meta.py, ne pas éditer à la main.",
     "-- Données de modèle et d'animation seulement : prix et disponibilité restent dans ItemConfig (Hugo).", "",
     "export type AnimInfo = { Frames: number, Fps: number, Seconds: number, Loop: boolean, Description: string }",
     "export type WeaponSkinStock = {", "\tItemId: string, DisplayName: string, ClassId: string, Rarity: string, RarityRank: number,",
     "\tConcept: string, Bones: { string }, Animations: { [string]: AnimInfo }, SourceFolder: string,", "}", "",
     "local Stock: { WeaponSkinStock } = {"]
for m in meta:
    L.append("\t{")
    for k in ("ItemId", "DisplayName", "ClassId", "Rarity"):
        L.append(f"\t\t{k} = {lq(m[k])},")
    L.append(f"\t\tRarityRank = {m['RarityRank']},")
    L.append(f"\t\tConcept = {lq(m['Concept'])},")
    L.append("\t\tBones = { " + ", ".join(lq(b) for b in m["Bones"]) + " },")
    L.append("\t\tAnimations = {")
    for an, a in m["Animations"].items():
        L.append(f"\t\t\t{an} = {{ Frames = {a['frames']}, Fps = {a['fps']}, Seconds = {a['seconds']}, Loop = {str(a['loop']).lower()}, Description = {lq(a['Description'])} }},")
    L.append("\t\t},")
    L.append(f"\t\tSourceFolder = {lq('combat/skins-armes/' + m['Folder'])},")
    L.append("\t},")
L += ["}", "", "return table.freeze(Stock)", ""]
open(os.path.join(D, "WeaponSkinsStock.luau"), "w", encoding="utf-8").write("\n".join(L))
rows = ["| Classe | Rareté | ItemId | Nom | Concept (géométrie propre) | Pièces animées | Tris | Equip / Idle / Attack / Inspect |", "|---|---|---|---|---|---|---|---|"]
for m in meta:
    A = m["Animations"]
    rows.append(f"| {m['ClassName']} | {m['RarityName']} | `{m['ItemId']}` | {m['DisplayName']} | {m['Concept']} | "
                f"{', '.join(b for b in m['Bones'] if b != 'Root') or '—'} | {m['Triangles']} | "
                f"{A['Equip']['seconds']} s / {A['Idle']['seconds']} s (boucle) / {A['Attack']['seconds']} s / {A['Inspect']['seconds']} s |")
open(os.path.join(D, "_table.md"), "w", encoding="utf-8").write("\n".join(rows) + "\n")
print("META", len(meta))
