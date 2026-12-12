"""config/crate_config.json + config/display_odds.json -> luau/CrateConfig.luau (ne pas modifier le .luau à la main).
Usage : python3 tools/gen_luau.py"""
import json, os
from crate_model import CONFIG, load

HERE = os.path.dirname(os.path.abspath(__file__))
cfg = load()
odds = json.load(open(os.path.join(HERE, "..", "config", "display_odds.json")))


def lstr(s):
    return '"' + s.replace("\\", "\\\\").replace('"', '\\"') + '"'


def num(x):
    return repr(float(x)) if isinstance(x, float) else str(x)


L = []
w = L.append
w("--!strict")
w("-- ReplicatedStorage/Shared/Config/CrateConfig — CRATE-001. FICHIER GÉNÉRÉ par assets/caisses/tools/gen_luau.py")
w("-- depuis assets/caisses/config/crate_config.json : modifier le JSON puis relancer calibrate.py, simulate.py, gen_luau.py.")
w("-- Le prix des caisses n'est PAS ici : il est dans ItemConfig (Hugo), ItemId = id de la caisse, type \"Crate\".")
w("")
w("export type Rarity = { id: string, rank: number, label: string, color: Color3, duplicateRefund: number }")
w("export type Pity = { targetMean: number, softStart: number, softStep: number, hardPity: number, base: number }")
w("export type Crate = { id: string, name: string, shortName: string?, description: string, kind: string, color: Color3, pityGroup: string, maxPerPurchase: number, pool: { [string]: { string } }, pity: { [string]: Pity }, displayOdds: { [string]: number } }")
w("")
w("local CrateConfig = {}")
w("")
w("CrateConfig.Version = " + str(cfg["version"]))
w("-- Respecter PolicyService.ArePaidRandomItemsRestricted (obligatoire si la devise s'achète un jour en Robux)")
w("CrateConfig.RespectPaidRandomItemsPolicy = true")
w("CrateConfig.OpenCooldown = 1.0 -- secondes entre deux ouvertures (anti double clic, en plus du verrou serveur)")
w("CrateConfig.HistorySize = 20 -- dernières ouvertures gardées dans le profil")
w("")
w("CrateConfig.Rarities = {")
for r in sorted(cfg["rarities"], key=lambda r: r["rank"]):
    c = r["color"]
    w(f"\t{{ id = {lstr(r['id'])}, rank = {r['rank']}, label = {lstr(r['label'])}, color = Color3.fromRGB({c[0]}, {c[1]}, {c[2]}), duplicateRefund = {r['duplicateRefund']} }},")
w("} :: { Rarity }")
w("")
w("CrateConfig.RarityById = {} :: { [string]: Rarity }")
w("for _, r in CrateConfig.Rarities do")
w("\tCrateConfig.RarityById[r.id] = r")
w("end")
w("")
w("-- Modèles de pity (chaque caisse a sa propre copie calibrée dans Crates[id].pity, paliers présents seulement)")
w("-- p_T(n) = 1 si n >= hardPity, sinon min(1, base + max(0, n - softStart) * softStep) ; base calibrée pour targetMean")
w("CrateConfig.Pity = {")
for k, t in cfg["pity"].items():
    if k == "_doc":
        continue
    w(f"\t{k} = {{ targetMean = {t['targetMean']}, softStart = {t['softStart']}, softStep = {num(t['softStep'])}, hardPity = {t['hardPity']}, base = {num(t['base'])} }},")
w("} :: { [string]: Pity }")
w("")
w("CrateConfig.Crates = {")
for c in cfg["crates"]:
    w(f"\t{c['id']} = {{")
    w(f"\t\tid = {lstr(c['id'])},")
    w(f"\t\tname = {lstr(c['name'])},")
    if c.get("shortName"):
        w(f"\t\tshortName = {lstr(c['shortName'])}, -- onglet de la boutique")
    w(f"\t\tdescription = {lstr(c['description'])},")
    w(f"\t\tkind = {lstr(c.get('kind', 'weapon'))}, -- weapon | title | effect (animation de révélation)")
    col = c.get("color", [70, 14, 18])
    w(f"\t\tcolor = Color3.fromRGB({col[0]}, {col[1]}, {col[2]}), -- laque de la caisse")
    w(f"\t\tpityGroup = {lstr(c.get('pityGroup', c['id']))},")
    w(f"\t\tmaxPerPurchase = {c['maxPerPurchase']},")
    w("\t\tpool = {")
    for tier, items in c["pool"].items():
        w(f"\t\t\t{tier} = {{ " + ", ".join(lstr(i) for i in items) + " },")
    w("\t\t},")
    w("\t\tpity = {")
    for k, t in c.get("pity", {}).items():
        w(f"\t\t\t{k} = {{ targetMean = {t['targetMean']}, softStart = {t['softStart']}, softStep = {num(t['softStep'])}, hardPity = {t['hardPity']}, base = {num(t['base'])} }},")
    w("\t\t},")
    w("\t\tdisplayOdds = { -- % affichés avant l'achat (simulate.py)")
    for k, v in odds.get(c["id"], {}).items():
        w(f"\t\t\t{k} = {v},")
    w("\t\t},")
    w("\t},")
w("} :: { [string]: Crate }")
w("")
w("-- Arme d'un skin (pour l'animation de révélation) : préfixe de l'ItemId")
w("CrateConfig.WeaponOf = {")
for k, v in cfg["weaponOf"].items():
    w(f"\t{{ prefix = {lstr(k)}, weapon = {lstr(v)} }},")
w("} :: { { prefix: string, weapon: string } }")
w("")
w("return table.freeze(CrateConfig)")
out = os.path.join(HERE, "..", "luau", "CrateConfig.luau")
open(out, "w", encoding="utf-8").write("\n".join(L) + "\n")
print("écrit", os.path.normpath(out))
