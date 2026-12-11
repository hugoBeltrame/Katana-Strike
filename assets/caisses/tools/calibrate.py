"""Recalcule pity.<palier>.base pour que la moyenne de tirages jusqu'au palier (ou mieux) = targetMean.
Palier le plus rare : calcul exact (somme des probabilités de survie). Paliers suivants : les paliers au-dessus
remettent aussi leur compteur à zéro, donc base est cherchée par simulation (mêmes nombres aléatoires à chaque essai,
600 000'ouvertures). Usage : python3 tools/calibrate.py"""
import json, random
from crate_model import CONFIG, load, chance, ordered_pity, roll, crate_view, crate_pity

MC_ROLLS = 600_000


def mc_mean(cfg, tier, crate):
    rank = {r["id"]: r["rank"] for r in cfg["rarities"]}
    rng, c, hits = random.Random(12345), {}, 0
    for _ in range(MC_ROLLS):
        _, r, c = roll(cfg, crate, c, rng)
        hits += rank[r] >= rank[tier]
    return MC_ROLLS / hits


def stats(t):
    surv, mean, med, p90 = 1.0, 0.0, None, None
    for n in range(1, t["hardPity"] + 1):
        mean += surv
        surv *= 1 - chance(t, n)
        if med is None and surv <= 0.5:
            med = n
        if p90 is None and surv <= 0.1:
            p90 = n
    return mean, med, p90


def solve(t):
    lo, hi = 0.0, 1.0
    for _ in range(200):
        t["base"] = (lo + hi) / 2
        if stats(t)[0] > t["targetMean"]:
            lo = t["base"]
        else:
            hi = t["base"]
    t["base"] = round((lo + hi) / 2, 8)


def solve_mc(cfg, name, crate):
    t = cfg["pity"][name]
    solve(t)  # départ : calcul exact du palier seul (moyenne un peu trop courte avec les paliers au-dessus)
    lo, hi = t["base"] * 0.3, min(1.0, t["base"] * 1.6 + 0.001)
    for _ in range(16):
        t["base"] = (lo + hi) / 2
        if mc_mean(cfg, name, crate) > t["targetMean"]:
            lo = t["base"]
        else:
            hi = t["base"]
    t["base"] = round((lo + hi) / 2, 8)


if __name__ == "__main__":
    full = load()
    for crate in full["crates"]:
        crate.pop("pity", None)
        crate["pity"] = crate_pity(full, crate)  # paliers présents dans la réserve, modèles = pity globale
        cfg = crate_view(full, crate)
        print(f"--- {crate['id']} ({crate['name']})")
        for i, name in enumerate(ordered_pity(cfg)):
            t = cfg["pity"][name]
            if t["softStart"] >= t["hardPity"] or stats(dict(t, base=0.0))[0] < t["targetMean"]:
                raise SystemExit(f"{name} : targetMean {t['targetMean']} impossible avec softStart/softStep/hardPity")
            if i == 0:
                solve(t)
            else:
                solve_mc(cfg, name, crate)
            m, med, p90 = stats(t)
            print(f"{name:11s} base = {t['base']*100:.4f} %  moyenne (palier seul) = {m:.2f}  médiane = {med}  90 % avant {p90}  garanti à {t['hardPity']}")
    with open(CONFIG, "w", encoding="utf-8") as f:
        json.dump(full, f, ensure_ascii=False, indent=2)
        f.write("\n")
