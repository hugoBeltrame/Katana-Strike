# API_CONTRACTS — Katana Strike

> Dernière mise à jour : 2026-12-13 · Version des contrats : **v1.21** (v1.20 + social lot 8 : Social/PlayEmote, EmotePlayed, GetEmotes, ClanAction, type d'objet Emote, data.matchHistory, data.clan, profil public enrichi, D-062). v1.20 (v1.19 + modes lot 7 : Competitive/StartPrivate, MatchSpec.mode "Private" / forceClass / eventId, Combat/DuelAction, DuelState, GetDuelState, TutorialAction, DuelService.AreOpponents, D-061). v1.19 (v1.18 + économie lot 6 : Progression/GetEconomy, BuyOffer, ClaimPass, RequestEconomyProduct, EconomyState, data.economy, data.seasonPass, D-060). v1.18 (v1.17 + FighterStats.assists, Died info.assists, Remote Competitive/GetScoreboard, KillFeed assists, RoundService.GetMatchEntries, D-059). v1.17 (v1.16 + Remotes Social/FriendAction, FriendState, FriendNotify, FriendProfile, data.friends, D-058). v1.16 (v1.15 + DamageService.Died(info), DestructibleService.Break, Remotes Combat/KillFeed, Combat/Barrel, Progression/Recycle, inventory.copies dans le profil public, D-057). v1.15 (v1.14 + RoundService.IsInActiveMatch, DamageService.CanDamage, D-056). v1.14 (v1.13 + Remotes Combat/Trade*, data.tradeLog, settings.tradeRequests, D-055). v1.13 (v1.12 + DestructibleService.HitEvent / Restore, D-053). v1.12 (v1.11 + Competitive/Lineup, D-052). v1.11 (v1.10 + Competitive/LeaveMatch, D-050). v1.10 (v1.9 + invitations interserveurs SOC-003). v1.9 (v1.8 + classements et saisons). v1.8 (v1.7 + mises à jour hors ligne, D-018). v1.7 (v1.6 + écrans : SelectClass, profil public enrichi). v1.6 (v1.5 + MatchService et MatchSummary détaillés). v1.5 (v1.4 + progression, inventaire, boutique). v1.4 (v1.3 + RankedService détaillé). v1.3 (v1.2 + extensions CombatService D-016, Remotes/Core du profil). v1.2 = matchmaking et MMR caché, D-015. v1.1 = groupes et lobby, D-014. v1.0 = v0.1 + D-012 + D-013, validée par Hugo et Colin
> Règle : un service n'utilise que ce qui est écrit ici. Changer un contrat = accord du propriétaire + entrée dans `DECISIONS.md`
> + incrément de version ci-dessus.

Notation : `Service.Method(arg: Type): Retour`. Les signaux sont des objets `Signal` (`Shared/Util/Signal`) :
`:Connect(fn)`, `:Once(fn)`, `:Fire(...)` (seul le propriétaire appelle `Fire`).

---

## 0. Conventions communes
- Chaque service serveur est un ModuleScript qui retourne une table avec `Init()`, `Start()`, et optionnellement `RunOn` et `Priority`.
  Les fonctions s'appellent **sans `self`** : `DataService.GetData(player)` (D-013).
- Accès à un autre service : `local DataService = require(path.to.DataService)` dans `Init()`, jamais d'appel avant `Start()`.
- Identifiants : `ClassId = "Katana" | "Shuriken"`, `Mode = "Unranked" | "Ranked"`, `Format = "1v1" | "2v2" | "3v3"`,
  `TeamId = "A" | "B"`, `ItemId = string` (ex. `"skin_katana_crimson"`), `MatchId = string` (GUID).
- Les erreurs « métier » sont retournées, pas levées : `(ok: boolean, reason: string?)`.

---

## 1. Types partagés (`ReplicatedStorage/Shared/Types`, propriétaire Hugo)
Modules : `GameTypes` (ci-dessous + `Party`, `Ticket`, `MatchState`, `ServerRole`) et `PlayerDataTypes` (profil, §2).
Usage : `local GameTypes = require(ReplicatedStorage.Shared.Types.GameTypes)` puis `type MatchSpec = GameTypes.MatchSpec`.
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
| `ProfileLoaded: Signal(player, data)` | profil chargé et verrouillé pour ce serveur (`data` = copie) |
| `ProfileReleasing: Signal(player)` | juste avant la sauvegarde finale |
| `DataChanged: Signal(player, data)` | après chaque `Update` réussi (`data` = copie) |
| `GetData(player): PlayerData?` | **copie** à lire seulement (la modifier ne change rien) ; `nil` si pas encore chargé |
| `WaitForData(player, timeout?): PlayerData?` | attend le chargement (30 s par défaut) |
| `IsLoaded(player): boolean` | |
| `Update(player, mutator: (data) -> ()): boolean` | `mutator` modifie une copie, appliquée seulement s'il ne lève pas d'erreur ; `version` et `meta` sont protégés |
| `IncrementStat(player, key: string, amount: number): boolean` | raccourci pour `stats` ; clé inconnue = refus |
| `ForceSave(player): boolean` | sauvegarde immédiate (fin de match, achat) |
| `IsMemoryOnly(): boolean` | `true` en Studio sans accès aux API (rien n'est sauvegardé) |
| `QueuePatch(userId, patchId, ops): boolean` | mise à jour d'un joueur **absent de ce serveur** : `ops = { { op = "inc" \| "set", path = {...}, value } }`, appliquée une seule fois (anti-doublon par `patchId`) par le serveur qui a le profil ouvert (MessagingService + sauvegarde auto) ou au prochain chargement. DataStore `ProfilePatches_v1` (MATCH-003) |

Schéma `PlayerData` v1 :
```lua
{
	version = 1,
	level = 1, xp = 0, coins = 0,
	inventory = { owned = { [ItemId]: true }, equipped = { katanaSkin = ItemId?, shurikenSkin = ItemId?, fanSkin = ItemId?, blowgunSkin = ItemId?, title = ItemId?, effect = ItemId? } (D-036) },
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
| `GetMatchState(): { phase: "Waiting" \| "Countdown" \| "Fighting" \| "RoundEnd" \| "Ended", round: number, score: {A: number, B: number}, countdown: number? }` | état courant |
| `IsInActiveMatch(player): boolean` | D-056 : le joueur est dans le match en cours (non terminé) ; utilisé pour le PvP |
| `GetAvailableMaps(): { string }` | cartes de `ServerStorage/Maps` utilisables ; MatchService choisit le `mapId` |
| `RoundStarted: Signal(roundNumber: number)` | |
| `RoundEnded: Signal(result: RoundResult)` | |
| `MatchEnded: Signal(result: MatchResult)` | **une seule fois par match** |

Règles côté Colin : `roundsToWin` vient de la `MatchSpec` (jamais recalculé), un joueur qui quitte = éliminé pour la manche en cours ;
si une équipe n'a plus aucun joueur connecté, victoire par forfait de l'autre équipe (`reason = "Forfeit"`).

Précisions v1.0 (D-012) :
1. **Fin de manche au temps** (`Timeout`) : l'équipe avec le plus de PV restants au total gagne. Égalité parfaite = manche nulle
   (`winnerTeam = nil`), non comptée, rejouée. Au-delà de `CombatConfig.MaxDrawRounds` manches nulles : match nul
   (`MatchResult.winnerTeam = nil`, `reason = "Completed"`).
2. **Carte** : RoundService clone `ServerStorage/Maps/<mapId>` au `StartMatch`, lit les points d'apparition (attributs `TeamId`, `Slot`)
   et appelle `CombatService.SpawnFighter`. `mapId` nil ou inconnu → carte par défaut de `CombatConfig`.
3. **Classe** : MatchService remplit `MatchPlayer.classId` avec `lastClassId` du profil ; si `nil`, RoundService prend
   `ClassService.GetClass(player)`, sinon `CombatConfig.DefaultClass`. En match, changement de classe seulement en phase `RoundEnd`.
4. **Statistiques** : DamageService compte `damageDealt` (dégâts réellement infligés, hors part bloquée), `kills`, `deaths` ;
   RoundService les recopie dans `MatchResult.playerStats`.
5. **Reconnexion** : un joueur attendu (`MatchService.IsExpectedPlayer`) qui revient pendant le match réintègre son équipe
   à la manche suivante (MatchService garde le code d'accès du serveur réservé dans MemoryStore pour le renvoyer).
6. `AbortMatch` n'émet `MatchEnded` que si le match n'est pas déjà terminé.
7. `RunOn` : RoundService `"Match"` (démarre aussi en Studio) ; les autres services de combat `"Any"` (arène d'entraînement du lobby).

### MatchService (Hugo) expose
| Méthode / signal | Description |
|---|---|
| `GetCurrentSpec(): MatchSpec?` | fiche du match en cours sur ce serveur |
| `IsExpectedPlayer(userId): boolean` | |
| Test Studio | attribut `KS_TestMatchId` sur ServerScriptService = un `matchId` présent dans `mm_matches` : MatchService joue le rôle de serveur de match |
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
| `Combat/KillFeed` (S→C) | `{ killer = { name, userId, team, classId }?, victim = {…}, weapon, head, kind }` à chaque mort (FX-003) |
| `Combat/Barrel` (S→C) | `{ kind = "Boom", pos, radius, by? }` à tous ; `{ kind = "Blast", pos, strength, up }` au joueur soufflé (FX-003) |
| `Progression/Recycle` (C→S, Function, Hugo) | `(itemId) -> { ok, reason?, coins? }` recycle un exemplaire (FX-003, D-057) |
| `DamageService.Died: Signal(victim: Player, killer: Player?, info)` | info = { source, head, … } (FX-003, D-057) ; utilisé par KillFeedService |
| `DestructibleService.Break(model, attacker?, from?)` | casse tout de suite (barils en chaîne, D-057) |
| `ClassService.GetClass(player): ClassId?` | |
| `ClassService.SetClass(player, classId): (boolean, string?)` | refusé pendant une manche |
| `ClassService.GetAvailableClasses(): { ClassId }` | lu par l'UI de sélection (Hugo) |
| `StateService.GetState(player): PlayerState` | |
| `DamageService.GetHealth(player): (number, number)` | PV actuels, PV max |
| `CombatService.SpawnFighter(player, classId, spawnCFrame, teamId?)` | 4e argument optionnel : empêche le tir ami (D-016) |
| `CombatService.IsCombatEnabled()`, `GetFighter(player)`, `SendEvent(payload, to?)`, `SendRoundEvent(payload)` | internes au combat (Colin) |
| `DamageService.GetStats()` / `ResetStats()` | stats par userId, recopiées par RoundService dans `MatchResult.playerStats` |
| Type `PlayerState` | dans `Shared/Types/GameTypes` |
| `DestructibleService.HitEvent: RBXScriptSignal(model, amount, attacker: Player?, broken: boolean)` | chaque coup sur un objet `KS_Destructible` (D-053) |
| `DestructibleService.Restore(model): boolean` | remet un objet cassé en état (utilisé par `KoiService`) |

`CombatService` est appelé par **RoundService** uniquement (côté Hugo, personne n'appelle directement les services de combat,
sauf `ClassService.GetAvailableClasses` / `SetClass` pour la sélection de classe dans le lobby).

---

## 5. Services Hugo appelés par d'autres
| Service | API publique |
|---|---|
| `ServerService` | `GetRole(): "Lobby" \| "Match" \| "Studio"`, `GetPrivateServerId(): string?`, `IsStudio(): boolean`, `ShouldRun(runOn): boolean`, `OnShutdown(fn)` (appelé dans l'unique `BindToClose`), `IsShuttingDown(): boolean`. En Studio, l'attribut `KS_ForceRole` (`"Lobby"`/`"Match"`) sur ServerScriptService force un rôle. |
| `PartyService` | `GetParty(player): Party?`, `GetPartyByUserId(userId): Party?`, `GetPartyById(partyId): Party?`, `IsLeader(player): boolean`, `SetSearching(partyId, boolean)` (réservé à MatchmakingService), `PartyChanged: Signal(partyId, party)`, `PartyDisbanded: Signal(partyId)`. Toutes les valeurs renvoyées sont des copies. |
| `LobbyService` | `IsAvailable(player): boolean`, `GetStatus(player): string`, `SetBusy(player, reason?)` (`"Searching"`, `"Teleporting"` ; `nil` = disponible), `AvailabilityChanged: Signal(player, available, status)`. Attribut `KS_Status` sur le joueur (`"Loading"`, `"Available"` ou la raison) lisible par l'UI. |
| `MatchmakingService` | `IsSearching(player): boolean`, `CancelSearch(player)`, `FindMatches(tickets, teamSize, now)` (calcul pur). Lobby uniquement. |
| `UnrankedMMRService` | `GetRating(player, format): (rating, deviation)` (incertitude d'inactivité incluse), `GetTeamRating(players, format): number`, `ApplyResult(result, spec, snapshot?): (applied, absentUpdates)` (Unranked seulement, idempotent par `matchId` ; absents = défaite, D-018), `Compute(teamA, teamB, scoreA)` (calcul pur). Jamais exposé au client. |
| `RankedService` | `IsUnlocked(player): boolean`, `GetRank(player, format): (rankId, division, mmr)` (division 3 = la plus basse), `GetTeamMMR(players, format)`, `RegisterWin(player, result, spec): (counted, reason?)` (règles D-009, appelé par MatchService pour chaque gagnant Unranked), `ApplyResult(result, spec, snapshot?): ({ [userId]: Change }, absentUpdates)` (Ranked, idempotent, absents = défaite D-018 ; `Change` = mmr et rang avant / après pour `MatchSummary`), `RankFromMMR(mmr)`, `GetLeaderboard(format)`, `UpdateLeaderboard(userId, format, mmr)`, `RolloverSeason(player)` (appelé au chargement du profil). |
| `ProgressionService` | `AddXP(player, amount, source): { levelsGained, coins, items }?` (récompenses de niveau données dans la même mise à jour), `GetLevel(player): (level, xp, xpToNext)`, `XPToNext(level)`, `GetLevelRewards(level)`, `LevelUp: Signal(player, newLevel, rewards)` |
| `RewardService` | `GrantMatchRewards(result, spec): { [userId]: { xp, coins, levelsGained, items } }` (idempotent, rien si `Aborted`), `ComputeMatchRewards(result, spec, userId)`. Les récompenses de niveau sont dans ProgressionService. |
| `InventoryService` | `Owns(player, itemId)`, `Grant(player, itemId, source)`, `Equip(player, itemId): (ok, reason?)`, `Unequip(player, slot)`, `GetOwned(player)`, `GetEquipped(player): { katanaSkin, shurikenSkin, fanSkin, blowgunSkin, title, effect, outfitKatana, outfitShuriken, outfitFan, outfitBlowgun }` (D-036, D-048), `EquippedChanged: Signal(player, equipped)` |
| `ShopService` | `Purchase(player, itemId): (boolean, string?)` (caisses ; D-048 : tenues `Outfit` en pièces, près du PNJ), `GetCatalog()`, `IsNearOutfitShop(player)`, `CheckRobuxOutfit(player, itemId): (ok, productId?, reason?)` ; seul `ProcessReceipt` du jeu (D-048, `RunOn = "Any"`) |

**Cosmétiques en combat** : Colin lit `InventoryService.GetEquipped(player)` au spawn pour appliquer le skin.
Le skin ne change **aucune** valeur de gameplay (hitbox, portée, vitesse).

---

## 6. Remotes
Tous les remotes serveur passent par `Shared/Util/Net` (validation des types, bornes, rate limit). Colonnes : nom, type,
direction, arguments, limite de fréquence.

Utilisation de `Net` (D-013) :
```lua
local Net = require(ReplicatedStorage.Shared.Util.Net)
local T = Net.T
-- serveur : crée le Remote s'il n'existe pas, puis branche un handler protégé
local useAbility = Net.Event("Combat", "UseAbility")
Net.OnServerEvent(useAbility, {
	rate = { 20, 1 }, -- 20 appels par seconde et par joueur
	args = { T.string(32), T.optional(T.table({ dir = T.optional(T.unitVector3()), aim = T.optional(T.unitVector3()) })) },
}, function(player, abilityId, payload) end)
-- client : attend le Remote créé par le serveur
Net.Event("Combat", "UseAbility"):FireServer("Slash", {})
```
Validateurs : `T.any`, `T.boolean`, `T.string(max)`, `T.number(min, max)`, `T.integer(min, max)`, `T.vector3(maxMag)`,
`T.unitVector3`, `T.enum(list)`, `T.optional(v)`, `T.table(shape?, maxKeys?)`, `T.userId`. Trop d'arguments = refus.
Aussi : `Net.Function`, `Net.UnreliableEvent`, `Net.OnServerInvoke` (renvoie `nil` si refus), `Net.FireClients(remote, players, ...)`.

### `Remotes/Core` (Hugo)
| Nom | Type | Sens | Arguments | Limite |
|---|---|---|---|---|
| `GetInitialState` | RemoteFunction | C→S | — ; renvoie le profil public (ci-dessous) ou `nil` si pas encore chargé | 2/s |
| `ProfileUpdated` | RemoteEvent | S→C | profil public : `{ level, xp, coins, lastClassId, rankedUnlock = { wins, required, unlocked }, stats = { matchesPlayed, wins, losses }, ranked = { [format] = { rankId, division, games } } }` — **jamais de MMR** (ProfileSyncService) | — |
| `Notify` | RemoteEvent | S→C | `{ kind: string, text: string }` | — |

### `Remotes/Social` (Hugo)
| Nom | Type | Sens | Arguments | Limite |
|---|---|---|---|---|
| `PartyAction` | RemoteEvent | C→S | `action: "Invite" \| "InviteFriend" \| "Accept" \| "Decline" \| "Leave" \| "Kick" \| "Promote" \| "SetMode" \| "SetFormat"`, `target: number?` (userId pour Invite / Kick / Promote), `value: string?` (partyId pour Accept / Decline, mode ou format) | 5/s |
| `GetPartyState` | RemoteFunction | C→S | — ; renvoie `{ party: Party, invites: { { fromUserId, fromName, partyId, expiresAt } } }` | 3/s |
| `PartyState` | RemoteEvent | S→C | `Party` (envoyé à chaque membre à chaque changement) | — |
| `PartyInvite` | RemoteEvent | S→C | `{ fromUserId, fromName, partyId, expiresAt, remote? }` (`remote = true` : ami sur un autre serveur, « Accept » le téléporte) | — |

Les refus d'action sont envoyés en texte par `Remotes/Core/Notify` (`kind = "Party"`). Pas d'action `Create` : chaque joueur a toujours un groupe (D-014).

### `Remotes/Competitive` (Hugo)
| Nom | Type | Sens | Arguments | Limite |
|---|---|---|---|---|
| `StartSearch` | RemoteEvent | C→S | `mode?: Mode, format?: Format` (D-033 : appliqués au groupe avant la recherche ; sans argument = mode et format du groupe) | 1/2 s |
| `CancelSearch` | RemoteEvent | C→S | — | 1/s |
| `SearchState` | RemoteEvent | S→C | `{ status: "Idle" \| "Searching" \| "Found" \| "Teleporting" \| "InMatch" \| "Error", mode?, format?, startedAt?: number (os.time ; le client compare à `workspace:GetServerTimeNow()`), reason: string? }` (`InMatch` : match lancé sur le serveur de test Studio, D-033) | — |
| `MapVote` | RemoteEvent | S→C | D-034 : `{ kind = "Start", maps, endsAt, seconds, players = { { userId, name, teamId } }, mode, format }` · `{ kind = "Update", votes = { [userIdTexte] = mapId }, endsAt }` · `{ kind = "Result", mapId, counts, tie, votes }` | — |
| `CastVote` | RemoteEvent | C→S | `mapId: string` (une carte de `MapConfig.Order`) | 6/s |
| `GetLeaderboard` | RemoteFunction | C→S | `format: Format` ; renvoie `{ { position, userId, name, mmr, rankId, division } }` (top 50 de la saison, cache 60 s) | 3/5 s |
| `MatchSummary` | RemoteEvent | S→C | `{ matchId, mode, format, yourTeam, winnerTeam?, score, reason, xpGained, coinsGained, levelsGained, itemsGained, mmrDelta?, rankBefore?, rankAfter?, rankedUnlock, justUnlockedRanked }` (`rank*` = `{ rankId, division }`, Ranked seulement) | — |
| `LeaveMatch` | RemoteEvent | C→S | UI-022 : aucun argument. Accepté seulement entre l'envoi de `MatchSummary` et le retour automatique : le joueur part tout de suite au lobby | 2/s |
| `Lineup` | RemoteEvent | S→C | UI-023 / D-052 : `{ kind = "Start", endsAt, seconds, players = { { userId, name, teamId } }, yourTeam, mapId, mode, format }` puis `{ kind = "End" }` ; le choix de classe passe par `Progression/SelectClass` | — |

### `Remotes/Progression` (Hugo)
| Nom | Type | Sens | Arguments | Limite |
|---|---|---|---|---|
| `Purchase` | RemoteFunction | C→S | `itemId: string` ; renvoie `{ ok, reason? }` | 2/s |
| `GetCatalog` | RemoteFunction | C→S | — ; renvoie `{ { id, name, type, price, rarity } }` | 2/s |
| `Unequip` | RemoteEvent | C→S | `slot: "katanaSkin" | "shurikenSkin" | "fanSkin" | "blowgunSkin" | "effect" | "title"` (D-036)\| "shurikenSkin" \| "effect" \| "title"` | 4/s |
| `Equip` | RemoteEvent | C→S | `itemId: string` | 4/s |
| `SelectClass` | RemoteEvent | C→S | `classId: ClassId` | 2/s (`Progression/LoadoutService` → `ClassService.SetClass` ; refus affiché par `Core/Notify`) |
| `GetSettings` | RemoteFunction | C→S | — ; renvoie `{ antiLag: boolean, sfx: number, music: number }` (D-029, `Progression/SettingsService`) | 2/s |
| `SaveSettings` | RemoteEvent | C→S | `{ antiLag: boolean?, sfx: number? (0..1), music: number? (0..1) }` | 4/s |
| `RedeemCode` | RemoteFunction | C→S | `code: string` (≤ 64) ; renvoie `{ ok: boolean, message: string }` (`Progression/CodeService`) | 3/10 s |
| `OutfitShopOpen` | RemoteEvent | S→C | — ; ouvrir la boutique de tenues (ProximityPrompt du PNJ Kimono, D-048) | — |
| `RequestOutfitRobux` | RemoteFunction | C→S | `itemId: string` (≤ 64) ; renvoie `{ ok, productId?, reason? }` ; le client appelle ensuite `PromptProductPurchase` (D-048) | 2/s |

### `Remotes/Combat` (Colin)
| Nom | Type | Sens | Arguments | Limite |
|---|---|---|---|---|
| `UseAbility` | RemoteEvent | C→S | `abilityId: string`, `payload: { dir: Vector3?, aim: Vector3? }` (vecteurs unitaires, bornés) | 20/s |
| `Reload` | RemoteEvent | C→S | — (le rechargement est aussi automatique à 0 munition) | 2/s |
| `SetSprint` | RemoteEvent | C→S | `active: boolean` → la vitesse est fixée par le serveur (`MovementService`) | 10/s |
| `AirJump` | RemoteEvent | C→S | `kind: "Double" \| "Wall"` → le serveur vérifie compteurs et mur ; s'il accorde : `CombatEvent AirJumpGranted` (au joueur) et `AirJump` (à tous) | 6/s |
| `CombatEvent` | RemoteEvent | S→C | `{ kind: "Hit" \| "Blocked" \| "Parried" \| "Dodge" \| "Dash" \| "Throw" \| "ProjectileHit" \| "Death" \| "StateChanged" \| "Ammo" \| "Cooldown" \| "AirJump" \| "AirJumpGranted" \| "Slash" \| "DashHit" \| "Vanish" \| "Inspect", ... }` | — |
| `RoundEvent` | RemoteEvent | S→C | `{ phase, round, score, countdown? }` | — |

`abilityId` autorisés (D-022) : Katana `Slash`, `Parry`, `Dodge`, `Dash` ; Shuriken `ThrowSingle` (1 munition), `ThrowTriple` (3 munitions),
`Dodge`. Un `abilityId` inconnu pour la classe du joueur est ignoré et journalisé. `SetBlocking` est retiré (remplacé par `Parry`).
Détails des événements ajoutés : `Throw = { userId, mode: "Single" | "Triple", origin, dirs, ids, speed, range }`,
`ProjectileHit = { id, pos, normal?, victim?, head?, owner }` (impact et zone décidés par le serveur), `Parried = { victim (défenseur), attacker? }`,
`Ammo = { ammo, max, reloading }`. D-023 : `Slash = { userId, variant: 1..4 }` (numéro du coup du combo, décidé par le serveur),
`Hit = { victim, attacker?, amount, health, source: "Melee" | "Projectile", head? }`. `DamageService.Damaged` reçoit aussi `info` (5e argument).
D-028 : profil v2 `classChosen: boolean` (profil public aussi) ; `SelectClass` met `classChosen = true` ; attribut de personnage
`LobbyClass` (classe affichée dans le lobby, visuel). Client : `ClassPickerController.Open(mustChoose?)`, `.Close()`, `.Toggle()`.
D-027 : classes `Blowgun` (capacités `Shoot`, `HealGrenade`, `Dodge`) et `Fan` (`Gust`, `Updraft`, `Dodge`) ; remote `Glide`
(C→S, `boolean`, 8/s) ; événements `Dart = { userId, id, origin, dir, speed, range, drop, mode? }`, `DartHit = { id, pos, normal?, victim?, head? }`,
`Poison = { victim, active, duration?, attacker? }`, `Healed = { victim, amount, source? }`, `GrenadeThrow = { userId }`,
`Grenade = { userId, id, origin, vel, gravity, maxTime }`, `GrenadeBurst = { id, pos, radius, owner, healed }`, `GustCast = { userId, variant, windup }`,
`Gust = { userId, id, variant, origin, dir, roll, speed, range, halfWidth, halfHeight }`, `GustHit = { id, victim?, pos, dir }`, `GustEnd = { id, pos, wall?, normal? }`,
`Updraft = { userId, pos }` ; au seul joueur concerné : `UpdraftGranted = { velocity }`, `Knockback = { velocity }`.
`DamageService.Heal(target, amount, source?)`, `DamageService.ApplyPoison(target, attacker?, cfg)`, `DamageService.IsPoisoned(target)` ;
`DamageInfo.source` accepte `"Poison"` et `"Wind"`, `DamageInfo.noStun`. `MovementService.GrantVertical(player, velocity)`.
D-026 : remote `Slide` (C→S, `Vector3?` direction unitaire, 3/s) ; événements `Slide = { userId, duration }`,
`Deflect = { victim, attacker, pos }` (shuriken renvoyé par une parade), `Throw.mode = "Reflect"` pour le projectile renvoyé (pas un lancer) ;
`DamageService.IsParrying(target, fromPosition): boolean` ; `MovementService.RequestSlide(player, dir?): number`.
D-024 : `DashHit = { userId, victim?, pos }`, `Vanish = { userId, active, duration? }`, `Inspect = { userId, classId }` ;
remote `Inspect` (C→S, sans argument, 1/s) ; capacité Shuriken `Vanish` ; `SetSprint` et `AirJump` acceptés aussi hors combat sur un serveur lobby.

D-055 (échanges, serveur `Combat/TradeService`, client `Combat/TradeController`) : `TradeRequest` (C→S, `targetUserId`, 3 / 5 s),
`TradeRespond` (C→S, `fromUserId, accept: boolean`, 5 / 5 s), `TradeAction` (C→S, `op: "add" | "remove" | "coins" | "ready" | "unready" | "cancel" | "askMore" | "setRequests"`,
`arg: { itemId?, index?, amount?, version?, enabled? }`, 12/s ; `ready` exige `version` = version actuelle), `TradeState` (S→C, état complet vu par ce joueur
ou `{ state = "closed", reason }`), `TradeIncoming` (S→C, `{ fromUserId, name, seconds }`), `TradeAsked` (S→C, `{ from, itemId?, itemName? }`),
`TradeNotify` (S→C, `{ text, kind }`). D-056 : `targetUserId` / `fromUserId` = entier non nul (négatif en test Studio), pas de limite de distance ;
`TradeController.OpenPicker()` / `ClosePicker()` (liste des joueurs du menu). `DamageService.CanDamage(target, attacker?, info?): boolean` (PvP seulement en match actif). Données : `data.tradeLog`, `data.settings.tradeRequests` (via `DataService.Update` seulement).

---

## 7. Config (lecture libre, écriture par le propriétaire)
- `GameConfig` (Hugo) : `Formats`, `RoundsToWin = { Unranked = 2, Ranked = 3 }`, `RankedUnlockWins = 10`, paramètres du matchmaking
  (fenêtre MMR initiale, élargissement par seconde, attente max), délais de téléportation.
- `RankConfig` (Hugo) : liste ordonnée des rangs, seuils, divisions, gains / pertes, saison courante.
- `ItemConfig` (Hugo) : `[ItemId] = { type, classId?, price, rarity, displayName, assetPath }`. `assetPath` pointe vers `Assets/Cosmetics` (Colin).
  D-048 : type `Outfit` = `{ type = "Outfit", classId, name, rarity, price? (pièces), productId? (Robux, rareté Divin) }`, modèle dans
  `Assets/Costumes/<ItemId>` ; `Slots.Outfit<Classe>` ; `SlotOf(itemId)`, `ItemForProduct(productId)`, `RarityOrder` (+ Divin),
  `RarityColors`, `RarityGradients`, `OutfitPrices`. `OutfitShopConfig` : PNJ, ProximityPrompt, distance d'achat, textes.
- `LevelConfig` (Hugo) : courbe d'XP, XP par victoire / défaite / manche, récompenses par niveau.
- `CombatConfig` + `Classes/*` (Colin) : PV, règles de blocage, durées d'états, valeurs de chaque capacité, munitions, rechargement,
  distance de bascule tir simple / tir triple, durée du compte à rebours, durée max d'une manche.

### Social/Friend* (UI-024, D-058, v1.17)
- `FriendAction` (C→S) : `(action: "Request" | "Accept" | "Decline" | "Cancel" | "Remove", userId)`, 6 / 5 s.
- `FriendState` (S→C) : `{ friends = { { userId, name, level, here } }, incoming = { { userId, name } }, outgoing = { userId } }`.
- `FriendNotify` (S→C) : `(texte, kind?)`.
- `FriendProfile` (C→S, Function) : `(userId) -> { userId, name, level, here, title?, stats?, ranked?, rankedUnlocked?, lastClassId?, inventory? = { owned, equipped, copies } }` (inventory : UI-025) (jamais le MMR caché ; stats seulement si le joueur est présent).
- Profil : `data.friends` (ajouté aux anciens profils par `reconcile`). API serveur : `FriendService.AreFriends(a, b)`.

### Assistances et tableau des scores (UI-027, D-059, v1.18)
- `DamageService.FighterStats` : `{ damageDealt, kills, deaths, assists }`. `DamageService.Died(victim, killer?, info)` : `info` est une copie avec `assists = { Player }`.
- `CombatConfig.Assist.DamageShare = 0.3`.
- `Combat/KillFeed` : champ `assists = { { name, userId, team, classId } }`.
- `RoundService.GetMatchEntries() -> ({ { userId, teamId } }?, score?)` ; `playerStats[userId].assists` en fin de match.
- `Competitive/GetScoreboard` (C→S, Function, 8 / 2 s) : `() -> { score = { A, B }, myTeam, players = { { userId, name, teamId, classId, kills, deaths, assists, alive, connected } } } | nil` (nil hors match ou si le joueur n'est pas du match).

### Social, lot 1 (AM-01)
- `Social/FriendAction` accepte aussi `"Join"` (rejoindre un ami au lobby d'un autre serveur).
- `Social/FriendState.friends[i]` : `+ wins, kills, online, joinable, inMatch`.
- `Social/ReportPlayer` (C→S, Event, 2 / 10 s) : `(userId, reason: string ≤ 40, details: string ≤ 200)`.
- `Social/GetTradeLog` (C→S, Function, 4 / 5 s) : `() -> { { with, name?, gave, got, coinsGave, coinsGot, t } }`.
- MemoryStore HashMap `KS_Presence` : `[userId] = { jobId, role, t }` (TTL 150 s). DataStore `KS_Reports`.
- AM-02 : `Progression/SaveSettings` accepte aussi `sens, fov, crosshair, reduceFx` ; attributs joueur (client) `KS_FOV: number`, `KS_CrosshairColor: Color3`, `KS_ReducedEffects: boolean`.

### Quêtes (AM-03)
- `Progression/GetQuests` (Function) : `() -> { daily, weekly, dailyResetIn, weeklyResetIn, login = { streak, claimable, rewards }, achievements, partyBonus }`.
- `Progression/ClaimQuest` (Function, 6 / 3 s) : `(kind: "daily"|"weekly"|"login", index?) -> (ok, message)`.
- `Progression/QuestState` (Event S→C) : `(état, { completed = { text }, achievements = { name } }?)`.
- `QuestService.Progress(player, { [stat] = n })` (serveur) ; stats : `kills, kills_<ClassId>, headshots, assists, matches, wins`.
- `RewardService.MatchRewarded : Signal(player, { won, draw, mode, format, partyBonus })` ; résumé de fin de match : `partyBonus`.
- Profil : `questData = { day, daily, week, weekly, life, ach, login }`.

### Retours de combat (AM-04)
- `Competitive/HitFeedback` (S→C) : `{ kind = "taken", from: Vector3?, dmg, blocked }` à la victime ; `{ kind = "dealt", head, blocked, killed }` à l'attaquant (pas pour le poison).
- `Competitive/DeathInfo` (S→C) : `{ killer = { name, userId, classId }?, weapon, head, killerHealth?, killerMaxHealth?, assists = { name } }`.
- Résumé de fin de match : `mvp = { userId, name, teamId, kills, deaths, assists }`.
- AM-05 : `RewardService.MatchRewarded` payload `+ classId, coins, stats` ; `AnalyticsGateway.Source/Sink/Custom/Onboarding` (serveur) ; DataStore `KS_Balance` : `jour_<n>` = `{ [classId] = { matches, wins, losses, draws, kills, deaths, assists, damage } }` ; attribut joueur `KS_AvgFps`.

### Économie, lot 6 (AM-06, D-060, v1.19)
- Config : `Shared/Config/EconomyConfig` (`DailyOffer`, `SeasonPass`, `StarterPack` ; produits Robux à 0 = pas en vente).
- `Progression/GetEconomy` (Function, 3 / s) : `() -> { offers = { { id, price, basePrice, featured, bought, owned } }, offerResetIn, discount, pass = { season, xp, premium, free, prem, xpPerTier, onSale, priceText }, starter = { bought, eligible, onSale, priceText } }`.
- `Progression/BuyOffer` (Function, 2 / s) : `(itemId) -> { ok, reason?, state }` (une fois par objet et par jour, prix décidé par le serveur).
- `Progression/ClaimPass` (Function, 4 / s) : `(kind: "free"|"premium", tier: 1..100) -> { ok, reason?, got?, state }`.
- `Progression/RequestEconomyProduct` (Function, 2 / s) : `(kind: "pass"|"starter") -> { ok, productId?, reason? }` ; le client appelle ensuite `PromptProductPurchase`, l'achat est accordé dans `ShopService.processReceipt` (le seul `ProcessReceipt`).
- `Progression/EconomyState` (Event S→C) : même table que `GetEconomy`, après un achat Robux.
- Serveur : `ShopService.GetDailyOffer(day?)`, `GetEconomyState(player)`, `BuyDailyOffer`, `ClaimPassTier`, `CheckEconomyProduct`, `AddSeasonXP(data, amount)` (appelé par `ProgressionService.AddXP` dans la même mise à jour).
- Profil (champs nouveaux, absents = vides, pas de nouvelle version) : `economy = { offerDay, offerBought = { [itemId] = true }, starterPack? }`, `seasonPass = { season, xp, premium, free = { ["n"] = true }, prem = { ["n"] = true } }`.

### Modes, lot 7 (AM-07, D-061, v1.20)
- Config : `Shared/Config/ModesConfig` (`Private`, `Duel`, `Events` + `GetEvent(now?) -> (enCours?, prochain, heure)`, `FindEvent(id)`, `Tutorial`).
- `Competitive/StartPrivate` (Function, 2 / 10 s) : `(mapId: string, roundsToWin: int) -> { ok, reason? }` (chef du groupe, 2 à 6 membres présents et disponibles).
  `MatchSpec` : `mode = "Private"`, `private = true`, `mapId` fixé. `MatchService` n'applique **rien** au profil pour ce mode (écran de fin seulement) ; attribut `ReplicatedStorage.KS_PrivateMatch` pendant le match.
- Événement : `MatchService` met `spec.forceClass` / `spec.eventId` en Unranked le week-end ; `RoundService.classFor` renvoie `forceClass` pour toutes les manches. Studio : attribut `KS_ForceEvent = "<id>"` sur ServerScriptService.
- Duel : `Combat/DuelAction` (C→S, 4 / 2 s) : `("join" | "leave")` ; `Combat/DuelState` (S→C, à tous) et `Combat/GetDuelState` (Function) : `{ champion = { userId, name, streak }?, fight = { a, aName, b, bName, phase = "countdown"|"fight", endsAt }?, queue = { { userId, name } }, available }`.
  Serveur : `DuelService.AreOpponents(a, b)` (utilisé par `DamageService.CanDamage`), `IsDueling(player)`, `GetState()`. Attribut joueur `KS_InDuel` (TrainingService l'ignore). Arène : `Workspace/KS_DuelArena` (`Center`, `PadA`, `PadB`, panneau tagué `KS_DuelSign`).
- Tutoriel : `Combat/TutorialAction` (C→S, 2 / 5 s) : `("go" | "done")` ; profil `tutorialDone` (champ nouveau) ; attribut joueur `KS_TutorialDone`.
- `QuestService` : une élimination ne compte que si le tueur est dans le match actif (`RoundService.IsInActiveMatch`) et pas en partie privée.

### Social, lot 8 (AM-08, D-062, v1.21)
- Config : `Shared/Config/SocialConfig` (`Profile.HistorySize`, `Emotes`, `Clans`, `BestRank(data)`).
- Profil (champs nouveaux) : `matchHistory = { { t, mode, format, r = "W"|"L"|"D", k, dth, c } }` (10 derniers, écrit par `MatchService`, pas les parties privées), `clan = { tag, name }`.
  `Core/ProfileUpdated` ajoute `matchHistory`, `bestRank = { rankId, name, color, seasonId }?`, `clan`, `tutorialDone`.
  `Social/FriendProfile` ajoute `recent` (= matchHistory), `bestRank`, `clan`, `skins = { [classId] = itemId équipé }`.
- Emotes : objets `ItemConfig` de type `"Emote"` (`emote_salut`, `emote_defi` gratuits ; `emote_applaudir`, `emote_rire`, `emote_danse`). `Social/PlayEmote` (C→S, 3 / 4 s) : `(emoteId)` ;
  `Social/EmotePlayed` (S→C, à tous) : `{ userId, emote }` ; `Social/GetEmotes` (Function) : `() -> { [emoteId] = true }`. Joué par le serveur (Animator), jamais pendant un combat de match ni un duel.
- Clans : `Social/ClanAction` (Function, 4 / 10 s) : `(action: "state"|"create"|"join"|"leave"|"info", a?, b?) -> { ok, reason?, state = { clan = { tag, name, wins, members = { { userId, name, owner } }, max }?, board = { { rank, tag, wins } }, cost } , info? }`.
  `create(nom, tag)`, `join(tag)`, `info(tag)`. DataStore `KS_Clans` (+ `_Studio`), OrderedDataStore `KS_ClanBoard`. `ClanService.AddWin(player)` (MatchService, victoire en match). Attribut joueur `KS_ClanTag` (étiquette `[TAG]` au-dessus du pseudo).

### Corrections FIX-10 (D-063, v1.22)
- **Supprimé** : pages `Modes`, `Offers`, `Quests`, `Clan` du menu ; remotes `Combat/TutorialAction`, `Social/ClanAction` ; `Combat/DuelService` ; `Social/ClanService` ; `SocialConfig.Clans` ;
  champ `clan` de `Core/ProfileUpdated` et `Social/FriendProfile` ; attribut joueur `KS_ClanTag` ; `tutorialDone` ; `spec.forceClass`. `ModesConfig` ne garde que `Private`.
- **Menu** : page `Pass` (« Passe de combat ») avec cadres `PassHost` et `QuestHost` ; `UI/QuestsController` dessine dans `QuestHost`.
- **UI/OffersController** : `Mount(frame, "offer"|"starter")`, `OnState(fn)`, `FeaturedItem("daily"|"starter") -> itemId?`, `Open(which)`.
- **Combat/CorpseService** (serveur) : ragdoll du corps à `DamageService.Died` ; groupe de collision `KS_Corpse` ; attribut du personnage `KS_Corpse`.
- **Défi 1v1** : `Social/FriendAction` accepte aussi `"Duel"`, `"DuelAccept"`, `"DuelDecline"` (userId = défié, puis challenger) ; `Social/DuelInvite` (S→C) : `(fromUserId, fromName, expiresInSec)`.
  `MatchmakingService.StartDuel(challenger, target) -> (ok, reason?)` (partie privée 1v1, `spec.private = true`, `spec.duel = true`).
- **OverheadConfig** : `SizeStuds`, `CanvasPixels`, `HeadGap` (étiquette en studs) ; `SizePixels` n'est plus utilisé.
