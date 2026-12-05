# PLAN — Combat en première personne, animations et déplacements

> Rédigé le 2026-12-05 par Hugo (IA) à partir de la demande de Hugo. Statut : **accepté (D-022)** : Hugo a décidé que son IA fait tout le chantier ; double saut et wall jump pour les deux classes.
> Rien n'a encore été modifié dans Studio pour ce plan.

## 1. Ce qui existe aujourd'hui (analyse en lecture seule)

| Élément | Où | Propriétaire | État |
|---|---|---|---|
| Caméra | `StarterPlayer.CameraMode = Classic` (troisième personne, zoom 128) | — | aucune vue à la première personne |
| Entrées | `StarterPlayerScripts/Combat/InputController` | Colin | Clic = attaque, F / clic droit = blocage **maintenu**, Q = esquive, E = dash, R = recharge |
| Animations | `Assets/Animations/{Katana,Shuriken,Common}` + `AnimationController` | Colin | 11 animations troisième personne (Attack, Block, Dash, Throw, ThrowTriple, Reload, Run, RunR6, Dodge, Stunned, Death), publiées sur le compte de Colin |
| Course | `StarterPlayerScripts/Combat/MovementController` | Colin | animation de course + traînées de flou (vidéo 03.45) ; **pas de vraie touche de course**, pas de double saut ni de wall jump |
| Déplacements spéciaux | `ServerScriptService/Combat/MovementService` | Colin | déplacement piloté par le serveur (esquive, dash), arrêt avant les murs, anti-téléportation basé sur la vitesse de marche |
| Katana | `Shared/Classes/Katana`, `Combat/Abilities/Katana` | Colin | Slash 20 dégâts ; Dodge 10 studs ; Dash 22 studs, cooldown 5 s ; blocage maintenu (dégâts × 0,2, angle 120°) |
| Esquive | `Combat/Abilities/_Dodge` | Colin | commune aux deux classes, invulnérabilité 0,15 s ; pas de transparence |
| Shuriken | `Shared/Classes/Shuriken`, `Combat/Abilities/Shuriken` | Colin | **6** munitions, recharge 1,8 s ; un seul bouton « Throw », le serveur choisit simple ou triple selon la distance ; triple = 2 munitions ; projectiles simulés serveur (raycast par pas), arrêt aux murs ; visuel client = boules |
| États | `Combat/StateService` | Colin | Idle, Attacking, Blocking, Dodging, Dashing, Reloading, Stunned (0,5 s), Dead |
| Modèles | `Assets/Cosmetics` | Colin | 5 katanas 3D (Blender, COS-002) ; shurikens basiques |
| Blender | `C:\Program Files\Blender Foundation\Blender 5.3` | Hugo (PC) | utilisable en ligne de commande (déjà utilisé pour un autre jeu) ; pas de MCP Blender |

## 2. Contraintes à connaître avant de commencer

