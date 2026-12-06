"""Vérifie la distribution par simulation (même algorithme que CrateRoll.luau).
Usage : python3 tools/simulate.py [--players 2000] [--rolls 1500] [--seed 7] [--out rendus/simulation.md]
Échec (code 1) si une vérification ne passe pas."""
import argparse, json, random, statistics, sys, os
from collections import Counter
from crate_model import load, roll, ordered_pity
from calibrate import stats

ap = argparse.ArgumentParser()
ap.add_argument("--players", type=int, default=300)
ap.add_argument("--rolls", type=int, default=15000)
ap.add_argument("--seed", type=int, default=7)
ap.add_argument("--out", default=None)
a = ap.parse_args()

cfg = load(); crate = cfg["crates"][0]
rank = {r["id"]: r["rank"] for r in cfg["rarities"]}
rng = random.Random(a.seed)
rar, items = Counter(), Counter()
gaps = {t: [] for t in ordered_pity(cfg)}
first_myth = []
for p in range(a.players):
    c, last = {}, {t: 0 for t in gaps}
    got_myth = None
    for i in range(1, a.rolls + 1):
        it, r, c = roll(cfg, crate, c, rng)
        rar[r] += 1; items[it] += 1
        for t in gaps:
            if rank[r] >= rank[t]:
                gaps[t].append(i - last[t]); last[t] = i
        if r == "Mythique" and got_myth is None:
            got_myth = i
    first_myth.append(got_myth)
N = a.players * a.rolls
lines, ok = [], True
def check(cond, msg):
    global ok
    ok &= cond
    lines.append(("OK   " if cond else "ÉCHEC") + " " + msg)

lines.append(f"Simulation : {a.players} joueurs × {a.rolls} caisses = {N:,} ouvertures (graine {a.seed})".replace(",", " "))
lines.append("")
lines.append("| Rareté | Part observée | 1 sur | Taux par skin (÷4) |")
lines.append("|---|---|---|---|")
for r in sorted(cfg["rarities"], key=lambda r: -r["rank"]):
    share = rar[r["id"]] / N
    lines.append(f"| {r['label']} | {share*100:.3f} % | {1/share:.1f} | {share*100/4:.3f} % |")
lines.append("")
lines.append("| Palier (ou mieux) | Moyenne visée | Moyenne observée | Médiane | Écart max | Garanti à |")
lines.append("|---|---|---|---|---|---|")
for t, g in gaps.items():
    pc = cfg["pity"][t]
    lines.append(f"| {t} | {pc['targetMean']} | {statistics.mean(g):.2f} | {statistics.median(g):.0f} | {max(g)} | {pc['hardPity']} |")
lines.append("")
gm = statistics.mean(gaps["Mythique"])
check(abs(gm - 300) / 300 < 0.02, f"Mythique : moyenne {gm:.1f} tirages (visé 300, tolérance 2 %)")
fmm = statistics.mean([x for x in first_myth if x])
check(abs(fmm - 300) / 300 < 0.03, f"Mythique : premier Mythique en {fmm:.1f} tirages en moyenne (visé 300, tolérance 3 %)")
for t, g in gaps.items():
    check(max(g) <= cfg["pity"][t]["hardPity"], f"{t} : jamais plus de {cfg['pity'][t]['hardPity']} tirages sans {t} ou mieux (max {max(g)})")
lo = gaps["Legendaire"]; ep = gaps["Epique"]
check(abs(statistics.mean(lo) - 50) / 50 < 0.05, f"Légendaire ou mieux : moyenne {statistics.mean(lo):.2f} (visé 50, tolérance 5 %)")
check(abs(statistics.mean(ep) - 8) / 8 < 0.05, f"Épique ou mieux : moyenne {statistics.mean(ep):.2f} (visé 8, tolérance 5 %)")
check(sum(rar.values()) == N, "Chaque ouverture donne un skin (aucun tirage vide)")
ranks = [rank[r] for r in sorted(rar, key=lambda k: rank[k])]
shares = [rar[r] for r in sorted(rar, key=lambda k: rank[k])]
check(all(shares[i] > shares[i + 1] for i in range(len(shares) - 1)), "Plus la rareté est haute, plus elle est rare")
for tier, pool in crate["pool"].items():
    cnt = [items[i] for i in pool]
    spread = (max(cnt) - min(cnt)) / statistics.mean(cnt)
    check(spread < 0.12 if tier != "Mythique" else spread < 0.25, f"{tier} : les 4 skins sortent autant (écart {spread*100:.1f} %)")
# pity : distribution du premier Mythique
fm = [x for x in first_myth if x]
lines.append(f"Premier Mythique : {len(fm)}/{a.players} joueurs l'ont eu en {a.rolls} caisses, moyenne {statistics.mean(fm):.1f}, médiane {statistics.median(fm):.0f}, max {max(fm)}.")
# exact
lines.append("")
lines.append("Calcul exact (palier seul) :")
for t, pc in cfg["pity"].items():
    if t == "_doc": continue
    m, med, p90 = stats(pc)
    lines.append(f"- {t} : base {pc['base']*100:.4f} %, hausse de {pc['softStep']*100:.1f} pts par tirage dès le {pc['softStart']+1}e, garanti au {pc['hardPity']}e → moyenne {m:.2f}, médiane {med}, 90 % avant {p90}")
# taux à afficher avant achat (part à long terme de chaque rareté, pity comprise), arrondis, total = 100
disp = {r["id"]: round(rar[r["id"]] / N * 100, 2) for r in cfg["rarities"]}
low = min(cfg["rarities"], key=lambda r: r["rank"])["id"]
disp[low] = round(100 - sum(v for k, v in disp.items() if k != low), 2)
json.dump(disp, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "config", "display_odds.json"), "w"), indent=2)
lines.append("")
lines.append("Taux affichés avant achat (config/display_odds.json) : " + ", ".join(f"{k} {v} %" for k, v in disp.items()))
txt = "\n".join(lines)
print(txt)
if a.out:
    open(a.out, "w", encoding="utf-8").write("# Vérification des taux des caisses\n\n" + txt + "\n")
sys.exit(0 if ok else 1)
