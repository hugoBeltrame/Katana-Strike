# ARCHITECTURE — Katana Strike

> Dernière mise à jour : 2026-12-05 · Propriétaire du document : Hugo (Colin valide la partie Combat)
> Statut : **proposition Phase 1, en attente de validation**.

## 1. État de départ (analyse du 2026-12-05)
- Place Studio : `82701005902580` (univers `10781226846`), propriété d'un compte utilisateur, ouverte en mode Edit.
- Contenu : **place vierge** (Baseplate + SpawnLocation, éclairage par défaut avec Atmosphere / Bloom / DepthOfField / SunRays / Sky).
  **Aucun script**, aucun dossier dans ReplicatedStorage, ServerScriptService, ServerStorage, StarterGui, StarterPack.
- Pas de Rojo, pas de Packages. `StreamingEnabled = true`, `MaxPlayers = 60`, `CharacterAutoLoads = true`.
- Dépôt GitHub `hugoBeltrame/Katana-Strike` : une seule branche `main`, un seul fichier `CLAUDE.md`.
- Outils : Roblox Studio + MCP Studio (lecture, édition de scripts, playtest, console), Git pour `docs/`.

## 2. Principes
1. **Serveur autoritaire** : le client envoie des intentions, le serveur valide et décide.
2. **Un système = un ModuleScript** avec `Init()` puis `Start()`. Pas de gros script fourre-tout.
3. **Un seul script de démarrage par côté** (`ServerMain`, `ClientMain`) qui découvre et charge les modules
   automatiquement : ajouter un service ne demande pas de toucher au script de démarrage de l'autre développeur.
