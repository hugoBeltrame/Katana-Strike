# TEAM_ASSIGNMENTS — Katana Strike

> Dernière mise à jour : 2026-12-05 · Source de vérité des rôles : `CLAUDE.md` sections 3 et 4.
> L'équipe compte **2 développeurs**, chacun avec sa propre IA. (Le prompt initial parlait de 3 ; c'est remplacé par cette répartition.)

## 1. Rôles
| | Hugo (owner, lead) | Colin |
|---|---|---|
| Domaine | Systèmes, données, menus | Gameplay et visuel |
| Valide | Architecture, contrats, intégration finale | Tout ce qui touche au combat |
| Services serveur | ServerMain, DataService, ServerService, LobbyService, PartyService, MatchmakingService, MatchService, UnrankedMMRService, RankedService, ProgressionService, RewardService, InventoryService, ShopService | CombatService, StateService, ClassService, AbilityService, CooldownService, DamageService, RoundService, modules `Combat/Abilities` |
| Client | ClientMain *(proposé)*, contrôleurs `UI/*`, `StarterGui/Menus`, écran de chargement *(proposé)* | Contrôleurs `Combat/*` (entrées, animations, effets, CombatUIController), `StarterGui/CombatHUD` |
| Partagé | `Shared/Types`, `Shared/Util`, `GameConfig`, `RankConfig`, `ItemConfig`, `LevelConfig`, `Remotes/Core`, `Social`, `Competitive`, `Progression` | `Shared/Classes`, `CombatConfig`, `Remotes/Combat`, `Assets/Animations`, `Assets/VFX`, `Assets/Cosmetics` *(proposé)* |
| Monde | — | `Workspace`, `Lighting`, `ServerStorage/Maps` *(proposé)* |

*(proposé)* = dossier non listé dans `CLAUDE.md` §4, à confirmer (décision D-008).

## 2. Tâches par développeur (ordre conseillé)
### Hugo
1. **P1** ORG-002 (Team Create, accès Colin, API Services), ORG-003 (validation des contrats avec Colin)
2. **P2** CORE-001 → CORE-002 → CORE-003 → CORE-004 → CORE-005 → CORE-006 → CORE-007 → DATA-001 → DATA-002
3. **P4** SOC-001 → SOC-002 → MMR-001 → MM-001 → MM-002 → MM-003 → MATCH-001 → MATCH-002 → INT-001 → SOC-003
4. **P5** PROG-001 → INV-001 → PROG-002 → SHOP-001
5. **P6** RANK-001 → RANK-002 → RANK-004 → RANK-003
6. **P7** UI-001 → UI-002 → UI-005 → UI-003 → UI-004 → UI-010 → UI-006 → UI-007 → UI-008 → UI-009 (UI-001 à UI-005 peuvent démarrer tôt, en parallèle de P4)
7. **P8** TEST-001, TEST-002, TEST-003

### Colin
1. **P1** ORG-003 (relecture des contrats, surtout `RoundService` ↔ `MatchService`)
2. **P2** COMBAT-001 (dès que CORE-001 est fait)
3. **P3** COMBAT-002 → COMBAT-003 → COMBAT-004 → COMBAT-005 → COMBAT-006 → **ROUND-001** (avancée, D-012 : bloque MATCH-001) → ANTI-001 → KATANA-001 → KATANA-002 → KATANA-003 → KATANA-004 → SHURI-001 → SHURI-002 → SHURI-003 → SHURI-004 → VFX-001 → ANIM-001
4. **Monde** MAP-002 (tôt, pour tester), MAP-001, MAP-003
5. **P7** HUD-001
6. **P5** COS-001
7. **P8** BAL-001, TEST-001, TEST-002

## 3. Points de synchronisation entre Hugo et Colin
| Moment | Qui attend quoi |
|---|---|
| Après ORG-003 | Les deux démarrent ; contrats v1.0 figés |
| CORE-001, CORE-002, CORE-004 | Colin attend l'arborescence, le bootstrap et `Net` avant COMBAT-002 / COMBAT-005 (il peut faire COMBAT-001 et MAP-002 avant) |
| ROUND-001 | Hugo attend RoundService avant MATCH-001 (il peut avancer sur DataService, Party, Matchmaking entre-temps) |
| COMBAT-006 | Hugo attend `ClassService.GetAvailableClasses` avant UI-005 |
| INV-001 | Colin attend `GetEquipped` avant COS-001 |
| INT-001 | Session commune de test bout en bout |

## 4. Règles de travail
1. Ne modifier **que ses propres dossiers** dans Studio. Besoin de toucher le dossier de l'autre → ligne dans `TASKS.md` au statut « En attente » + message à l'autre.
2. Avant chaque tâche : `git pull`, lire `HANDOFF.md`, `TASKS.md`, ce fichier et les contrats concernés ; passer la tâche « En cours » + push.
3. Après chaque tâche : tester, mettre à jour `TASKS.md`, `CHANGELOG.md`, et `HANDOFF.md` si important ; commit + push.
4. Un système = un module. Jamais de deuxième version d'un système existant.
5. Changer un contrat = accord du propriétaire + `DECISIONS.md` + version de `API_CONTRACTS.md`.
6. Les IA ne partagent pas leur mémoire : tout ce que l'autre doit savoir est écrit dans `docs/`.
7. Team Create : ne pas laisser de brouillons de scripts non validés (« drafts ») ; valider (commit) ses scripts dans Studio à la fin de chaque session.
