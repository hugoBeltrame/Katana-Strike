# CLAUDE.md — Katana Strike

Ce fichier est lu automatiquement par **chaque IA** de l'équipe au début de chaque session.
Il contient les règles permanentes. Le suivi du travail est dans `docs/`.
Les IA ne partagent ni mémoire ni historique : **tout ce qui doit être su par les autres doit être écrit dans `docs/`.**

---

## 1. Le jeu en bref
Jeu Roblox de **combat compétitif multijoueur** (Luau). Combats techniques : réflexes, timing,
placement, esquive, blocage. Lobby, groupes, matchmaking Unranked (MMR caché) et Ranked,
manches BO3 (Unranked) / BO5 (Ranked), formats 1v1 / 2v2 / 3v3, niveaux, récompenses,
inventaire, boutique de cosmétiques. Détails complets : `docs/PROJECT_OVERVIEW.md`.

### Classes (V1) — à respecter partout
| Capacité | Katana | Shuriken |
|---|---|---|
| Attaque principale | Sabre (corps à corps) | Shurikens (distance) |
| Parade 0,5 s (remplace le blocage, D-022) | Oui | **Non** |
| Esquive courte (légère transparence) | Oui | Oui |
| Projection avant (dash long) | Oui | **JAMAIS** |
| Tir simple (1 munition) / triple tir (3 munitions), deux commandes | Non | Oui |
| Chargeur de 12 + rechargement automatique à 0 | Non | Oui |
| Course, double saut, wall jump (déplacements communs, D-022) | Oui | Oui |

Le Shuriken n'a **aucune** capacité de déplacement propre à une classe en dehors de l'esquive : pas de projection,
pas de dash long. Les déplacements communs (course, double saut, wall jump) sont les mêmes pour toutes les classes.
Combat et entraînement se jouent **en première personne** (bras et arme visibles, D-022).
Ajouter une classe = ajouter un module de config + un module de capacités, **sans modifier le système de combat**.

### États du joueur (un seul à la fois, transitions contrôlées)
Idle · Attacking · Blocking · Dodging · Dashing (Katana) · Reloading (Shuriken) · Stunned · Dead

---

## 2. Environnement de travail
- **Pas de Rojo** pour l'instant : les scripts sont créés et modifiés **directement dans Roblox Studio via le MCP**,
  dans une place partagée en **Team Create**.
- Le dépôt GitHub contient `CLAUDE.md` et le dossier `docs/` (suivi, contrats, décisions).
  Ces fichiers sont modifiés sur `main`, avec des commits courts et descriptifs. Toujours faire `pull` avant d'écrire.
- Comme les scripts ne sont pas dans Git, la protection contre les conflits repose sur **la propriété des dossiers
  dans Studio** (section 4) et sur `docs/TASKS.md`. Si le projet passe un jour à Rojo ou Script Sync,
  on passera à une branche par développeur + Pull Requests (à noter dans `docs/DECISIONS.md`).

---

## 3. Équipe et rôles (2 développeurs, chacun avec son IA)
| Développeur | Rôle | Périmètre |
|---|---|---|
| **Hugo** (owner) | Lead : systèmes, données, menus | Architecture, coordination, intégration finale, DataService, lobby, groupes, invitations, matchmaking, MMR caché, Ranked, rangs, saisons, gestion des matchs et serveurs, XP et niveaux, récompenses, inventaire, boutique, cosmétiques (logique), **interfaces hors combat** (menu, lobby, groupe, matchmaking, Ranked, profil, inventaire, boutique, progression) |
| **Colin** | Gameplay et visuel | Combat, états du joueur, classes Katana et Shuriken, attaques, blocage, esquives, dash, munitions, rechargement, dégâts, cooldowns, manches (BO3/BO5), animations, effets visuels, équilibrage, **interface de combat** (vie, cooldowns, munitions, rechargement, score, compte à rebours), **map et décor** |

Hugo valide les changements d'architecture et de contrats. Colin valide tout ce qui touche au combat.

---

## 4. Propriété des dossiers dans Studio
**Ne modifier QUE ses propres dossiers.** Pour toucher à un dossier de l'autre : le noter dans `docs/TASKS.md`
(statut « En attente ») et attendre son accord.

| Dossier dans Studio | Propriétaire |
|---|---|
| `ServerScriptService/Core` (bootstrap, DataService, ServerService) | Hugo |
| `ServerScriptService/Social` (LobbyService, PartyService) | Hugo |
| `ServerScriptService/Competitive` (MatchmakingService, MatchService, UnrankedMMRService, RankedService) | Hugo |
| `ServerScriptService/Progression` (ProgressionService, RewardService, InventoryService, ShopService) | Hugo |
| `ServerScriptService/Combat` (CombatService, StateService, ClassService, AbilityService, CooldownService, DamageService, RoundService) | Colin |
| `ReplicatedStorage/Shared/Types`, `Shared/Util` | Hugo |
| `ReplicatedStorage/Shared/Config/GameConfig`, `RankConfig`, `ItemConfig`, `LevelConfig` | Hugo |
| `ReplicatedStorage/Shared/Classes` (Katana, Shuriken), `Shared/Config/CombatConfig` | Colin |
| `ReplicatedStorage/Remotes/Core`, `Social`, `Competitive`, `Progression` | Hugo |
| `ReplicatedStorage/Remotes/Combat` | Colin |
| `ReplicatedStorage/Assets/Animations`, `Assets/VFX` | Colin |
| `StarterPlayer/StarterPlayerScripts/UI` (MainMenu, Lobby, Party, Matchmaking, Ranked, Profile, Inventory, Shop, Progression Controllers) | Hugo |
| `StarterPlayer/StarterPlayerScripts/Combat` (entrées, animations locales, effets, CombatUIController) | Colin |
| `StarterGui/Menus` | Hugo |
| `StarterGui/CombatHUD` | Colin |
| `Workspace` (cartes, lobby visuel, éclairage) | Colin |
| `StarterPlayer/StarterPlayerScripts/ClientMain` (démarrage client) | Hugo |
| `ReplicatedFirst` (écran de chargement) | Hugo |
| `ServerStorage/Maps` (arènes de match) | Colin |
| `ReplicatedStorage/Assets/Cosmetics` (modèles de skins, rangés par ItemId) | Colin |
| `Lighting` | Colin |