4. **Config centralisée** : aucune valeur de gameplay en dur.
5. **Contrats explicites** entre services (`API_CONTRACTS.md`). Un service n'appelle que l'API publique d'un autre.
6. **Données** : seul `DataService` touche aux DataStores.
7. **Interserveurs** : MemoryStoreService (files d'attente, verrous, infos de match), MessagingService (notifications),
   TeleportService (serveurs réservés).

## 3. Topologie serveurs
**Proposition (D-006, à valider)** : **une seule place** pour le lobby et les matchs.
- Serveur public = **serveur lobby**.
- Serveur réservé (`TeleportService:ReserveServer`) = **serveur de match**. Au démarrage, `ServerService` détecte le rôle
  (`game.PrivateServerId ~= ""` et `PrivateServerOwnerId == 0`) puis lit la fiche du match dans MemoryStore à partir du `matchId`.
- Avantage : sans Rojo, un seul jeu de scripts à maintenir (deux places obligeraient à dupliquer chaque script à la main).
- Les services lobby (Lobby, Party, Matchmaking) ne démarrent que sur un serveur lobby ; Match / Round / Combat de match
  seulement sur un serveur de match. Le combat reste démarrable sur un serveur lobby **en mode test** (arène d'entraînement / Studio).

## 4. Structure des dossiers dans Studio
Propriétaire entre crochets : **[H]** Hugo, **[C]** Colin. Les éléments marqués *(proposé)* ne figurent pas encore dans
`CLAUDE.md` section 4 et sont à confirmer (voir `DECISIONS.md`).

```
ServerScriptService
├── Core                         [H]
│   ├── ServerMain (Script)            bootstrap : require + Init + Start de tous les services
│   ├── DataService                    profils joueurs, DataStores, session lock
│   └── ServerService                  rôle du serveur (lobby / match / studio), infos serveur, arrêt propre
├── Social                       [H]
│   ├── LobbyService                   arrivée au lobby, disponibilité des joueurs
│   └── PartyService                   groupes, invitations (locales et interserveurs)
├── Competitive                  [H]
│   ├── MatchmakingService             tickets, files MemoryStore, appariement, réservation, téléportation
│   ├── MatchService                   cycle de vie d'un match sur le serveur de match, résultats, retour lobby
│   ├── UnrankedMMRService             MMR caché (note + incertitude) par format
│   └── RankedService                  MMR Ranked, rangs, divisions, saisons, déblocage (10 victoires), classements
├── Progression                  [H]
│   ├── ProgressionService             XP, niveaux, statistiques de progression
│   ├── RewardService                  récompenses de niveau, de match, de fin de saison
│   ├── InventoryService               objets possédés / équipés
│   └── ShopService                    achats en pièces
└── Combat                       [C]
    ├── CombatService                  point d'entrée combat : spawn de combattant, entrées validées, mort
    ├── StateService                   machine à états du joueur
    ├── ClassService                   classe choisie, chargement des modules de classe
    ├── AbilityService                 exécution serveur des capacités (délègue aux modules de classe)
    ├── CooldownService                cooldowns serveur
    ├── DamageService                  PV, dégâts, blocage, morts
    ├── RoundService                   manches BO3 / BO5, compte à rebours, score, fin de match
    └── Abilities/ (Katana, Shuriken)  logique serveur des capacités par classe

ServerStorage
└── Maps                         [C] (proposé)  arènes clonées pour les matchs

ReplicatedStorage
├── Shared
│   ├── Types                    [H]  types de contrat (PlayerData, MatchSpec, MatchResult, Party, Ticket…)
│   ├── Util                     [H]  Signal, Net (helpers Remotes + validation), RateLimiter, Trove (nettoyage), Log
│   ├── Config
│   │   ├── GameConfig           [H]  formats, BO3/BO5, matchmaking, déblocage Ranked
│   │   ├── RankConfig           [H]  rangs, seuils MMR, divisions, saisons
│   │   ├── ItemConfig           [H]  catalogue cosmétiques (id, type, prix, rareté, asset)
│   │   ├── LevelConfig          [H]  courbe d'XP, récompenses par niveau
│   │   └── CombatConfig         [C]  valeurs communes du combat (PV, états, règles de blocage, manches)
│   └── Classes                  [C]
│       ├── ClassRegistry              liste des classes disponibles
│       ├── Katana                     config + définition des capacités
│       └── Shuriken                   config + définition des capacités
├── Remotes
│   ├── Core / Social / Competitive / Progression   [H]
│   └── Combat                   [C]
└── Assets
    ├── Animations               [C]  Katana/, Shuriken/, Common/ : Animation <Nom> (ID publié) + KeyframeSequence <Nom>_R15 (D-019)
    ├── VFX                      [C]
    └── Cosmetics                [C] (proposé)  modèles des skins, rangés par ItemId

ReplicatedFirst                  [H] (proposé)  écran de chargement

StarterPlayer/StarterPlayerScripts
├── ClientMain (LocalScript)     [H] (proposé)  bootstrap client : charge les contrôleurs UI et Combat
├── UI                           [H]  MainMenu, Lobby, Party, Matchmaking, Ranked, Profile, Inventory, Shop, Progression Controllers
└── Combat                       [C]  InputController, AnimationController, VFXController, CombatUIController, MovementController

StarterGui
├── Menus                        [H]
└── CombatHUD                    [C]

Workspace                        [C]  lobby visuel, arène d'entraînement, éclairage (Lighting aussi [C])
```

## 5. Démarrage
**Serveur** (`ServerMain`) : parcourt `Core`, `Social`, `Competitive`, `Progression`, `Combat`, `require` chaque ModuleScript
de premier niveau, appelle `Init()` sur tous (dans l'ordre : Core puis le reste), puis `Start()` sur tous.
- `Init()` : aucune attente, aucune requête réseau, juste créer l'état interne et récupérer les références aux autres services.
- `Start()` : connexions aux événements, boucles, lectures de données.
- Un service peut déclarer `RunOn = "Lobby" | "Match" | "Any"` ; `ServerMain` ne démarre que les services adaptés au rôle du serveur.
- Erreur dans un service : elle est journalisée avec son nom, les autres services continuent à démarrer.

**Client** (`ClientMain`) : même principe pour `StarterPlayerScripts/UI` et `StarterPlayerScripts/Combat`.

## 6. Flux principaux
### 6.1 Connexion
`PlayerAdded` → `DataService` charge le profil (session lock) → signal `ProfileLoaded` → Lobby / Progression / Ranked lisent le profil
→ le client reçoit son état initial via `Remotes/Core/GetInitialState`.

### 6.2 Recherche de partie
Client (chef) → `Remotes/Competitive/StartSearch(mode, format)` → `MatchmakingService` vérifie : chef du groupe, taille du groupe,
Ranked débloqué pour **tous** les membres, personne déjà en recherche → crée un ticket dans la file MemoryStore
`mm:<mode>:<format>` (clé de tri = MMR moyen du groupe) → un serveur lobby **élu** (verrou MemoryStore) apparie les tickets
avec une fenêtre de MMR qui s'élargit avec le temps → `ReserveServer` → fiche `match:<matchId>` écrite dans MemoryStore
→ MessagingService prévient les serveurs concernés → chaque serveur téléporte ses joueurs (`TeleportData = { matchId }` seulement).

### 6.3 Match
Serveur de match → `ServerService` détecte le rôle → `MatchService` lit `match:<matchId>`, vérifie que chaque joueur arrivé est
attendu (sinon le renvoie au lobby), attend les joueurs (délai max configurable), puis appelle `RoundService.StartMatch(matchSpec)`.
`RoundService` gère les manches et appelle `CombatService` pour faire apparaître les combattants. À la fin :
`RoundService.MatchEnded(result)` → `MatchService` valide le résultat, appelle `UnrankedMMRService` ou `RankedService`,
`ProgressionService`, `RewardService`, met à jour les statistiques via `DataService`, puis renvoie tout le monde au lobby.

### 6.4 Combat (une capacité)
Client : entrée → animation locale prédite → `Remotes/Combat/UseAbility(abilityId, payload)`.
Serveur : rate limit → `StateService.CanTransition` → `CooldownService.IsReady` → règles de la classe
(ex. `Dash` refusé si la classe n'est pas Katana, tir refusé si munitions à 0) → exécution (hitbox serveur, déplacement borné)
→ `DamageService.ApplyDamage` → réplication des effets aux clients via `Remotes/Combat/CombatEvent`.

## 7. Données (schéma v1, détail dans `API_CONTRACTS.md`)
Un seul DataStore `PlayerData_v1`, clé `u_<UserId>`. Profil : version, niveau, XP, pièces, inventaire (possédés + équipés),
statistiques, progression du déblocage Ranked, MMR Unranked par format (note, incertitude, matchs),
MMR Ranked par format (MMR, rang, division, pic), saison, paramètres. Écritures par `UpdateAsync`, sauvegarde automatique
périodique, à `PlayerRemoving` et à `BindToClose`, session lock dans le profil, migration par numéro de version.

## 8. Sécurité
- Tous les Remotes passent par `Shared/Util/Net` côté serveur : vérification des types et des bornes, rate limit par joueur et par remote.
- Le client n'envoie jamais de dégâts, de position cible validée, de résultat, de MMR, de pièces ou de munitions.
- Déplacements spéciaux (esquive, dash) : le serveur calcule la position finale autorisée et contrôle les écarts de position.
- Résultats de match : seul `RoundService` (serveur) les produit, seul `MatchService` les applique, une seule fois par `matchId` (idempotence).
- Achats : `ShopService` vérifie le prix dans `ItemConfig`, le solde et la possession, dans un seul `UpdateAsync`.

## 9. Interserveurs (clés MemoryStore)
| Structure | Clé | Contenu | Durée |
|---|---|---|---|
| SortedMap `mm_queue_<mode>_<format>` | `ticketId` | ticket (joueurs, MMR, heure d'entrée, serveur d'origine) | 10 min |
| SortedMap `mm_lock` | `leader` | serveur élu pour apparier | 15 s, renouvelé |
| HashMap `mm_matches` | `matchId` | `{ spec: MatchSpec, accessCode }` | 30 min |
| HashMap `mm_servers` | `privateServerId` | `matchId` (le serveur de match retrouve sa fiche) | 30 min |
| HashMap `mm_assign` | `ticketId` | `matchId` affecté (lu en boucle par le serveur du ticket) | 10 min |
| MessagingService `mm_found` | — | `{ matchId, ticketIds }` | — |
| MessagingService `party_invite` | — | invitation interserveurs | — |

## 10. Git et intégration
- `docs/` et `CLAUDE.md` vivent sur `main` (commits courts, `git pull` avant d'écrire).
- Les scripts vivent dans Studio (Team Create) : protection par **propriété des dossiers** et par `TASKS.md`.
- Passage futur à Rojo / Script Sync : une branche par développeur + Pull Requests (voir `DECISIONS.md`).
