"""Copie Python exacte de luau/CrateRoll.luau (même algorithme, même ordre des tirages).
Sert aux outils (calibrate.py, simulate.py). Si CrateRoll.luau change, changer ce fichier aussi."""
import json, os, random

HERE = os.path.dirname(os.path.abspath(__file__))
CONFIG = os.path.join(HERE, "..", "config", "crate_config.json")


def load(path=CONFIG):
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def crate_view(cfg, crate):
    """Vue « une caisse » : pity = celle de la caisse (paliers présents dans sa réserve seulement, base calibrée
    pour CETTE caisse par calibrate.py). Chaque caisse a ses propres compteurs (pityGroup = id de la caisse)."""
    v = dict(cfg)
    v["pity"] = crate_pity(cfg, crate)
    return v


def crate_pity(cfg, crate):
    if "pity" in crate:
        return crate["pity"]
    out = {}
    for tier, t in cfg["pity"].items():
        if tier != "_doc" and crate["pool"].get(tier):
            out[tier] = dict(t)
    return out


def chance(t, n):
    """Probabilité d'obtenir le palier (ou mieux) au n-ième tirage depuis le dernier (n >= 1)."""
    if n >= t["hardPity"]:
        return 1.0
    return min(1.0, t["base"] + max(0, n - t["softStart"]) * t["softStep"])


def ordered_pity(cfg):
    """Paliers avec pity, du plus rare au moins rare."""
    rank = {r["id"]: r["rank"] for r in cfg["rarities"]}
    return sorted(cfg["pity"].keys() - {"_doc"}, key=lambda k: -rank[k])


def roll(cfg, crate, counters, rng):
    """counters : {palier: tirages depuis le dernier palier-ou-mieux}. Renvoie (itemId, rareté, nouveaux compteurs)."""
    rank = {r["id"]: r["rank"] for r in cfg["rarities"]}
    lowest = min(cfg["rarities"], key=lambda r: r["rank"])["id"]
    # Un seul nombre u : palier T choisi si u < P(T ou mieux). P(T ou mieux) = max(chance(T), P(palier au-dessus)),
    # donc chaque palier « ou mieux » suit exactement sa courbe calibrée.
    u = rng.random()
    chosen, cum = lowest, 0.0
    for tier in ordered_pity(cfg):
        cum = max(cum, chance(cfg["pity"][tier], counters.get(tier, 0) + 1))
        if u < cum:
            chosen = tier
            break
    # repli si la réserve de ce palier est vide : on descend (une caisse donne toujours un skin)
    by_rank = sorted(cfg["rarities"], key=lambda r: -r["rank"])
    ids = [r["id"] for r in by_rank]
    i = ids.index(chosen)
    while not crate["pool"].get(ids[i]):
        i = (i + 1) % len(ids)
    chosen = ids[i]
    pool = crate["pool"][chosen]
    item = pool[int(rng.random() * len(pool))]
    new = {}
    for tier in ordered_pity(cfg):
        new[tier] = 0 if rank[chosen] >= rank[tier] else counters.get(tier, 0) + 1
    return item, chosen, new
