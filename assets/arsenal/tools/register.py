"""ARSENAL-001 : inscrit les armes exportées (assets/arsenal/export/<ItemId>.json) dans les données du jeu.
Usage : python3 assets/arsenal/tools/register.py
  1. assets/caisses/config/crate_config.json : ajoute chaque arme NON Divin à la caisse du Ronin et à la caisse de sa classe
     (réserve de sa rareté). Les armes Divin ne vont JAMAIS dans une caisse (vérifié ici, erreur sinon).
  2. assets/arsenal/luau/ItemConfig_arsenal.luau : lignes à poser dans ItemConfig.Items (bloc entre les repères
     « ARSENAL-001 début / fin », remplacé en entier à chaque passage par l'outil Studio).
Ensuite : python3 assets/caisses/tools/calibrate.py && python3 assets/caisses/tools/simulate.py && python3 assets/caisses/tools/gen_luau.py
"""
import json, os, glob

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
EXPORT = os.path.join(ROOT, "arsenal", "export")
CRATES = os.path.join(ROOT, "caisses", "config", "crate_config.json")
OUT = os.path.join(ROOT, "arsenal", "luau", "ItemConfig_arsenal.luau")

TYPE = {"Katana": "KatanaSkin", "Shuriken": "ShurikenSkin", "Fan": "FanSkin", "Blowgun": "BlowgunSkin"}
CLASS_CRATE = {"Katana": "crate_katana", "Shuriken": "crate_shuriken", "Fan": "crate_eventail", "Blowgun": "crate_sarbacane"}
LABEL = {"Commun": "Commun", "Rare": "Rare", "Epique": "Épique", "Legendaire": "Légendaire", "Mythique": "Mythique", "Divin": "Divin", "Fondateur": "Fondateur"}
ORDER = ["Commun", "Rare", "Epique", "Legendaire", "Mythique", "Divin", "Fondateur"]
PRODUCTS = os.path.join(ROOT, "arsenal", "export", "product_ids.json")  # Divin : { itemId: productId }


def lstr(s):
    return '"' + s.replace("\\", "\\\\").replace('"', '\\"') + '"'


weapons = []
for p in sorted(glob.glob(os.path.join(EXPORT, "skin_*.json"))):
    m = json.load(open(p))
    weapons.append(m)
weapons.sort(key=lambda m: (m["classId"], ORDER.index(m["rarity"]), m["itemId"]))
products = {k: v for k, v in json.load(open(PRODUCTS)).items() if not k.startswith("_")} if os.path.exists(PRODUCTS) else {}

cfg = json.load(open(CRATES))
crates = {c["id"]: c for c in cfg["crates"]}
added = 0
NO_CRATE = ("Divin", "Fondateur")  # Divin = Robux ; Fondateur = code FONDATEUR (CodeConfig) : jamais en caisse
for m in weapons:
    if m["rarity"] in NO_CRATE:
        continue
    for cid in ("crate_ronin", CLASS_CRATE[m["classId"]]):
        pool = crates[cid]["pool"].setdefault(m["rarity"], [])
        if m["itemId"] not in pool:
            pool.append(m["itemId"])
            added += 1
# garde-fou : aucune arme Divin dans aucune caisse
divin = {m["itemId"] for m in weapons if m["rarity"] in NO_CRATE}
for c in cfg["crates"]:
    for r, pool in c["pool"].items():
        assert r not in NO_CRATE, f"rareté {r} dans {c['id']}"
        bad = divin.intersection(pool)
        assert not bad, f"arme Divin dans {c['id']} : {bad}"
json.dump(cfg, open(CRATES, "w"), ensure_ascii=False, indent=2)

lines = ["\t-- ARSENAL-001 début (généré par assets/arsenal/tools/register.py, ne pas modifier à la main)"]
cur = None
for m in weapons:
    if m["classId"] != cur:
        cur = m["classId"]
        lines.append(f"\t-- Arsenal · {cur}")
    tail = " },"
    if m["rarity"] == "Fondateur":
        tail = ", exclusive = true }, -- FOND-001 : code FONDATEUR uniquement (jamais en caisse, en vente ni recyclable)"
    if m["rarity"] == "Divin":
        tail = f", productId = {int(products.get(m['itemId'], 0))} }}, -- Developer Product (399 R$), jamais en caisse"
    lines.append(f"\t{m['itemId']} = {{ type = {lstr(TYPE[m['classId']])}, classId = {lstr(m['classId'])}, "
                 f"name = {lstr(m['name'])}, rarity = {lstr(LABEL[m['rarity']])}, price = nil, arsenal = true" + tail)
lines.append("\t-- ARSENAL-001 fin")
os.makedirs(os.path.dirname(OUT), exist_ok=True)
open(OUT, "w", encoding="utf-8").write("\n".join(lines) + "\n")
print(f"{len(weapons)} armes ; {added} ajouts dans les caisses ; {len(divin)} Divin hors caisse ; {OUT}")
