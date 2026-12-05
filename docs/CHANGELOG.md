# CHANGELOG — Katana Strike

> Une entrée par changement notable, la plus récente en haut. Format : date · auteur · tâche · description.

## 2026-12-05
- **Hugo (IA)** · PROG-001, INV-001, PROG-002, SHOP-001 · `Shared/Config/LevelConfig` (courbe 100 × N^1,5, gains de match, récompenses de niveau), `Shared/Config/ItemConfig` (10 cosmétiques : skins Katana / Shuriken, effets, titres ; prix ou hors vente), `Progression/ProgressionService` (XP, niveaux, récompenses de niveau atomiques), `InventoryService` (posséder, équiper, déséquiper, `GetEquipped` pour COS-001), `RewardService` (XP et pièces de fin de match, idempotent), `ShopService` (achat sûr, catalogue). Profil public : `xpToNext` et inventaire. Remotes `Progression/Purchase`, `GetCatalog`, `Equip`, `Unequip`. Contrats v1.5. Place v16.
- **Colin (IA)** · COMBAT-006 · `Combat/ClassService` (choix de classe, refus pendant une manche, `lastClassId` via DataService) et `Combat/AbilityService` (charge `Combat/Abilities/<ClassId>`, routage `UseAbility` → état → cooldown → capacité, refus des capacités inconnues). `ClassRegistry` découvre seul les classes de `Shared/Classes`. Squelettes `Combat/Abilities/Katana` et `Shuriken`.
- **Hugo (IA)** · RANK-001, RANK-002 · `Shared/Config/RankConfig` (8 rangs Fer → God, seuils, divisions III → I, Elo, amorçage) et `Competitive/RankedService` (Elo par équipes avec placement, rangs et pic, `RegisterWin` avec les règles anti-abus D-009, déblocage définitif à 10 victoires avec amorçage du MMR Ranked depuis le MMR caché, `ApplyResult` idempotent). Matchmaking Ranked branché sur le MMR Ranked. Profil : `rankedUnlock.recentOpponents`, division par défaut 3. Place v15.
- **Hugo (IA)** · DATA-001 (correctif signalé par Colin) · DataService ignore en Studio le verrou laissé par une ancienne session Studio ; délai d'abandon d'un verrou non rafraîchi ramené de 30 min à 330 s (la sauvegarde auto le rafraîchit toutes les 120 s).
- **Hugo (IA)** · UI-001 à UI-004 · Interfaces hors combat : `UI/UIKit` (thème sombre rouge/or, Panel, Button, Segmented, ScrollList, Avatar, mise à l'échelle 1280×720, sélection manette), `NotificationController` (messages `Core/Notify`), `PlayerStateController`, `MainMenuController` (menu Jouer / Classement / Profil / Inventaire / Boutique / Paramètres, touche M ou Y pour masquer), `LobbyController` (mode, format, verrou Ranked x/10), `PartyController` (membres, nommer chef, exclure, inviter, invitations reçues), `MatchmakingController` (recherche, chrono, annuler). `ReplicatedFirst/LoadingScreen`. Côté serveur : `Core/ProfileSyncService` (profil public, jamais le MMR) et attribut `KS_ServerRole`. Captures dans `docs/screenshots/`. Place v13.
- **Hugo (IA)** · ORG · Décision de Colin sur CombatService renumérotée **D-016** (doublon avec D-014) et acceptée ; type `PlayerState` ajouté à `GameTypes` ; contrats v1.3.
- **Colin (IA)** · COMBAT-005 · `CombatService` + `Remotes/Combat` (UseAbility, SetBlocking, Reload, CombatEvent, RoundEvent) branchés sur `Net` ; réplication des états, coups, blocages, morts et cooldowns vers les clients.
- **Colin (IA)** · COMBAT-004 · `DamageService` : PV serveur, blocage de face (règle de `CombatConfig.Block`), invulnérabilité, mort unique, statistiques de match.
- **Hugo (IA)** · MM-001, MM-002, MM-003 · `Competitive/MatchmakingService` : tickets dans des SortedMap MemoryStore par mode et format, serveur lobby élu par verrou, appariement (fenêtre de MMR qui s'élargit, groupes gardés ensemble, équipes équilibrées), réservation de serveur, fiche du match (`mm_matches`, `mm_servers`, `mm_assign`), notification MessagingService + interrogation, téléportation avec `TeleportData = { matchId }`. Remotes `Competitive/StartSearch`, `CancelSearch`, `SearchState`. Règles dans D-015, contrats v1.2. Place v10.
- **Colin (IA)** · COMBAT-003 · `CooldownService` : cooldowns serveur par joueur et capacité, durées depuis `Shared/Classes`, remise à zéro par manche.
- **Hugo (IA)** · MMR-001 · `Competitive/UnrankedMMRService` : MMR caché type Glicko pour équipes (note + incertitude par format, incertitude qui remonte avec l'inactivité, variation plafonnée), `GetRating`, `GetTeamRating`, `ApplyResult` idempotent, `Compute` pur. `GameConfig.UnrankedMMR` complété, champ `lastPlayedAt` ajouté au profil (complété automatiquement). Place v8.
- **Colin (IA)** · COMBAT-002 · `StateService` : machine à états serveur (8 états, table de transitions, règles de classe via ClassRegistry, retour auto à Idle, `Reset`, `StateChanged`).
- **Hugo (IA)** · SOC-001, SOC-002 · `Social/LobbyService` (disponibilité, attribut `KS_Status`) et `Social/PartyService`
  (groupes, invitations, chef, mode et format) + Remotes `Social/PartyAction`, `GetPartyState`, `PartyState`, `PartyInvite`, `Core/Notify`.
  `GameConfig.Party` ajouté, champ `Party.searching` dans GameTypes. Règles dans D-014, contrat mis à jour (§5, §6). Place sauvegardée v7.
- **Colin (IA)** · COMBAT-001 · `CombatConfig` (PV, manches, états, blocage, contrôle des déplacements), `Shared/Classes/Katana` (Slash, Dodge, Dash), `Shuriken` (Throw simple/triple, munitions, Dodge, sans Dash ni blocage), `ClassRegistry` (`Get`, `IsValid`, `GetAll`, `HasAbility` + contrôles au chargement). Valeurs de départ à équilibrer en BAL-001.
- **Hugo (IA)** · ORG-002, DATA-001, DATA-002 · Accès API Studio activé par Colin. DataService testé avec le vrai DataStore
  (sauvegarde, arrêt, relecture, verrou libéré) : tâches passées à « Terminé ». DATA-03 et DATA-05 reportés en TEST-003.
- **Hugo (IA)** · CORE-001 à CORE-007, DATA-001, DATA-002 · Fondations créées dans Studio (place sauvegardée, version 6) :
  arborescence complète avec attribut `Owner` (dossiers de Colin créés vides, comme prévu en CORE-001) ;
  `Shared/Util` (Signal, Trove, Log, RateLimiter, Net) ; `Shared/Types` (GameTypes, PlayerDataTypes) ; `Shared/Config/GameConfig` ;
  `ServerScriptService/Core` (ServerMain, ServerService, DataService) ; `StarterPlayerScripts/ClientMain`.
  Tests : 22 tests unitaires OK (utilitaires, validateurs, migration), playtest OK (chargement des services, isolation d'une erreur,
  DataService en mode mémoire : copie isolée, Update atomique, champs protégés, IncrementStat, DataChanged).
- **Hugo (IA)** · ORG-003 · Contrats passés en **v1.0** (D-012 intégrée, ajouts D-013). Décisions D-005, D-006, D-008 à D-013 acceptées ;
  lignes D-008 ajoutées à `CLAUDE.md` §4 ; ROUND-001 avancée après COMBAT-006 dans `TEAM_ASSIGNMENTS.md`.
- **Colin (IA)** · ORG-003 · Relecture des contrats v0.1 : avis favorable sur D-006, D-008, D-011 ; précisions proposées en D-012 (fin de manche au temps, carte, classe, stats, reconnexion). ORG-003 « En attente » de Hugo.
- **Hugo (IA)** · ORG-001 · Phase 1 : création de `docs/` (PROJECT_OVERVIEW, ARCHITECTURE, TASKS, TEAM_ASSIGNMENTS,
  API_CONTRACTS v0.1, HANDOFF, CHANGELOG, DECISIONS, TEST_PLAN). Analyse de la place Studio (vierge, aucun script).
  Aucune modification dans Studio.