1. **Propriété** : tout ce qui est demandé est dans les dossiers de **Colin** (combat, classes, animations, effets, HUD, déplacements). D'après `CLAUDE.md` §4, il faut son accord, et son IA travaille actuellement sur ces mêmes fichiers (ANIM-001, HUD-001) : deux IA sur les mêmes scripts = risque d'écrasement.
2. **Animations Roblox** : une animation ne se joue dans un jeu que si elle appartient au **propriétaire du jeu** (compte de Colin aujourd'hui, D-007). Les animations créées avec Blender sur le PC de Hugo devront être **publiées depuis le compte de Colin** (ou depuis un groupe Roblox si le jeu y passe). C'est déjà le cas des animations actuelles (D-019).
3. **Règle du Shuriken** : `CLAUDE.md` §1 dit « le Shuriken n'a aucune capacité de déplacement autre que l'esquive ». La demande ajoute double saut et wall jump au Shuriken (et la course pour tous) : il faut modifier cette règle (la projection longue reste réservée au Katana).
4. **Changements de règles de jeu** (à inscrire dans `DECISIONS.md`) : la parade de 0,5 s remplace le blocage maintenu ; deux boutons de tir au lieu du choix automatique ; triple tir = 3 munitions ; chargeur de 12 ; dash beaucoup plus long ; vue à la première personne obligatoire en combat et à l'entraînement.
5. **Vidéos de référence** : la vidéo de 03.45 montre la course actuelle (troisième personne, traînées de flou). La vidéo de 13.43 (72 Mo) n'a pas pu être récupérée depuis la bibliothèque du projet : à renvoyer, ou en extrait plus court.
6. **Animations définitives** : pas avant les vidéos de référence (demande de Hugo). On pose d'abord les systèmes avec des animations provisoires.

## 3. Ce que je propose de modifier, par lots

Chaque lot est testé avant de passer au suivant. Les valeurs vont dans `Shared/Classes/*` et `CombatConfig` (jamais en dur).

### Lot 0 — Règles et contrats (Hugo, fichiers de Hugo)
- `DECISIONS.md` : nouvelle décision (parade, tirs, munitions, dash, vue FPS, mobilité du Shuriken).
- `API_CONTRACTS.md` §6 : `UseAbility` accepte `Parry` (Katana), `ThrowSingle` et `ThrowTriple` (Shuriken) ; `SetBlocking` retiré ; nouveaux événements `Parried` et `Stunned` ; `Inspect` reste côté client (aucun effet de jeu).
- `CLAUDE.md` §1 : règle du Shuriken mise à jour (double saut et wall jump autorisés pour les deux classes, projection longue toujours Katana seul).
- `TASKS.md` : tâches FPS-001 à FPS-010 ci-dessous.

### Lot 1 — Première personne (client)
- Nouveau `StarterPlayerScripts/Combat/FirstPersonController` : caméra verrouillée en première personne (`LockFirstPerson`) en combat et à l'entraînement, retour à la troisième personne dans le lobby.
- **Viewmodel** : bras + mains + arme visibles seulement par le joueur local (modèle `Assets/Viewmodels/<Classe>` qui suit la caméra), arme équipée lue dans l'inventaire (skins compris). Le corps reste visible des autres joueurs.
- Balancement de l'arme à la marche / course, recul à l'attaque, léger roulis de caméra.
- Touche **Inspecter** (V / manette : haut de la croix) : animation d'inspection différente pour Katana et Shuriken, annulée par toute action.

### Lot 2 — Déplacements
- **Course** : touche dédiée (Maj gauche / L3), vitesse de course dans la config, FOV légèrement élargi et petit balancement de caméra.
- **Saut** : montée, descente et atterrissage distincts (animations + léger choc de caméra à l'atterrissage).
- **Double saut** : une impulsion supplémentaire en l'air, réinitialisée au sol.
- **Wall jump** : appui sur un mur proche (raycast) → impulsion vers le haut et à l'opposé du mur ; maximum N appuis avant de toucher le sol, pas deux fois de suite sur le même mur.
- **Serveur** : `MovementService` doit accepter la vitesse de course et les impulsions verticales (sinon l'anti-téléportation replace le joueur) ; il vérifie les compteurs de double saut / wall jump (anti-abus).

### Lot 3 — Katana
- **Dash** : distance fortement augmentée (proposition 40 studs, cooldown configurable), effet de vitesse (FOV, lignes de vitesse) et traînée lumineuse sur l'arme et le corps.
- **Esquive** (les deux classes) : le personnage devient légèrement transparent (fondu d'entrée et de sortie) + effet de vitesse discret.
- **Parade** (remplace le blocage) : appui → le katana passe devant le joueur, devient gris, le joueur est immobile ; dure **0,5 s** puis cooldown (même sans coup reçu). Coup reçu pendant la parade = 0 dégât, **l'attaquant est étourdi 1 s** (état `Stunned`), oiseaux qui tournent au-dessus de sa tête, éclat et son de réussite.

### Lot 4 — Shuriken
- **Deux commandes** : tir simple (clic gauche, 1 munition) et triple tir (clic droit, 3 munitions, 3 projectiles en éventail).
- **Chargeur de 12**, affichage des munitions (HUD de Colin), rechargement **automatique** à 0, tirs bloqués pendant le rechargement, chargeur remis à 12 à la fin.
- **Projectiles** : vrais modèles 3D de shurikens qui tournent, vitesse nettement plus élevée, petite traînée, partent dans la direction visée (caméra), s'arrêtent sur un mur ou un ennemi, effet d'impact. Collisions et dégâts toujours décidés par le serveur (raycast par pas déjà en place).
- **Nouveau modèle 3D** du shuriken (Blender) : lames biseautées, métal, anneau central.

### Lot 5 — Animations et modèles (Blender)
- Animations provisoires d'abord (dans Studio), puis définitives d'après les vidéos de référence : repos, marche, course, saut, double saut, wall jump, attaque, parade, dash, esquive, lancer simple et triple, rechargement, inspection (×2 classes).
- Chaîne envisagée : Blender (ligne de commande) → FBX → import Studio → publication depuis le compte de Colin.

## 4. Ordre et dépendances
Lot 0 → Lot 1 → Lot 2 → Lot 3 et Lot 4 (en parallèle possible) → Lot 5 (après les vidéos).
Tests à chaque lot : playtest Studio (vue, entrées, effets), tests serveur (munitions, cooldowns, parade et étourdissement, anti-abus des sauts), puis match à deux sur le jeu publié.

## 5. Décisions à prendre
1. **Qui fait quoi** : (a) l'IA de Colin fait tout (son périmètre), Hugo fait le lot 0 ; (b) partage : Hugo fait les lots 1 et 2 dans de nouveaux fichiers, Colin les lots 3 et 4, avec accord écrit de Colin dans `TASKS.md` ; (c) Hugo fait tout avec l'accord de Colin, son IA s'arrête sur ces fichiers le temps du chantier.
2. **Mobilité du Shuriken** : double saut et wall jump pour les deux classes ?
3. **Vidéo de 13.43** : la renvoyer (plus courte ou en morceaux).
