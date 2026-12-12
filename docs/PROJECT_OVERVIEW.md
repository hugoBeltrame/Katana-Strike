# PROJECT_OVERVIEW — Katana Strike

> Dernière mise à jour : 2026-12-05 · Propriétaire du document : Hugo

## 1. Pitch
**Katana Strike** est un jeu Roblox de combat compétitif multijoueur (Luau). Les combats sont courts,
techniques et lisibles : réflexes, timing, placement, esquive et blocage. Le joueur choisit une classe,
rejoint un lobby, forme un groupe avec ses amis et lance une recherche de partie en Unranked ou en Ranked.

## 2. Boucle de jeu
1. Le joueur arrive dans le **lobby** (menu principal : Jouer, Classement, Profil, Inventaire, Boutique, Paramètres).
2. Il crée ou rejoint un **groupe** (invitations, chef de groupe, expulsion).
3. Le chef choisit le **mode** (Unranked / Ranked) et le **format** (1v1, 2v2, 3v3), puis lance la recherche.
4. Le **matchmaking** (interserveurs) trouve des adversaires de niveau comparable et téléporte tout le monde sur un serveur de match.
5. Le **match** se joue en manches : **BO3 en Unranked** (2 manches gagnantes), **BO5 en Ranked** (3 manches gagnantes).
6. Fin du match : MMR, statistiques, XP, pièces, compteur de déblocage du Ranked, puis **retour au lobby**.

## 3. Classes (V1)
| Capacité | Katana | Shuriken |
|---|---|---|
| Attaque principale | Sabre (corps à corps) | Shurikens (distance) |
| Attaque à distance | Non | Oui |
| Blocage | Oui (parade parfaite possible plus tard) | **Non** |
| Esquive courte | Oui | Oui |
| Projection avant (dash long) | Oui | **JAMAIS** |
| Tir individuel | Non | Oui |
| Tir triple (courte distance) | Non | Oui |
| Munitions + rechargement | Non | Oui |

- **Katana** : attaque au sabre (dégâts, hitbox, animation, cooldown), blocage (état dédié, dégâts réduits ou annulés),
  esquive courte directionnelle, **projection vers l'avant** (distance supérieure à l'esquive, cooldown propre).
- **Shuriken** : tir individuel à distance, tir triple à courte distance (le type de tir dépend de la distance de la cible
  et des règles de `CombatConfig`), munitions limitées, rechargement d'une durée configurable, esquive classique uniquement.
- Toutes les valeurs (dégâts, cooldowns, distances, vitesses, durées, munitions, rechargement) sont dans `CombatConfig` / modules de classe.
- Ajouter une classe = un module de config + un module de capacités, sans toucher au système de combat.

### États du joueur
`Idle` · `Attacking` · `Blocking` · `Dodging` · `Dashing` (Katana) · `Reloading` (Shuriken) · `Stunned` · `Dead`
Un seul état à la fois, transitions contrôlées par le serveur (`StateService`).

## 4. Modes et formats
| | Unranked | Ranked |
|---|---|---|
| Format de match | BO3 | BO5 |
| MMR | Caché, jamais affiché | Visible via le rang |
| Accès | Libre | Après **10 victoires** (définitif) |
| Formats | 1v1 · 2v2 · 3v3 | 1v1 · 2v2 · 3v3 |
| MMR par format | Indépendant | Indépendant |

## 5. Lobby et groupes
Créer, rejoindre, quitter un groupe ; inviter des amis ; accepter / refuser ; le chef expulse, choisit le mode et le format,
lance la recherche. Un joueur ne peut être que dans un seul groupe. La taille du groupe doit être compatible avec le format,
et tous les membres doivent être disponibles (pas déjà en recherche ou en match).

## 6. Compétitif
- **MMR caché Unranked** : protège les débutants, prend en compte victoires, défaites, nombre de matchs et incertitude.
- **Ranked** : rangs **Fer, Bronze, Or, Platine, Diamant, Émeraude, Master, God**, seuils de MMR configurables,
  divisions possibles, promotions / rétrogradations, saisons et récompenses de fin de saison, classement par format.
- **Déblocage du Ranked** : 10 victoires comptées côté serveur, les défaites ne retirent rien.

## 7. Progression et économie
- Niveau général indépendant du Ranked, courbe d'XP, récompenses par niveau et paliers.
- Pièces gagnées en jouant, boutique de cosmétiques (skins de katana, skins de shuriken, effets visuels, titres).
- Inventaire : objets possédés et équipés. **Les cosmétiques ne donnent jamais d'avantage compétitif.**

## 8. Interfaces
Menu principal, lobby / groupe, matchmaking, HUD de combat (vie, cooldowns, compétences, munitions, rechargement,
score des manches, compte à rebours), profil, Ranked, inventaire, boutique, progression. PC, mobile et console.

## 9. Évolutivité visée
Nouvelles classes, armes, capacités, cartes, modes, cosmétiques, saisons, événements, récompenses exclusives.

## 10. Hors périmètre V1
(D-048 : les achats en Robux sont désormais en V1, pour les tenues Divin uniquement.)
Parade parfaite (prévue mais non développée), modes autres que 1v1/2v2/3v3, classes autres que Katana et Shuriken.
