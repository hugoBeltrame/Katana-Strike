# API_CONTRACTS — Katana Strike

> Dernière mise à jour : 2026-12-05 · Version des contrats : **v0.1 (proposition, en attente de validation)**
> Règle : un service n'utilise que ce qui est écrit ici. Changer un contrat = accord du propriétaire + entrée dans `DECISIONS.md`
> + incrément de version ci-dessus.

Notation : `Service.Method(arg: Type): Retour`. Les signaux sont des objets `Signal` (`Shared/Util/Signal`) :
`:Connect(fn)`, `:Once(fn)`, `:Fire(...)` (seul le propriétaire appelle `Fire`).

---

## 0. Conventions communes
- Chaque service serveur est un ModuleScript qui retourne une table avec `Init()`, `Start()`, et optionnellement `RunOn`.
- Accès à un autre service : `local DataService = require(path.to.DataService)` dans `Init()`, jamais d'appel avant `Start()`.
- Identifiants : `ClassId = "Katana" | "Shuriken"`, `Mode = "Unranked" | "Ranked"`, `Format = "1v1" | "2v2" | "3v3"`,
  `TeamId = "A" | "B"`, `ItemId = string` (ex. `"skin_katana_crimson"`), `MatchId = string` (GUID).
- Les erreurs « métier » sont retournées, pas levées : `(ok: boolean, reason: string?)`.

---

## 1. Types partagés (`ReplicatedStorage/Shared/Types`, propriétaire Hugo)
```lua
export type MatchPlayer = { userId: number, teamId: TeamId, classId: ClassId?, partyId: string? }
export type MatchSpec = {
	matchId: MatchId, mode: Mode, format: Format,
	roundsToWin: number,            -- 2 en Unranked (BO3), 3 en Ranked (BO5), lu dans GameConfig
	players: { MatchPlayer },
	mapId: string?,                  -- choisi par MatchService parmi les cartes déclarées par Colin
	createdAt: number,
}
export type RoundResult = { roundNumber: number, winnerTeam: TeamId?, reason: "Elimination" | "Timeout" | "Forfeit" }
export type MatchResult = {
	matchId: MatchId, winnerTeam: TeamId?, -- nil = match nul / annulé
	score: { A: number, B: number },
	rounds: { RoundResult },
	reason: "Completed" | "Forfeit" | "Aborted",
	playerStats: { [number]: { damageDealt: number, kills: number, deaths: number } }, -- clé = userId
	durationSec: number,
}
export type PlayerData = { ... } -- voir section 2
```

---

## 2. DataService (Hugo) — `ServerScriptService/Core/DataService`
Seul module qui lit et écrit les DataStores.

| Méthode / signal | Description |
|---|---|
| `ProfileLoaded: Signal(player, data)` | profil chargé et verrouillé pour ce serveur |
| `ProfileReleasing: Signal(player)` | juste avant la sauvegarde finale |
| `GetData(player): PlayerData?` | **lecture seule** (copie gelée) ; `nil` si pas encore chargé |
| `WaitForData(player, timeout?): PlayerData?` | attend le chargement |
| `Update(player, mutator: (data) -> ()): boolean` | modifie le profil en mémoire ; marque « à sauvegarder » |
| `IncrementStat(player, key: string, amount: number)` | raccourci pour `stats` |
| `ForceSave(player): boolean` | sauvegarde immédiate (fin de match, achat) |

Schéma `PlayerData` v1 :
```lua
{
	version = 1,
	level = 1, xp = 0, coins = 0,
	inventory = { owned = { [ItemId]: true }, equipped = { katanaSkin = ItemId?, shurikenSkin = ItemId?, title = ItemId?, effect = ItemId? } },
	stats = { matchesPlayed = 0, wins = 0, losses = 0, roundsWon = 0, roundsLost = 0, kills = 0, deaths = 0 },
	rankedUnlock = { wins = 0, unlocked = false },
	unrankedMMR = { ["1v1"] = { rating = 1500, deviation = 350, games = 0 }, ["2v2"] = ..., ["3v3"] = ... },
	ranked = { ["1v1"] = { mmr = 0, rankId = "Fer", division = 3, games = 0, peakRankId = "Fer" }, ... },
	season = { id = 1, rewardsClaimed = {} },
	lastClassId = "Katana",
	settings = {},
	meta = { sessionLock = nil, lastSave = 0 },
}
```

---

## 3. Contrat prioritaire : MatchService (Hugo) ↔ RoundService (Colin)
C'est le **point de contact principal** entre les deux périmètres.

