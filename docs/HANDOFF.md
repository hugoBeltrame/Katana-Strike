# HANDOFF — Katana Strike

> Résumé permanent pour reprendre le projet sans l'historique des conversations. À mettre à jour après chaque changement important.
> Dernière mise à jour : 2026-12-05 par Hugo (IA)

## Où en est le projet
- **Phase 1 terminée** (organisation validée par Hugo, contrats **v1.0**).
- **Phase 2 (fondations) : socle de Hugo terminé.** Colin peut démarrer COMBAT-001 puis COMBAT-002 à COMBAT-006.
- Place Studio : `82701005902580` (univers `10781226846`), Team Create actif, sauvegardée en version 8.
- Dépôt : `hugoBeltrame/Katana-Strike`, branche `main`, contient `CLAUDE.md` + `docs/`.

## Ce qui existe dans Studio
| Élément | Rôle |
|---|---|
| `ServerScriptService/Core/ServerMain` | démarrage serveur : charge les ModuleScripts de premier niveau de Core, Social, Competitive, Progression, Combat ; `Init()` puis `Start()` |
| `ServerScriptService/Core/ServerService` | rôle Lobby / Match / Studio, `ShouldRun`, `OnShutdown` (BindToClose unique) |
| `ServerScriptService/Social/LobbyService` | disponibilité des joueurs (`IsAvailable`, `SetBusy`), attribut `KS_Status` |
| `ServerScriptService/Social/PartyService` | groupes (toujours un groupe par joueur), invitations, chef, mode et format ; Remotes `Social/*` (D-014) |
| `ServerScriptService/Competitive/UnrankedMMRService` | MMR caché Unranked (Glicko pour équipes), jamais envoyé au client |
| `ServerScriptService/Core/DataService` | profils joueurs (UpdateAsync, verrou de session, autosave, migrations). **Mode mémoire en Studio** tant que l'accès API est désactivé |
| `StarterPlayerScripts/ClientMain` | démarrage client : charge `UI/*` puis `Combat/*` |
| `ReplicatedStorage/Shared/Util` | `Signal`, `Trove`, `Log`, `RateLimiter`, `Net` (Remotes + validation + rate limit) |
| `ReplicatedStorage/Shared/Types` | `GameTypes`, `PlayerDataTypes` |
| `ReplicatedStorage/Shared/Config/GameConfig` | formats, BO3/BO5, déblocage Ranked, matchmaking, données |
| Dossiers vides avec attribut `Owner` | Social, Competitive, Progression, Combat (+ Abilities), Shared/Classes, Remotes/*, Assets/*, UI, Combat client, Menus, CombatHUD, ServerStorage/Maps |

**Pour écrire un service** : ModuleScript dans son dossier qui retourne `{ RunOn = "Any", Priority = 100, Init = function() end, Start = function() end }`,
fonctions appelées sans `self`. Remotes : `Net.Event("Combat", "Nom")` + `Net.OnServerEvent(remote, { rate = {n, s}, args = {...} }, handler)`.
Exemple complet dans `API_CONTRACTS.md` §6.

## Décisions prises
- D-001 2 développeurs · D-002 pas de Rojo · D-003 serveur autoritaire, un seul DataService · D-004 bootstrap par côté
- D-005 matchmaking MemoryStore + serveur élu · D-006 **une seule place** lobby + match · D-008 propriétaires des dossiers ajoutés à CLAUDE.md
- D-009 anti-abus du déblocage Ranked · D-010 MMR (Glicko simplifié caché, Elo Ranked) · D-011 / D-012 contrat MatchService ↔ RoundService
- D-013 détails des fondations (Remotes créés par le serveur, types, `GetPrivateServerId`, appels sans `self`, mode mémoire)

## En attente
- **D-007** : la place appartient au compte de **Colin** (« lebosseabab ») ; Hugo = « princesse_hugo ». Groupe Roblox commun à décider avant la publication.
- Accès API Studio **activé** (2026-12-05) : DataService sauvegarde réellement en Studio. Attention, les playtests écrivent dans les vrais profils.

## Prochaines tâches
| Qui | Tâche |
|---|---|
| Hugo | MM-001 → MM-002 → MM-003 (matchmaking) ; en parallèle UI-001 → UI-003 (qui permettra de finir la vérification de SOC-002) |
| Colin | ~~COMBAT-001~~ (fait : `CombatConfig`, `Shared/Classes/*`, `ClassRegistry`) → ~~COMBAT-002~~ (fait : `StateService`) → COMBAT-003 → COMBAT-004 → COMBAT-005 → COMBAT-006 → ROUND-001 ; MAP-002 |

## Points de vigilance
- Les tests interserveurs (MemoryStore, MessagingService, téléportation) exigent le jeu publié et plusieurs comptes.
- `require` depuis la barre de commande ou `execute_luau` crée une autre instance des modules : pour tester un service en jeu, passer par un Script de test temporaire (le supprimer ensuite).
- Team Create : valider ses brouillons de scripts à la fin de chaque session.
