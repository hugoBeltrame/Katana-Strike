# TASKS — Katana Strike

> Dernière mise à jour du fichier : 2026-12-06 (CRATE-001, CRATE-002, CRATE-003 le 2026-12-11)
> **Avant de commencer une tâche** : `git pull`, vérifier les dépendances, passer le statut à « En cours », commit + push.
> **Après** : tester, passer à « En vérification » ou « Terminé », mettre à jour la date, `CHANGELOG.md`, et `HANDOFF.md` si important.

**Statuts** : À faire · En cours · En attente · En vérification · Terminé
**Priorités** : critique · haute · moyenne · basse
**Responsables** : Hugo (systèmes, données, menus) · Colin (gameplay, combat, visuel)
**Phases** : P1 Organisation · P2 Fondations · P3 Gameplay · P4 Multijoueur · P5 Progression · P6 Compétition · P7 Interface · P8 Tests

---

## Tableau de suivi

| ID | Tâche | Resp. | Prio. | Statut | Phase | Dépend de |
|---|---|---|---|---|---|---|
| ORG-001 | Organisation et documentation Phase 1 | Hugo | critique | Terminé | P1 | — |
| ORG-002 | Team Create, accès Colin, API Services | Hugo | critique | Terminé | P1 | — |
| ORG-003 | Validation des contrats v0.1 et des décisions ouvertes | Hugo + Colin | critique | Terminé | P1 | ORG-001 |
| CORE-001 | Arborescence des dossiers dans Studio | Hugo | critique | Terminé | P2 | ORG-003 |
| CORE-002 | Scripts de démarrage ServerMain et ClientMain | Hugo | critique | Terminé | P2 | CORE-001 |
| CORE-003 | Utilitaires Signal, Trove, Log | Hugo | critique | Terminé | P2 | CORE-001 |
| CORE-004 | Net (Remotes sécurisés) et RateLimiter | Hugo | critique | Terminé | P2 | CORE-003 |
| CORE-005 | Types partagés v1 | Hugo | haute | Terminé | P2 | CORE-001 |
| CORE-006 | GameConfig | Hugo | haute | Terminé | P2 | CORE-001 |
| CORE-007 | ServerService (rôle du serveur) | Hugo | haute | Terminé | P2 | CORE-002 |
| DATA-001 | DataService : chargement, sauvegarde, session lock | Hugo | critique | Terminé | P2 | CORE-002, CORE-005, ORG-002 |
| DATA-002 | DataService : versions, migration, tests de perte | Hugo | haute | Terminé | P2 | DATA-001 |
| COMBAT-001 | CombatConfig, ClassRegistry, configs Katana / Shuriken | Colin | critique | Terminé | P2 | CORE-001 |
| COMBAT-002 | StateService (machine à états) | Colin | critique | Terminé | P3 | CORE-002, COMBAT-001 |
| COMBAT-003 | CooldownService | Colin | critique | Terminé | P3 | CORE-002, COMBAT-001 |
| COMBAT-004 | DamageService (PV, blocage, mort) | Colin | critique | Terminé | P3 | COMBAT-002 |
| COMBAT-005 | CombatService et Remotes/Combat | Colin | critique | Terminé | P3 | CORE-004, COMBAT-002, COMBAT-003 |
| COMBAT-006 | ClassService et AbilityService | Colin | critique | Terminé | P3 | COMBAT-005 |
| KATANA-001 | Katana : attaque au sabre | Colin | haute | Terminé | P3 | COMBAT-006, COMBAT-004 |
| KATANA-002 | Katana : blocage | Colin | haute | Terminé | P3 | KATANA-001 |
| KATANA-003 | Katana : esquive courte | Colin | haute | Terminé | P3 | COMBAT-006 |
| KATANA-004 | Katana : projection vers l'avant (dash) | Colin | haute | Terminé | P3 | KATANA-003, ANTI-001 |
| SHURI-001 | Shuriken : tir individuel | Colin | haute | Terminé | P3 | COMBAT-006, COMBAT-004 |
| SHURI-002 | Shuriken : tir triple et choix selon distance | Colin | haute | Terminé | P3 | SHURI-001 |
| SHURI-003 | Shuriken : munitions et rechargement | Colin | haute | Terminé | P3 | SHURI-001 |
| SHURI-004 | Shuriken : esquive courte | Colin | haute | Terminé | P3 | KATANA-003 |
| ANTI-001 | Contrôle serveur des déplacements spéciaux | Colin | haute | Terminé | P3 | COMBAT-005 |
| ROUND-001 | RoundService BO3 / BO5 + mode test Studio | Colin | critique | Terminé | P3 | COMBAT-005, CORE-005 |
| ANIM-001 | Animations des deux classes | Colin | moyenne | En vérification | P3 | COMBAT-006 |
| VFX-001 | Contrôleurs client combat (entrées, animations, effets) | Colin | haute | Terminé | P3 | COMBAT-005, CORE-002 |
| MAP-001 | Arène de match (1v1 à 3v3) | Colin | haute | Terminé | P3 | CORE-001 |
| MAP-002 | Arène d'entraînement (tests de combat) | Colin | moyenne | Terminé | P3 | CORE-001 |
| SOC-001 | LobbyService | Hugo | moyenne | Terminé | P4 | DATA-001 |
| SOC-002 | PartyService (groupes locaux) | Hugo | haute | En vérification | P4 | CORE-004, SOC-001 |
| SOC-003 | Invitations interserveurs | Hugo | moyenne | En vérification | P4 | SOC-002 |
| MM-001 | Matchmaking : tickets et files MemoryStore | Hugo | critique | Terminé | P4 | SOC-002, CORE-006, CORE-007 |
| MM-002 | Matchmaking : appariement, élargissement MMR, équipes | Hugo | haute | Terminé | P4 | MM-001, MMR-001 |
| MM-003 | Matchmaking : réservation et téléportation | Hugo | critique | En vérification | P4 | MM-002 |
| MATCH-001 | MatchService : accueil des joueurs et lancement | Hugo | critique | En vérification | P4 | CORE-007, ROUND-001 |
| MATCH-002 | MatchService : résultats et retour au lobby | Hugo | critique | En vérification | P4 | MATCH-001, DATA-001 |
| MATCH-003 | Résultats des joueurs partis avant la fin (écriture hors ligne) | Hugo | haute | Terminé | P4 | MATCH-002 |
| INT-001 | Intégration bout en bout lobby → match → lobby | Hugo | critique | À faire | P4 | MM-003, MATCH-002, KATANA-001, SHURI-001 |
| PROG-001 | LevelConfig et ProgressionService | Hugo | haute | Terminé | P5 | DATA-001 |
| PROG-002 | RewardService | Hugo | moyenne | Terminé | P5 | PROG-001, INV-001 |
| INV-001 | ItemConfig et InventoryService | Hugo | moyenne | Terminé | P5 | DATA-001 |
| SHOP-001 | ShopService | Hugo | moyenne | Terminé | P5 | INV-001 |
| COS-001 | Modèles des cosmétiques et application au spawn | Colin | basse | Terminé | P5 | INV-001, COMBAT-006 |
| COS-002 | Katanas 3D (Blender) pour les skins | Colin | basse | Terminé | P5 | COS-001 |
| COS-003 | Ajouter `skin_katana_or` dans `ItemConfig` | Hugo | basse | Terminé | P5 | COS-002 |
| COS-004 | 16 skins d'armes par rareté (importés dans Studio, animés ; ItemConfig en attente) | Colin | basse | En vérification | P5 | COS-002 |
| COS-005 | ItemConfig + types `FanSkin` / `BlowgunSkin` pour les 16 skins COS-004 (D-036) | Hugo | basse | Terminé | P5 | COS-004 |
| CRATE-001 | Caisses de skins : raretés, probabilités, pity, tirage, animations Blender | Colin | moyenne | Terminé | P5 | COS-004 |
| CRATE-002 | Caisses de skins : achat, inventaire, ouverture (DataService, boutique, inventaire, remotes) | Hugo | moyenne | En vérification | P5 | CRATE-001, COS-005 |
| CRATE-003 | Une caisse par sorte : Katana, Éventail, Sarbacane, Shuriken, Titres, Effets ; 15 titres et 9 effets nouveaux ; pity par caisse (D-046). Posé par l'IA de Colin dans `ItemConfig`, `ShopController`, `AdminCommandService` : **Hugo, à relire** | Colin (IA) | moyenne | En vérification | P5 | CRATE-002, COS-006 |
| CRATE-004 | Menus sans saut ni attaque ; titre au centre de l'écran ; effet montré et porté sur l'arme équipée, trajectoires et textures Blender (D-047). `InventoryController` (Hugo) modifié à la demande de Colin : **Hugo, à relire** | Colin (IA) | moyenne | En vérification | P5 | CRATE-003 |
| MMR-001 | UnrankedMMRService (MMR caché) | Hugo | haute | Terminé | P6 | DATA-001 |
| RANK-001 | RankConfig et RankedService (MMR, rangs, divisions) | Hugo | haute | Terminé | P6 | DATA-001 |
| RANK-002 | Déblocage du Ranked (10 victoires) | Hugo | haute | Terminé | P6 | MATCH-002 |
| RANK-003 | Saisons et récompenses de fin de saison | Hugo | moyenne | Terminé | P6 | RANK-001, PROG-002 |
| RANK-004 | Classements par format | Hugo | moyenne | Terminé | P6 | RANK-001 |
| UI-001 | Kit UI commun (styles, responsive, manette) | Hugo | haute | En vérification | P7 | CORE-002 |
| UI-002 | Écran de chargement et menu principal | Hugo | haute | Terminé | P7 | UI-001 |
| UI-003 | Interface lobby, groupe et invitations | Hugo | haute | En vérification | P7 | UI-001, SOC-002 |
| UI-004 | Interface de matchmaking | Hugo | haute | Terminé | P7 | UI-003, MM-001 |
| UI-005 | Sélection de classe | Hugo | haute | Terminé | P7 | UI-001, COMBAT-006 |
| UI-006 | Profil et statistiques | Hugo | moyenne | Terminé | P7 | UI-001, DATA-001 |
| UI-007 | Interface Ranked (rang, progression, 7/10) | Hugo | moyenne | Terminé | P7 | UI-001, RANK-001, RANK-002 |
| UI-008 | Inventaire | Hugo | moyenne | En vérification | P7 | UI-001, INV-001 |
| UI-009 | Boutique | Hugo | moyenne | Terminé | P7 | UI-008, SHOP-001 |
| UI-010 | Écran de fin de match et progression | Hugo | moyenne | Terminé | P7 | UI-001, MATCH-002, PROG-001 |
| HUD-001 | HUD de combat | Colin | haute | Terminé | P7 | COMBAT-005, ROUND-001 |
| MAP-003 | Lobby visuel | Colin | moyenne | En vérification | P7 | CORE-001 |
| MAP-004 | Map principale japonaise (île-lobby, zones 1v1/2v2/3v3) | Colin | haute | En vérification | P7 | MAP-003, UI-004 |
| MAP-005 | Refonte visuelle de la map : ambiance dynamique (jour/nuit, lune de sang, pluie), limites, grotte, eau | Colin | haute | En vérification | P7 | MAP-004 |
| MAP-006 | Lobby explorable : temple principal = hub matchmaking, maisons ouvertes, temple d'entraînement, mannequins ragdoll | Colin | haute | En cours | P7 | MAP-005 |
| BAL-001 | Équilibrage des classes | Colin (1re passe : IA de Hugo) | moyenne | En vérification | P8 | INT-001 |
| TEST-001 | Tests de sécurité des Remotes | Hugo + Colin | haute | En attente | P8 | INT-001 |
| TEST-002 | Tests multiserveurs publiés (1v1, 2v2, 3v3) | Hugo + Colin | haute | À faire | P8 | INT-001 |
| TEST-003 | Tests de sauvegarde et de déconnexion | Hugo | haute | À faire | P8 | DATA-002, INT-001 |
| FPS-001 | Vue à la première personne : caméra, bras et arme (viewmodel) | Hugo | critique | Terminé | P3 | COMBAT-006 |
| FPS-002 | Inspection de l'arme (Katana / Shuriken) | Hugo | basse | Terminé | P3 | FPS-001 |
| FPS-003 | Course (touche dédiée) + effets de caméra | Hugo | haute | Terminé | P3 | ANTI-001 |
| FPS-004 | Saut (montée, descente, atterrissage), double saut, wall jump + contrôles serveur | Hugo | haute | En vérification | P3 | FPS-003 |
| FPS-005 | Katana : dash plus long, traînée, effets de vitesse | Hugo | haute | En vérification | P3 | KATANA-004 |
| FPS-006 | Esquive transparente (deux classes) | Hugo | moyenne | En vérification | P3 | KATANA-003 |
| FPS-007 | Katana : parade 0,5 s, étourdissement 1 s de l'attaquant, oiseaux, effet de réussite | Hugo | critique | En vérification | P3 | KATANA-002 |
| FPS-008 | Shuriken : tir simple / triple tir, chargeur 12, recharge automatique | Hugo | critique | Terminé | P3 | SHURI-003 |
| FPS-009 | Shuriken : projectiles 3D (rotation, traînée, impact) + nouveau modèle (Blender) | Hugo | haute | Terminé | P3 | FPS-008 |
| FPS-010 | Animations définitives FPS (après les vidéos de référence) | Hugo | moyenne | En attente | P3 | FPS-001 à FPS-009 |
| UI-011 | Menu « Choisissez votre voie » (4 classes), sauvegarde de la classe, réticules par classe | Hugo | haute | En vérification | P3 | FPS-014 |
| OUTFIT-002 | Bras de la tenue en 1re personne + touche H pour masquer arme, bras et barre de compétences (D-049) | Colin (IA) | moyenne | En vérification | P5 | OUTFIT-001 |
| ARSENAL-001 | Arsenal : 96 armes Blender, 4 par rareté × 6 raretés × 4 classes, Divin en Robux (D-068) | Colin (IA, accord de Colin pour les dossiers de Hugo) | haute | En vérification (6/6 vagues faites ; 16 produits Robux Divin créés) | P5 | CRATE-003, OUTFIT-001 |
| FOND-001 | Skins Fondateur (1 par classe), rareté Fondateur, code FONDATEUR (D-069) | Colin (IA) | moyenne | En vérification | P5 | ARSENAL-001 |
| FOND-002 | Tenues Fondateur (1 par classe) + titre Fondateur, via le code FONDATEUR (D-070) | Colin (IA) | moyenne | En vérification | P5 | FOND-001 |
| OUTFIT-001 | Tenues complètes par classe (24, 6 raretés dont Divin en Robux), PNJ et boutique Kimono (D-048) | Colin (IA, accord de Colin pour les dossiers de Hugo) | haute | En vérification | P5 | CRATE-003 |
| COS-010 | Animations liées au skin : gerbes synchronisées, traînées et lueur aux couleurs du skin (D-044) | Hugo (IA) | haute | En vérification | P8 | COS-009 |
| COS-009 | 30 inspections spectaculaires (arme libre devant la caméra), vérifiées en FPS (D-043) | Hugo (IA) | haute | En vérification | P8 | COS-008 |
| COS-008 | Gestuelle unique par skin : 24 inspections + attaques / lancers / tirs stylés (D-042) | Hugo (IA) | haute | En vérification | P8 | COS-006 |
| COS-006 | Skins : bug Éventail / Sarbacane, rareté Commun + 4 skins, projectiles au skin, particules, inspections (D-041) | Hugo (IA) | haute | En vérification (relecture Colin) | P8 | COS-005 |
| COS-007 | Retravailler les 16 skins existants dans Blender (sources chez Colin) | Colin | moyenne | À faire | P8 | COS-006 |
| UI-019 | Panneau classe + PV au-dessus des coéquipiers (alliés seulement) (D-040) | Hugo (IA) | haute | En vérification (test à plusieurs à faire) | P7 | UI-018 |
| SHOP-002 | Boutique en caisses uniquement : aperçu 3D, liste des skins, taux par rareté ; inventaire en 3D avec arme de base (D-040) | Hugo (IA) | haute | En vérification | P8 | CRATE-002 |
| COMBAT-012 | Déplacements plus vifs (course, glissade longue + effet de vitesse, accroupi), attaque lourde chargée du Katana, cadences et projectiles plus rapides (D-039) | Hugo (IA) | haute | En vérification (relecture Colin) | P5 | FPS-012 |
| UI-018 | Sang réaliste (écran, taches sur le corps, gouttes au sol) et bandeau des équipes en haut (D-039) | Hugo | haute | En vérification | P7 | UI-014 |
| MAP-011 | Centre d'entraînement enrichi (kit 3 Blender), murs du Village et du Port alignés (D-038) | Hugo (IA) | moyenne | En vérification | P5 | MAP-010 |
| UI-017 | Animation guerrière du logo sur l'écran de chargement (D-038) | Hugo | moyenne | En vérification | P7 | UI-016 |
| MAP-010 | Level design : accès aux bâtiments, rivières naturelles, bordures naturelles alignées sur les murs invisibles, Port agrandi, Centre d'entraînement à la place de l'Entrepôt (D-037) | Hugo (IA) | haute | En vérification | P5 | MAP-009 |
| UI-016 | Logo officiel sur le menu principal et l'écran de chargement (D-037) | Hugo | moyenne | En vérification | P7 | UI-015 |
| MAP-009 | Arènes refaites : intérieurs ouverts, verticalité, ruelles, destructibles tactiques, spawns asymétriques + changement de côté (D-035) | Hugo (IA) | haute | En vérification | P5 | MAP-008 |
| PERF-001 | Serveur de match allégé : seulement la carte votée (D-035) | Hugo | haute | En vérification | P4 | MATCH-001 |
| UI-015 | Écran de chargement (lancement + téléportations), logo officiel à fournir (D-035) | Hugo | moyenne | En vérification | P7 | UI-002 |
| MAP-008 | 4 arènes de combat (Forêt, Village, Entrepôt abandonné, Port) faites avec Blender + objets destructibles (D-034) | Hugo (IA) | haute | En vérification | P5 | MAP-001 |
| ROUND-002 | Vote de carte 15 s, « 3, 2, 1, COMBAT ! », musique de combat, transitions en fondu, remise à neuf des destructibles (D-034) | Hugo (IA) | haute | En vérification | P5 | ROUND-001, MATCH-001 |
| UI-014 | Écrans Victoire / Défaite refaits, sons et animations des boutons et du HUD (D-034) | Hugo | haute | En vérification | P7 | UI-010 |
| MM-004 | Matchmaking fiable à 2 joueurs : match lancé en Studio, tickets fantômes, échec de téléportation, mode choisi sur la carte (D-033) | Hugo | critique | En vérification | P4 | MM-003 |
| UI-013 | Menu principal en hub (Jouer, Inventaire, Boutique, Profil, Classement), sélection des modes, barre de file d'attente (D-033) | Hugo | haute | En vérification | P7 | UI-012 |
| UI-012 | D-029 : HUD minimal du lobby, fenêtre Paramètres (anti-lag, SFX, musique, codes), menus au style du menu des classes, plus d'ouverture auto | Colin (IA, accord de Hugo) | haute | En vérification (Hugo relit UIKit / MainMenuController) | P7 | UI-011 |
| FPS-014 | Classes Sarbacane et Éventail, Katana plus rapide, costumes Blender des 4 classes, icônes, sons | Hugo | haute | En vérification | P3 | FPS-013 |
| FPS-013 | Corrections gameplay : Shuriken rééquilibré, glissade, parade complète, sang à l'écran, poussière, marche, costumes, sons | Hugo | haute | En vérification | P3 | FPS-012 |
| FPS-012 | Projection traversante, invisibilité, mode test Studio, costumes, icônes du HUD, animations du corps complètes, effets, sons v2 | Hugo | haute | En vérification | P3 | FPS-011 |
| FPS-011 | Qualité : bras samouraï, combo de 4 coups, dégâts par zone, modèle Blender du shuriken, mouvements du corps, sons | Hugo | haute | En vérification | P3 | FPS-001 à FPS-009 |
| HUD-002 | Barre de compétences qui disparaît en combat : cause racine + garde-fous, touche H bloquée en combat | Hugo (IA, dossier de Colin avec l'accord de Hugo) | critique | En vérification | P7 | HUD-001, OUTFIT-002 |
| MAP-012 | Temple des Trois : escalier et palier qui flottent au-dessus du chemin, dalles du chemin mal alignées | Hugo (IA, dossier de Colin avec l'accord de Hugo) | haute | En vérification | P7 | MAP-006 |
| SHOP-003 | Boutique en 4 catégories à icônes (Box d'armes, Skins Divin, Titres, Effets) avec aperçus 3D | Hugo (IA) | haute | En vérification | P7 | SHOP-002 |
| UI-020 | Inventaire à onglets (Armes, Tenues, Effets, Titres, Caisses), état équipé lisible, rendu sans tout reconstruire | Hugo (IA) | haute | En vérification | P7 | UI-008, SHOP-002 |
| ANIM-002 | Katana FPS : charge qui ne masque plus l'écran, 4 coups et frappe lourde refaits, garde-fou pour tous les skins | Hugo (IA, dossier de Colin à la demande de Hugo) | haute | En vérification (relecture Colin) | P7 | FPS-011, COMBAT-012 |
| QUEST-UI | Menu des quêtes plus lisible et graphique : onglets Du jour / De la semaine / Succès avec pastille, cartes à pictogramme, grande barre « p / but », récompenses en pastilles (pièces, XP, titre), bouton RÉCUPÉRER qui pulse, temps restant | Colin (IA ; fichiers de Hugo, à relire par Hugo) | haute | En vérification | AM-03 | 2026-12-13 |
| FIX-10 | Bugs et nettoyage : classe respectée, corps au sol et caméra spectateur, alliés en surbrillance, modes, tutoriel et clans retirés, menus (Boutique, Passe de combat + Quêtes), aperçus 3D, pseudos fixes, défi 1v1 entre amis | Hugo (IA) | haute | En vérification (défi 1v1 et vue d'un allié à tester à 2 joueurs) | AM-08 | 2026-12-13 |
| FIX-11 | Correctifs : spectateur jusqu'à la fin de la manche (plus de réapparition auto), cour de temple d'attente, images des récompenses du passe, pack de démarrage | Hugo (IA) | haute | En vérification (à tester sur le jeu publié à 2 joueurs) | FIX-10 | 2026-12-13 |
| FIX-12 | Correctifs : caisses sans socle, skins Étoile de jade et Braise supprimés (Hira-shuriken dans le pack), Divin en haut de la forge, classement entre amis retiré de Social, clic dans le vide ferme le menu | Hugo (IA) | moyenne | En vérification | FIX-11 | 2026-12-13 |
| BOT-001 | Bots de combat quand personne ne cherche (Unranked, après 25 s) : IA crédible et pas trop forte, vus comme des joueurs partout (D-065) | Hugo (IA) | haute | En vérification (testé en Studio : match solo contre bots via le matchmaking ; à tester sur le jeu publié) | FIX-14 | 2026-12-16 |
| FIX-14 | Surbrillance des alliés et spectateur (vraies causes), code BETATEST25 (titre + 4 skins exclusifs), bordure ronde du lobby, 4 cartes de combat refaites (D-064) | Hugo (IA) | haute | En vérification (surbrillance et spectateur à tester sur le jeu publié à plusieurs) | FIX-13 | 2026-12-15 |
| FIX-13 | Correctifs : spectateur jusqu'à la fin de la manche sur le vrai serveur de match, alliés toujours chargés (surbrillance), sang plus visible | Hugo (IA) | haute | En cours (sang : gouttes sur le corps à régler ; reste à tester sur le jeu publié à 2 joueurs) | FIX-12 | 2026-12-13 |
| UI-100 | Refonte complète de l'interface (menus, HUD lobby et combat) : étape 1 = analyse des écrans + 3 concepts (A Encre & Sceau, B Néon Rōnin, C Laque & Or), maquettes sur le canevas https://claude.ai/artifact/MtLdqoTjGqq2A4NguPq84H ; étape 2 = implémentation du concept choisi | Hugo (IA) ; HUD de combat avec accord de Colin | haute | En cours (concept A clair essayé puis refusé par Hugo : ancien style sombre gardé et retravaillé ; menu principal refait et validé ; pages Inventaire, Boutique, Passe, Social, Classement animées et habillées ; page Jouer refaite ; caisses ouvertes dès l'achat avec récap, onglet Caisses retiré ; reste : HUD, fenêtres hors menu) | — | 2026-12-16 |
| UI-101 | Grosse MAJ (demande de Hugo, 2026-12-17) — UI : HUD en jeu refait, Passe de combat repensé, catégorie « Packs » (3 packs progressifs), vote de carte et choix de classe d'avant-match, écrans de transition / victoire / défaite, au style UI-100 | Hugo (IA) ; HUD de combat dans les dossiers de Colin avec l'accord de Hugo | haute | En vérification (UI faite et testée en Studio ; produits Robux des 3 nouveaux packs à créer) | UI-100 | 2026-12-17 |
| GP-001 | Grosse MAJ — gameplay : déplacement bloqué pendant le décompte (serveur + client), glissade qui suit la pente du sol, éventail fermé par défaut (ouvert à la frappe, skins non compatibles inchangés) | Hugo (IA) ; dossiers Combat de Colin avec l'accord de Hugo | haute | En vérification (testé en Studio ; à revoir à 2 joueurs sur le jeu publié) | UI-101 | 2026-12-17 |
| MAP-020 | Grosse MAJ — cartes : document de level design, 4 cartes refaites ~20 % plus grandes (assets propres, destructibles, intérieurs accessibles), 2 nouvelles cartes (Sommet enneigé, Forge volcanique) | Hugo (IA) ; ServerStorage/Maps de Colin avec l'accord de Hugo | haute | En vérification (6 cartes en place et testées en Studio ; à jouer à plusieurs sur le jeu publié) | GP-001 | 2026-12-17 |
| BAL-002 | Rééquilibrage des classes (Katana résistance + parade miroir, Sarbacane tête one-shot + mobilité au rechargement, Ninja dégâts + invisibilité + fumigène, Éventail dash de brume) (D-067) | Hugo (IA) ; dossiers Combat de Colin avec l'accord de Hugo | haute | En vérification (testé en Studio ; à jouer à plusieurs sur le jeu publié) | — | 2026-12-17 |
| MAP-021 | Refonte complète des 6 cartes : décor naturel / organique, ligne de vue coupée entre spawns au décompte, destructibles en 1 coup, interactions propres à chaque carte, ~40 modèles Blender par carte, une carte à la fois | Hugo (IA) ; ServerStorage/Maps de Colin avec l'accord de Hugo | haute | En vérification (6 cartes refaites et testées en match en Studio, place v363 ; à valider par Hugo et Colin en jeu à plusieurs) | BAL-002 | 2026-12-17 |
| AM-08 | Lot 8 social : profil public enrichi, emotes et salut, clans (V1) | Colin (IA ; fichiers de Hugo, à relire par Hugo) | moyenne | En vérification (emotes vues par un 2e joueur à vérifier) | AM-07 | 2026-12-13 |
| AM-07 | Lot 7 modes : partie privée entre amis, duel en chaîne au lobby, mode événement, tutoriel guidé | Colin (IA ; fichiers de Hugo, à relire par Hugo) | haute | En vérification (duel, partie privée et événement à tester à 2 joueurs) | AM-06 | 2026-12-13 |
| AM-06 | Lot 6 économie : offre du jour (rotation, -30 %), passe de saison (gratuit + premium Robux), packs de démarrage | Colin (IA ; fichiers de Hugo, à relire par Hugo) | haute | En vérification (IDs Robux en place, vrai achat à tester sur le jeu publié) | AM-05 | 2026-12-13 |
| AM-05 | Lot 5 technique : statistiques d'équilibrage par classe, analytique (économie, découverte, fins de match), conseil anti-lag si le jeu rame | Hugo (IA) | moyenne | En vérification (analytique visible seulement sur le jeu publié) | AM-04 | 2026-12-13 |
| AM-04 | Lot 4 combat : direction des dégâts, marqueurs et sons de touche, écran de mort, MVP de fin de match | Hugo (IA) | haute | En vérification (à voir en vrai match) | AM-03 | 2026-12-13 |
| AM-03 | Lot 3 : quêtes du jour et de la semaine, connexion 7 jours, succès + titres, bonus d'XP en groupe | Hugo (IA) | haute | En vérification (à tester en vrai match) | AM-02 | 2026-12-13 |
| AM-02 | Lot 2 confort : sensibilité, champ de vision, couleur du réticule, effets réduits, astuces au chargement | Hugo (IA ; fichiers Combat de Colin) | moyenne | En vérification (relecture Colin) | AM-01 | 2026-12-13 |
| AM-01 | Lot 1 social : pastille Social, présence + Rejoindre un ami, Signaler, classement entre amis, historique des échanges | Hugo (IA) | haute | En vérification (Rejoindre à tester en jeu publié) | UI-028 | 2026-12-13 |
| UI-028 | Recherche toujours visible dans « Échanger avec… », KD au lieu du KDA dans le tableau TAB, liste d'améliorations (docs/AMELIORATIONS.md) | Hugo (IA) | moyenne | En vérification | UI-027 | 2026-12-13 |
| UI-027 | Échange dans le thème du menu, recherche pour ajouter un ami, onglet Mail (invitations d'ami), assistances (30 % des dégâts) dans le fil, tableau des scores TAB (K, M, A, KDA) | Hugo (IA ; fichiers Combat et Config de Colin à la demande de Hugo) | haute | En vérification (relecture Colin : TradeController, DamageService, RoundService, KillFeedService, CombatConfig.Assist ; test en match à plusieurs) | UI-026 | 2026-12-13 |
| UI-025 | Social : Inviter à côté de Profil (toujours affiché, UI-026), bouton Voir l’inventaire sur le profil d’un ami (Inviter retiré du profil) | Hugo (IA) | moyenne | En vérification (test à 2 joueurs) | UI-024 | 2026-12-13 |
| UI-024 | Fil des éliminations plus petit, crâne brisé à la tête, retour bref quand on est touché à la tête, onglet Social (Amis, Profil, Échange), amis (point vert au lobby), groupe en surbrillance, menus allégés | Hugo (IA ; fichiers Combat de Colin à la demande de Hugo) | haute | En vérification (relecture Colin : Combat/KillFeedController, Combat/HeadshotController, Combat/HeadHitController ; test à 2 joueurs) | FX-003 | 2026-12-13 |
| FX-003 | Tirs à la tête satisfaisants, fil des éliminations, barils explosifs, décor du lobby et des arènes, Espace pour quitter la fin de match, écran de chargement, doublons ×N, recyclage, titres échangeables | Hugo (IA ; fichiers Combat, Workspace et Maps de Colin à la demande de Hugo) | haute | En vérification (relecture Colin : DamageService.Died, DestructibleService, TradeConfig, Combat/Barrel*, Combat/KillFeed*, Combat/HeadshotController, décors FX003_Decor) | FX-002 | — |
| FX-002 | Traces de katana sans débord, vie basse plus sombre, course et glissade plus rapides, vitrine des skins chez le forgeron, maison des caisses avec PNJ | Hugo (IA ; fichiers Combat, Classes/Config et Workspace de Colin à la demande de Hugo) | haute | En vérification (relecture Colin : VFXController, CombatConfig, MovementService, WeaponShopNpcController, Maison_CAISSES) | FX-001 | — |
| FX-001 | Alliés visibles à travers les murs, flaques de sang, traces de katana, essoufflement à vie basse, spectateur après la mort en équipe | Hugo (IA ; fichiers Combat de Colin à la demande de Hugo) | haute | En vérification (test à 2+ joueurs ; relecture Colin pour Combat) | P7 | — |
| UI-023 | Titre au-dessus de la tête (encart selon la rareté), pseudos cachés aux ennemis, écran d'avant-match 10 s (équipe en 3D + changement de classe) | Hugo (IA ; OverheadController dans le dossier de Colin à la demande de Hugo) | haute | En vérification (match publié à 2+ joueurs ; relecture Colin pour Combat/OverheadController) | P7 | UI-022 |
| UI-022 | Version téléphone (menus à la bonne taille, boutons de combat tactiles, course auto) + CONTINUER = retour immédiat au lobby | Hugo (IA ; Combat tactile dans le dossier de Colin à la demande de Hugo) | haute | En vérification (test sur vrai téléphone + match publié ; relecture Colin pour Combat) | P7 | — |
| ANIM-003 | Éventail / Shuriken FPS : skins trop grands réduits (MaxExtent), coups refaits pour ne plus masquer l'écran | Hugo (IA, dossier de Colin à la demande de Hugo) | haute | En vérification (relecture Colin) | P7 | ANIM-002 |
| UI-021 | Menus plus lisibles et dynamiques : défilement corrigé partout, armes centrées, icônes animées Titres / Effets, animations d'apparition et de survol | Hugo (IA) | haute | En vérification | P7 | SHOP-003, UI-020 |
| OVH-001 | Overhead : pseudo + titre équipé (couleur de rareté) au-dessus des joueurs ; en match, pseudos ennemis cachés (alliés seulement) | Colin (IA) | haute | En vérification | P7 | UI-020 |
| NPC-001 | PNJ forgeron dans `Maison_ARMES` : ProximityPrompt qui ouvre la page des armes Divin (achat existant côté serveur) | Colin (IA) | moyenne | En vérification | P7 | SHOP-003 |
| MAP-016 | Courant visible de la cascade à la mer (Beams qui défilent, écume) | Colin (IA) | moyenne | En vérification | P7 | MAP-007 |
| KOI-001 | Carpes koï Blender dans les 4 bassins de la place centrale (bassins creusés, nage côté client) | Colin (IA) | moyenne | En vérification | P7 | MAP-004 |
| KOI-002 | Koï : dos vers le haut, plus de « points » dans les bassins, koï attaquables (mort, retour après 20 s, +5 pièces au tueur côté serveur) | Colin (IA) | haute | En vérification | P7 | KOI-001 |
| DIVIN-001 | Forgeron : acheter les armes Divin (Robux) dans sa vitrine ; armes et tenues rachetables (exemplaire en plus pour un futur échange), avertissement avant | Colin (IA) | haute | En vérification | P7 | NPC-001, FX-002 |
| TRADE-001 | Échanges entre joueurs : demande (T / `/echange`), offres objets + pièces, Robux contre Robux, double validation + compte à rebours 4 s, anti-arnaque (version, blocage 3 s), indice d'équité, transfert serveur + sauvegarde | Colin (IA) | haute | En vérification | P7 | DIVIN-001 |
| TRADE-002 | Échange réparé (UserId négatifs des tests Studio refusés par `Net.T.userId`) ; bouton « Échange » dans le menu principal (liste des joueurs + recherche), carte de demande en bas à droite, plus de limite de distance | Colin (IA) | haute | En vérification | P7 | TRADE-001 |
| SAFE-001 | Lobby sans PvP : dégâts joueur → joueur seulement entre joueurs du match actif (`DamageService.CanDamage`, `CombatConfig.PvP`) ; koï, destructibles, mannequins toujours attaquables | Colin (IA) | haute | En vérification | P3 | COMBAT-004 |
| TRADE-003 | Échange demandé uniquement par le menu principal : invite « Échanger » (T) sur les joueurs et `/echange <nom>` retirées | Colin (IA) | haute | En vérification | P7 | TRADE-002 |

---

## Détail des tâches

### P1 — Organisation

#### ORG-001 — Organisation et documentation Phase 1
- **Description** : analyser la place et le dépôt, créer les 9 fichiers de `docs/`, l'architecture, les contrats, la répartition, le plan de test.
- **Responsable** : Hugo (rédigé par son IA) · **Priorité** : critique · **Statut** : Terminé (validé par Hugo le 2026-12-05)
- **Dépendances** : —
- **Dossiers / fichiers** : `docs/*`
- **Validation** : Hugo valide l'organisation ; Colin a lu `CLAUDE.md`, `TEAM_ASSIGNMENTS.md` et `API_CONTRACTS.md`.
- **Date** : 2026-12-05

#### ORG-002 — Team Create, accès Colin, API Services
- **Description** : activer Team Create sur la place, donner à Colin les droits d'édition, activer « Enable Studio Access to API Services »
  (DataStores en Studio), vérifier que le MCP Studio fonctionne chez les deux développeurs. Décider du propriétaire de l'expérience (D-007).
- **Responsable** : Hugo · **Priorité** : critique · **Statut** : Terminé — Team Create actif, place sur le compte de Colin (propriétaire), accès API Studio activé le 2026-12-05
- **Dépendances** : —
- **Dossiers / fichiers** : paramètres du jeu (Game Settings), `docs/DECISIONS.md`
- **Validation** : Colin voit la place en Team Create et peut créer un script de test dans un dossier à lui ; un `DataStore:GetAsync` en Studio ne renvoie pas d'erreur d'accès.
- **Date** : 2026-12-05

#### ORG-003 — Validation des contrats v0.1 et des décisions ouvertes
- **Description** : relire ensemble `API_CONTRACTS.md` (surtout MatchService ↔ RoundService) et trancher les décisions « Proposée » de `DECISIONS.md`.
- **Responsable** : Hugo + Colin · **Priorité** : critique · **Statut** : Terminé — contrats v1.0 ; D-005, D-006, D-008 à D-013 acceptées ; D-007 reste ouverte (compte propriétaire / groupe)
- **Dépendances** : ORG-001
- **Dossiers / fichiers** : `docs/API_CONTRACTS.md`, `docs/DECISIONS.md`
- **Validation** : contrats passés en v1.0, décisions D-005 à D-010 au statut « Acceptée » ou « Refusée ».
- **Date** : 2026-12-05

### P2 — Fondations

#### CORE-001 — Arborescence des dossiers dans Studio
- **Description** : créer tous les dossiers vides de `ARCHITECTURE.md` section 4 (y compris ceux de Colin, une seule fois, avec son accord), avec un attribut `Owner` (`Hugo` / `Colin`) sur chaque dossier racine.
- **Responsable** : Hugo · **Priorité** : critique · **Statut** : Terminé
- **Dépendances** : ORG-003
- **Dossiers / fichiers** : tous les dossiers racine de `ARCHITECTURE.md` §4
- **Validation** : l'arborescence dans Studio correspond exactement au document ; aucun script créé.
- **Date** : 2026-12-05

#### CORE-002 — Scripts de démarrage ServerMain et ClientMain
- **Description** : `ServerMain` charge automatiquement les ModuleScripts de `Core`, `Social`, `Competitive`, `Progression`, `Combat`, appelle `Init` puis `Start`, respecte `RunOn`, isole les erreurs. `ClientMain` fait de même pour `StarterPlayerScripts/UI` et `/Combat`.
- **Responsable** : Hugo · **Priorité** : critique · **Statut** : Terminé
- **Dépendances** : CORE-001
- **Dossiers / fichiers** : `ServerScriptService/Core/ServerMain`, `StarterPlayerScripts/ClientMain`
- **Validation** : un module de test vide dans chaque dossier est chargé (log `Init`/`Start` dans l'Output) ; un module qui lève une erreur n'empêche pas les autres de démarrer.
- **Date** : 2026-12-05

#### CORE-003 — Utilitaires Signal, Trove, Log
- **Description** : `Signal` (Connect, Once, Fire, Wait, DisconnectAll), `Trove` (nettoyage des connexions et instances), `Log` (niveaux, préfixe du service).
- **Responsable** : Hugo · **Priorité** : critique · **Statut** : Terminé
- **Dépendances** : CORE-001
- **Dossiers / fichiers** : `ReplicatedStorage/Shared/Util`
- **Validation** : tests manuels en Studio (connexion, déconnexion, nettoyage) sans erreur ; `--!strict` sans avertissement.
- **Date** : 2026-12-05

#### CORE-004 — Net (Remotes sécurisés) et RateLimiter
- **Description** : helper serveur `Net.OnServerEvent(remote, schema, limit, handler)` qui vérifie types, bornes (longueur de chaîne, vecteurs finis et unitaires), joueur valide, et rate limit par joueur ; journalise et ignore les appels invalides.
- **Responsable** : Hugo · **Priorité** : critique · **Statut** : Terminé
- **Dépendances** : CORE-003
- **Dossiers / fichiers** : `ReplicatedStorage/Shared/Util/Net`, `ReplicatedStorage/Shared/Util/RateLimiter`
- **Validation** : un appel avec un mauvais type, un NaN, une chaîne trop longue ou au-delà de la limite est rejeté sans erreur serveur.
- **Date** : 2026-12-05

#### CORE-005 — Types partagés v1
- **Description** : `MatchSpec`, `MatchPlayer`, `MatchResult`, `RoundResult`, `PlayerData`, `Party`, `Ticket`, énumérations Mode / Format / ClassId / TeamId.
- **Responsable** : Hugo · **Priorité** : haute · **Statut** : Terminé
- **Dépendances** : CORE-001
- **Dossiers / fichiers** : `ReplicatedStorage/Shared/Types`
- **Validation** : types identiques à `API_CONTRACTS.md` §1 ; Colin les importe sans erreur.
- **Date** : 2026-12-05

#### CORE-006 — GameConfig
- **Description** : formats, `RoundsToWin`, `RankedUnlockWins = 10`, paramètres du matchmaking, délais de téléportation et d'attente des joueurs.
- **Responsable** : Hugo · **Priorité** : haute · **Statut** : Terminé
- **Dépendances** : CORE-001
- **Dossiers / fichiers** : `ReplicatedStorage/Shared/Config/GameConfig`
- **Validation** : aucune de ces valeurs n'apparaît en dur ailleurs (recherche dans les scripts).
- **Date** : 2026-12-05

#### CORE-007 — ServerService (rôle du serveur)
- **Description** : détecter Lobby / Match / Studio, exposer `GetRole`, `GetMatchId`, `IsStudio` ; arrêt propre (`BindToClose`) coordonné avec DataService.
- **Responsable** : Hugo · **Priorité** : haute · **Statut** : Terminé
- **Dépendances** : CORE-002
- **Dossiers / fichiers** : `ServerScriptService/Core/ServerService`
- **Validation** : en Studio le rôle vaut `Studio` ; sur un serveur réservé publié il vaut `Match` avec le bon `matchId`.
- **Date** : 2026-12-05

#### DATA-001 — DataService : chargement, sauvegarde, session lock
- **Description** : profil par défaut, chargement avec `UpdateAsync` + session lock, `pcall` + nouvelles tentatives avec attente croissante, sauvegarde auto, à `PlayerRemoving` et `BindToClose`, API de `API_CONTRACTS.md` §2.
- **Responsable** : Hugo · **Priorité** : critique · **Statut** : Terminé — testé avec le vrai DataStore (écriture, arrêt, relecture, libération du verrou) ; le cas « deux serveurs sur le même profil » se teste en TEST-003 (DATA-03, jeu publié)
- **Dépendances** : CORE-002, CORE-005, ORG-002
- **Dossiers / fichiers** : `ServerScriptService/Core/DataService`
- **Validation** : données conservées après déconnexion / reconnexion en Studio ; un second serveur qui ouvre le même profil attend la libération du verrou ; aucune perte en arrêtant le playtest brutalement.
- **Date** : 2026-12-05

#### DATA-002 — DataService : versions, migration, tests de perte
- **Description** : champ `version`, fonctions de migration v1 → vN, remplissage des champs manquants, journalisation des échecs.
- **Responsable** : Hugo · **Priorité** : haute · **Statut** : Terminé — migration et refus de version future testés ; erreur DataStore simulée reportée en TEST-003 (DATA-05)
- **Dépendances** : DATA-001
- **Dossiers / fichiers** : `ServerScriptService/Core/DataService`
- **Validation** : un profil v1 incomplet est migré sans perte ; cas d'erreur DataStore simulé correctement géré.
- **Date** : 2026-12-05

#### COMBAT-001 — CombatConfig, ClassRegistry, configs Katana / Shuriken
- **Description** : toutes les valeurs du combat (PV, durées d'états, blocage, compte à rebours, durée max de manche) et des capacités de chaque classe. `ClassRegistry` liste les classes ; la capacité `Dash` n'existe que dans la config Katana.
- **Responsable** : Colin · **Priorité** : critique · **Statut** : Terminé — 4 ModuleScripts créés dans Studio (`Shared/Config/CombatConfig`, `Shared/Classes/ClassRegistry`, `Katana`, `Shuriken`), tests en barre de commande OK (voir journal `TEST_PLAN.md`). Valeurs de départ, à ajuster en BAL-001
- **Dépendances** : CORE-001
- **Dossiers / fichiers** : `ReplicatedStorage/Shared/Config/CombatConfig`, `ReplicatedStorage/Shared/Classes`
- **Validation** : aucune valeur de combat en dur ailleurs ; la config Shuriken ne contient aucune capacité de déplacement autre que `Dodge`.
- **Date** : 2026-12-05

### P3 — Gameplay (Colin) et arènes

#### COMBAT-002 — StateService
- **Description** : un état par joueur, table de transitions autorisées, `Dashing` réservé au Katana et `Reloading` au Shuriken, durées d'état depuis la config, signal `StateChanged`.
- **Responsable** : Colin · **Priorité** : critique · **Statut** : Terminé — `ServerScriptService/Combat/StateService` : `Register`, `Unregister`, `GetState`, `CanTransition`, `SetState(player, state, duration?)` (retour auto à Idle), `Reset`, signal `StateChanged`. 20 tests OK + chargé par ServerMain en playtest. **Demande à Hugo (En attente)** : ajouter `export type PlayerState = "Idle" | "Attacking" | "Blocking" | "Dodging" | "Dashing" | "Reloading" | "Stunned" | "Dead"` dans `Shared/Types/GameTypes` ; il est provisoirement exporté par StateService
- **Dépendances** : CORE-002, COMBAT-001
- **Dossiers / fichiers** : `ServerScriptService/Combat/StateService`
- **Validation** : impossible de bloquer, attaquer et esquiver en même temps ; un Shuriken ne peut jamais entrer en `Dashing`.
- **Date** : 2026-12-05

#### COMBAT-003 — CooldownService
- **Description** : cooldowns serveur par joueur et par capacité, horloge serveur, réinitialisation au début de chaque manche.
- **Responsable** : Colin · **Priorité** : critique · **Statut** : Terminé — `ServerScriptService/Combat/CooldownService` : `GetDuration` (lue dans `Shared/Classes`), `IsReady`, `GetRemaining`, `StartCooldown`, `TryUse`, `ResetPlayer`, `ResetAll`, signal `CooldownStarted`. 13 tests OK (spam de 50 appels bloqué)
- **Dépendances** : CORE-002, COMBAT-001
- **Dossiers / fichiers** : `ServerScriptService/Combat/CooldownService`
- **Validation** : un client qui spamme une capacité est limité par le serveur.
- **Date** : 2026-12-05

#### COMBAT-004 — DamageService
- **Description** : PV, application des dégâts, réduction par blocage selon la config, mort (`Dead`), signal `FighterDied`, crédit du tueur.
- **Responsable** : Colin · **Priorité** : critique · **Statut** : Terminé — `ServerScriptService/Combat/DamageService` : `SetupFighter(player, teamId?)`, `RemoveFighter`, `GetHealth`, `IsAlive`, `SetInvulnerable`, `ApplyDamage(target, amount, attacker?, info?) -> (infligé, bloqué)` (blocage de face, pas de tir ami, invulnérabilité, mort unique), `GetStats`/`ResetStats` (pour `MatchResult.playerStats`), signaux `HealthChanged`, `Damaged`, `Died`. 20 tests OK
- **Dépendances** : COMBAT-002
- **Dossiers / fichiers** : `ServerScriptService/Combat/DamageService`
- **Validation** : seuls les appels serveur modifient les PV ; mort déclenchée une seule fois.
- **Date** : 2026-12-05

#### COMBAT-005 — CombatService et Remotes/Combat
- **Description** : `SpawnFighter`, `DespawnFighter`, `SetCombatEnabled`, remotes `UseAbility`, `SetBlocking`, `Reload`, `CombatEvent`, `RoundEvent` branchés sur `Net`.
- **Responsable** : Colin · **Priorité** : critique · **Statut** : Terminé — `ServerScriptService/Combat/CombatService` : `SpawnFighter(player, classId, spawnCFrame, teamId?)`, `DespawnFighter`, `SetCombatEnabled`, `IsCombatEnabled`, `GetFighter`, `SendEvent`, `SendRoundEvent`, signal `FighterDied`. Remotes `Combat/UseAbility` (20/s), `SetBlocking` (10/s), `Reload` (2/s), `CombatEvent`, `RoundEvent` créés via `Net`. Testé en playtest solo (voir journal). Extensions de contrat proposées en D-016 (ex-D-014, acceptée)
- **Dépendances** : CORE-004, COMBAT-002, COMBAT-003
- **Dossiers / fichiers** : `ServerScriptService/Combat/CombatService`, `ReplicatedStorage/Remotes/Combat`
- **Validation** : contrat `API_CONTRACTS.md` §4 et §6 respecté ; remotes invalides ignorés.
- **Date** : 2026-12-05

#### COMBAT-006 — ClassService et AbilityService
- **Description** : choix de classe (refusé pendant une manche), chargement du module de capacités de la classe, routage `UseAbility` → capacité, refus des `abilityId` inconnus pour la classe.
- **Responsable** : Colin · **Priorité** : critique · **Statut** : Terminé
- **Dépendances** : COMBAT-005
- **Dossiers / fichiers** : `ServerScriptService/Combat/ClassService`, `AbilityService`, `Combat/Abilities`
- **Validation** : ajouter une classe factice ne demande que de nouveaux modules dans `Shared/Classes` et `Combat/Abilities`.
- **Date** : 2026-12-05

#### KATANA-001 — Attaque au sabre
- **Description** : hitbox serveur (portée et angle depuis la config), dégâts, cooldown, animation.
- **Responsable** : Colin · **Priorité** : haute · **Statut** : Terminé (animations : ANIM-001)
- **Dépendances** : COMBAT-006, COMBAT-004
- **Dossiers / fichiers** : `Combat/Abilities/Katana`, `Shared/Classes/Katana`, `Assets/Animations`
- **Validation** : touche une cible à portée, rate hors portée ; ne touche pas un allié.
- **Date** : 2026-12-05

#### KATANA-002 — Blocage
- **Description** : état `Blocking` maintenu, dégâts réduits / annulés selon les règles, prévu pour une parade parfaite future.
- **Responsable** : Colin · **Priorité** : haute · **Statut** : Terminé (animations : ANIM-001)
- **Dépendances** : KATANA-001
- **Dossiers / fichiers** : `Combat/Abilities/Katana`, `CombatConfig`
- **Validation** : un coup de sabre bloqué applique la règle de blocage ; impossible d'attaquer en bloquant.
- **Date** : 2026-12-05

#### KATANA-003 — Esquive courte
- **Description** : déplacement court dans la direction des commandes, cooldown, invulnérabilité éventuelle selon la config. Module d'esquive réutilisable par les deux classes.
- **Responsable** : Colin · **Priorité** : haute · **Statut** : Terminé (animations : ANIM-001)
- **Dépendances** : COMBAT-006
- **Dossiers / fichiers** : `Combat/Abilities`, `Shared/Classes/Katana`
- **Validation** : distance conforme à la config, cooldown respecté.
- **Date** : 2026-12-05

#### KATANA-004 — Projection vers l'avant (dash)
- **Description** : dash vers l'avant, distance supérieure à l'esquive, cooldown propre, collisions, **Katana uniquement**.
- **Responsable** : Colin · **Priorité** : haute · **Statut** : Terminé (animations : ANIM-001)
- **Dépendances** : KATANA-003, ANTI-001
- **Dossiers / fichiers** : `Combat/Abilities/Katana`
- **Validation** : un Shuriken qui envoie `UseAbility("Dash")` est refusé côté serveur ; pas de traversée de mur.
- **Date** : 2026-12-05

#### SHURI-001 — Tir individuel
- **Description** : projectile simulé côté serveur (vitesse, portée, dégâts depuis la config), effet visuel côté client.
- **Responsable** : Colin · **Priorité** : haute · **Statut** : Terminé (effets visuels : VFX-001)
- **Dépendances** : COMBAT-006, COMBAT-004
- **Dossiers / fichiers** : `Combat/Abilities/Shuriken`, `Shared/Classes/Shuriken`
- **Validation** : touche à distance, consomme une munition, dégâts serveur uniquement.
- **Date** : 2026-12-05

#### SHURI-002 — Tir triple et choix selon la distance
- **Description** : trois shurikens en éventail à courte distance ; le serveur choisit simple ou triple selon la distance de la cible la plus proche dans la direction visée et le seuil de la config.
- **Responsable** : Colin · **Priorité** : haute · **Statut** : Terminé (effets visuels : VFX-001)
- **Dépendances** : SHURI-001
- **Dossiers / fichiers** : `Combat/Abilities/Shuriken`
- **Validation** : sous le seuil → triple, au-dessus → simple ; consommation de munitions conforme à la config.
- **Date** : 2026-12-05

#### SHURI-003 — Munitions et rechargement
- **Description** : munitions max, consommation, blocage à 0, état `Reloading` d'une durée configurable, rechargement interrompu par la mort.
- **Responsable** : Colin · **Priorité** : haute · **Statut** : Terminé (effets visuels : VFX-001)
- **Dépendances** : SHURI-001
- **Dossiers / fichiers** : `Combat/Abilities/Shuriken`, `Shared/Classes/Shuriken`
- **Validation** : impossible de tirer à 0 munition ou pendant le rechargement ; le client ne peut pas modifier son nombre de munitions.
- **Date** : 2026-12-05

#### SHURI-004 — Esquive courte Shuriken
- **Description** : réutilise le module d'esquive de KATANA-003 avec les valeurs Shuriken. Aucune autre mobilité.
- **Responsable** : Colin · **Priorité** : haute · **Statut** : Terminé (animations : ANIM-001)
- **Dépendances** : KATANA-003
- **Dossiers / fichiers** : `Shared/Classes/Shuriken`
- **Validation** : esquive conforme ; aucune capacité de dash disponible.
- **Date** : 2026-12-05

#### ANTI-001 — Contrôle serveur des déplacements spéciaux
- **Description** : le serveur calcule la destination autorisée (esquive, dash) par raycast, applique le déplacement et surveille les écarts de position anormaux.
- **Responsable** : Colin · **Priorité** : haute · **Statut** : Terminé
- **Dépendances** : COMBAT-005
- **Dossiers / fichiers** : `ServerScriptService/Combat`
- **Validation** : un client qui se téléporte est replacé ; un dash contre un mur s'arrête au mur.
- **Date** : 2026-12-05

#### ROUND-001 — RoundService BO3 / BO5 + mode test
- **Description** : préparation, compte à rebours, combat, fin de manche, score, manche suivante, victoire finale, forfait ; contrat `API_CONTRACTS.md` §3 ; `StartMatch` avec une `MatchSpec` de test en Studio.
- **Responsable** : Colin · **Priorité** : critique · **Statut** : Terminé (fin au temps et reconnexion à revérifier en TEST-001)
- **Dépendances** : COMBAT-005, CORE-005
- **Dossiers / fichiers** : `ServerScriptService/Combat/RoundService`
- **Validation** : BO3 se termine à 2 manches gagnées, BO5 à 3 ; `MatchEnded` émis une seule fois ; forfait géré.
- **Date** : 2026-12-05

#### ANIM-001 — Animations des deux classes
- **Description** : animations sabre, blocage, esquive, dash, lancer simple, lancer triple, rechargement, mort ; IDs dans `Assets/Animations`.
- **Responsable** : Colin · **Priorité** : moyenne · **Statut** : En vérification (course + 9 animations de combat publiées, branchées et testées une par une ; à voir en vrai combat 1v1)
- **Dépendances** : COMBAT-006
- **Dossiers / fichiers** : `ReplicatedStorage/Assets/Animations`
- **Validation** : chaque capacité joue son animation, visible par les autres joueurs.
- **Date** : 2026-12-05

#### VFX-001 — Contrôleurs client combat
- **Description** : `InputController` (clavier, souris, tactile, manette), `AnimationController`, `VFXController` ; prédiction locale des animations, aucune décision de gameplay côté client.
- **Responsable** : Colin · **Priorité** : haute · **Statut** : En cours
- **Dépendances** : COMBAT-005, CORE-002
- **Dossiers / fichiers** : `StarterPlayerScripts/Combat`, `ReplicatedStorage/Assets/VFX`
- **Validation** : jouable au clavier / souris, mobile et manette (émulateur Studio).
- **Date** : 2026-12-05

#### MAP-001 — Arène de match
- **Description** : une arène compétitive lisible, points d'apparition par équipe pour 1v1 / 2v2 / 3v3 (attributs `TeamId`, `Slot`), `mapId` déclaré.
- **Responsable** : Colin · **Priorité** : haute · **Statut** : Terminé
- **Dépendances** : CORE-001
- **Dossiers / fichiers** : `ServerStorage/Maps`, `Workspace`
- **Validation** : 6 points d'apparition par équipe valides ; pas de zone où rester hors d'atteinte.
- **Date** : 2026-12-05

#### MAP-002 — Arène d'entraînement
- **Description** : zone dans le lobby (ou place de test) avec mannequins pour tester le combat sans match.
- **Responsable** : Colin · **Priorité** : moyenne · **Statut** : Terminé
- **Dépendances** : CORE-001
- **Dossiers / fichiers** : `Workspace`
- **Validation** : chaque capacité testable sur un mannequin.
- **Date** : 2026-12-05

### P4 — Multijoueur (Hugo)

#### SOC-001 — LobbyService
- **Description** : arrivée au lobby, disponibilité des joueurs (`IsAvailable`, `SetBusy`), retour au lobby après match.
- **Responsable** : Hugo · **Priorité** : moyenne · **Statut** : Terminé
- **Dépendances** : DATA-001
- **Dossiers / fichiers** : `ServerScriptService/Social/LobbyService`
- **Validation** : un joueur en recherche ou en téléportation est indisponible.
- **Date** : 2026-12-05

#### SOC-002 — PartyService (groupes locaux)
- **Description** : créer, rejoindre, quitter, inviter, accepter, refuser, expulser, changement de chef au départ du chef, un seul groupe par joueur, mode et format choisis par le chef, remotes `Remotes/Social`.
- **Responsable** : Hugo · **Priorité** : haute · **Statut** : En vérification — 25 scénarios OK avec des joueurs simulés ; reste le test à 2-3 vrais joueurs (Local Server), à faire avec l'UI du groupe (UI-003)
- **Dépendances** : CORE-004, SOC-001
- **Dossiers / fichiers** : `ServerScriptService/Social/PartyService`, `ReplicatedStorage/Remotes/Social`
- **Validation** : seul le chef peut expulser ou changer le format ; taille du groupe ≤ taille d'équipe du format ; tests à 2 et 3 joueurs en Studio (Local Server).
- **Date** : 2026-12-05

#### SOC-003 — Invitations interserveurs
- **Description** : inviter un ami présent sur un autre serveur lobby via MessagingService ; à l'acceptation, téléportation sur le serveur du chef.
- **Responsable** : Hugo · **Priorité** : moyenne · **Statut** : En vérification — logique testée (9 cas : invitation d'un ami publiée, non-ami refusé, réception, message mal formé ou du même serveur ignoré, accepter = téléportation, arrivée = ajout au groupe, attente expirée) ; la vraie téléportation entre serveurs se teste sur le jeu publié avec 2 comptes
- **Dépendances** : SOC-002
- **Dossiers / fichiers** : `ServerScriptService/Social/PartyService`
- **Validation** : testé sur le jeu publié avec deux comptes sur deux serveurs.
- **Date** : 2026-12-05

#### MM-001 — Tickets et files MemoryStore
- **Description** : `StartSearch` / `CancelSearch`, vérifications (chef, disponibilité, Ranked débloqué pour tous), ticket dans `mm_queue_<mode>_<format>`, état dans `mm_tickets`, annulation au départ d'un membre.
- **Responsable** : Hugo · **Priorité** : critique · **Statut** : Terminé — testé dans Studio (ticket écrit / retiré, annulation, double recherche refusée)
- **Dépendances** : SOC-002, CORE-006, CORE-007
- **Dossiers / fichiers** : `ServerScriptService/Competitive/MatchmakingService`, `ReplicatedStorage/Remotes/Competitive`
- **Validation** : un ticket apparaît puis disparaît à l'annulation ; un groupe avec un membre sans Ranked débloqué est refusé en Ranked.
- **Date** : 2026-12-05

#### MM-002 — Appariement, élargissement MMR, équipes
- **Description** : serveur lobby élu par verrou MemoryStore, fenêtre MMR qui s'élargit avec l'attente, composition d'équipes de niveau global comparable (groupes gardés ensemble), MMR par format.
- **Responsable** : Hugo · **Priorité** : haute · **Statut** : Terminé — 10 cas de l'algorithme OK + appariement réel dans Studio avec un ticket simulé
- **Dépendances** : MM-001, MMR-001
- **Dossiers / fichiers** : `ServerScriptService/Competitive/MatchmakingService`
- **Validation** : tests unitaires de l'algorithme sur des tickets simulés (écart de MMR, élargissement, 2v2 avec un duo + deux solos).
- **Date** : 2026-12-05

#### MM-003 — Réservation et téléportation
- **Description** : `ReserveServer`, écriture de la `MatchSpec` dans `mm_matches`, notification MessagingService, téléportation avec `TeleportData = { matchId }`, gestion des échecs (`TeleportInitFailed`, retour en file).
- **Responsable** : Hugo · **Priorité** : critique · **Statut** : En vérification — réservation, fiche du match et affectation testées dans Studio ; la téléportation réelle exige le jeu publié et 2 comptes (TEST_PLAN MM-01)
- **Dépendances** : MM-002
- **Dossiers / fichiers** : `ServerScriptService/Competitive/MatchmakingService`
- **Validation** : sur le jeu publié, deux comptes en 1v1 arrivent sur le même serveur réservé.
- **Date** : 2026-12-05

#### MATCH-001 — Accueil des joueurs et lancement
- **Description** : lire la `MatchSpec` depuis MemoryStore, refuser les joueurs non attendus, attendre les joueurs (délai max), choisir la carte, appeler `RoundService.StartMatch`.
- **Responsable** : Hugo · **Priorité** : critique · **Statut** : En vérification — fiche retrouvée dans MemoryStore, joueur attendu / inconnu, annulation si une équipe est absente (testé en Studio avec une fiche de test) ; match complet à 2 vrais joueurs à faire en INT-001
- **Dépendances** : CORE-007, ROUND-001
- **Dossiers / fichiers** : `ServerScriptService/Competitive/MatchService`
- **Validation** : un joueur absent au délai max donne un forfait ou un match annulé selon `GameConfig`.
- **Date** : 2026-12-05

#### MATCH-002 — Résultats et retour au lobby
- **Description** : à `MatchEnded`, appliquer une seule fois (par `matchId`) MMR, stats, victoires de déblocage, XP, pièces, puis renvoyer au lobby ; envoyer `MatchSummary`.
- **Responsable** : Hugo · **Priorité** : critique · **Statut** : En vérification — stats, MMR caché, victoire de déblocage, XP / pièces, Ranked, résumé, idempotence, match annulé (testé) ; retour au lobby réel à tester sur le jeu publié (INT-001)
- **Dépendances** : MATCH-001, DATA-001
- **Dossiers / fichiers** : `ServerScriptService/Competitive/MatchService`
- **Validation** : rejouer `MatchEnded` deux fois ne double rien ; tout le monde revient au lobby.
- **Date** : 2026-12-05

#### MATCH-003 — Résultats des joueurs partis avant la fin
- **Description** : aujourd'hui un joueur qui quitte avant la fin n'est ni pénalisé (MMR, défaite) ni récompensé, ce qui permet d'éviter une défaite Ranked en partant. Ajouter à DataService une écriture « hors ligne » sûre (UpdateAsync qui respecte le verrou ; si le joueur est déjà chargé sur un autre serveur, transmettre la mise à jour par MessagingService) et l'appeler depuis MatchService pour les absents.
- **Responsable** : Hugo · **Priorité** : haute · **Statut** : Terminé — file de mises à jour hors ligne (DataService.QueuePatch), défaite forcée pour les absents (D-018), testé : application locale unique, file d'un autre serveur appliquée puis vidée, anti-doublon, absent de l'équipe gagnante = défaite
- **Dépendances** : MATCH-002
- **Dossiers / fichiers** : `ServerScriptService/Core/DataService`, `ServerScriptService/Competitive/MatchService`, `RankedService`, `UnrankedMMRService`
- **Validation** : un joueur qui quitte un match Ranked perd son MMR et une défaite est comptée, sans écraser un profil ouvert ailleurs.
- **Date** : 2026-12-05

#### INT-001 — Intégration bout en bout
- **Description** : lobby → groupe → recherche → match → manches → résultats → lobby, en 1v1 puis 2v2, sur le jeu publié. Colin disponible pour la partie combat.
- **Responsable** : Hugo · **Priorité** : critique · **Statut** : À faire
- **Dépendances** : MM-003, MATCH-002, KATANA-001, SHURI-001
- **Dossiers / fichiers** : aucun nouveau (corrections dans le périmètre de chacun)
- **Validation** : scénarios `TEST_PLAN.md` INT-01 à INT-05 réussis.
- **Date** : 2026-12-05

### P5 — Progression (Hugo, sauf COS-001)

#### OUTFIT-002 — Bras de la tenue en 1re personne, touche de masquage (D-049)
- **Description** : bras FPS habillés par la tenue équipée (`FirstPersonController` + `CostumeFit`, réglages `FirstPersonConfig.OutfitArms`) ;
  touche H / croix bas (`FirstPersonConfig.HideViewKeys`) qui masque l'arme FPS, les bras FPS et la barre de compétences (visuel seulement).
- **Responsable** : Colin (IA) · **Statut** : En vérification · **Date** : 2026-12-12
- **Testé** (Studio, place v231) : 4 classes avec tenue, sans tenue (bras de classe), bascule H aller-retour, Output propre.
  Captures `docs/screenshots/outfit002-*`.
- **Reste** : avis de Colin sur la part manche / avant-bras (`UpperArmShare`) ; test manette.

#### OUTFIT-001 — Tenues complètes et boutique Kimono (D-048)
- **Description** : 6 tenues complètes par classe (24), une par rareté (Commun → Mythique, en pièces) + rareté exclusive
  « Divin » (Robux, Developer Product) ; modèles Blender au format des costumes de classe ; type `Outfit` dans `ItemConfig`,
  un emplacement par classe ; achat direct en pièces (ShopService) et en Robux (ProcessReceipt idempotent) ; tenue posée par
  CosmeticService à la place du costume de classe ; PNJ « Kimono » dans `Maison_KIMONO` avec ProximityPrompt ; UI dédiée.
- **Responsable** : Colin (IA) · **Priorité** : haute · **Statut** : En vérification · **Date** : 2026-12-12
- **Testé** (Studio, 1 client, place v230) : achat en pièces (500 débitées), rachat refusé, refus sans fonds, refus loin du PNJ, Divin refusé
  (ID 0), équiper / retirer, tenue sur le personnage, au respawn et au changement de classe, boutique + aperçus 3D des 24 tenues, Output propre.
- **Reste** : IDs des 4 Developer Products Divin (Colin), test d'un vrai achat Robux sur le jeu publié, publication (profil v4),
  relecture de Hugo.
- **Dossiers** : `Assets/Costumes/<ItemId>`, `Shared/Config/ItemConfig`, `Progression/ShopService`, `InventoryService`,
  `Core/DataService`, `Combat/CosmeticService`, `UI/*` (copies d'avant dans `ServerStorage/_Backup_D048`).

#### PROG-001 — LevelConfig et ProgressionService
- **Description** : courbe d'XP, XP par match (victoire, défaite, manches), montée de niveau, signal `LevelUp`.
- **Responsable** : Hugo · **Priorité** : haute · **Statut** : Terminé — courbe, montée de plusieurs niveaux d'un coup, récompenses de niveau atomiques, XP invalide refusée (testé)
- **Dépendances** : DATA-001
- **Dossiers / fichiers** : `Shared/Config/LevelConfig`, `ServerScriptService/Progression/ProgressionService`
- **Validation** : passage de niveau correct sur plusieurs niveaux d'un coup ; XP accordée uniquement par le serveur.
- **Date** : 2026-12-05

#### PROG-002 — RewardService
- **Description** : récompenses de match (pièces), de niveau et de paliers ; jamais d'avantage compétitif.
- **Responsable** : Hugo · **Priorité** : moyenne · **Statut** : Terminé — gains testés et appel par MatchService en place
- **Dépendances** : PROG-001, INV-001
- **Dossiers / fichiers** : `ServerScriptService/Progression/RewardService`
- **Validation** : une récompense de niveau n'est donnée qu'une fois.
- **Date** : 2026-12-05

#### INV-001 — ItemConfig et InventoryService
- **Description** : catalogue (ID uniques, type, classe, prix, rareté, chemin d'asset), possession, équipement, `GetEquipped`.
- **Responsable** : Hugo · **Priorité** : moyenne · **Statut** : Terminé — catalogue de 10 objets, possession, équiper / déséquiper, refus objet non possédé ou inconnu (testé) ; Remotes Progression/Equip et Unequip
- **Dépendances** : DATA-001
- **Dossiers / fichiers** : `Shared/Config/ItemConfig`, `ServerScriptService/Progression/InventoryService`
- **Validation** : impossible d'équiper un objet non possédé.
- **Date** : 2026-12-05

#### SHOP-001 — ShopService
- **Description** : achat en pièces : prix lu dans `ItemConfig`, solde, déjà possédé, débit + ajout dans une seule mise à jour.
- **Responsable** : Hugo · **Priorité** : moyenne · **Statut** : Terminé — solde insuffisant, objet hors vente, rachat refusé, double clic simultané = un seul achat (testé) ; Remotes Progression/Purchase et GetCatalog
- **Dépendances** : INV-001
- **Dossiers / fichiers** : `ServerScriptService/Progression/ShopService`, `ReplicatedStorage/Remotes/Progression`
- **Validation** : double clic rapide = un seul achat ; solde insuffisant refusé.
- **Date** : 2026-12-05

#### COS-001 — Modèles des cosmétiques et application au spawn
- **Description** : modèles de skins Katana / Shuriken et effets, rangés par `ItemId`, appliqués au spawn d'après `InventoryService.GetEquipped`, sans impact sur la hitbox.
- **Responsable** : Colin · **Priorité** : basse · **Statut** : Terminé
- **Dépendances** : INV-001, COMBAT-006
- **Dossiers / fichiers** : `ReplicatedStorage/Assets/Cosmetics` (proposé), `ServerScriptService/Combat`
- **Validation** : skin visible par tous, valeurs de combat inchangées.
- **Date** : 2026-12-05

#### COS-002 — Katanas 3D (Blender) pour les skins
- **Description** : 5 katanas modélisés dans Blender d'après les photos de Colin, importés et rangés dans `Assets/Cosmetics` : Classique → `_DefaultKatana`, Pourpre → `skin_katana_crimson`, Damas → `skin_katana_obsidian`, Ronin → `skin_katana_moonlight`, Or → `skin_katana_or` (nouveau). Anciens modèles gardés dans `ServerStorage/_KS_OldKatanas`.
- **Responsable** : Colin · **Priorité** : basse · **Statut** : Terminé
- **Dépendances** : COS-001
- **Dossiers / fichiers** : `ReplicatedStorage/Assets/Cosmetics` ; sources (FBX, .blend, scripts) dans les fichiers du projet `combat/katanas3d/`
- **Validation** : katana tenu en main droite, lame vers l'avant, 4,4 studs, sans collision (testé en Studio).
- **Date** : 2026-12-05

#### COS-003 — Ajouter `skin_katana_or` dans `ItemConfig`
- **Description** : le modèle `Assets/Cosmetics/skin_katana_or` (katana doré) existe ; il faut l'ItemId `skin_katana_or` (type `KatanaSkin`, `classId = "Katana"`, prix et rareté au choix de Hugo) dans `ItemConfig` pour qu'il soit achetable et équipable.
- **Responsable** : Hugo · **Priorité** : basse · **Statut** : Terminé — `skin_katana_or` « Lame d'or », Légendaire, 2000 pièces ; visible en boutique, acheté et équipé en test (profil restauré)
- **Dépendances** : COS-002
- **Dossiers / fichiers** : `ReplicatedStorage/Shared/Config/ItemConfig`
- **Validation** : le katana Or apparaît dans la boutique et s'équipe.
- **Date** : 2026-12-05

#### COS-004 — 16 skins d'armes par rareté (Blender, en stock)
- **Description** : demande de Colin (2026-12-06). 4 classes (Katana, Éventail, Sarbacane, Ninja = Shuriken) × 4 raretés (Commun/Rare, Épique, Légendaire, Mythique). Géométrie propre à chaque skin (aucun recolor), rig à os rigides et 4 animations par skin (Equip, Idle en boucle, Attack, Inspect ; 30 i/s, position + rotation seulement). Katana : `skin_katana_shirasaya`, `_oni`, `_homura`, `_tenku`. Éventail : `skin_fan_tessen`, `_karasu`, `_raijin`, `_fujin`. Sarbacane : `skin_blowgun_bambou`, `_vipere`, `_jade`, `_mukade`. Shuriken : `skin_shuriken_hira`, `_fuma`, `_lotus`, `_eclipse`. **Pas encore importés ni branchés** (HUD, inventaire, boutique, `ItemConfig` inchangés).
- **Responsable** : Colin · **Priorité** : basse · **Statut** : En vérification — 16/16 modèles importés et rangés dans `Assets/Cosmetics/<ItemId>` (échelle, rotation de 180°, couleurs, `Handle`, Neon corrigés), 64 animations en `KeyframeSequence` dans `Assets/Animations/WeaponSkins`, `Combat/WeaponSkinAnimator` branché (viewmodel + arme tenue, Equip / Idle / Attack / Inspect). Testé en playtest Studio sur 1 skin par classe (Oni, Raijin, Vipère, Éclipse) + Homura (éclats animés), aucune erreur. `skin_katana_homura.fbx` corrigé (maillages `Shard1/2/3` renommés `Blade1/2/3`, ils avaient le nom de leurs os) puis réimporté. **Reste** : vrai test en jeu après COS-005 (Hugo)
- **Dépendances** : COS-002
- **Dossiers / fichiers** : fichiers du projet `combat/skins-armes/` (README, `.blend` rangé Classe > Rareté > Skin, FBX modèle + 1 FBX par animation, `skins_meta.json` / `.csv`, `WeaponSkinsStock.luau`, rendus, vidéos, scripts). Cible à l'import : `Assets/Cosmetics/<ItemId>` et `Assets/Animations/WeaponSkins/<ItemId>` (Colin).
- **Pour Hugo (plus tard)** : ItemId à ajouter dans `ItemConfig` ; types `FanSkin` / `BlowgunSkin` et emplacements équipés correspondants à créer (changement de contrat).
- **Validation** : chaque skin s'importe comme rig dans Studio, les 4 animations se jouent sur l'arme, `Handle` présent. Test en jeu réel (skin acheté puis équipé) après COS-005.
- **Date** : 2026-12-06

#### COS-005 — ItemConfig pour les 16 skins COS-004 (Hugo)
- **Description** : demande de Colin (2026-12-06). Ajouter les 16 ItemId de COS-004 dans `ItemConfig` et créer les types `FanSkin` / `BlowgunSkin` avec leurs emplacements équipés (`fanSkin`, `blowgunSkin` dans `GetEquipped`, `Unequip`, profil). C'est un **changement de contrat** (`API_CONTRACTS.md` §5–6 + entrée `DECISIONS.md`) : accord de Hugo requis. Colin ne touche ni `ItemConfig`, ni `InventoryService`, ni les contrats.
- **Responsable** : Hugo · **Priorité** : basse · **Statut** : En attente (accord de Hugo)
- **Dépendances** : COS-004 (modèles dans `Assets/Cosmetics/<ItemId>` ; un ItemId sans modèle donne l'arme par défaut, sans erreur)
- **Remarque** : Éventail et Sarbacane ne sont pas des classes jouables en V1 (CLAUDE.md §1). Les 8 skins `FanSkin` / `BlowgunSkin` peuvent rester hors vente (`price = nil`) tant que ces classes n'existent pas ; à décider par Hugo.
- **Bloc proposé** (prix indicatifs, repère : `skin_katana_or` Légendaire = 2000 ; format `[ItemId] = { type, classId?, price, rarity, displayName, assetPath }`) :
```lua
-- COS-004 · Katana
skin_katana_shirasaya = { type = "KatanaSkin", classId = "Katana", price = 500,  rarity = "Rare",       displayName = "Shirasaya de Cerisier",           assetPath = "Assets/Cosmetics/skin_katana_shirasaya" },
skin_katana_oni       = { type = "KatanaSkin", classId = "Katana", price = 1000, rarity = "Epique",     displayName = "Kiba de l'Oni",                    assetPath = "Assets/Cosmetics/skin_katana_oni" },
skin_katana_homura    = { type = "KatanaSkin", classId = "Katana", price = 2000, rarity = "Legendaire", displayName = "Homura, la Lame Brisée",           assetPath = "Assets/Cosmetics/skin_katana_homura" },
skin_katana_tenku     = { type = "KatanaSkin", classId = "Katana", price = 3500, rarity = "Mythique",   displayName = "Tenkū, la Lame Céleste",           assetPath = "Assets/Cosmetics/skin_katana_tenku" },
-- COS-004 · Shuriken (classe « Ninja » du stock)
skin_shuriken_hira    = { type = "ShurikenSkin", classId = "Shuriken", price = 500,  rarity = "Rare",       displayName = "Hira-Shuriken d'Argent",     assetPath = "Assets/Cosmetics/skin_shuriken_hira" },
skin_shuriken_fuma    = { type = "ShurikenSkin", classId = "Shuriken", price = 1000, rarity = "Epique",     displayName = "Fūma Démoniaque",            assetPath = "Assets/Cosmetics/skin_shuriken_fuma" },
skin_shuriken_lotus   = { type = "ShurikenSkin", classId = "Shuriken", price = 2000, rarity = "Legendaire", displayName = "Lotus Tournoyant",           assetPath = "Assets/Cosmetics/skin_shuriken_lotus" },
skin_shuriken_eclipse = { type = "ShurikenSkin", classId = "Shuriken", price = 3500, rarity = "Mythique",   displayName = "Éclipse Noire",              assetPath = "Assets/Cosmetics/skin_shuriken_eclipse" },
-- COS-004 · Éventail (nouveau type, classe non jouable en V1 : hors vente proposé)
skin_fan_tessen       = { type = "FanSkin", classId = "Fan", price = nil, rarity = "Rare",       displayName = "Tessen Laqué",               assetPath = "Assets/Cosmetics/skin_fan_tessen" },
skin_fan_karasu       = { type = "FanSkin", classId = "Fan", price = nil, rarity = "Epique",     displayName = "Aile du Tengu Corbeau",      assetPath = "Assets/Cosmetics/skin_fan_karasu" },
skin_fan_raijin       = { type = "FanSkin", classId = "Fan", price = nil, rarity = "Legendaire", displayName = "Roue du Raijin",             assetPath = "Assets/Cosmetics/skin_fan_raijin" },
skin_fan_fujin        = { type = "FanSkin", classId = "Fan", price = nil, rarity = "Mythique",   displayName = "Fūjin, l'Œil du Typhon",     assetPath = "Assets/Cosmetics/skin_fan_fujin" },
-- COS-004 · Sarbacane (nouveau type, classe non jouable en V1 : hors vente proposé)
skin_blowgun_bambou   = { type = "BlowgunSkin", classId = "Blowgun", price = nil, rarity = "Rare",       displayName = "Fukiya de Bambou Noble",           assetPath = "Assets/Cosmetics/skin_blowgun_bambou" },
skin_blowgun_vipere   = { type = "BlowgunSkin", classId = "Blowgun", price = nil, rarity = "Epique",     displayName = "Crochet de la Vipère",             assetPath = "Assets/Cosmetics/skin_blowgun_vipere" },
skin_blowgun_jade     = { type = "BlowgunSkin", classId = "Blowgun", price = nil, rarity = "Legendaire", displayName = "Souffle de Jade",                  assetPath = "Assets/Cosmetics/skin_blowgun_jade" },
skin_blowgun_mukade   = { type = "BlowgunSkin", classId = "Blowgun", price = nil, rarity = "Mythique",   displayName = "Ōmukade, le Mille-Pattes Céleste", assetPath = "Assets/Cosmetics/skin_blowgun_mukade" },
```
  Vérifier les noms de rareté déjà utilisés dans `ItemConfig` (le stock utilise `Rare` / `Epique` / `Legendaire` / `Mythique`) et les aligner.
- **Validation** : les 8 skins Katana / Shuriken achetables (ou donnés en test) et équipables ; `GetEquipped` inchangé pour les emplacements existants.
#### CRATE-001 — Caisses de skins : tirage et animations (Colin)
- **Description** : config des raretés et des taux (Mythique ≈ 1 sur 300 en moyenne, pity), module de tirage pur et testé,
  animations d'ouverture faites dans Blender (caisse, montée en tension, ouverture, révélation selon la rareté), lecteur
  client de l'animation. Brouillons dans `assets/caisses/` (voir son README).
- **Responsable** : Colin · **Priorité** : moyenne · **Statut** : En vérification — fait hors Studio : config, tirage,
  calibrage + simulation (4,5 M d'ouvertures, tous les contrôles OK), caisse et 4 animations Blender, export FBX + données,
  vidéos d'aperçu, `CrateReveal`, `PrepareCrate`. **Reste à faire dans Studio** : Import 3D de `Caisse_Ronin.fbx`,
  `PrepareCrate`, poser `CrateReveal` + `CrateAnimData`, lancer `_TestCrateRoll`, jouer les 4 raretés (D-045).
- **Dépendances** : COS-004 (les 16 skins)
- **Dossiers / fichiers** : `Assets/Cosmetics/Crates`, `Assets/VFX/CrateReveal`, `Shared/Config/CrateConfig` (dossier à confirmer avec Hugo)
- **Date** : 2026-12-06

#### CRATE-002 — Caisses de skins : achat, inventaire, ouverture (Hugo)
- **Description** : acheter des caisses en pièces, les garder dans l'inventaire (avec quantité), les ouvrir depuis l'inventaire
  (caisse retirée, skin tiré et donné dans la même mise à jour), taux affichés avant l'achat. Code proposé par l'IA de Colin
  dans `assets/caisses/hugo/` : **rien n'est posé dans les dossiers de Hugo sans son accord**.
- **Responsable** : Hugo · **Priorité** : moyenne · **Statut** : En vérification — **posé dans Studio le 2026-12-06 par l'IA de Colin, à la demande de Colin, sans l'accord préalable de Hugo : Hugo doit relire** (place v191, copies de ses 7 scripts dans `ServerStorage/_Backup_CRATE002`). Testé en Play : boutique avec taux, achat ×1/×5/×10, refus de pièces, ouverture depuis l'inventaire avec animation, pity, doublon remboursé, double clic refusé. Ancien texte : En attente — accord de Hugo sur le schéma du profil
  (`inventory.crates`, `crateState`), les remotes `Progression/BuyCrate`, `OpenCrate`, `GetCrateOdds`, le prix des caisses
  et les pages Boutique / Inventaire. Les 16 skins sont déjà dans `ItemConfig` (COS-005, D-036).
- **Dépendances** : CRATE-001, COS-005
- **Dossiers / fichiers** : `Core/DataService`, `Progression/CrateService` (nouveau), `ShopService`, `InventoryService`, `Remotes/Progression`, `UI/ShopController`, `UI/InventoryController`
- **Date** : 2026-12-06

### P6 — Compétition (Hugo)

#### MMR-001 — UnrankedMMRService
- **Description** : note + incertitude par format (type Glicko simplifié), mise à jour après chaque match Unranked, comparaison de la moyenne d'équipe ; jamais envoyée au client.
- **Responsable** : Hugo · **Priorité** : haute · **Statut** : Terminé — limite V1 : un joueur parti avant la fin n'est pas mis à jour (pas d'écriture hors ligne), à traiter en MATCH-002
- **Dépendances** : DATA-001
- **Dossiers / fichiers** : `ServerScriptService/Competitive/UnrankedMMRService`
- **Validation** : tests sur des séries de résultats simulés (l'incertitude baisse, un nouveau joueur bouge plus vite) ; aucun remote n'expose la valeur.
- **Date** : 2026-12-05

#### RANK-001 — RankConfig et RankedService
- **Description** : rangs Fer → God, seuils, divisions, gains / pertes, promotions et rétrogradations, MMR par format.
- **Responsable** : Hugo · **Priorité** : haute · **Statut** : Terminé — 11 tests (rangs/divisions, amorçage, Elo, placement, gain minimal, ApplyResult idempotent) ; matchmaking Ranked branché sur le MMR Ranked
- **Dépendances** : DATA-001
- **Dossiers / fichiers** : `Shared/Config/RankConfig`, `ServerScriptService/Competitive/RankedService`
- **Validation** : promotion et rétrogradation correctes aux seuils ; formats indépendants.
- **Date** : 2026-12-05

#### RANK-002 — Déblocage du Ranked
- **Description** : compteur de victoires (règles D-009), déblocage définitif à 10, refus du Ranked avant, progression envoyée au client.
- **Responsable** : Hugo · **Priorité** : haute · **Statut** : Terminé — règles D-009 testées et appel par MatchService en place
- **Dépendances** : MATCH-002
- **Dossiers / fichiers** : `ServerScriptService/Competitive/RankedService`
- **Validation** : 9 → 10 victoires débloque ; une défaite ne retire rien ; un match annulé ne compte pas.
- **Date** : 2026-12-05

#### RANK-003 — Saisons et récompenses de fin de saison
- **Description** : identifiant de saison dans `RankConfig`, réinitialisation douce du MMR, récompenses selon le rang max de la saison.
- **Responsable** : Hugo · **Priorité** : moyenne · **Statut** : Terminé — changement de saison au chargement du profil (RankConfig.SeasonId), récompenses selon le meilleur rang (pièces + titres de saison), réinitialisation douce ×0,7 et placements à refaire, historique ; testé (une seule fois, format non joué inchangé)
- **Dépendances** : RANK-001, PROG-002
- **Dossiers / fichiers** : `Shared/Config/RankConfig`, `RankedService`
- **Validation** : changement de saison simulé : récompenses données une seule fois, MMR réinitialisé selon la règle.
- **Date** : 2026-12-05

#### RANK-004 — Classements par format
- **Description** : OrderedDataStore par format et par saison, lecture paginée avec cache.
- **Responsable** : Hugo · **Priorité** : moyenne · **Statut** : Terminé — OrderedDataStore par format et par saison, top 50 en cache 60 s, Remote Competitive/GetLeaderboard, section « Top 50 » de la page Classement ; testé (écriture, lecture, format invalide refusé)
- **Dépendances** : RANK-001
- **Dossiers / fichiers** : `RankedService`, `Remotes/Competitive/GetLeaderboard`
- **Validation** : top 50 cohérent avec les profils ; limite de requêtes respectée.
- **Date** : 2026-12-05

### P7 — Interface

#### UI-001 — Kit UI commun
- **Description** : styles, couleurs, composants (bouton, panneau, liste, modal), mise à l'échelle PC / mobile / console, navigation à la manette. Colin peut s'en servir pour le HUD (lecture seule).
- **Responsable** : Hugo · **Priorité** : haute · **Statut** : En vérification — version compacte téléphone (référence 900×500, navigation qui défile, page Jouer resserrée) vérifiée sur Galaxy A06 et iPad 10 ; reste console / manette
- **Dépendances** : CORE-002
- **Dossiers / fichiers** : `StarterPlayerScripts/UI`, `StarterGui/Menus`
- **Validation** : rendu correct dans l'émulateur Studio (téléphone, tablette, 1080p, console).
- **Date** : 2026-12-05

#### UI-002 — Écran de chargement et menu principal
- **Description** : Jouer, Classement, Profil, Inventaire, Boutique, Paramètres.
- **Responsable** : Hugo · **Priorité** : haute · **Statut** : Terminé — écran de chargement (ReplicatedFirst) + menu principal ; pages Classement, Profil, Inventaire, Boutique, Paramètres en « Bientôt disponible »
- **Dépendances** : UI-001
- **Dossiers / fichiers** : `ReplicatedFirst` (proposé), `StarterPlayerScripts/UI/MainMenuController`, `StarterGui/Menus`
- **Validation** : chaque bouton ouvre le bon écran ; navigation manette.
- **Date** : 2026-12-05

#### UI-003 — Lobby, groupe et invitations
- **Description** : liste des membres, invitations reçues / envoyées, gestion du groupe (chef), choix du mode et du format.
- **Responsable** : Hugo · **Priorité** : haute · **Statut** : En vérification — page Jouer (mode, format, groupe, invitations) testée seul ; test à 2-3 joueurs à faire avec SOC-002
- **Dépendances** : UI-001, SOC-002
- **Dossiers / fichiers** : `UI/LobbyController`, `UI/PartyController`
- **Validation** : un non-chef ne voit pas les actions de chef ; l'état se met à jour pour tous les membres.
- **Date** : 2026-12-05

#### UI-004 — Matchmaking
- **Description** : bouton de recherche (chef), temps d'attente, annulation, états Trouvé / Téléportation / Erreur.
- **Responsable** : Hugo · **Priorité** : haute · **Statut** : Terminé — recherche, chrono, annulation testés en playtest
- **Dépendances** : UI-003, MM-001
- **Dossiers / fichiers** : `UI/MatchmakingController`
- **Validation** : affichage conforme à chaque état de `SearchState`.
- **Date** : 2026-12-05

#### UI-005 — Sélection de classe
- **Description** : choix Katana / Shuriken dans le lobby, liste fournie par `ClassService.GetAvailableClasses`, description des capacités lue dans `Shared/Classes`.
- **Responsable** : Hugo · **Priorité** : haute · **Statut** : Terminé — choix de classe sur la page Jouer (liste lue dans ClassRegistry, description des capacités), passerelle serveur Progression/LoadoutService ; changement Shuriken → Katana vérifié dans le profil
- **Dépendances** : UI-001, COMBAT-006
- **Dossiers / fichiers** : `UI/MainMenuController` ou `UI/LobbyController`
- **Validation** : une nouvelle classe ajoutée au registre apparaît sans modifier l'UI.
- **Date** : 2026-12-05

#### UI-006 — Profil et statistiques
- **Description** : niveau, XP, victoires, défaites, statistiques, rangs par format.
- **Responsable** : Hugo · **Priorité** : moyenne · **Statut** : Terminé — page Profil (niveau, barre d'XP, titre, 8 statistiques, rangs) ; jamais le MMR caché
- **Dépendances** : UI-001, DATA-001
- **Dossiers / fichiers** : `UI/ProfileController`
- **Validation** : valeurs identiques au profil serveur ; le MMR caché n'apparaît nulle part.
- **Date** : 2026-12-05

#### UI-007 — Ranked
- **Description** : rang actuel, progression MMR, historique, récompenses, verrou « 7/10 victoires pour débloquer le Ranked ».
- **Responsable** : Hugo · **Priorité** : moyenne · **Statut** : Terminé — page Classement : verrou x/10, rang et progression par format, échelle des rangs, top 50 par format
- **Dépendances** : UI-001, RANK-001, RANK-002
- **Dossiers / fichiers** : `UI/RankedController`
- **Validation** : verrou correct avant 10 victoires, déverrouillé après.
- **Date** : 2026-12-05

#### UI-008 — Inventaire
- **Description** : objets possédés par catégorie (skins Katana, skins Shuriken, effets, titres), équipement.
- **Responsable** : Hugo · **Priorité** : moyenne · **Statut** : En vérification — page Inventaire (catégories, équiper / retirer) ; à revoir visuellement avec des objets possédés
- **Dépendances** : UI-001, INV-001
- **Dossiers / fichiers** : `UI/InventoryController`
- **Validation** : équiper met à jour l'affichage et le profil serveur.
- **Date** : 2026-12-05

#### UI-009 — Boutique
- **Description** : catalogue, prix, achat, objets déjà possédés grisés.
- **Responsable** : Hugo · **Priorité** : moyenne · **Statut** : Terminé — page Boutique (catalogue serveur, prix, achat, refus « il te manque X pièces » affiché)
- **Dépendances** : UI-008, SHOP-001
- **Dossiers / fichiers** : `UI/ShopController`
- **Validation** : achat réussi et refus (solde) affichés correctement.
- **Date** : 2026-12-05

#### UI-010 — Écran de fin de match et progression
- **Description** : résultat, score des manches, XP et pièces gagnées, changement de rang, barre de niveau.
- **Responsable** : Hugo · **Priorité** : moyenne · **Statut** : Terminé — écran de fin de match (résultat, score, XP, pièces, niveau, objets, rang avant / après, déblocage)
- **Dépendances** : UI-001, MATCH-002, PROG-001
- **Dossiers / fichiers** : `UI/ProgressionController`
- **Validation** : affichage cohérent avec `MatchSummary`.
- **Date** : 2026-12-05

#### HUD-001 — HUD de combat
- **Description** : barre de vie, cooldowns, compétences de la classe, munitions et barre de rechargement (Shuriken), score des manches, compte à rebours.
- **Responsable** : Colin · **Priorité** : haute · **Statut** : Terminé
- **Dépendances** : COMBAT-005, ROUND-001
- **Dossiers / fichiers** : `StarterGui/CombatHUD`, `StarterPlayerScripts/Combat/CombatUIController`
- **Validation** : HUD Katana sans munitions, HUD Shuriken sans dash ; lisible sur mobile.
- **Date** : 2026-12-05

#### MAP-003 — Lobby visuel
- **Description** : décor du lobby, éclairage, emplacement de l'arène d'entraînement.
- **Responsable** : Colin · **Priorité** : moyenne · **Statut** : En vérification (perf mobile réelle à vérifier sur le jeu publié)
- **Dépendances** : CORE-001
- **Dossiers / fichiers** : `Workspace`, `Lighting`
- **Validation** : performances correctes sur mobile (StreamingEnabled activé).
- **Date** : 2026-12-05

#### MAP-004 — Map principale japonaise (île-lobby)
- **Description** : remplacer le décor du lobby par une île japonaise : place centrale + spawn intégré, zones de matchmaking 1v1 (dojo), 2v2 (dojo d'entraînement), 3v3 (grand temple surélevé), grand temple, jardin sakura, jardin zen, cascade et rivière, village, bambouseraie, montagnes. Modèles faits dans Blender. Les zones ne contiennent aucune logique de matchmaking : elles utilisent les Remotes existants de Hugo (`Social/PartyAction` SetMode / SetFormat, puis `Competitive/StartSearch`), aucun nouveau contrat. L'arène d'entraînement (MAP-002) est conservée.
- **Responsable** : Colin · **Priorité** : haute · **Statut** : En vérification (perf mobile et test à plusieurs sur le jeu publié)
- **Problème relevé par Hugo (IA), place v62 : réglé.** `TrainingArena` a été déplacée en entier dans la cour de `Island/C_Dojo2v2` (sol vers (278, 9, 12)), plus rien ne la recouvre. Testé en jeu : marcher sur `PadShuriken` donne `ClassId = Shuriken` et le HUD.
- **Fait** : 10 zones dans `workspace.Island` (A place centrale + `PorteArrivee`, B dojo 1v1, C dojo 2v2 + entraînement, D temple 3v3, E grand temple, F jardin sakura, G jardin zen, H cascade, I village, J bambouseraie) + `K_Nature` (76 arbres, 60 rochers), montagnes en terrain. Bornes `BorneMatchmaking_<format>` (tag `MatchKiosk`, attributs `Format` et `Mode`, 2 ProximityPrompts : E = Classé, R = Non classé). `Combat/LobbyZoneController` appelle `PartyController.Action("SetMode")` puis `("SetFormat")` et ouvre la page Jouer : c'est toujours PartyService qui accepte ou refuse (taille du groupe, déblocage Ranked). `Combat/LobbyAmbienceController` (client) : koï et pétales locaux dans `workspace.AmbianceLocale`. Outils : `ServerStorage/MapTools/IslandKit`, modèles Blender dans `ServerStorage/MapKit`, ancien décor dans `ServerStorage/Backup_MAP003`. Scripts de construction dans les fichiers du projet `combat/map/luau/`.
- **Testé (playtest Studio)** : apparition sur la place ; borne 2v2 Non classé → `SetMode Unranked` + `SetFormat 2v2` acceptés et menu sur 2v2 ; borne 3v3 Classé → `SetMode Ranked` + `SetFormat 3v3` ; 15 koï et 24 sources de pétales créés ; aucune erreur dans l'Output.
- **Dépendances** : MAP-003, UI-004
- **Dossiers / fichiers** : `Workspace`, `Lighting`, `StarterPlayerScripts/Combat/LobbyZoneController` (client, Colin)
- **Validation** : spawn sur la place, chaque zone lance la bonne recherche (groupe trop grand refusé par PartyService), perf mobile correcte (StreamingEnabled).
- **Date** : 2026-12-05

#### MAP-005 — Refonte visuelle de la map, environnement et ambiance dynamique
- **Description** : améliorer l'île de MAP-004 sans la refaire : corrections de textures, cycle jour/nuit synchronisé, lune de sang rare (visuelle seulement), pluie occasionnelle (visuelle seulement), lanternes et lucioles la nuit, sons d'ambiance, limites invisibles, cascade retravaillée, grotte secrète, plantes d'eau, kit Blender v2 (arbres, bambous, décor). Décision D-025.
- **Responsable** : Colin · **Priorité** : haute · **Statut** : En vérification (Studio) ; kit Blender v2 importé et intégré (arbres et bambous)
- **Fait** :
  - `Combat/EnvironmentService` (serveur) : heure commune à tous les serveurs (`GetServerTimeNow`), lune de sang (15 % des nuits) et pluie (tirage toutes les 150 s) déterministes, attributs `KS_*` sur `Lighting`, boîtes des arènes publiées (`KS_ZoneCenter` / `KS_ZoneSize`).
  - `Combat/EnvironmentController` (client) : lumière, ciel, brume, nuages, vent, lanternes progressives, lucioles, pluie (coupée sous un toit et dans la grotte), lune de sang, sons, feuillage qui ondule, 3 niveaux de qualité. Dans une arène (serveur de match ou `TrainingArena`) : lumière minimale, brume plafonnée, **pas de pluie**.
  - `Shared/Config/EnvironmentConfig` : toutes les valeurs (durée du jour, couleurs par heure, chances, sons, quantités de particules).
  - `Workspace/KS_Limites` : 4 murs invisibles + plafond autour de l'île (x -430 à 440, z -430 à 440, 1 100 studs de haut).
  - Grotte secrète derrière la cascade (`Island/H_Cascade/GrotteSecrete`) : salle creusée dans le terrain, sanctuaire, 12 grappes de cristaux lumineux, 22 stalactites, 10 stalagmites, bougies, gouttes, réverbération et lumière plus sombre à l'intérieur.
  - Cascade : écume, gerbes, remous, brume haute (`H_Cascade/EffetsCascade`). Plantes d'eau (`Island/VegetationEau`) : 31 nénuphars, lotus, 13 touffes de roseaux.
  - Textures : 188 pièces Foil → Metal, dalles et couleurs de la cour, dos des noren, colonnes en double retirées.
  - Kit Blender v2 importé par Colin, rangé dans `ServerStorage/MapKit2` (37 modèles, mis à l'échelle en studs, couleurs et matières posées, attribut `KS_Base` = base du tronc). Les 221 arbres et bambous de l'île sont remplacés par ceux du kit v2 (même place, hauteur proche, rotation au hasard) : sakura Small / Medium / Large, érables rouge / ambre, pins niwaki / grand, bambous jeune / moyen / dense. Grand sakura (SakuraLarge) au centre de la place. Les anciens arbres sont gardés dans `ServerStorage/Backup_MAP005_Arbres` (retour possible avec `RESTORE=true` dans `K_arbres_v2`).
  - Feuillage bien plus détaillé (demande de Colin) : 6 820 touffes (`Touffe`, copies réduites du maillage de feuillage, sans collision ni ombre) posées sur la vraie surface du feuillage par lancer de rayons ; teintes plus claires en haut, plus sombres en bas ; le feuillage Blender devient un cœur un peu plus petit.
  - Pétales de sakura qui tombent (sakura seulement) : `LobbyAmbienceController` (client) remplace l'ancien émetteur de fumée par de vrais pétales 3D recyclés : ils partent du feuillage, tombent en se balançant (feuille morte), tournent, suivent le vent, se posent au sol, restent 3 à 6 s puis s'effacent. Seulement autour des sakura à moins de 110 studs. 30 / 90 / 160 pétales selon la qualité graphique. Valeurs dans `EnvironmentConfig.Petals`.
  - Cerisiers v4 (demande de Colin, 2026-12-05 soir) : 209 photos de référence analysées (`combat/map/references/sakura/REFERENCES_SAKURA.md`), 5 variantes générées par script dans Blender (`combat/map/blender_sakura/v4/sakura4.py`, rendus de contrôle 3 vues à chaque essai) : `SakuraYoshino` (31k triangles), `SakuraShidare` (25k), `SakuraKanzan` (17k), `SakuraJeune` (7k), `SakuraBuisson` (6k). Pièces `Bark`, `Twig`, `Blossom` (cartes de fleurs texturées, transparence 0.02 sinon Roblox ignore la découpe de l'image, sans ombre). Rangées dans `ServerStorage/SakuraKit3` avec un cylindre `TroncCollision` (seul élément solide). Les 33 sakura du kit v2 de l'île sont remplacés (15 Yoshino, 6 Kanzan, 3 Shidare, 2 Jeune, 7 Buisson, même pied, taille et rotation au hasard) ; anciens dans `ServerStorage/Backup_MAP005_SakuraV3` (retour : `MODE='RESTAURER'` dans `K_sakura_v3`). Réglages dans `EnvironmentConfig.SakuraV3`.
- **Testé (playtest Studio)** : heure qui avance et identique serveur / client ; nuit lisible avec lanternes ; lune de sang ; pluie (1 200 gouttes/s en qualité moyenne) coupée dans une maison du village ; `TrainingArena` sans pluie ni brume forte ; 10 sons chargés sans erreur de permission ; mur Ouest touché par le raycast du dash, poussée à 250 studs/s bloquée ; aller-retour à pied jusqu'au sanctuaire de la grotte.
- **Testé aussi (playtest Studio, 2026-12-05 soir)** : 143 arbres détaillés et 6 820 touffes présents côté client ; 90 pétales actifs en qualité moyenne autour du sakura central (28 en l'air, 62 au sol) ; pétales posés sur les dalles ; images par seconde identiques avec ou sans les touffes (15 i/s dans les deux cas, Studio en arrière-plan) ; aucune erreur du nouveau code dans l'Output.
- **Testé aussi (cerisiers v4)** : playtest Studio, 33 cerisiers v4 et 33 feuillages découpés côté client, 95 pétales visibles, aucune erreur.
- **Reste à vérifier** : perf mobile des cerisiers v4 (fleurs transparentes, jusqu'à 31k triangles par arbre) ; tri des cartes transparentes vu de près ; écouter les sons (Studio non focalisé ne les joue pas) ; perf mobile sur le jeu publié (environ 6 800 pièces de feuillage en plus) ; vérifier que les branches des nouveaux arbres (avec collisions) ne gênent pas les chemins ; placer le reste du kit v2 (buissons, fleurs, rochers moussus, Jizo) dans les zones vides.
- **Dossiers / fichiers** : `Workspace`, `Lighting`, `ServerScriptService/Combat/EnvironmentService`, `StarterPlayerScripts/Combat/EnvironmentController`, `Shared/Config/EnvironmentConfig` (nouveau fichier dans un dossier de Hugo, voir D-025). Scripts de construction : fichiers du projet `combat/map/luau/H_grotte.luau`, `H_eau.luau`, `K_kit2_normaliser.luau`, `K_kit2_troncs.luau`, `K_arbres_v2.luau`, `K_feuillage_v2.luau` ; copies des modules dans `combat/map/env/`.
- **Dépendances** : MAP-004
- **Date** : 2026-12-05

#### MAP-006 — Lobby explorable et vivant
- **Description** : demande de Colin (2026-12-05 soir). (1) Grand temple (`E_GrandTemple/Hondo`) ouvert, intérieur complet, 6 autels de matchmaking (1v1 / 2v2 / 3v3 × Unranked / Ranked) qui utilisent le tag existant `MatchKiosk` et `LobbyZoneController` (aucun nouveau système, règles de groupe et de déblocage Ranked inchangées, côté serveur de Hugo). (2) Plus aucune inscription « Sake ». (3) Toutes les maisons du village ouvertes, avec intérieur différent (forge, maison de thé, herboristerie, auberge…). (4) Sanctuaire du temple 3v3 (à côté du dojo 1v1) ouvert et transformé en salle d'entraînement branchée sur `TrainingService` (4 classes : Katana, Shuriken, Sarbacane, Éventail). (5) Mannequins ragdoll physiques, réaction selon la classe, chute puis retour à leur place. (6-9) Passe qualité, lumière, sons, bugs, mobile. Mobilier fait dans Blender.
- **Responsable** : Colin · **Priorité** : haute · **Statut** : En cours
- **Fait (2026-12-06, testé en playtest Studio)** :
  - « Sake » retiré (maison renommée `Maison_GUERRIERS`, offrandes de la grotte).
  - Mannequins ragdoll (`TrainingService/DummyRagdoll` + `TrainingDummyConfig`) : réaction selon la classe et la force, poison vert (Sarbacane), poussée du vent (Éventail), chute à la mort puis retour en place avec toute la vie, aucune chute à travers le sol.
  - Grand temple : intérieur complet + 6 autels `Autel_<format>_<mode>` (tag `MatchKiosk` existant ; E sur l'autel 1v1 Non classé → `SetMode Unranked` + `SetFormat 1v1` + page Jouer). Ancienne façade dans `ServerStorage/Backup_MAP006/HondoFacade`.
  - Salle d'entraînement `D_Temple3v3/SalleEntrainement` (tag `KS_TrainingArena`, lu par `TrainingService`) : 4 postes Katana / Shuriken / Sarbacane / Éventail, socles copiés de `TrainingArena`, mannequins ragdoll.
  - 12 maisons ouvertes : porte coulissante (client `Combat/DoorController` + `Shared/Config/DoorConfig`, visuelle seulement), marche, intérieur différent par maison (thé, soba, forge avec feu, douceurs, auberge, guerriers, tissus, herboriste avec sarbacanes, boutique, archerie, artisan, grenier), 2 cachettes.
  - Lumières d'intérieur (attribut `KS_Interior`) allumées jour et nuit (`EnvironmentController`).
  - Kit Blender importé : 43 modèles dans `ServerStorage/MapKit3` (script `K_kit3_preparer.luau`), 92 meubles provisoires remplacés, hub et salle refaits avec le kit. Mannequins du kit testés avec les 4 classes (Éventail pousse le plus, poison de la Sarbacane visible, mort → chute de 4,5 studs → retour exact). Captures `docs/screenshots/map006-*.jpg`.
- **Reste** : vrai son de porte coulissante, sons forge / temple ; test à 2 clients ; passe mobile ; republier la place.
- **Dossiers / fichiers** : `Workspace`, `ServerScriptService/Combat/TrainingService` (+ module enfant `DummyRagdoll`), `Shared/Config/TrainingDummyConfig`, `Shared/Config/DoorConfig`, `StarterPlayerScripts/Combat/DoorController`, `Combat/EnvironmentController`, `ServerStorage/MapKit3` (mobilier Blender). Scripts : fichiers du projet `combat/map/luau/L_*.luau`, `combat/map/client/`, `combat/training/`. Rien dans les dossiers de Hugo.
- **Dépendances** : MAP-005
- **Date** : 2026-12-05

#### HUD-002 — Barre de compétences qui disparaît en combat
- **Description** : la barre (`CombatHUD/KS_Root/Abilities`) disparaît au hasard pendant un combat. Bug antérieur à la touche H. Cause racine trouvée : `CombatUIController` et `InputController` remettent la classe à vide sur `CharacterRemoving` sans vérifier QUEL personnage part ; à chaque manche, `RoundService` refait `LoadCharacter`, et quand la suppression de l'ancien personnage arrive après l'apparition du nouveau, la barre est cachée et les entrées coupées jusqu'à la manche suivante. Aussi : `StarterGui/CombatHUD` est un Folder vide du même nom que le ScreenGui (copié dans PlayerGui à chaque apparition). Correction : ne réagir qu'au départ du personnage courant, resynchroniser la classe et l'affichage toutes les 0,25 s en combat, chercher le ScreenGui par sa classe (pas par son nom), touche H refusée pendant un combat et barre réaffichée en entrant en combat.
- **Responsable** : Hugo (IA), dossier de Colin avec l'accord de Hugo (owner) du 2026-12-12 · **Priorité** : critique · **Statut** : En vérification (testé en Studio : 5 réapparitions rapides, barre toujours là ; H bloqué avec KS_InMatch, actif au lobby ; barre masquée de force réaffichée en < 0,25 s. Reste : un vrai match à 2 joueurs)
- **Dossiers / fichiers** : `StarterPlayerScripts/Combat/CombatUIController`, `Combat/InputController`, `Combat/FirstPersonController`, `StarterGui/CombatHUD`
- **Critères de validation** : en playtest, 5 manches de suite (dont mort et changement de classe) avec la barre toujours affichée et les sorts utilisables ; H sans effet pendant un combat, actif au lobby ; aucune erreur dans l'Output.
- **Dépendances** : HUD-001, OUTFIT-002
- **Date** : 2026-12-12

#### MAP-012 — Temple des Trois : escalier qui flotte
- **Description** : l'escalier du temple 3v3 (23 `Marche` + `Palier`) a sa base à y = 14,6 alors que le chemin est à y ≈ 7,2 : il flotte et sa première marche fait 11 studs. Le haut (terrasse à 37,8) est correct. Les dalles du `Chemin` sont irrégulières (deux tournées à 80° au lieu de ~50°, chevauchements). Correction : prolonger les marches jusqu'au sol, ajouter les marches manquantes du bas, réaligner les dalles.
- **Responsable** : Hugo (IA), dossier de Colin avec l'accord de Hugo (owner) du 2026-12-12 · **Priorité** : haute · **Statut** : En vérification (escalier de 17 marches posé sur le sol, palier abaissé, 22 dalles régulières ; vérifié en captures. Reste : la montée à pied en playtest)
- **Dossiers / fichiers** : `Workspace/Island/D_Temple3v3` (Marche, Palier, Rampe, Chemin)
- **Critères de validation** : depuis le chemin, on monte l'escalier jusqu'au temple à pied sans sauter ; plus aucun bloc qui flotte ; dalles alignées sans chevauchement.
- **Dépendances** : MAP-006
- **Date** : 2026-12-12

#### SHOP-003 — Boutique en 4 catégories à icônes
- **Description** : à l'ouverture, 4 grandes tuiles à icône : Box d'armes, Skins Divin, Titres, Effets. Chaque catégorie montre ses objets avec un aperçu 3D (`ViewportPreview`) quand c'est pertinent, le prix (pièces ou Robux), la rareté et un seul bouton d'achat. Logique serveur inchangée (`BuyCrate`, `RequestWeaponRobux`).
- **Responsable** : Hugo (IA) · **Priorité** : haute · **Statut** : En vérification (testé en playtest : 4 catégories, achat ×1, taux de drop, prix Robux réel lu chez Roblox, remote Divin OK pour armes et tenues)
- **Dossiers / fichiers** : `StarterPlayerScripts/UI/ShopController`, `ServerScriptService/Progression/ShopService` (le gestionnaire `RequestWeaponRobux` était enregistré dans `IsNearOutfitShop` au lieu de `Start` : corrigé ; il accepte aussi les tenues Divin)
- **Critères de validation** : les 4 catégories s'ouvrent et se ferment sans erreur ; achat d'une caisse ×1 / ×5 / ×10 et invite Robux d'un skin Divin fonctionnent ; taux de drop toujours consultables.
- **Dépendances** : SHOP-002
- **Date** : 2026-12-12

#### UI-020 — Inventaire à onglets
- **Description** : onglets Armes (filtre par classe), Tenues (filtre par classe), Effets, Titres, Caisses ; état équipé visible (contour et pastille) ; changement d'onglet sans reconstruire tout l'inventaire ; Equip / Unequip inchangés côté serveur (`InventoryService`, `DataService`).
- **Responsable** : Hugo (IA) · **Priorité** : haute · **Statut** : En vérification (testé en playtest : 5 onglets, filtres de classe, équiper met à jour la carte sur place, onglet Caisses)
- **Dossiers / fichiers** : `StarterPlayerScripts/UI/InventoryController`
- **Critères de validation** : chaque onglet et chaque filtre de classe affiche les bons objets ; équiper / retirer met à jour l'état en moins d'une seconde et est sauvegardé ; l'ouverture d'une caisse fonctionne toujours.
- **Dépendances** : UI-008, SHOP-002
- **Date** : 2026-12-12

#### UI-021 — Menus plus lisibles et dynamiques
- **Description** : demande de Hugo du 2026-12-12. Barre de défilement qui allait trop loin (AutomaticCanvasSize compte deux fois le UIScale : `UIKit.FitCanvas`, appliqué à toutes les `UIKit.ScrollList`) ; armes recentrées dans leurs aperçus 3D (`ViewportPreview` cadre ce qui est réellement visible) ; Titres et Effets représentés par un ruban de titre et un orbe animé, plus par une caisse ; apparition en cascade, survol, reflets (`UIKit.Reveal`, `HoverLift`, `Shine`, `EffectOrb`, `CountTo`) ; un seul bouton Retour (`MainMenuController.SetBackHandler`) ; état équipé en vert ; page Jouer plus compacte (le groupe est visible en entier).
- **Responsable** : Hugo (IA) · **Priorité** : haute · **Statut** : En vérification (testé en playtest : boutique, inventaire, Jouer, Paramètres, Output sans erreur)
- **Dossiers / fichiers** : `StarterPlayerScripts/UI/UIKit`, `ViewportPreview`, `MainMenuController`, `ShopController`, `InventoryController`, `LobbyController`
- **Critères de validation** : aucune liste ne défile au-delà de son dernier élément ; armes centrées dans les cartes ; Retour ramène à l'accueil de la boutique ; animations fluides sans erreur.
- **Dépendances** : SHOP-003, UI-020
- **Date** : 2026-12-12

### P8 — Tests et équilibrage

#### BAL-001 — Équilibrage des classes
- **Description** : ajuster `CombatConfig` et `Shared/Classes` après des matchs Katana vs Shuriken ; consigner chaque changement dans `CHANGELOG.md`.
- **Responsable** : Colin · 1re passe faite par l'IA de Hugo à sa demande (2026-12-12) · **Priorité** : moyenne · **Statut** : En vérification (relecture Colin, puis matchs réels à plusieurs)
- **1re passe (2026-12-12)** : calcul du temps pour tuer (100 PV). Avant : Katana 1,2 s au corps à corps ; Shuriken tir simple 1,4 s au corps et 0,4 s en 3 têtes jusqu'à 160 studs ; triple tir 1 s à bout portant ; Éventail 3,45 s ; Sarbacane ~2,8 s (tête + corps). Changements : Shuriken tir simple recharge 0,2 -> 0,28 s, tête 34 -> 26, vitesse 340 -> 300, portée 160 -> 120 ; triple tir 13 -> 11 par shuriken (tête 26 -> 20) ; le camouflage s'arrête quand on lance (`Vanish.BreakOnAttack = true`) ; Éventail onde 26 -> 34, recharge 1,15 -> 1,0 s (3 ondes, 2 s). Katana et Sarbacane inchangés. Vérifié sur mannequin (34 par onde, tirs simples refusés sous 0,28 s, 11 par shuriken du triple tir). Copies d'avant : `ServerStorage/_Backup_BAL001`.
- **Dépendances** : INT-001
- **Dossiers / fichiers** : `Shared/Config/CombatConfig`, `Shared/Classes`
- **Validation** : aucune classe ne gagne plus de 60 % des duels sur une série de tests.
- **Date** : 2026-12-05

#### TEST-001 — Tests de sécurité des Remotes
- **Description** : envoyer des arguments invalides, des fréquences abusives et des capacités interdites sur chaque remote.
- **Responsable** : Hugo + Colin (chacun ses remotes) · **Priorité** : haute · **Statut** : En attente — partie Hugo faite (tous les Remotes Core / Social / Competitive / Progression : mauvais types, chaînes trop longues, NaN, arguments en trop, rafales, objets non possédés : tout refusé, profil inchangé) ; reste la partie Remotes/Combat (Colin)
- **Dépendances** : INT-001
- **Dossiers / fichiers** : —
- **Validation** : scénarios SEC de `TEST_PLAN.md` réussis.
- **Date** : 2026-12-05

#### TEST-002 — Tests multiserveurs publiés
- **Description** : 1v1, 2v2, 3v3 en Unranked et Ranked avec plusieurs comptes, déconnexions en recherche et en match.
- **Responsable** : Hugo + Colin · **Priorité** : haute · **Statut** : À faire
- **Dépendances** : INT-001
- **Dossiers / fichiers** : —
- **Validation** : scénarios MM et INT de `TEST_PLAN.md` réussis.
- **Date** : 2026-12-05

#### TEST-003 — Tests de sauvegarde et de déconnexion
- **Description** : déconnexion pendant un match, arrêt de serveur, changement de serveur rapide, migration de version.
- **Responsable** : Hugo · **Priorité** : haute · **Statut** : À faire
- **Dépendances** : DATA-002, INT-001
- **Dossiers / fichiers** : —
- **Validation** : scénarios DATA de `TEST_PLAN.md` réussis, aucune perte.
- **Date** : 2026-12-05

### Chantier FPS (D-022, plan : `docs/PLAN_COMBAT_FPS.md`)
Responsable : Hugo (IA), y compris dans les dossiers de combat de Colin (décision de Hugo du 2026-12-05). Colin valide le résultat.
Date de toutes les tâches : 2026-12-05.

#### FPS-001 — Vue à la première personne
- **Description** : caméra verrouillée en première personne en combat et à l'entraînement (troisième personne au lobby) ; bras, mains et arme visibles par le joueur local, arme = skin équipé ; balancement à la marche / course, recul aux attaques.
- **Statut** : Terminé (FirstPersonController + FirstPersonConfig ; Katana et Shuriken vérifiés en images ; shuriken en main réduit et tenu entre les doigts, pose de parade réglée) · **Dossiers** : `StarterPlayerScripts/Combat` (nouveau `FirstPersonController`), `Assets/Viewmodels`
- **Validation** : en combat, la vue est à la première personne et l'arme est bien tenue ; les autres joueurs voient toujours le corps entier.

#### FPS-002 — Inspection de l'arme
- **Description** : touche V (manette : croix haut), animation différente selon la classe, annulée par toute action. Aucun effet de jeu.
- **Statut** : Terminé (touche V / croix haut, vérifié en images : Katana = lame présentée puis retournée, Shuriken = présenté puis tourné sur lui-même ; animations provisoires, définitives dans FPS-010) · **Validation** : l'inspection se joue et s'interrompt proprement.

#### FPS-003 — Course
- **Description** : Maj gauche / L3, vitesse dans la config, FOV élargi et balancement de caméra ; le serveur accepte la vitesse de course.
- **Statut** : Terminé (Maj gauche / L3, vitesse 26 fixée par le serveur, testé) · **Dossiers** : `StarterPlayerScripts/Combat`, `Combat/MovementService`, `CombatConfig`
- **Validation** : la course ne déclenche pas l'anti-téléportation ; une vitesse supérieure est replacée.

#### FPS-004 — Sauts avancés
- **Description** : montée / descente / atterrissage, double saut (réinitialisé au sol), wall jump (raycast, maximum par saut, pas deux fois le même mur) ; contrôles serveur anti-abus.
- **Statut** : En vérification (double saut accordé une fois, wall jump refusé sans mur, saut forcé replacé : testé ; wall jump contre un vrai mur à tester à la main) · **Validation** : impossible d'enchaîner des sauts infinis ; le serveur refuse un saut non autorisé.

#### FPS-005 — Dash du Katana
- **Description** : distance augmentée (config), effets de vitesse (FOV, lignes), traînée lumineuse.
- **Statut** : En vérification (42 studs, traînée, silhouettes, lignes de vitesse, coup de FOV ; dash et cooldown testés sans erreur, effets à regarder en vrai jeu) · **Validation** : distance conforme, arrêt avant les murs, cooldown respecté.

#### FPS-006 — Esquive transparente
- **Description** : transparence partielle avec fondu d'entrée et de sortie, vue par tous ; effet de vitesse discret.
- **Statut** : En vérification (fondu de transparence vu par les autres joueurs ; test à 2 joueurs) · **Validation** : visible sur les deux classes, aucune trace après l'esquive.

#### FPS-007 — Parade
- **Description** : action `Parry` (0,5 s, immobile, katana gris) ; coup reçu = 0 dégât et attaquant `Stunned` 1 s, oiseaux au-dessus de sa tête, effet de réussite ; cooldown même sans coup. Remplace `SetBlocking`.
- **Statut** : En vérification (testé en Studio : parade = 0 dégât + signal Parried, coup hors parade = dégâts normaux, katana gris en garde horizontale ; reste l'étourdissement de l'attaquant et les oiseaux, à voir à 2 joueurs) · **Dossiers** : `Shared/Classes/Katana`, `Combat/Abilities/Katana`, `DamageService`, `StateService`, `CombatService`, effets client
- **Validation** : tests serveur (dégât annulé, étourdissement 1 s, cooldown) + rendu visuel.

#### FPS-008 — Tirs du Shuriken
- **Description** : `ThrowSingle` (1 munition) et `ThrowTriple` (3 munitions, éventail) sur deux commandes, chargeur 12, recharge automatique à 0 (durée config), tirs bloqués pendant la recharge.
- **Statut** : Terminé (testé : 9 → 6 → 3 → 0, recharge automatique, tir refusé pendant la recharge, retour à 12, 12 impacts serveur) · **Validation** : munitions exactes côté serveur, recharge automatique, HUD à jour.

#### FPS-009 — Projectiles 3D
- **Description** : modèle 3D de shuriken (Blender), rotation, traînée, vitesse augmentée, impact ; plus de boules.
- **Statut** : Terminé (modèle détaillé en pièces Roblox dans Assets/VFX/Shuriken et _DefaultShuriken, rotation, traînée, arrêt à l'impact serveur ; triple tir et impacts vérifiés en images) · **Validation** : les projectiles suivent la trajectoire serveur et s'arrêtent sur murs et ennemis.

#### FPS-014 — Nouvelles classes et refonte des costumes (D-027)
- **Description** : Sarbacane (fléchette empoisonnée, rechargement en 4 temps, mise en joue, grenade de soin pour tous) et Éventail
  (3 ondes de vent, propulsion, vol plané) intégrées au système existant (menu de classe, socles d'entraînement, HUD et icônes,
  vue FPS, corps entier, effets, sons) ; Katana plus rapide ; costumes Blender des 4 classes. Fichiers Blender : `weapons_ks.py`,
  `costumes_ks.py`, `icons2_ks.py`, `sfx2_ks.py`, `ks_lib.py`.
- **Responsable** : Hugo (IA) · **Statut** : En vérification · **Date** : 2026-12-05
- **Testé** (Studio, 1 client) : tir, rechargement, grenade (+25 PV exacts), poison, ondes de vent, propulsion, vol plané (chute
  plafonnée), costumes des 4 classes en 3e personne, vue FPS des 2 nouvelles armes, sons chargés, console sans erreur.
- **Reste** : test à 2 clients (soin d'un ennemi, poison sur un joueur, ondes contre un joueur, synchronisation), avis de Colin
  sur l'équilibrage, permissions audio si le jeu change de propriétaire.

#### FPS-013 — Corrections et améliorations du gameplay (D-026)
- **Description** : dégâts du Shuriken réduits, triple tir à courte portée (baisse avec la distance) ; shuriken en main corrigé
  (normales du modèle Blender) ; glissade ; parade avec posture du corps entier, réaction, renvoi des shurikens et étourdissement 1 s ;
  barre de vie remplacée par du sang sur les bords de l'écran (`blender/blood_ks.py`, image 95306006866097) ; marche « prête au combat » ;
  poussière au sol à la place des traînées ; costumes samouraï / ninja refaits ; banque de sons de secours préchargée.
- **Responsable** : Hugo (IA) · **Statut** : En vérification · **Date** : 2026-12-05
- **Testé** (Studio, 1 client) : glissade (événement, déplacement, pose vue de l'extérieur, poussière), sang à 25 PV, barre Roblox
  cachée, costumes de face et de dos, 17/17 sons de secours chargés, console sans erreur.
- **Reste** : test à 2 clients (renvoi de shuriken, étourdissement, sons spatialisés), permission audio, avis de Hugo sur la marche.

#### FPS-012 — Deuxième passe qualité (D-024)
- **Description** : bug d'affichage du shuriken (prise en main FPS et 3e personne, couleurs) ; portée du sabre 9,7 ; projection qui traverse et blesse ; invisibilité partielle ; mode test Studio (combat entre joueurs dans le lobby) ; déplacements identiques partout ; animations du corps pour parade, lancers, triple, recharge, inspection, étourdissement ; costumes samouraï / ninja (+ bras FPS ninja) ; icônes du HUD (atlas `blender/icons_ks.py`, image 88969739127454) avec cooldown, touche, effets utilisé / disponible, durée d'invisibilité ; coupes dans l'air, traînée de lame vue par les autres, impacts de lame, shuriken planté dans le décor, éclats d'impact ; 42 sons (atlas 91174464297526).
- **Responsable** : Hugo (IA) · **Statut** : En vérification · **Date** : 2026-12-05
- **Testé** (Studio, 1 client) : projection à travers un mannequin (dégâts, DashHit), invisibilité (bras transparents, voile, HUD 5 s), icônes, costumes en 3e personne, coups / parade / inspection / lancers / recharge vus de l'extérieur (vidéo).
- **Reste** : permission audio (Hugo), test à 2 clients (le MCP ne lance qu'un client : à faire par Hugo avec « Serveur et clients » dans Studio), décision `BreakOnAttack`.

#### FPS-011 — Qualité du combat, des modèles, des mouvements et des sons (D-023)
- **Description** : bras style Roblox classique en samouraï ; 4 coups de sabre en combo (diagonale, revers, vertical, horizontal) en vue FPS et vus par les autres ; Katana 30 dégâts / 9 studs sans traverser les murs ; Shuriken tête 50 / corps 20 ; nouveau shuriken modélisé dans Blender d'après la référence de Hugo (version FPS détaillée + version projectile) ; mouvements du corps (course de ninja, salto du double saut, appui du wall jump, esquive, dash) ; silhouettes d'esquive et de dash, effets de double saut et de contact au mur ; 36 bruitages synthétisés (atlas audio).
- **Responsable** : Hugo (IA) · **Statut** : En vérification · **Date** : 2026-12-05
- **Dossiers** : `StarterPlayerScripts/Combat` (FirstPersonController, BodyMotionController, SoundController, VFXController, AnimationController), `Shared/Config` (FirstPersonConfig, BodyMotionConfig, SoundConfig), `Shared/Classes`, `Combat/Abilities`, `DamageService`, `CombatService`, `Assets/Cosmetics/_DefaultShuriken`, `Assets/VFX/Shuriken`.
- **Testé** : dégâts (5 × 20 = élimination, tête bien détectée, chapeaux traversés), 4 coups en vue FPS et vus de l'extérieur (vidéo), salto, dash, esquive, course, modèle du shuriken en main, sifflement attaché aux projectiles.
- **Reste** : permission de l'audio pour l'expérience (Hugo), écoute et réglage des volumes, test à 2 joueurs sur le jeu publié, wall jump contre un vrai mur.

#### FPS-010 — Animations définitives
- **Description** : animations FPS et troisième personne définitives (repos, marche, course, sauts, attaques, parade, dash, esquive, tirs, recharge, inspection) d'après les vidéos de référence de Hugo ; publication depuis le compte de Colin.
- **Statut** : En attente des vidéos de référence (en attendant, animations procédurales FPS améliorées le 2026-12-05 : coups alternés, lancers, recharge, effets de caméra, place v66)

#### TRADE-002 / SAFE-001 — Échange réparé, bouton menu, lobby sans PvP (Colin, IA, 2026-12-13)
- **À relire par Hugo** : aucun fichier de Hugo modifié. Le bouton « Échange » est ajouté **depuis** `Combat/TradeController` dans
  `KS_Menus/Root/Hub/Column` (entrée `Item_Trade`, LayoutOrder 15) : si Hugo renomme `Root`, `Hub` ou `Column` de `UI/MainMenuController`,
  le bouton n'apparaît plus (pas d'erreur). Il appelle `MainMenuController.SetVisible(false)` puis `TradeController.OpenPicker()`.
- `TradeService` accepte les UserId négatifs (joueurs de test Studio) ; `Net` n'est pas modifié (`T.userId()` refuse toujours < 1).
- `RoundService.IsInActiveMatch(player)` (nouveau, contrats v1.15), utilisé par `DamageService.CanDamage`.
- Copies d'avant : `ServerStorage/_Backup_TRADE002` (TradeController, TradeService, TradeConfig, DamageService, CombatConfig, RoundService, TrainingService).
- Reste à tester : vrai coup (sabre / shuriken / onde) entre 2 joueurs au lobby à la main, demande via le menu sur le jeu publié (vrais UserId).

#### TRADE-003 — Échange par le menu principal seulement (Colin, IA, 2026-12-13)
- `Combat/TradeController` ne pose plus de ProximityPrompt sur les joueurs et ne crée plus `/echange` (code gardé derrière
  `TradeConfig.PlayerPrompt` / `ChatRequest`, false). `/echanges on|off` reste. Aucun changement serveur. Aucun fichier de Hugo touché.
- Copies d'avant : `ServerStorage/_Backup_TRADE003` (TradeController, TradeConfig).

#### QUEST-UI — Quêtes plus lisibles (Colin, IA, 2026-12-13)
- **À relire par Hugo** : `UI/QuestsController` réécrit (même API : `Get`, `Changed`, nouveau `ShowTab(id)`), `Config/QuestConfig.Display`
  (pictogramme et couleur par compteur ; `kills_<Classe>` prend le kanji et la couleur de `ClassPresentation`). Serveur inchangé.
- Copies d'avant : `ServerStorage/_Backup_QUESTUI`. Capture : `katana-strike/captures/quest-ui-jour.jpg` sur le Mac de Colin (pas dans Git).

#### AM-06 — Lot 6 économie (Colin, IA, 2026-12-13, D-060)
- **À relire par Hugo** : `Progression/ShopService` (bloc AM-06 + `processReceipt` reconnaît les produits du lot 6), `Progression/ProgressionService`
  (`AddXP` remplit aussi le passe), `UI/MainMenuController` (entrée « Offres »). Nouveaux : `Shared/Config/EconomyConfig`, `UI/OffersController`.
- **Fait (2026-12-13)** : Colin a créé les 2 Developer Products ; ID dans `EconomyConfig` : `SeasonPass.PremiumProductId = 3744997536`
  (« Passe de saison premium », 399 R$) et `StarterPack.ProductId = 3744997740` (« Pack de démarrage », 99 R$). Vérifié en Studio (place v327) : boutons en vente, bon productId renvoyé.
- Copies d'avant : `ServerStorage/_Backup_AM06`.

#### AM-07 — Lot 7 modes (Colin, IA, 2026-12-13, D-061)
- **À relire par Hugo** : `Competitive/MatchmakingService` (`startPrivate`, Remote `StartPrivate`), `Competitive/MatchService` (mode `Private` sans effet,
  événement `forceClass`, attribut `KS_PrivateMatch`), `Progression/QuestService` (éliminations seulement en match, pas en privée), `UI/MainMenuController` (entrée « Modes »).
- **Colin (tes dossiers)** : nouveau `Combat/DuelService` ; `Combat/DamageService.CanDamage` (duel) ; `Combat/RoundService.classFor` (classe imposée) ;
  `Combat/TrainingService` (ignore `KS_InDuel`, tutoriel « Y aller » / « terminé ») ; arène `Workspace/KS_DuelArena` (sol de terrain mis en « Ground » dessous, pin `PineNiwaki` décalé de 8 studs).
- Nouveaux : `Shared/Config/ModesConfig`, `UI/ModesController`, `UI/TutorialController`. Copies d'avant : `ServerStorage/_Backup_AM07`.
- **À tester à 2 joueurs** (Studio : Test > Serveur et clients, 2) : duel complet (file, compte à rebours, dégâts seulement entre les 2, mort, champion, série) ;
  partie privée (groupe de 2, carte et manches, fin sans gain) ; événement (`KS_ForceEvent = "all_ninja"` sur ServerScriptService puis un match Unranked).

#### AM-08 — Lot 8 social (Colin, IA, 2026-12-13, D-062)
- **À relire par Hugo** : `Config/ItemConfig` (5 emotes), `Config/EconomyConfig` (emotes dans l'offre du jour et 3 paliers premium), `Competitive/MatchService`
  (`matchHistory`, `ClanService.AddWin`), `Core/ProfileSyncService`, `Social/FriendService` (carte enrichie), `UI/SocialController` (profil d'un ami),
  `UI/ProfileController` (section PROFIL + DERNIERS MATCHS), `UI/MainMenuController` (entrée « Clan »).
- **Colin (tes dossiers)** : `Combat/OverheadController` (`[TAG]` devant le pseudo).
- Nouveaux : `Shared/Config/SocialConfig`, `Social/EmoteService`, `Social/ClanService`, `UI/EmoteController`, `UI/ClanController`. Copies d'avant : `ServerStorage/_Backup_AM08`.
- À tester à 2 joueurs : l'autre joueur voit l'emote (animation + bulle) et le tag `[TAG]` ; rejoindre le clan d'un autre ; victoire en match comptée pour le clan.