### RoundService (Colin) expose
| Méthode / signal | Description |
|---|---|
| `StartMatch(spec: MatchSpec): (boolean, string?)` | lance le match ; refuse si un match est déjà en cours |
| `AbortMatch(reason: string)` | arrête proprement (serveur qui ferme, trop de joueurs absents) ; déclenche `MatchEnded` avec `reason = "Aborted"` |
| `GetMatchState(): { phase: "Waiting" \| "Countdown" \| "Fighting" \| "RoundEnd" \| "Ended", round: number, score: {A: number, B: number} }` | état courant |
| `RoundStarted: Signal(roundNumber: number)` | |
| `RoundEnded: Signal(result: RoundResult)` | |
| `MatchEnded: Signal(result: MatchResult)` | **une seule fois par match** |

Règles côté Colin : `roundsToWin` vient de la `MatchSpec` (jamais recalculé), un joueur qui quitte = éliminé pour la manche en cours ;
si une équipe n'a plus aucun joueur connecté, victoire par forfait de l'autre équipe (`reason = "Forfeit"`).

### MatchService (Hugo) expose
| Méthode / signal | Description |
|---|---|
| `GetCurrentSpec(): MatchSpec?` | fiche du match en cours sur ce serveur |
| `IsExpectedPlayer(userId): boolean` | |
| `PlayerReady: Signal(player)` | joueur arrivé, profil chargé, classe connue |

Séquence : `MatchService` attend les joueurs → `RoundService.StartMatch(spec)` → … → `RoundService.MatchEnded(result)`
→ `MatchService` applique MMR / XP / stats (idempotent sur `matchId`) → téléportation retour lobby.

**Mode test Studio** : `RoundService.StartMatch` doit accepter une `MatchSpec` fabriquée à la main (matchId `"studio-test"`) pour
tester le combat sans matchmaking. Dans ce cas `MatchService` n'applique aucun résultat.

---

## 4. CombatService et services de combat (Colin)
| Méthode / signal | Description |
|---|---|
| `CombatService.SpawnFighter(player, classId, spawnCFrame): boolean` | prépare le personnage pour le combat (PV, classe, état `Idle`) |
| `CombatService.DespawnFighter(player)` | |
| `CombatService.SetCombatEnabled(enabled: boolean)` | gèle / dégèle les entrées (compte à rebours) |
| `CombatService.FighterDied: Signal(victim: Player, killer: Player?)` | utilisé par RoundService |
| `ClassService.GetClass(player): ClassId?` | |
| `ClassService.SetClass(player, classId): (boolean, string?)` | refusé pendant une manche |
| `ClassService.GetAvailableClasses(): { ClassId }` | lu par l'UI de sélection (Hugo) |
| `StateService.GetState(player): PlayerState` | |
| `DamageService.GetHealth(player): (number, number)` | PV actuels, PV max |

`CombatService` est appelé par **RoundService** uniquement (côté Hugo, personne n'appelle directement les services de combat,
sauf `ClassService.GetAvailableClasses` / `SetClass` pour la sélection de classe dans le lobby).

---

## 5. Services Hugo appelés par d'autres
| Service | API publique |
|---|---|
| `ServerService` | `GetRole(): "Lobby" \| "Match" \| "Studio"`, `GetMatchId(): MatchId?`, `IsStudio(): boolean` |
| `PartyService` | `GetParty(player): Party?`, `IsLeader(player): boolean`, `PartyChanged: Signal(partyId)` |
| `LobbyService` | `IsAvailable(player): boolean`, `SetBusy(player, reason?)` |
| `MatchmakingService` | `IsSearching(player): boolean`, `CancelSearch(player)` |
| `UnrankedMMRService` | `GetRating(userId, format): (rating, deviation)`, `ApplyResult(result: MatchResult, spec: MatchSpec)` |
| `RankedService` | `IsUnlocked(player): boolean`, `GetRank(player, format)`, `ApplyResult(result, spec)`, `RegisterWin(player)` |
| `ProgressionService` | `AddXP(player, amount, source)`, `GetLevel(player)`, `LevelUp: Signal(player, newLevel)` |
| `RewardService` | `GrantMatchRewards(result, spec)`, `GrantLevelRewards(player, level)` |
| `InventoryService` | `Owns(player, itemId)`, `Grant(player, itemId, source)`, `Equip(player, itemId)`, `GetEquipped(player): { katanaSkin, shurikenSkin, title, effect }` |
| `ShopService` | `Purchase(player, itemId): (boolean, string?)` |

**Cosmétiques en combat** : Colin lit `InventoryService.GetEquipped(player)` au spawn pour appliquer le skin.
Le skin ne change **aucune** valeur de gameplay (hitbox, portée, vitesse).

