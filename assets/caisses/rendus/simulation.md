# Vérification des taux des caisses

Simulation : 300 joueurs × 15000 caisses = 4 500 000 ouvertures (graine 7)

| Rareté | Part observée | 1 sur | Taux par skin (÷4) |
|---|---|---|---|
| Mythique | 0.332 % | 301.3 | 0.083 % |
| Légendaire | 1.666 % | 60.0 | 0.417 % |
| Épique | 10.487 % | 9.5 | 2.622 % |
| Commun / Rare | 87.515 % | 1.1 | 21.879 % |

| Palier (ou mieux) | Moyenne visée | Moyenne observée | Médiane | Écart max | Garanti à |
|---|---|---|---|---|---|
| Mythique | 300 | 298.05 | 356 | 384 | 420 |
| Legendaire | 50 | 49.95 | 61 | 72 | 72 |
| Epique | 8 | 8.01 | 9 | 10 | 10 |

OK    Mythique : moyenne 298.1 tirages (visé 300, tolérance 2 %)
OK    Mythique : premier Mythique en 300.4 tirages en moyenne (visé 300, tolérance 3 %)
OK    Mythique : jamais plus de 420 tirages sans Mythique ou mieux (max 384)
OK    Legendaire : jamais plus de 72 tirages sans Legendaire ou mieux (max 72)
OK    Epique : jamais plus de 10 tirages sans Epique ou mieux (max 10)
OK    Légendaire ou mieux : moyenne 49.95 (visé 50, tolérance 5 %)
OK    Épique ou mieux : moyenne 8.01 (visé 8, tolérance 5 %)
OK    Chaque ouverture donne un skin (aucun tirage vide)
OK    Plus la rareté est haute, plus elle est rare
OK    Rare : les 4 skins sortent autant (écart 0.3 %)
OK    Epique : les 4 skins sortent autant (écart 1.1 %)
OK    Legendaire : les 4 skins sortent autant (écart 1.0 %)
OK    Mythique : les 4 skins sortent autant (écart 4.2 %)
Premier Mythique : 300/300 joueurs l'ont eu en 15000 caisses, moyenne 300.4, médiane 357, max 373.

Calcul exact (palier seul) :
- Mythique : base 0.1047 %, hausse de 1.5 pts par tirage dès le 351e, garanti au 420e → moyenne 300.00, médiane 356, 90 % avant 365
- Legendaire : base 0.5752 %, hausse de 6.0 pts par tirage dès le 59e, garanti au 72e → moyenne 52.82, médiane 61, 90 % avant 65
- Epique : base 3.3727 %, hausse de 30.0 pts par tirage dès le 9e, garanti au 10e → moyenne 8.38, médiane 10, 90 % avant 10

Taux affichés avant achat (config/display_odds.json) : Rare 87.51 %, Epique 10.49 %, Legendaire 1.67 %, Mythique 0.33 %
