"""Vérifie la distribution de CHAQUE caisse par simulation (même algorithme que CrateRoll.luau).
Usage : python3 tools/simulate.py [--players 150] [--rolls 10000] [--seed 7] [--out rendus/simulation.md]
Écrit config/display_odds.json (taux à afficher avant achat, par caisse). Échec (code 1) si une vérification ne passe pas."""
import argparse, json, random, statistics, sys, os
from collections import Counter
from crate_model import load, roll, ordered_pity, crate_view
from calibrate import stats

ap = argparse.ArgumentParser()
ap.add_argument("--players", type=int, default=150)
ap.add_argument("--rolls", type=int, default=10000)
ap.add_argument("--seed", type=int, default=7)
ap.add_argument("--out", default=None)
a = ap.parse_args()

full = load()
rank = {r["id"]: r["rank"] for r in full["rarities"]}
label = {r["id"]: r["label"] for r in full["rarities"]}
lines, ok, disp_all = [], True, {}


def check(cond, msg):
    global ok
    ok &= cond
    lines.append(("OK   " if cond else "ÉCHEC") + " " + msg)


for crate in full["crates"]:
    cfg = crate_view(full, crate)
    rng = random.Random(a.seed)
    rar, items = Counter(), Counter()
    tiers = ordered_pity(cfg)
    gaps = {t: [] for t in tiers}
    first_top = []
    for p in range(a.players):
        c, last, got = {}, {t: 0 for t in gaps}, None
        for i in range(1, a.rolls + 1):
            it, r, c = roll(cfg, crate, c, rng)
            rar[r] += 1; items[it] += 1
            for t in gaps:
                if rank[r] >= rank[t]:
                    gaps[t].append(i - last[t]); last[t] = i
            if tiers and r == tiers[0] and got is None:
                got = i
        first_top.append(got)
    N = a.players * a.rolls
    lines.append(f"## {crate['name']} (`{crate['id']}`)")
    lines.append(f"{a.players} joueurs × {a.rolls} caisses = {N:,} ouvertures".replace(",", " "))
    lines.append("")
    lines.append("| Rareté | Skins | Part observée | 1 sur |")
    lines.append("|---|---|---|---|")
    present = [r for r in sorted(full["rarities"], key=lambda r: -r["rank"]) if crate["pool"].get(r["id"])]
    for r in present:
        share = rar[r["id"]] / N
        lines.append(f"| {r['label']} | {len(crate['pool'][r['id']])} | {share*100:.3f} % | {1/share:.1f} |" if share else f"| {r['label']} | 0 | 0 | — |")
    lines.append("")
    for t, g in gaps.items():
        pc = cfg["pity"][t]
        mean = statistics.mean(g) if g else float("inf")
        tol = 0.03 if t == tiers[0] else 0.05
        check(abs(mean - pc["targetMean"]) / pc["targetMean"] < tol, f"{label[t]} ou mieux : moyenne {mean:.2f} (visé {pc['targetMean']}), garanti au {pc['hardPity']}e")
        check(max(g) <= pc["hardPity"], f"{label[t]} : jamais plus de {pc['hardPity']} ouvertures (max {max(g)})")
    check(sum(rar.values()) == N, "chaque ouverture donne un objet de la caisse")
    shares = [rar[r["id"]] for r in reversed(present)]
    check(all(shares[i] > shares[i + 1] for i in range(len(shares) - 1)), "plus la rareté est haute, plus elle est rare")
    for tier, pool in crate["pool"].items():
        if len(pool) > 1:
            cnt = [items[i] for i in pool]
            spread = (max(cnt) - min(cnt)) / statistics.mean(cnt)
            check(spread < (0.3 if rank[tier] >= 3 else 0.12), f"{label[tier]} : les {len(pool)} objets sortent autant (écart {spread*100:.1f} %)")
    disp = {r["id"]: round(rar[r["id"]] / N * 100, 2) for r in present}
    low = present[-1]["id"]
    disp[low] = round(100 - sum(v for k, v in disp.items() if k != low), 2)
    disp_all[crate["id"]] = disp
    lines.append("Taux affichés : " + ", ".join(f"{label[k]} {v} %" for k, v in disp.items()))
    lines.append("")

json.dump(disp_all, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "config", "display_odds.json"), "w"), indent=2)
txt = "\n".join(lines)
print(txt)
if a.out:
    open(a.out, "w", encoding="utf-8").write("# Vérification des taux des caisses\n\n" + txt + "\n")
sys.exit(0 if ok else 1)