---

## 6. Remotes
Tous les remotes serveur passent par `Shared/Util/Net` (validation des types, bornes, rate limit). Colonnes : nom, type,
direction, arguments, limite de fréquence.

### `Remotes/Core` (Hugo)
| Nom | Type | Sens | Arguments | Limite |
|---|---|---|---|---|
| `GetInitialState` | RemoteFunction | C→S | — | 2/10 s |
| `ProfileUpdated` | RemoteEvent | S→C | `{ level, xp, coins, rankedUnlock, ranks }` | — |
| `Notify` | RemoteEvent | S→C | `{ kind: string, text: string }` | — |

### `Remotes/Social` (Hugo)
| Nom | Type | Sens | Arguments | Limite |
|---|---|---|---|---|
| `PartyAction` | RemoteEvent | C→S | `action: "Create" \| "Leave" \| "Invite" \| "Accept" \| "Decline" \| "Kick" \| "SetFormat" \| "SetMode"`, `target: number?`, `value: string?` | 5/s |
| `PartyState` | RemoteEvent | S→C | `Party?` | — |
| `PartyInvite` | RemoteEvent | S→C | `{ fromUserId, partyId, expiresAt }` | — |

### `Remotes/Competitive` (Hugo)
| Nom | Type | Sens | Arguments | Limite |
|---|---|---|---|---|
| `StartSearch` | RemoteEvent | C→S | — (mode et format pris dans le groupe) | 1/2 s |
| `CancelSearch` | RemoteEvent | C→S | — | 1/s |
| `SearchState` | RemoteEvent | S→C | `{ status: "Idle" \| "Searching" \| "Found" \| "Teleporting" \| "Error", elapsed: number, reason: string? }` | — |
| `GetLeaderboard` | RemoteFunction | C→S | `format: Format` | 1/5 s |
| `MatchSummary` | RemoteEvent | S→C | `{ result, xpGained, coinsGained, mmrDelta?, rankBefore?, rankAfter? }` | — |

### `Remotes/Progression` (Hugo)
| Nom | Type | Sens | Arguments | Limite |
|---|---|---|---|---|
| `Purchase` | RemoteFunction | C→S | `itemId: string` | 2/s |
| `Equip` | RemoteEvent | C→S | `itemId: string` | 4/s |
| `SelectClass` | RemoteEvent | C→S | `classId: ClassId` | 2/s (transmis à `ClassService.SetClass`) |

### `Remotes/Combat` (Colin)
| Nom | Type | Sens | Arguments | Limite |
|---|---|---|---|---|
| `UseAbility` | RemoteEvent | C→S | `abilityId: string`, `payload: { dir: Vector3?, aim: Vector3? }` (vecteurs unitaires, bornés) | 20/s |
| `SetBlocking` | RemoteEvent | C→S | `active: boolean` | 10/s |
| `Reload` | RemoteEvent | C→S | — | 2/s |
| `CombatEvent` | RemoteEvent | S→C | `{ kind: "Hit" \| "Blocked" \| "Dodge" \| "Dash" \| "Throw" \| "Death" \| "StateChanged" \| "Ammo" \| "Cooldown", ... }` | — |
| `RoundEvent` | RemoteEvent | S→C | `{ phase, round, score, countdown? }` | — |

`abilityId` autorisés en V1 : Katana `Slash`, `Dodge`, `Dash` ; Shuriken `Throw` (le serveur choisit simple ou triple selon la distance),
`Dodge`. Un `abilityId` inconnu pour la classe du joueur est ignoré et journalisé.

---

## 7. Config (lecture libre, écriture par le propriétaire)
- `GameConfig` (Hugo) : `Formats`, `RoundsToWin = { Unranked = 2, Ranked = 3 }`, `RankedUnlockWins = 10`, paramètres du matchmaking
  (fenêtre MMR initiale, élargissement par seconde, attente max), délais de téléportation.
- `RankConfig` (Hugo) : liste ordonnée des rangs, seuils, divisions, gains / pertes, saison courante.
- `ItemConfig` (Hugo) : `[ItemId] = { type, classId?, price, rarity, displayName, assetPath }`. `assetPath` pointe vers `Assets/Cosmetics` (Colin).
- `LevelConfig` (Hugo) : courbe d'XP, XP par victoire / défaite / manche, récompenses par niveau.
- `CombatConfig` + `Classes/*` (Colin) : PV, règles de blocage, durées d'états, valeurs de chaque capacité, munitions, rechargement,
  distance de bascule tir simple / tir triple, durée du compte à rebours, durée max d'une manche.
