# HANDOFF — Katana Strike

> Résumé permanent pour reprendre le projet sans l'historique des conversations. À mettre à jour après chaque changement important.
> Dernière mise à jour : 2026-12-13 par Hugo (IA)

- **Colin (IA), 2026-12-13 (AM-08, D-062)** : profil enrichi (derniers matchs, meilleur rang de saison, skin favori, clan), **emotes** (touche B, `Social/EmoteService`, type d'objet `Emote`), **clans V1** (page Clan, `Social/ClanService`, tag `[TAG]` au-dessus du pseudo). **Hugo, à relire** : `ItemConfig`, `EconomyConfig`, `MatchService`, `ProfileSyncService`, `FriendService`, `SocialController`, `ProfileController`, `MainMenuController`. Note de relecture pour Colin : `docs/RELECTURE_COLIN.md`. Copies `ServerStorage/_Backup_AM08`.
- **Colin (IA), 2026-12-13 (AM-07, D-061)** : page **Modes** (partie privée, duel en chaîne, événement du week-end, tutoriel). **Hugo, à relire** : `Competitive/MatchmakingService` (`startPrivate`), `Competitive/MatchService` (mode `Private` sans effet, `forceClass`), `Progression/QuestService`, `UI/MainMenuController`. Nouveaux : `Combat/DuelService`, `Config/ModesConfig`, `UI/ModesController`, `UI/TutorialController`, arène `Workspace/KS_DuelArena`. **À tester à 2** : duel, partie privée, événement (`KS_ForceEvent`). Copies `ServerStorage/_Backup_AM07`.
- **Colin (IA), 2026-12-13 (AM-06, QUEST-UI, D-060)** : **Hugo, à relire** (tes fichiers, à la demande de Colin) : `Progression/ShopService` (offre du jour, passe de saison, pack, produits Robux du lot 6 dans le même `processReceipt`), `Progression/ProgressionService` (`AddXP` → `ShopService.AddSeasonXP`), `UI/MainMenuController` (entrée « Offres »), `UI/QuestsController` (refonte visuelle), `Config/QuestConfig.Display`. Nouveaux : `Config/EconomyConfig`, `UI/OffersController`. Developer Products en place (`EconomyConfig` : passe premium 3744997536, pack de démarrage 3744997740). Copies `ServerStorage/_Backup_AM06`, `_Backup_QUESTUI`.

- **Hugo (IA), 2026-12-13 (UI-027, D-059)** : **Colin, à relire** (copies `ServerStorage/_Backup_UI027`) : `Combat/TradeController` (palette seulement : `C.bg/panel/slot/gold/edge`), `Combat/DamageService` (assistances : `damageBy`, `FighterStats.assists`, `Died` reçoit une copie de `info` avec `assists`), `Combat/RoundService` (`GetMatchEntries`, `assists` en fin de match), `Combat/KillFeedService` (`assists`), `Config/CombatConfig.Assist`. Nouveaux (Hugo) : `Competitive/ScoreboardService`, `UI/ScoreboardController` (TAB en match), onglet Mail et recherche d'amis dans `UI/SocialController`. À tester en vrai match à plusieurs : assistances et tableau.

- **Hugo (IA), 2026-12-13 (UI-024, D-058)** : onglet **Social** (Amis / Mon profil / Échange) dans le menu ; la page `Profile` existe toujours (ouverte depuis Social). Amis du jeu : `Social/FriendService` + `UI/SocialController` (`data.friends`). **Colin, à relire** (tes dossiers, copies `ServerStorage/_Backup_UI024`) : `Combat/KillFeedController` (échelle), `Combat/HeadshotController` (crâne brisé), nouveau `Combat/HeadHitController` (recul + flou de la victime). Ton bouton `Item_Trade` est masqué dans la colonne par `MainMenuController` (nom gardé). Point vert : ajouté par `SocialController` dans tes étiquettes `KS_Overheads` (enfant `KS_FriendDot` du label `Name`, rien modifié chez toi). À tester à 2 joueurs : demande d'ami, échange depuis la liste, surbrillance du groupe.

- **Hugo (IA), 2026-12-13 (FX-003, D-057)** : **Colin, à relire** (tes dossiers, à la demande de Hugo, copies `ServerStorage/_Backup_FX003`) : `Combat/DamageService` (`Died` passe `info`, source `Explosion`), `Combat/DestructibleService` (`Break`, les barils comptent les coups), `Config/TradeConfig` (titres échangeables, `base` refusé), nouveaux `Combat/BarrelService`, `Combat/KillFeedService`, `Combat/BarrelFxController`, `Combat/KillFeedController`, `Combat/HeadshotController`, `Config/BarrelConfig`, gabarit `MapTools/BarilExplosif`, barils dans `Maps/*/Breakables`, décor dans les dossiers `FX003_Decor` (Island et chaque arène ; outil `ServerStorage/_DecorTool`). Doublons gardés (`inventory.copies`) et recyclage (`Progression/Recycle`). Reste à vérifier sur le jeu publié : Espace en fin de match sur le serveur de match.

- **Hugo (IA), 2026-12-12 (HUD-002, MAP-012, SHOP-003, UI-020)** : **Colin, à relire** (tes dossiers, avec l'accord de Hugo) :
  `Combat/CombatUIController` (resync toutes les 0,25 s en combat, `IsInCombat()`), `Combat/InputController` (ignore un
  `CharacterRemoving` qui n'est pas le personnage suivi), `Combat/FirstPersonController` (H refusé en combat, `IsInCombat()`),
  `Island/D_Temple3v3` (escalier, palier, rampes, dalles). Le ScreenGui du HUD se cherche par sa classe : le Folder vide
  `StarterGui/CombatHUD` porte le même nom. Boutique : 4 catégories (`ShopController.Open("boxes"|"divin"|"titles"|"effects")`) ;
  `RequestWeaponRobux` accepte aussi les tenues Divin. Inventaire : onglets (`InventoryController.Open(tab, classId)`). Copies d'avant :
  `ServerStorage/_Backup_HUD002`, `_Backup_MAP012`, `_Backup_UI020`. Reste à tester : un vrai match à 2 joueurs pour la barre.

- **Colin (IA), 2026-12-13 (TRADE-002, SAFE-001, D-056)** : **lobby sans PvP** (`DamageService.CanDamage`, `CombatConfig.PvP`) : seuls les joueurs du match actif se blessent. Échange : bouton « Échange » dans le menu principal (ajouté par `Combat/TradeController` dans `KS_Menus/Root/Hub/Column`, **Hugo : garder ces noms**), plus de limite de distance. Le bug venait des UserId négatifs des tests Studio refusés par `Net.T.userId()`. Place v293, copies `ServerStorage/_Backup_TRADE002`.
- **Colin (IA), 2026-12-13 (TRADE-001, D-055)** : système d'échange en place (`Combat/TradeService`, `Combat/TradeController`, `Config/TradeConfig`). **Hugo, à valider** : nouveaux champs `data.tradeLog` et `data.settings.tradeRequests` (écrits par `DataService.Update`), choix des dossiers Combat. À tester à 2 joueurs (Studio : Test > 2 joueurs) : invite T, fenêtre, vrai transfert.
- **Colin (IA), 2026-12-13 (DIVIN-001, D-054)** : **Hugo, à relire et valider** : `Progression/ShopService` (rachat permis, `inventory.copies`), `UI/ShopController` (`BuyDivine`, `ConfirmRebuy`, `REBUY_TEXT`, bouton Racheter page Divin), `UI/WeaponSkinsController` (bouton Acheter Divin), `UI/OutfitShopController` (bouton Racheter). Copies d'avant : `ServerStorage/_Backup_DIVIN001`.
- **Colin (IA), 2026-12-13 (KOI-002, D-053)** : koï attaquables. **Hugo** : `Combat/KoiService` donne 5 pièces par koï tué via `DataService.Update` (plafond 120 / min, `KoiConfig`). `DestructibleService` a `HitEvent` et `Restore`. Les cibles serveur sont dans `Workspace/KS_Koi`, les koï visibles dans `KS_KoiLocal` (client).

## Où en est le projet
- **Phase 1 terminée** (organisation validée par Hugo). Contrats en **v1.2**.
- **Fondations (P2) terminées** côté Hugo. **Multijoueur (P4) côté Hugo** : lobby, groupes, MMR caché et matchmaking faits ;
  MatchService fait (MATCH-001 / 002 en vérification). **Le jeu est jouable de bout en bout en théorie** : prochaine étape INT-001 sur le jeu publié avec 2 comptes.
- Colin : COMBAT-001 à COMBAT-006 faits (configs, états, cooldowns, dégâts, CombatService + remotes, classes + capacités). ROUND-001 fait : RoundService prêt pour MATCH-001 (Hugo). Test Studio : attribut `KS_StudioTestMatch` sur ServerScriptService + Server and Clients à 2 joueurs. KATANA-001..004, SHURI-001..004, ANTI-001, VFX-001 faits (contrôleurs client : `InputController.Fire` utilisable par le HUD). HUD-001 fait : le HUD s'affiche quand le personnage a `ClassId`. **Pour Hugo** : le menu principal doit être masqué sur le serveur de match, sinon il couvre le HUD. MAP-001 (arène `Dojo`) et MAP-002 (entraînement dans le lobby, `TrainingService` active le combat sur le serveur lobby pour les joueurs sur les socles) faits. MAP-003 : décor du lobby + **StreamingEnabled activé** (Hugo : côté client, utiliser WaitForChild pour les objets du Workspace). COS-001 fait : les modèles sont dans `Assets/Cosmetics/<ItemId>` (pas besoin de `assetPath` dans ItemConfig) ; tout nouvel objet KatanaSkin / ShurikenSkin / Effect doit avoir son modèle à ce nom (sinon arme par défaut).
- **Colin, 2026-12-05 (animations et katanas)** : ANIM-001 fait, en vérification. Course R15 avec flou (`MovementController`). 9 animations de combat publiées et branchées : sabre, blocage, dash, lancer, triple, recharge, esquive, étourdi, mort. Règles dans D-019. COS-002 : 5 nouveaux katanas 3D dans `Assets/Cosmetics`. Les skins existants changent de modèle, pas d'ItemId. COS-003 fait par Hugo (`skin_katana_or`, 2000 pièces). Le jeu doit être republié pour que tout passe en ligne.
- **Colin, 2026-12-05 (map japonaise, MAP-004 en vérification)** : le lobby est une île japonaise (`workspace.Island`, 10 zones). Apparition dans `Island/A_PlaceCentrale/PorteArrivee`. Les bornes 1v1 / 2v2 / 3v3 (tag `MatchKiosk`) appellent seulement `PartyController.Action("SetMode" / "SetFormat")` puis ouvrent la page Jouer (`Combat/LobbyZoneController`) : **Hugo, si tu renommes ces fonctions, préviens Colin**. La map du lobby existe aussi sur le serveur de match (une seule place, D-006). Pour reconstruire une zone : scripts dans les fichiers du projet `combat/map/luau/` (chaque script détruit et refait sa zone), kit `ServerStorage/MapTools/IslandKit`.
- **Colin, 2026-12-05 (MAP-005, ambiance dynamique, en vérification)** : l'heure, la lune de sang et la pluie sont décidées par `Combat/EnvironmentService` et lues par `Combat/EnvironmentController` (attributs `KS_*` de `Lighting`, voir D-025). Rien n'affecte le combat. Toutes les valeurs sont dans `Shared/Config/EnvironmentConfig`. Murs invisibles dans `Workspace/KS_Limites`. Grotte secrète derrière la cascade. Pour tester une ambiance en Studio : barre de commande côté serveur, `game.Lighting:SetAttribute("KS_ForceClock", 22)` (ou `KS_ForceRain` / `KS_ForceBloodMoon` à true). Kit Blender v2 dans `ServerStorage/MapKit2` : tous les arbres et bambous de l'île viennent de ce kit (anciens dans `ServerStorage/Backup_MAP005_Arbres`). Les touffes de feuillage s'appellent `Touffe` (sans collision). Les pétales de sakura qui tombent sont gérés par `Combat/LobbyAmbienceController` (client), réglages dans `EnvironmentConfig.Petals`. Les sakura de l'île sont maintenant les cerisiers v4 de `ServerStorage/SakuraKit3` (`SakuraYoshino`, `SakuraShidare`, `SakuraKanzan`, `SakuraJeune`, `SakuraBuisson`, réglages `EnvironmentConfig.SakuraV3`, script `combat/map/luau/K_sakura_v3.luau`, anciens dans `ServerStorage/Backup_MAP005_SakuraV3`). Les fleurs `Blossom` doivent garder `Transparency = 0.02`, sinon Roblox affiche le fond de l'image. Un nouvel arbre sakura doit porter un de ces noms (ou `SakuraSmall`, `SakuraMedium`, `SakuraLarge`, `SakuraAncient`) pour lâcher des pétales.
- **Colin, 2026-12-06 (MAP-006, en cours)** : autels de matchmaking dans le grand temple (`Hondo/HubMatchmaking`, tag `MatchKiosk`, attributs `Format` / `Mode` sur la ProximityPrompt). `TrainingService` lit aussi toute zone taguée `KS_TrainingArena` (Zone + Dummies ; plus de socles depuis D-029, la classe vient du menu K) : nouvelle salle `D_Temple3v3/SalleEntrainement`. Un mannequin avec l'attribut `Ragdoll` est physique (`TrainingService/DummyRagdoll`, réglages `TrainingDummyConfig`). Lumière avec `KS_Interior` (sur elle ou un parent) = jamais éteinte par le cycle jour/nuit. Portes du village : tag `KS_Porte` (attributs `Glisse`, `Centre`), animées par `Combat/DoorController`. Meubles du kit Blender dans `ServerStorage/MapKit3` (pivot au pied, face -Z), posés avec `ServerStorage/MapTools/Kit3`. Sauvegardes dans `ServerStorage/Backup_MAP006`.
- **Colin, 2026-12-06 (D-029)** : plus de socles. Chiffres de dégâts : `DamageService/DamagePop.Show(attacker, part, dmg, kind, killed)`. `TrainingService.HitDummy` prend un 4e argument `kind`, `TrainingService.PoisonDummy` existe. 1re personne aussi dans le lobby dès qu'une classe est choisie : **tout menu doit avoir un bouton `Modal` visible** pour libérer la souris.
- **Colin, 2026-12-06 (D-029, menus, avec l'accord de Hugo)** : **Hugo, à relire** : tes dossiers `UI/UIKit` (palette, boutons) et `UI/MainMenuController` (plus d'ouverture auto, Fermer, kanji, Modal) ont été modifiés ; nouveaux `UI/HudController`, `UI/SettingsController`, `Progression/SettingsService`, `Progression/CodeService`, `Config/SettingsConfig`, `Config/CodeConfig`. Profil : `settings` (antiLag, sfx, music) et `redeemedCodes`. Les sons de combat doivent passer par le SoundGroup `KS_SFX` et la musique par `KS_Musique` (les ambiances `KS_Ambiance` y sont rangées seules).
- **Colin, 2026-12-06 (D-032)** : commandes admin d'ambiance dans le chat (`/heure 22`, `/meteo pluie|clair|auto`, `/lune rouge|normale|auto`, `/env`), pour tous les serveurs pendant 1 h. **Hugo** : ajoute ton UserId dans `EnvironmentConfig.Admin.UserIds` pour les utiliser.
- **Colin, 2026-12-06 (D-031)** : les chiffres de dégâts suivent la classe de l'attaquant (attribut `ClassId` sur `KS_DamagePop`). **Hugo** : 3 petites lignes dans tes menus (accent de classe sur l'enso de `ClassPickerController` et de `HudController`, `UIScale` 0,88 sur `KS_Hud`).
- **Colin, 2026-12-06 (D-030)** : avec une classe choisie, le joueur est combattant (équipe `Training`) partout dans le lobby, pas seulement dans les salles (`CombatConfig.Training.CombatEverywhere`). **Hugo** : `KS_Hud` et le menu de partie restent visibles pendant ce combat de lobby ; la souris des menus est gérée par `Combat/MenuMouseController` (il suffit d'un bouton `Modal` visible dans le menu).
- **Colin (IA), 2026-12-12 (OUTFIT-002, D-049)** : bras FPS habillés par la tenue équipée (`FirstPersonController.buildOutfitArm`,
  `FirstPersonConfig.OutfitArms`) ; touche H / croix bas = masquer arme, bras et barre de compétences (`SetViewHidden`, attribut joueur
  `KS_ViewHidden`). **Hugo** : une ligne changée dans `UI/HudController` (rappel de la touche). Copies dans `ServerStorage/_Backup_D048/*_OUTFIT002`.
- **Colin (IA), 2026-12-12 (OUTFIT-001, D-048, accord de Colin pour les dossiers de Hugo)** : tenues complètes + boutique du PNJ Kimono (place v230, non publiée).
  **Hugo, à relire** : `ItemConfig` (type `Outfit`, `Slots.Outfit<Classe>`, `SlotOf`, `ItemForProduct`, `RarityColors` / `RarityGradients`, rareté Divin),
  `DataService` (**profil v4**, migration [3] = `receipts`), `PlayerDataTypes`, `InventoryService` (emplacement par `SlotOf`), `ShopService`
  (tenues en pièces près du PNJ, `RequestOutfitRobux`, **seul `ProcessReceipt`**, `RunOn = "Any"`), `InventoryController` (sections Tenues, couleurs
  depuis `ItemConfig`), `ViewportPreview` (`OutfitModel`, vue `figure`). Nouveaux : `UI/OutfitShopController`, `Shared/Config/OutfitShopConfig`,
  `Shared/Util/CostumeFit` (pose partagée avec `Combat/CosmeticService`), `ServerStorage/MapTools/OutfitImporter`, `Interieur/PNJ_Kimono`.
  Copies d'avant dans `ServerStorage/_Backup_D048`. Modèles Blender et IDs d'assets dans `assets/tenues` (`export/asset_ids.json`).
  **Colin** : créer les 4 Developer Products Divin et mettre leurs ID dans `ItemConfig` (`productId`, 0 = achat refusé), puis publier tout le jeu
  (profil v4). Pour une nouvelle tenue : `blender/build_outfits.py` (ou MCP Blender) → FBX + JSON → upload Open Cloud → `OutfitImporter`.
- Place Studio : `82701005902580` (univers `10781226846`), Team Create actif, sauvegardée en version 212. **D-044** : effets de skin synchronisés aux animations (`SkinFxController.BurstOn` / `SetBoost` / `Colors`, champ `Burst` des clés de `FirstPersonController`). `ServerScriptService/ZZ_TestCoins` (100 000 pièces pour Hugo) est encore présent : **à supprimer avant de publier**.
- Dépôt : `hugoBeltrame/Katana-Strike`, branche `main`, contient `CLAUDE.md` + `docs/`.

## Ce qui existe dans Studio (côté Hugo)
| Élément | Rôle |
|---|---|
| `ServerScriptService/Core/ServerMain` | démarrage serveur : charge les ModuleScripts de premier niveau de Core, Social, Competitive, Progression, Combat ; `Init()` puis `Start()` |
| `ServerScriptService/Core/ServerService` | rôle Lobby / Match / Studio, `ShouldRun`, `OnShutdown` (BindToClose unique), `GetPrivateServerId` |
| `ServerScriptService/Core/DataService` | profils joueurs (UpdateAsync, verrou de session, autosave, migrations). Mode mémoire seulement si l'accès API est coupé |
| `ServerScriptService/Social/LobbyService` | disponibilité des joueurs (`IsAvailable`, `SetBusy`), attribut `KS_Status` |
| `ServerScriptService/Social/PartyService` | groupes (toujours un groupe par joueur), invitations, chef, mode et format ; Remotes `Social/*` (D-014) |
| `ServerScriptService/Competitive/UnrankedMMRService` | MMR caché Unranked (Glicko pour équipes), jamais envoyé au client |
| `ServerScriptService/Competitive/RankedService` | MMR Ranked (Elo), rangs Fer → God (`Shared/Config/RankConfig`), déblocage à 10 victoires (D-009) |
| `ServerScriptService/Competitive/MatchService` | serveur de match : fiche, accueil, lancement de RoundService, résultats (stats, MMR, Ranked, déblocage, XP, pièces), `MatchSummary`, retour au lobby |
| `ServerScriptService/Competitive/MatchmakingService` | files MemoryStore, serveur élu, appariement, réservation, téléportation ; Remotes `Competitive/*` (D-015) |
| `StarterPlayerScripts/UI/*` | menus (D-017) : `UIKit`, `NotificationController`, `PlayerStateController`, `MainMenuController`, `LobbyController`, `PartyController`, `MatchmakingController`, `ClassSelectController`, `ProfileController`, `RankedController`, `InventoryController`, `ShopController`, `MatchSummaryController` |
| `ReplicatedFirst/LoadingScreen` | écran de chargement |
| `ServerScriptService/Core/ProfileSyncService` | profil public vers le client (`Core/GetInitialState`, `Core/ProfileUpdated`), jamais le MMR |
| `ServerScriptService/Progression/*` | `ProgressionService` (XP, niveaux, récompenses de niveau), `InventoryService`, `RewardService` (gains de match), `ShopService` ; configs `LevelConfig` et `ItemConfig` |
| `StarterPlayerScripts/ClientMain` | démarrage client : charge `UI/*` puis `Combat/*` |
| `ReplicatedStorage/Shared/Util` | `Signal`, `Trove`, `Log`, `RateLimiter`, `Net` (Remotes + validation + rate limit) |
| `ReplicatedStorage/Shared/Types` | `GameTypes`, `PlayerDataTypes` |
| `ReplicatedStorage/Shared/Config/GameConfig` | formats, BO3/BO5, groupes, matchmaking (+ noms MemoryStore), données, MMR caché, déblocage Ranked |

**Pour écrire un service** : ModuleScript dans son dossier qui retourne `{ RunOn = "Any", Priority = 100, Init = function() end, Start = function() end }`,
fonctions appelées sans `self`. Remotes : `Net.Event("Combat", "Nom")` + `Net.OnServerEvent(remote, { rate = {n, s}, args = {...} }, handler)`.
Exemple complet dans `API_CONTRACTS.md` §6.

**Côté match** : le serveur de match retrouve sa fiche avec `mm_servers[ServerService.GetPrivateServerId()]` → `matchId`,
puis `mm_matches[matchId]` → `{ spec, accessCode }` (noms dans `GameConfig.Matchmaking`). C'est le travail de MATCH-001.

## Chantier FPS (D-022) — fini sauf tests à 2 joueurs et animations définitives, IA de Hugo
- Fait : vue à la première personne (`FirstPersonController`), course / double saut / wall jump (`ParkourController` + `MovementService`), parade, dash long, esquive transparente, Shuriken (2 tirs, chargeur 12, recharge auto, projectiles 3D), effets. Animations provisoires.
- Vérifié en images (place v62) : vue Katana et Shuriken, parade, tir triple et impacts, inspections. Réglages visuels dans `FirstPersonConfig` (poses, échelle et prise des armes) et dans les tables d'actions de `FirstPersonController`.
- Reste : tests à 2 joueurs sur le jeu publié (étourdissement + oiseaux après une parade, transparence de l'esquive vue par l'autre, wall jump contre un vrai mur), animations définitives après les vidéos de Hugo (FPS-010). Colin ne touche pas ces fichiers pendant le chantier.
- Animations FPS procédurales refaites (place v66) : voir CHANGELOG. Pour régler une pose : désactiver le rendu (`RunService:UnbindFromRenderStep("KS_FirstPerson")`) dans un playtest, placer les pièces à la main, puis recopier les valeurs dans les tables d'actions ; vérifier les mouvements avec une capture vidéo découpée en images.
- D-023 (place v74) : combo de 4 coups, dégâts par zone, bras samouraï, shuriken Blender, mouvements du corps (`BodyMotionController`, articulations R15 = AnimationConstraint dans ce jeu, pas Motor6D), sons (`SoundController`, atlas audio de Hugo : l'expérience doit avoir la permission). Vérifier en vidéo : `video_capture` puis découpage en images avec Blender.
- D-041 (place v202) : **Colin, à relire** : `CosmeticService` (emplacements des 4 classes), `VFXController` (projectiles au skin), nouveau `Combat/SkinFxController`, `CrateConfig` / `CrateReveal` (rareté Commun ; reporter les taux dans crate_config.json). Script de test `ServerScriptService/ZZ_TestCoins` (100 000 pièces pour Hugo, Studio seulement) : à supprimer avant publication.
- D-040 (place v198) : `UI/ViewportPreview` (aperçus 3D), boutique = caisses seulement (`ShopService` refuse le reste), arme de base = emplacement vide. Anciennes versions dans `ServerStorage/_Backup_D040`.
- D-039 (place v195) : **Colin, à relire** : `MovementService` (accroupi, vitesse pendant la charge), `CombatService` (remote `Crouch`), `Abilities/Katana` (`Charge` / `HeavySlash`), `InputController` (maintien de l'attaque), valeurs dans `Classes/Katana`, `Shuriken`, `Blowgun`. Nouveaux contrôleurs : `UI/TeamHudController`, `Combat/BloodFxController`.
- D-038 (place v181) : kit `ArenaKit/Kit3` (ajouté à la recherche d'`ArenaBuilder`). Attention : un modèle inséré par `insert_asset` arrive tourné au hasard ; remettre les pièces à 0° avant de s'en servir comme kit.
- D-037 (place v178) : cartes `Foret`, `Village`, `Port`, `Entrainement` (plus de `Ruine`). Nouvelles fonctions de `MapTools/ArenaBuilder` : `B.attach(model)` (reprendre une carte existante), `:stream(points, largeur)`, `:limit(x1, z1, x2, z2, h)` (mur invisible sur une bordure), `:clearDoors()`. Logo : `rbxassetid://100147825845712`.
- D-035 (place v173) : arènes reconstruites (scripts dans l'historique, outil `MapTools/ArenaBuilder`, kit `ArenaKit/Kit2`). Logo : mettre l'id d'image dans l'attribut `LogoImage` de `ReplicatedFirst/LoadingScreenGui`. Test du monde de match en Studio : attribut `KS_ForceRole = "Match"` sur ServerScriptService (supprime le lobby pendant le test seulement).
- D-034 (place v159) : arènes dans `ServerStorage/Maps` (Foret, Village, Ruine, Port), kit dans `ServerStorage/ArenaKit`, outil `MapTools/ArenaBuilder`. **Colin, à relire** : `RoundService` (fondu + `DestructibleService.ResetAll` avant chaque apparition), hooks `ctx.Destructibles` dans Katana / Shuriken / Blowgun / Fan, bandeau de `CombatUIController` désactivé (remplacé par `UI/RoundFxController`). **Hugo** : autoriser les sons 81662551782454 et 103654470889584 pour l'expérience. Test à 2 en Studio : Serveur et clients (2), même carte du menu Jouer.
- D-033 (place v150) : **tester à 2 en Studio** : Test > Serveur et clients, 2 joueurs ; chacun ouvre M > Jouer et clique la même carte (ex. Unranked 1v1) : le match se lance sur le serveur de test, puis retour au lobby. Le chemin publié (téléportation) reste à valider avec INT-001.
- D-028 (place v129) : profil v2 (`classChosen`), menu de classe (K). Attention : un serveur publié avec l'ancienne version refusera un profil v2 (« version 2 > 1 ») : republier le jeu entier.
- D-027 (place v113) : 4 classes. Nouveaux socles d'entraînement (Sarbacane à gauche, Éventail à droite). Atlas audio 2 : 79938788679943. Costumes : `Assets/Costumes`. **Test à 2 clients** à faire.
- D-026 (place v98) : glissade, parade complète, sang à l'écran, poussière, costumes. **Audio** : toujours en banque de secours tant que 91174464297526 n'est pas autorisé. **Test à 2 clients** nécessaire pour le renvoi des shurikens.
- D-024 (place v79) : voir DECISIONS. **Audio** : l'atlas 91174464297526 (compte de Hugo) doit être autorisé pour l'expérience. **Test à 2** : Studio > Test > Serveur et clients (2), passer par un socle, le combat entre joueurs marche dans tout le lobby (Studio seulement).
- Pour tester sans les socles : Script temporaire qui appelle `TrainingService.Enter(joueur, classe)`.
- **Astuce test** : un `PivotTo` serveur sur un combattant est annulé par l'anti-téléportation de `MovementService` (comportement voulu).

## Lobby : noms, PNJ forgeron, koï (IA de Colin, 2026-12-12) — D-051
- Pour Hugo : `Combat/OverheadService` lit `InventoryService.GetEquipped(player).title` et écoute `EquippedChanged` ; garder ces
  deux API stables. Les noms Roblox par défaut sont coupés ; le nom affiché vient de `Combat/OverheadController` (attribut `KS_Title`).
- Le PNJ `PNJ_Forgeron` (Maison_ARMES) appelle `UI/ShopController.Open("divin")` : garder cette fonction et la catégorie "divin".
- Koï : modèles dans `ReplicatedStorage/Assets/Koi`, nage dans `Combat/KoiController`, réglages dans `Shared/Config/KoiConfig`.
- À tester : noms à 2 joueurs (lobby, puis match allié / ennemi), E devant le forgeron. Colin doit publier la place.

## Décisions prises
- D-001 2 développeurs · D-002 pas de Rojo · D-003 serveur autoritaire, un seul DataService · D-004 bootstrap par côté
- D-005 matchmaking MemoryStore + serveur élu · D-006 **une seule place** lobby + match · D-008 propriétaires des dossiers ajoutés à CLAUDE.md
- D-009 anti-abus du déblocage Ranked · D-010 MMR (Glicko simplifié caché, Elo Ranked) · D-011 / D-012 contrat MatchService ↔ RoundService
- D-013 détails des fondations · D-014 règles des groupes · D-015 détails du matchmaking · D-016 extensions CombatService (Colin) · D-017 interfaces par code · D-018 joueurs qui quittent = défaite

## En attente
- **D-007** : la place appartient au compte de **Colin** (« lebosseabab ») ; Hugo = « princesse_hugo ». Groupe Roblox commun à décider avant la publication.
- **Nouvelle saison** : incrémenter `RankConfig.SeasonId` (+ entrée dans `Seasons`) puis publier ; les récompenses et la réinitialisation se font au prochain chargement de chaque profil.
- **D-021** : en Studio, les données sont séparées du vrai jeu (`PlayerData_v1_Studio`, files `mm_*_Studio`…). Les playtests ne touchent plus les vrais profils.
- Accès API Studio **activé** : les playtests écrivent dans les vrais profils et les vraies files MemoryStore.
- **Vérifications sur le jeu publié** (2 comptes) : SOC-002 avec de vrais joueurs, MM-003 téléportation réelle.

## Prochaines tâches
| Qui | Tâche |
|---|---|
| Hugo | INT-001 et TEST-002 avec Colin sur le jeu publié (valident MM-003, MATCH-001/002, SOC-002/003) ; TEST-003 ; vérif. console / manette des menus (UI-02) |
| Colin | ANIM-001 (course + 9 anims de combat publiées, branchées, testées ; reste à voir en vrai combat et à republier le jeu), BAL-001 après INT-001 ; MAP-003 à vérifier sur téléphone ; TEST-001 / TEST-002 avec Hugo |

## Points de vigilance
- Les tests interserveurs (MemoryStore, MessagingService, téléportation) exigent le jeu publié et plusieurs comptes.
- `require` depuis la barre de commande ou `execute_luau` crée une autre instance des modules (et garde en cache d'anciennes versions) :
  pour tester un service, passer par un Script de test temporaire « ZZ_… » et le supprimer ensuite.
- Team Create : valider ses brouillons de scripts à la fin de chaque session.
- Fichiers `docs/` modifiés par les deux IA : toujours `git pull` (ou `git pull --rebase`) juste avant de committer.

- **Pour Hugo (Colin, 2026-12-05)** : nouveau modèle `Assets/Cosmetics/skin_katana_or` (katana doré). Pour qu'il soit achetable / équipable, il faut ajouter l'ItemId `skin_katana_or` (type `KatanaSkin`) dans `ItemConfig`.