Point de contact principal : **RoundService (Colin) ↔ MatchService (Hugo)**. Le contrat entre les deux
(début de manche, fin de manche, vainqueur, fin de match) est défini en priorité dans `API_CONTRACTS.md`.

Un système = un seul module. **Ne jamais créer une deuxième version d'un système existant.**

---

## 5. Communication entre systèmes
- Les systèmes se parlent **uniquement** via les méthodes et événements décrits dans `docs/API_CONTRACTS.md`.
  Le lire avant d'appeler le système d'un autre. Changer un contrat = accord du propriétaire + entrée dans `DECISIONS.md`.
- Seul **DataService** lit et écrit les DataStores. Les autres services passent par son API.
- Toutes les valeurs de gameplay (dégâts, cooldowns, distances, vitesses, durées, munitions, rechargement, MMR,
  prix, XP) sont dans les modules `Config`. **Jamais de valeur en dur dans un script.**

---

## 6. Sécurité (non négociable)
- **Le serveur décide de tout** : dégâts, cooldowns, collisions, déplacements spéciaux, munitions, rechargement,
  résultats de manche et de match, MMR, rang, XP, pièces, récompenses, achats.
- Le client gère seulement : les entrées, les animations locales, les effets visuels, l'affichage.
- Chaque RemoteEvent / RemoteFunction côté serveur : vérifier le type et les limites de chaque argument,
  vérifier l'état du joueur et le cooldown, limiter la fréquence (rate limit), ignorer les requêtes invalides.
- Victoires (déblocage du Ranked à 10 victoires) et résultats de match comptés **côté serveur uniquement**.

## 7. Règles de code Luau
- `--!strict` dans chaque nouveau script, types exportés dans `Shared/Types`.
- Services serveur = ModuleScripts avec `Init()` puis `Start()`, chargés par un seul script de démarrage par côté.
- `task.wait` / `task.spawn` / `task.delay` (jamais `wait`, `spawn`, `delay`).
- Déconnecter les connexions à la mort ou au départ d'un joueur.
- DataStore : `UpdateAsync` pour les écritures, `pcall` + nouvelles tentatives, sauvegarde à `PlayerRemoving`
  et `BindToClose`, numéro de version des données, session lock contre les sauvegardes concurrentes.
- Matchmaking global : **MemoryStoreService + MessagingService + TeleportService**, jamais de simples variables locales au serveur.

---

## 8. Procédure obligatoire
**Avant chaque tâche**
1. `git pull`, puis lire `docs/HANDOFF.md`, `docs/TASKS.md`, `docs/TEAM_ASSIGNMENTS.md` et les contrats concernés.
2. Vérifier les dépendances et que personne d'autre ne travaille sur les mêmes dossiers.
3. Passer la tâche en « En cours » dans `TASKS.md`, commit + push immédiatement.

**Après chaque tâche**
1. Tester réellement (playtest via le MCP, lire l'Output, suivre `docs/TEST_PLAN.md`).
   Le code qui existe n'est pas une fonctionnalité terminée.
2. Mettre à jour `TASKS.md` (« En vérification » ou « Terminé »), `CHANGELOG.md`, et `HANDOFF.md` si le changement est important.
3. Signaler tout blocage ou dépendance dans `TASKS.md` (statut « En attente » + explication).

**Ne jamais** : réécrire un système sans raison, créer des doublons, modifier le travail d'un autre sans accord,
ignorer un contrat, déclarer « terminé » sans test, inventer des systèmes hors du concept du jeu.

---

## 9. Documents de suivi (`docs/`)
`PROJECT_OVERVIEW.md` · `ARCHITECTURE.md` · `TASKS.md` · `TEAM_ASSIGNMENTS.md` · `API_CONTRACTS.md` ·
`HANDOFF.md` · `CHANGELOG.md` · `DECISIONS.md` · `TEST_PLAN.md`

## 10. Limites techniques à connaître
- Téléportation, MessagingService et MemoryStore entre serveurs ne se testent pas complètement dans un playtest Studio :
  il faut publier le jeu et tester sur de vrais serveurs (plusieurs comptes). Prévoir une « place lobby » et une « place match ».
- Les DataStores en Studio nécessitent d'activer « Enable Studio Access to API Services » dans les paramètres du jeu.
