"""Construit une vague de l'arsenal (une rareté, 4 classes) dans un .blend rangé Classe > Rareté > Arme.
Usage : python build_wave.py --wave commun --out DIR"""
import sys, os, json, importlib
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
import skinlib

WAVE = sys.argv[sys.argv.index("--wave") + 1]
OUT = sys.argv[sys.argv.index("--out") + 1]
os.makedirs(OUT, exist_ok=True)
mod = importlib.import_module(f"wave_{WAVE}")
CLASS_NAMES = {"Katana": "Samouraï (Katana)", "Shuriken": "Ninja (Shuriken)", "Fan": "Éventail", "Blowgun": "Sarbacane"}
RARITIES = {"Commun": (1, "Commun"), "Rare": (2, "Rare"), "Épique": (3, "Épique"), "Légendaire": (4, "Légendaire"),
            "Mythique": (5, "Mythique"), "Divin": (6, "Divin")}
GENERIC = {
    "Katana": dict(Equip="Dégainé : l'arme monte de la hanche jusqu'en garde.", Idle="Garde : léger balancement de respiration.",
                   Attack="Coupe : armé haut à droite puis taille diagonale.", Inspect="Inspection : l'arme tourne devant les yeux."),
    "Shuriken": dict(Equip="Sortie : l'arme glisse de la manche entre les doigts.", Idle="Prise : petit tremblement entre les doigts.",
                     Attack="Lancer : armé à l'oreille, lancer tournant vers l'avant, la main en reprend une.",
                     Inspect="Inspection : l'arme tourne à plat devant les yeux."),
    "Fan": dict(Equip="Ouverture : l'éventail sort et s'ouvre.", Idle="Garde : l'éventail ondule doucement.",
                Attack="Coup de vent : armé à droite puis balayage.", Inspect="Inspection : l'éventail tourne devant les yeux."),
    "Blowgun": dict(Equip="Mise en joue : le tube monte à la bouche.", Idle="Visée : léger balancement.",
                    Attack="Souffle : inspiration, souffle sec, la fléchette part.", Inspect="Inspection : le tube tourne sur lui-même."),
}

bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.render.fps = skinlib.FPS
root = bpy.data.collections.new(f"KS_Arsenal_{WAVE}")
scene.collection.children.link(root)
meta, cols = [], {}
for fn in mod.SKINS:
    skin, anims = fn()
    cid = skin.meta["ClassId"]
    rk, rname = RARITIES[skin.meta["Rarity"]]
    if cid not in cols:
        cc = bpy.data.collections.new(f"{cid} ({CLASS_NAMES[cid]})")
        root.children.link(cc)
        cr = bpy.data.collections.new(f"{cid} > {rk} {rname}")
        cc.children.link(cr)
        cols[cid] = (cc, cr)
    c_class, c_rar = cols[cid]
    c_skin = bpy.data.collections.new(f"{skin.id} | {skin.meta['DisplayName']}")
    c_rar.children.link(c_skin)
    skin.build(c_skin)
    for name, (length, keys, loop) in anims.items():
        skin.anim(name, length, keys, loop)
    notes = getattr(mod, "NOTES", {}).get(skin.id, {})
    for an, d in skin.anims.items():
        d["Description"] = notes.get(an, GENERIC[cid][an])
    tris = sum(len(o.data.polygons) for o in skin.objects)
    m = dict(skin.meta)
    m.update(ClassName=CLASS_NAMES[cid], RarityRank=rk, RarityName=rname,
             Collection=f"{c_class.name} / {c_rar.name} / {c_skin.name}",
             Bones=list(skin.bones), Parts=[o["part"] for o in skin.objects], Triangles=tris, Animations=skin.anims)
    meta.append(m)
    print("SKIN", skin.id, tris, "tris", len(skin.objects), "parts", list(skin.anims))
txt = bpy.data.texts.new("KS_SKINS_META.json")
txt.write(json.dumps(meta, ensure_ascii=False, indent=1))
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, f"ks_arsenal_{WAVE}.blend"))
with open(os.path.join(OUT, "build_meta.json"), "w", encoding="utf-8") as f:
    json.dump(meta, f, ensure_ascii=False, indent=1)
print("SAVED", len(meta))
