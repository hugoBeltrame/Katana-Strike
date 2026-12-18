# DECISIONS — Katana Strike

> Historique des décisions techniques. Une décision « Proposée » doit être validée par Hugo (et Colin si elle touche au combat)
> avant d'être appliquée. Format : ID, date, statut, contexte, décision, conséquences.

## D-070 — Tenues Fondateur (une par classe) et titre « Fondateur » (FOND-002)
- **Date** : 2026-12-17 · **Statut** : Acceptée (Colin, « feu vert » au plan) · IA de Colin
- **4 tenues** rareté Fondateur, au-dessus de Divin : Shōgun Fondateur (Katana, o-yoroi laqué noir, casque à kuwagata d'or,
  visage visible, jinbaori impérial), Ombre du Fondateur (Shuriken, shinobi de nuit, capuche **sans masque**, plastron or,
  écharpe rouge, kunaïs d'or, lames de poignet), Impératrice du Fondateur (Éventail, kimono de cour, manches furisode,
  grand éventail impérial ouvert dans le dos), Prêtre-dragon du Fondateur (Sarbacane, robe, cornes de dragon, chapelet
  jade et or, carquois). Commun aux 4 : auréole or + rouge lumineux, blason du Fondateur dans le dos, palette noir / or /
  rouge impérial. Faites dans Blender (`assets/tenues/blender/outfits_fondateur.py`, construites en direct dans la scène
  ouverte de Colin par `live_fondateur_tenues.py`), exportées par le kit des tenues (D-048), importées dans
  `Assets/Costumes/<ItemId>` par `MapTools/OutfitImporter` (IDs d'assets dans `assets/tenues/export/asset_ids.json`).
- **Titre** `title_fondateur` (type Title, rareté Fondateur). Style dans `OverheadConfig.TitleTag.Rarity.Fondateur` :
  contour épais (3), étoiles « ★ » (le « ✦ » n'existe pas dans la police Gotham), dégradé propre au titre (rouge → or →
  or pâle → or → rouge). `OverheadController` accepte désormais un champ facultatif `Gradient` dans le style d'une rareté
  (sinon `RarityGradients[rareté]` comme avant).
- **Obtention** : uniquement par le code **FONDATEUR** existant (`CodeConfig`, aucun nouveau système) : il donne maintenant
  les 4 skins (D-069) + les 4 tenues + le titre. Tous `exclusive = true`, `price = nil`, pas de `productId` : jamais en
  caisse, jamais en vente (`ShopService.Purchase` → « pas en vente »), non recyclables, non échangeables (règle existante
  des tenues sans prix ni produit). Le marchand Kimono (`OutfitShopController`) n'affiche une tenue exclusive que si le
  joueur la possède déjà (pour l'équiper).
- **Code FONDATEURTENUES** (ajout du 2026-12-18, demande de Colin) : pour ceux qui avaient déjà utilisé FONDATEUR avant
  l'ajout des tenues : donne seulement les 4 tenues + le titre (une fois par joueur, même règles d'exclusivité).
- **Attention** : un joueur qui a déjà utilisé le code ne reçoit pas les nouveaux objets (code une fois par joueur).
  Jeu pas encore publié : seul le profil Studio de Colin l'avait utilisé ; pendant le test on a retiré `redeemedCodes.FONDATEUR`
  de ce profil puis réutilisé le code (il possède donc tout, tenues et titre équipés).

## D-069 — Skins Fondateur (un par classe), code FONDATEUR (FOND-001)
- **Date** : 2026-12-17 · **Statut** : Acceptée (Colin, propriétaire du jeu, « feu vert » au plan) · IA de Colin
- **4 skins** (un par classe, choix de Colin sur la carte de décision) : Tenka, la lame du Fondateur (katana),
  Sceau du Fondateur (shuriken), Éventail impérial du Fondateur, Souffle du Fondateur (sarbacane). Faits dans Blender
  (`assets/arsenal/blender/weapons_fondateur.py`, construits en direct dans la scène Blender ouverte de Colin par le module MCP
  Blender, `live_fondateur.py`), 6 000 à 12 000 triangles, noir laqué / or royal / rouge impérial Neon. Même chaîne que
  l'Arsenal (D-068) : Open Cloud (asset 117240317920265, inséré par `insert_asset` : `InsertService:LoadAsset` est maintenant
  refusé) → `WeaponImporter` → `Assets/Cosmetics/<ItemId>`.
- **Rareté `Fondateur`** (`ItemConfig.RarityOrder`, au sommet, couleur or, dégradé rouge → or → noir) ; `exclusive = true` :
  jamais en caisse (absent de `CrateConfig`, `register.py` refuse), jamais en vente, non recyclable, jamais donné aux bots.
- **Obtention** : uniquement le code `FONDATEUR` (`CodeConfig.Codes`, système existant D-029 : serveur, une fois par joueur,
  `redeemedCodes`), qui donne les 4 skins. Aura propre (`SkinFxController`, `RARITY_FX.Fondateur`, or et rouge).
- **Hugo, à relire** : `ItemConfig` (4 lignes + couleur / dégradé / ordre), `CodeConfig` (1 code). Copies : `ServerStorage/_Backup_FOND001`.

## D-068 — Arsenal : 96 armes Blender (4 par rareté × 6 raretés × 4 classes), Divin en Robux (ARSENAL-001)
- **Date** : 2026-12-12 · **Statut** : Acceptée (Colin, propriétaire du jeu) · IA de Colin · **Hugo, à relire**
- **Autorisation** : Colin autorise l'IA de Colin à modifier les dossiers de Hugo pour ce chantier (`ItemConfig`, caisses,
  boutique, inventaire), à condition que **tout** soit dans GitHub. Originaux copiés dans `ServerStorage/_Backup_ARSENAL`.
- **Livraison par vagues** (une rareté × 4 classes = 16 armes, test + commit à chaque vague) : Commun, Rare, Épique,
  Légendaire, Mythique, puis Divin (399 R$ chacune, Developer Products, **jamais** en caisse, comme D-048).
- **Cosmétiques uniquement** : la règle d'`ItemConfig` (« un cosmétique ne change JAMAIS une valeur de combat ») est
  gardée. Les stats par arme / le multiplicateur Divin demandés n'ont pas été tranchés par Colin : rien n'est fait tant qu'il
  ne décide pas (jeu classé : un bonus payant fausserait le Ranked). Le « plus » des raretés hautes est visuel.
- **Chaîne** : `assets/arsenal/blender` (Blender 5.3 en ligne de commande, une fonction par arme) → FBX + manifeste JSON →
  envoi Open Cloud (Model, compte de Colin, `export/asset_ids.json`) → `InsertService:LoadAsset` → `ServerStorage/MapTools/
  WeaponImporter` (taille, centre, couleur, matière repris du manifeste ; géométrie retournée de 180° ; Handle invisible
  orientée comme l'arme de base de la classe ; `handleRotY` = 180 pour les armes allongées du Ninja) → `Assets/Cosmetics/<ItemId>`.
- **Divin (Robux)** : onglet « Divin » dans la boutique (`ShopController`), `ShopService.CheckRobuxWeapon` + remote
  `Progression/RequestWeaponRobux`, puis `PromptProductPurchase` ; accordé dans l'unique `ProcessReceipt` (D-048) par
  `ItemConfig.ItemForProduct`. `productId = 0` = « Bientôt » (achat refusé proprement). Auras par rareté
  (`SkinFxController`, attribut `Arsenal` du modèle).
- **Données** : `assets/arsenal/tools/register.py` ajoute les armes non Divin aux caisses du Ronin et de leur classe
  (`assets/caisses/config/crate_config.json` → calibrate / simulate / gen_luau → `CrateConfig`) et écrit le bloc
  `ItemConfig` (entre les repères « ARSENAL-001 début / fin », attribut `arsenal = true`). Taux par rareté inchangés.

## D-067 — Rééquilibrage des classes et nouvelles compétences (BAL-002)
- **Date** : 2026-12-17 · **Statut** : Acceptée (demande de Hugo ; fichiers de combat de Colin modifiés avec l'accord de Hugo)
- `CombatConfig.ClassBalance` : `DamageTaken.Katana = 0.9` (tous les dégâts reçus, tête et poison compris, joueurs et bots) ; `MirrorParryStun = 2` (Katana paré par un Katana : 2 s au lieu de 1 s).
- Sarbacane : tête 105 (tue toute classe à 100 PV, le Katana garde 5,5 PV) ; **pas de poison après une tête**. Course et glissade autorisées pendant l'état `Reloading` (`MovementService`).
- Ninja : shuriken 18 / 32, triple 13 / 24, invisibilité 6,5 s à 0,88 de transparence ; nouvelle capacité **`Smoke`** (touche G / croix haut) : nuage 2,5 s, `MovementService.SetSpeedBoost` ×1,3 pendant 7 s, recharge 25 s.
- Éventail : nouvelle capacité **`MistDash`** (touche R / X) : dash serveur de 18 studs en 0,28 s, recharge 6 s, état `Dashing` (autorisé par `StateService` aux classes qui ont `Dash` ou `MistDash`) — exception voulue par Hugo à « dash réservé au Katana ».
- Effets : `Combat/MistFxController` (brume, fumée) ; HUD : cases « Brume » (霧) et « Fumigène » (煙), barre bleue du bonus de vitesse.

## D-066 — Grosse mise à jour UI / gameplay / cartes (UI-101, GP-001, MAP-020)
- **Date** : 2026-12-17 · **Statut** : Acceptée (demande de Hugo ; dossiers de Colin modifiés avec l'accord de Hugo)
- **UI** : tout l'affichage de match suit le style du menu UI-100. `RoundEvent` porte en plus `endsAt` (fin de manche, heure serveur) et `roundsToWin` (affichage). Catégorie « Packs » : `EconomyConfig.Packs` (4 packs, achat unique par compte, `data.economy.packs[id]`), produit Robux `pack:<id>` dans `RequestEconomyProduct`. Les 3 nouveaux packs ont `ProductId = 0` (« Bientôt ») tant que les Developer Products n'existent pas.
- **Gel du décompte** : attribut `KS_Frozen` sur les combattants pendant le décompte (vitesse / saut à 0, racine ancrée, déplacements spéciaux refusés par `MovementService`).
- **Glissade** : `MovementService.SlideFollow` remplace `Displace` pour la glissade (suit le sol, pente, glace : `CombatConfig.Movement.SlideFollow`).
- **Éventail** : un skin n'est articulé que si ses pièces ont `FanBase` / `FanAngle` (base, Plumes du corbeau) ; les autres restent tels quels.
- **Cartes** : `MapTools/FightMapKit` v2 (6 cartes, +20 %, plan dans `docs/LEVEL_DESIGN.md`), nouveaux kits Blender `ArenaKit/Snow` et `ArenaKit/Volcano` (`blender/arena4_ks.py`, modèle 129538027605922). `workspace.KS_ActiveMap` (posé par `RoundService`) pilote l'ambiance client (`UI/MapAmbienceController`). Au début du décompte, la caméra est tournée vers le centre de la carte (`RoundFxController`).

## D-065 — Bots de combat quand un joueur ne trouve personne (BOT-001)
- **Date** : 2026-12-16 · **Statut** : Acceptée (demande de Hugo) · IA de Hugo (dossiers de Colin modifiés avec l'accord donné par Hugo)
- **Quand** : un groupe qui cherche en **Unranked** depuis `BotConfig.FillAfterSec` (25 s) sans adversaire part en match
  avec des bots (`MatchmakingService.startBotMatch` : ticket réservé, `MatchSpec.bots` = alliés pour compléter son équipe
  + adversaires, puis chemin normal : serveur réservé et téléportation, ou match local dans Studio). **Jamais en Ranked.**
  Résultats : XP et pièces normaux, mais **ni MMR caché ni victoire de déblocage du Ranked** (`BotConfig.AffectsMMR`).
- **Bot** = personnage R15 dans `workspace.KS_Bots` (attributs `KS_BotId` < 0, `KS_DisplayName`, `ClassId`, `TeamId`),
  habillé par `CosmeticService.ApplyEquipped` (costume ou tenue, skin d'arme tiré au hasard parmi les skins des caisses),
  pseudo crédible généré (syllabes + nombres), animations R15 serveur + gestes de combat dessinés par les clients via
  les mêmes événements que les joueurs (`userId` = `KS_BotId`). Classes jouées : Katana, Shuriken, Sarbacane
  (l'Éventail pas encore).
- **IA** (`Combat/BotService`, réglages `Shared/Config/BotConfig`) : mêmes valeurs de combat que les joueurs ; vision
  (portée, champ de vision, ligne de vue, camouflage), ouïe, mémoire courte, **temps de réaction** 0,3-0,75 s, **visée
  imparfaite** (2-7,5° d'erreur, anticipation partielle, moins précis en bougeant), rafales puis repositionnement, pas de
  côté, sauts, esquives, parades (Katana), projection, repli blessé vers les alliés, chemins (`PathfindingService`) et
  patrouille vers le centre / les abris / le côté adverse. Niveau tiré entre 0,32 et 0,62 par bot.
- **Branchements** : les capacités des joueurs touchent les bots via un adaptateur des cibles d'entraînement
  (`BotService.WrapTraining`, posé dans `AbilityService`) ; bot → joueur par `DamageService.ApplyDamage` (attaquant nil,
  `info.bot`) ; `RoundService` (entrées `bot`, apparition, mort, santé d'équipe, test Studio solo = 2v2 contre bots sur
  une vraie carte, attribut `KS_StudioTestMap`) ; fil des éliminations, écran de mort, tableau des scores (stats des bots),
  barils, écran d'avant-match (les bots attendent avec le joueur), vote de carte (les bots votent).
- **Clients** : `Shared/Util/Combatants` (bots vus comme des joueurs : `ByUserId`, `All`) utilisé par VFX, BodyMotion,
  Sound, FanRig, Cloth, WeaponSkinAnimator, BloodFx, SkinFx, EquippedEffect, TeamHud (portrait = vraie tête du bot),
  Spectate (on peut regarder un allié bot), Lineup.
- **Correctifs trouvés en testant** : propriétaire réseau des bots forcé au serveur (sinon le joueur proche le prenait et
  les bots ne marchaient plus) ; `TrainingService` ne retire plus le statut de combattant d'un joueur que le match vient
  de faire réapparaître ; `FightMapKit` : le mur placé au milieu de la sortie des spawns (kit tourné dans le mauvais sens)
  est retiré des 4 cartes.

## D-064 — FIX-14 : surbrillance et spectateur réparés, code BETATEST25, bordure ronde du lobby, cartes de combat refaites
- **Date** : 2026-12-15 · **Statut** : Acceptée (demande de Hugo) · IA de Hugo (dossiers de Colin avec son accord donné par Hugo)
- **Surbrillance des alliés** : vraie cause trouvée dans `UI/TeamHudController` : `plateFor` appelait `make` alors que la
  fonction locale était déclarée plus bas dans le fichier (donc nil à cet endroit) : erreur à chaque image dès qu'un allié
  était vivant, ni panneau ni Highlight. `make` est maintenant déclarée avant. Corps en ragdoll (`KS_Corpse`) exclus.
- **Spectateur** : vraie cause = le script « Health » que Roblox ajoute à chaque personnage fait remonter les PV de 1 %/s,
  même à 0 ; en match l'état Dead est coupé (FIX-11), donc le mort repassait à ~1 PV au bout d'une seconde et
  `UI/SpectateController` s'arrêtait aussitôt. Nouveau `StarterPlayer/StarterCharacterScripts/Health` vide (remplace celui
  de Roblox ; les PV qui comptent sont dans `DamageService`). En plus, `SpectateController` et `FirstPersonController`
  considèrent l'attribut `KS_Corpse` comme mort. Vérifié en Studio : PV restent à 0 après 3 s. Test à plusieurs : Hugo.
- **Code `BETATEST25`** (`CodeConfig`) : titre `title_betatesteur` « Bêta-testeur » + 4 skins « Prototype β »
  (`skin_katana_beta`, `skin_shuriken_beta`, `skin_fan_beta`, `skin_blowgun_beta`, modèles `blender/beta_skins_ks.py`,
  asset 72200486990957, effets dans `SkinFxController`). Nouvelle rareté **Exclusif** (`ItemConfig.RarityOrder`, couleur
  cyan, dégradé cyan → violet) : jamais en caisse, jamais en vente, non recyclable (`exclusive = true`).
- **Lobby** : `Workspace/KS_Limites` : les 4 murs du carré (rangés dans `ServerStorage/_Backup_FIX14/KS_Limites_carre`)
  remplacés par un cercle de 96 murs invisibles (`KS_Limites/Cercle`, centre (0, 0), rayon 420) qui suit la côte de l'île :
  plus d'accès aux montagnes. Le plafond reste.
- **Cartes de combat** (`ServerStorage/Maps` Foret, Village, Entrainement, Port ; anciennes dans `_Backup_FIX14/Maps_avant`) :
  reconstruites par le nouvel outil `ServerStorage/MapTools/FightMapKit` sur un plan commun inspiré des cartes
  compétitives (Rivals, Call of Duty, Gears of War) : arène 124 × 176, **3 couloirs** séparés par des bâtiments percés de
  passages, **centre surélevé** (plateau, rampes côté équipes, marches latérales, murets), une tour par camp, abris
  utilisables dans les deux sens, spawns protégés, **symétrie centrale parfaite** (même carte pour les deux équipes).
  Chaque couloir a une moitié « longue portée » et une moitié « corps à corps ». 6 barils explosifs et 26 à 36 objets
  destructibles par carte. Thèmes propres (forêt : cèdres, ruisseaux et passerelles ; village : maisons à portes shoji,
  place du puits ; entraînement : hangars, estrade du taiko, mannequins ; port : pontons, bassins, barques). Aperçus du
  vote refaits (`MapConfig`). Vérifié : aucun spawn bloqué. Reconstruire une carte :
  `require(ServerStorage.MapTools.FightMapKit)` → `K.Finish(K.Build("Village"), "Village")`.

## D-063 — Corrections FIX-10 : classe respectée, mort, menus, clans et modes retirés, défi 1v1
- **Date** : 2026-12-13 · **Statut** : Acceptée (demande de Hugo) · IA de Hugo. **À relire par Colin** (fichiers de Colin touchés, voir HANDOFF).
- Plus d'événement du week-end ni de classe imposée : chaque joueur joue la classe choisie.
- À la mort, le corps tombe en ragdoll (serveur), sans collision avec les vivants ; caméra sur un allié vivant, sinon au-dessus du corps.
- Retirés : page Modes, duel en chaîne et son arène, tutoriel, **clans** (données gardées mais plus lues ; remplace la partie clans de D-062).
- Menus : Boutique = offre du jour, pack de départ, caisses, skins, titres, effets ; « Passe de combat » = passe + quêtes.
- Défi 1v1 entre amis présents sur le même serveur, par le chemin de la partie privée (aucune récompense ni MMR).

## D-062 — Social lot 8 : profil enrichi, emotes, clans V1 (AM-08)
- **Date** : 2026-12-13 · **Statut** : Acceptée (demande de Colin) · IA de Colin. **À relire par Hugo** (ItemConfig, MatchService, ProfileSyncService, FriendService, SocialController, ProfileController, MainMenuController).
- **Profil** : 10 derniers matchs gardés dans le profil (`matchHistory`, écrit dans la même mise à jour que les statistiques), meilleur rang de saison calculé
  (rang max de la saison en cours et de `season.history`), skin équipé de la classe favorite, clan. Visible sur « Mon profil » et sur le profil d'un ami.
- **Emotes** : nouveau type d'objet `Emote` (gratuites : Salut, Défi ; à gagner : Applaudir, Rire, Danse du vainqueur via l'offre du jour et le passe premium).
  Animations R15 par défaut de Roblox (pas d'upload). Le serveur vérifie et joue l'animation ; interdit pendant un combat de match ou un duel. Touche B (roue).
- **Clans V1** : création payante (2 000 pièces), tag unique 2 à 4 lettres / chiffres, nom filtré par Roblox (TextService), 20 membres max, clan ouvert (on rejoint avec le tag).
  Fiches dans un DataStore à part (`KS_Clans`, UpdateAsync) — exception assumée au « seul DataService » comme `KS_Reports` / `KS_Balance` : ce ne sont pas des profils.
  Classement = victoires en match des membres. Pas encore : exclure un membre, inviter, renommer, chat de clan.

## D-061 — Modes lot 7 : partie privée, duel en chaîne, événement du week-end, tutoriel (AM-07)
- **Date** : 2026-12-13 · **Statut** : Acceptée (demande de Colin) · IA de Colin. **À relire par Hugo** (MatchmakingService, MatchService, QuestService, MainMenuController).
- **Partie privée** : lancée par le chef d'un groupe (2 à 6 joueurs), carte et manches gagnantes au choix, équipes alternées. Même chemin qu'un match trouvé
  (ReserveServer, fiches MemoryStore, téléportation avec le seul matchId) mais `mode = "Private"` : **aucun** effet sur le profil (stats, MMR, Ranked, XP, pièces, quêtes)
  pour éviter qu'on « farme » entre amis. En Studio, le match se joue sur le serveur de test (comme D-033).
- **Duel en chaîne** : nouvelle arène au lobby (`Workspace/KS_DuelArena`, au nord du dojo d'entraînement), file d'attente, le gagnant reste champion.
  Exception à D-056 : le PvP est permis entre les 2 duellistes **et seulement pendant leur combat** (`DuelService.AreOpponents` dans `DamageService.CanDamage`).
  Défaite : élimination, sortie de l'arène, abandon, départ ; au bout de 90 s, le plus de PV gagne. Aucune récompense (série affichée seulement).
- **Événement** : samedi et dimanche (UTC), un événement par semaine à tour de rôle ; en Unranked, tout le monde joue la classe imposée (Ninja, Samouraï, Éventail, Sarbacane).
- **Tutoriel** : 6 étapes vérifiées par le client à partir de ce que le serveur envoie déjà ; le serveur note seulement « terminé » (pas de récompense, le client ne peut rien gagner).

## D-060 — Économie lot 6 : offre du jour, passe de saison, pack de démarrage (AM-06)
- **Date** : 2026-12-13 · **Statut** : Acceptée (demande de Colin) · IA de Colin dans les dossiers de Hugo. **À relire par Hugo** (ShopService, ProgressionService, MainMenuController).
- **Offre du jour** : 4 objets tirés par le serveur avec la graine « jour UTC » (même offre pour tous, change à minuit UTC), dont 1 promo -30 %
  de rareté Épique ou plus. Exception assumée à D-040 (pas de vente directe de skins) : seulement pour ces 4 objets du jour. Prix : `price` d'ItemConfig,
  sinon `EconomyConfig.DailyOffer.PriceByRarity`. Jamais Divin, tenues ou titres. Un achat par objet et par jour ; un objet déjà possédé devient un exemplaire en plus (DIVIN-001).
- **Passe de saison** : 20 paliers de 500 XP, saison = `RankConfig.SeasonId` (changer de saison remet le passe à zéro). Toute l'XP de `ProgressionService.AddXP`
  remplit aussi le passe, dans la même mise à jour. Récompenses gratuites pour tous, premium si le passe est acheté (Developer Product, une saison).
- **Pack de démarrage** : Developer Product, un seul par compte, jusqu'au niveau 10 : 2 500 pièces, 4 objets, 2 caisses.
- **Robux** : un seul `ProcessReceipt` (ShopService) ; les produits du lot 6 sont reconnus par leur ID dans `EconomyConfig` avant `ItemConfig.ItemForProduct`.
  Tant que l'ID vaut 0, le bouton affiche « Bientôt » et le serveur refuse.

## D-059 — Assistances et tableau des scores (UI-027)
- **Décision** : une assistance revient à tout joueur, autre que le tueur et la victime, qui a infligé à la victime au moins 30 % de ses PV max pendant sa vie en cours (`CombatConfig.Assist.DamageShare`). Compté par `DamageService` (serveur), affiché dans le fil des éliminations et dans le tableau TAB. KD = K / max(1, M) (UI-028, remplace le KDA).
- Le tableau des scores n'existe qu'en match (joueurs du match seulement, `Competitive/GetScoreboard`) ; la liste des joueurs Roblox est masquée pendant un match pour libérer TAB.
- Les invitations d'ami passent par un onglet **Mail** de Social.
- **Pourquoi** : demande de Hugo.

## D-058 — Amis du jeu et onglet Social (UI-024)
- **Décision** : les amis sont des amis *du jeu*, gardés dans le profil (`data.friends[tostring(userId)] = { name, level, since }`), indépendants des amis Roblox. Amitié réciproque : demande à un joueur présent sur le serveur, l'autre accepte, les deux profils sont écrits. Retirer un ami le retire des deux côtés (hors ligne : `DataService.QueuePatch`). Demandes en mémoire (60 s).
- Le menu principal regroupe Amis, Profil et Échange dans un onglet **Social** pour alléger la colonne. Le bouton Échange ajouté par `Combat/TradeController` est masqué dans la colonne (nom `Item_Trade` gardé) et ouvert depuis Social.
- Lobby seulement : point vert devant le pseudo des amis, membres du groupe en surbrillance à travers les murs (local, rien n'est répliqué).
- **Pourquoi** : demande de Hugo (menus moins chargés, amis visibles). Les amis Roblox restent utilisés pour les invitations entre serveurs (SOC-003).

## D-057 — Kill feed, barils, doublons gardés, recyclage (FX-003)
- **Date** : 2026-12-13 · **Statut** : Appliquée (demande de Hugo) · IA de Hugo. **Colin doit relire** (ses dossiers).
- `DamageService.Died` passe un 3e argument `info` (source, head…) : `Died:Fire(victim, killer?, info)`. Les anciens abonnés l'ignorent.
- Nouvelle source de dégâts `Explosion`. Dégâts du baril sur son auteur : `attacker = nil`, `env = true` (pas de kill sur soi-même).
- Barils = objets destructibles `Kind = "Barrel"`, `MaxHealth` = nombre de coups (`BarrelConfig.Hits`) : un coup vaut 1 quel que soit le dégât. `DestructibleService.Break(model, attacker?, from?)`.
- Doublon de caisse : gardé dans `inventory.copies` (avant : remboursé). Le profil public envoie `inventory.copies`.
- Recyclage serveur seulement (`Progression/Recycle`) : retire d'abord une copie, sinon l'objet (déséquipé). Peu de pièces, toujours bien moins qu'une caisse.
- Titres échangeables (D-055 les excluait) ; un objet `base = true` n'est ni échangeable ni recyclable.
- Fin de match : `LeaveMatch` accepté tant que le match est fini et que le joueur n'est pas déjà parti.

## D-056 — Lobby sans PvP, échange sans limite de distance (SAFE-001, TRADE-002)
- **Date** : 2026-12-13 · **Statut** : Acceptée (demande de Colin) · IA de Colin. **À lire par Hugo** (contrat RoundService v1.15).
- Un joueur ne peut blesser un autre joueur que si les deux font partie du match actif du serveur (`RoundService.IsInActiveMatch`).
  Le contrôle est à un seul endroit : `DamageService.CanDamage` (appelé par `ApplyDamage` et `ApplyPoison`). Le lobby (y compris le
  « combat partout » de D-030 et le mode test Studio de D-024) devient une zone sans dégâts entre joueurs ; les compétences restent
  utilisables sur le décor (koï, destructibles, mannequins). Dégât sans attaquant hors match : seulement si `info.env = true`.
  Réglages : `CombatConfig.PvP.LobbyAllowed` (futur mode duel) et `StudioLobbyAllowed` (tests), false par défaut.
- Échange : la demande ne demande plus d'être près du joueur (`TradeConfig.RequestDistance = 0`), car elle se fait depuis le menu.
  Les autres contrôles serveur restent (rate limit, cible, `tradeRequests`, pas en match).
- TRADE-003 (demande de Colin) : la demande d'échange se fait **uniquement** par le bouton « Échange » du menu principal.
  Plus d'invite « Échanger » (touche T) sur les joueurs ni de commande `/echange <nom>` (`TradeConfig.PlayerPrompt` / `ChatRequest` = false ;
  `/echanges on|off` reste). Le serveur ne dépend pas de l'invite (même Remote `TradeRequest`).
- Les UserId de test Studio sont négatifs : un Remote qui reçoit un UserId ne doit pas exiger > 0 (`Net.T.userId()` le fait).

## D-055 — Système d'échange (TRADE-001)
- **Date** : 2026-12-13 · **Statut** : Proposée (demande de Colin, appliquée) · IA de Colin. **Hugo doit valider** (données joueur, nouveaux champs).
- Code dans les dossiers de Colin (`Combat/TradeService`, `Combat/TradeController`, `Config/TradeConfig`, `Remotes/Combat/Trade*`) car `Net`
  (catégories) et `ServerMain` (ordre des dossiers) n'acceptent pas de nouveau dossier « Trade ». Si Hugo préfère un dossier à lui, il faut l'ajouter dans ces deux fichiers.
- Échangeables : skins d'armes, tenues achetables, effets. Non : costumes de classe, titres, caisses. Robux (objet avec `productId`) seulement contre Robux ;
  objets pièces contre objets pièces ou pièces. On peut donner son seul exemplaire (il est déséquipé).
- Données : retire d'abord un exemplaire de `inventory.copies`, sinon `owned[itemId] = nil` ; recevoir un objet déjà possédé = `copies += 1`.
  Nouveaux champs (absents = vides, pas de changement de version) : `data.tradeLog` (20 derniers : id, with, gave, got, coinsGave, coinsGot, t),
  `data.settings.tradeRequests` (false = plus de demandes). Attribut joueur `KS_TradeRequests`.
- Les deux profils sont modifiés l'un après l'autre sans pause ; si le second échoue, le premier est remis comme avant. Puis `ForceSave` des deux.
- Indice d'équité : prix en pièces, sinon prix Robux lu chez Roblox, sinon valeur par rareté (`TradeConfig.RarityValue`). Purement informatif.

## D-054 — Rachat d'objets possédés et Divin au forgeron (DIVIN-001)
- **Date** : 2026-12-13 · **Statut** : Proposée (demande de Colin, appliquée) · IA de Colin. **Hugo doit valider** (ses fichiers, données joueur).
- Un objet possédé (arme ou tenue) peut être racheté. Le premier achat met `inventory.owned[itemId] = true` (inchangé) ; chaque achat
  suivant fait `inventory.copies[itemId] += 1` (nombre d'exemplaires EN PLUS). Champ nouveau, absent = 0 : pas de changement de version.
  Prévu pour un futur système d'échange (pas encore fait). Les doublons de caisse restent remboursés en pièces (inchangé).
- Le client avertit toujours avant un rachat (`ShopController.ConfirmRebuy`). Le serveur décide (refus retirés dans `ShopService`).
- Le forgeron vend les armes Divin (Robux) dans sa vitrine, par `ShopController.BuyDivine` (même Remote `RequestWeaponRobux`).

## D-053 — Koï attaquables (KOI-002)
- **Date** : 2026-12-13 · **Statut** : Acceptée (demande de Colin) · IA de Colin. **À relire par Hugo** (pièces données hors match).
- Les koï passent par `DestructibleService` (pas de nouveau système de dégâts) : chaque koï a une cible serveur invisible
  (`Workspace/KS_Koi`, Kind `Koi`). `DestructibleService` gagne `HitEvent` (BindableEvent `(model, amount, attacker, broken)`),
  `Restore(model)` et une liste de types silencieux (pas de débris réseau pour `Koi`).
- Le serveur déplace la cible à 15 Hz ; le client calcule le même trajet (`Assets/Koi/KoiSwim`, heure serveur) : aucun Remote ajouté.
- Pièces : `Combat/KoiService` appelle seulement `DataService.Update` (API de Hugo), 5 pièces par koï, plafond 120 par minute
  et par joueur (`KoiConfig`). L'attaquant vient du serveur (DestructibleService), jamais du client.
- Les anciens koï de MAP-005 (`LobbyAmbienceController`, attribut `KoiPond`) ne sont plus posés dans les 4 bassins.

## D-052 — Titres au-dessus de la tête et écran d'avant-match (UI-023)
- **Date** : 2026-12-12 · **Statut** : Acceptée (demande de Hugo) · IA de Hugo
- **Titres** : même système (`OverheadService` / `OverheadController`, pas de doublon) ; le titre est dans un encart aux couleurs de
  `ItemConfig.RarityColors`, réglages dans `OverheadConfig.TitleTag`. En match, aucune étiquette sur les ennemis (inchangé).
- **Avant-match** : `MatchService` lance, après le vote de carte et avant `RoundService.StartMatch`, un écran de
  `GameConfig.Match.LineupSeconds` (10 s). Remote `Competitive/Lineup` (S→C). Le changement de classe réutilise
  `Progression/SelectClass` (ClassService refuse seulement pendant une manche). Le serveur habille le personnage
  (`CosmeticService.Apply`, attribut de personnage `KS_LineupClass`) ; le client montre une copie du personnage dans un ViewportFrame.
  À la fin, la classe choisie remplace `classId` dans la fiche du match. Contrats v1.12.

## D-051 — Noms au-dessus des joueurs, PNJ boutique, koï (OVH-001, NPC-001, KOI-001)
- **Date** : 2026-12-12 · **Statut** : Acceptée (demande de Colin) · IA de Colin. **À relire par Hugo** (utilise son API).
- **Noms** : les noms Roblox par défaut sont coupés (`Humanoid.DisplayDistanceType = None`) par `Combat/OverheadService`.
  Le titre équipé est répliqué par l'attribut joueur `KS_Title` (ItemId de type Title, ou nil). Aucun fichier de Hugo modifié :
  seule l'API publique d'`InventoryService` est appelée (`GetEquipped`, `EquippedChanged`).
- **En match** : ennemis sans nom ni titre ; alliés visibles. Si `UI/TeamHudController` affiche déjà `KS_Ally_<UserId>`, notre
  étiquette se cache pour ne pas doubler.
- **PNJ boutique** : un PNJ tagué `KS_WeaponShopNpc` ouvre `ShopController.Open("divin")` (API client existante de Hugo).
  Pas de nouveau Remote : l'achat passe toujours par `ShopService` (serveur).
- **Koï** : décor 100 % client (pièces locales dans `Workspace/KS_KoiLocal`), aucune réplication réseau.

## D-050 — Version téléphone et retour immédiat au lobby (UI-022)
- **Date** : 2026-12-12 · **Statut** : Acceptée (demande de Hugo) · IA de Hugo
- **Retour au lobby** : nouveau Remote `Competitive/LeaveMatch` (C→S, sans argument, 2/s). Le bouton CONTINUER de l'écran de fin
  (Espace, A, toucher) l'envoie : `MatchService` renvoie CE joueur au lobby tout de suite. Les joueurs qui n'ont rien touché
  partent toujours après `GameConfig.Match.ReturnToLobbyDelaySec`. Contrats v1.11.
- **Échelle des interfaces sur téléphone** : `UIKit` calcule l'échelle sur la zone utile du ScreenGui (sans la barre Roblox) avec
  une référence de 1100×560 pour les écrans de moins de 500 px de haut (avant 900×500, les menus débordaient en bas).
- **Tactile** : détection par `UserInputService.PreferredInput` (pas `TouchEnabled`). Les boutons de combat sont les cases du HUD
  de `CombatUIController` (disposées en arc à gauche du bouton de saut), plus de boutons `ContextActionService`. Course
  automatique quand le joystick dépasse `CombatConfig.Movement.AutoSprintStick` ; le serveur garde la main sur la vitesse (SetSprint).
- **Conséquences** : PC et manette inchangés. Colin relit les changements de `Combat/` (CombatUIController, InputController,
  ParkourController, CombatConfig).

## D-049 — Bras de la tenue en 1re personne, touche H pour masquer l'arme, les bras et la barre (OUTFIT-002)
- **Date** : 2026-12-12 · **Statut** : Acceptée (demande de Colin) · IA de Colin
- **Bras FPS** : `FirstPersonController` (pas de second système) habille les bras FPS avec les pièces `UpperArm` / `LowerArm` / `Hand`
  de la tenue équipée (`OutfitId` posé par `CosmeticService`), posées par `Shared/Util/CostumeFit` sur un bras R15 virtuel levé vers
  l'avant, à la taille du bras FPS (le haut du bras occupe `UpperArmShare` = 70 % du bras FPS pour que les manches se voient).
  Sous les pièces : bras nu couleur de peau. Pans de tissu (`Flow`, furisode) et pièces de plus de 1 stud non affichés en 1re personne
  (ils sortiraient du bras levé et cacheraient l'arme). Sans tenue : bras de classe d'origine. Refait à l'équipement, au respawn et au
  changement de classe. Réglages : `FirstPersonConfig.OutfitArms`. Prises d'armes inchangées (même longueur de bras, même main).
- **Touche de masquage** : `FirstPersonConfig.HideViewKeys` = H (manette : croix bas) bascule l'affichage de l'arme FPS, des bras FPS et
  de la barre de compétences (`CombatHUD/KS_Root/Abilities`) pour les captures et vidéos. Purement visuel côté client, l'arme reste
  utilisable ; état exposé par l'attribut joueur `KS_ViewHidden`. Rappel dans le HUD du lobby (« H : masquer arme et barre »).

## D-048 — Tenues complètes par classe, boutique du PNJ Kimono, rareté Divin en Robux (OUTFIT-001)
- **Date** : 2026-12-12 · **Statut** : Acceptée (Colin, propriétaire du jeu) · IA de Colin
- **Autorisation** : Colin a validé le plan et autorise l'IA de Colin à modifier aussi les dossiers de Hugo (`ItemConfig`,
  `ShopService`, `InventoryService`, `DataService`, `PlayerDataTypes`, `UI/*`) sans attendre Hugo. Originaux copiés dans
  `ServerStorage/_Backup_D048`. Numéro D-048 : D-045 à D-047 sont déjà pris par le chantier des caisses (branche des caisses).
- **Remplace D-040 pour ce cas** : la boutique du menu reste « caisses uniquement », mais les **tenues** (type `Outfit`) s'achètent
  directement au PNJ Kimono (`Maison_KIMONO`). « Achats en Robux » sort de la liste hors V1 (`PROJECT_OVERVIEW`).
- **Tenues** : 6 par classe (24), une par rareté Commun → Mythique (500 / 1000 / 2000 / 3500 / 6000 pièces) + rareté exclusive
  **Divin** (Robux uniquement, `productId` de Developer Product dans `ItemConfig`, 0 tant que Colin n'a pas créé les produits :
  achat refusé proprement). Divin n'est **jamais** dans une caisse. Couleur blanc nacré / or avec dégradé (`ItemConfig.RarityColors`,
  `RarityGradients`, une seule source pour les interfaces).
- **Équipement** : un emplacement par classe (`outfitKatana`, `outfitShuriken`, `outfitFan`, `outfitBlowgun`, `ItemConfig.SlotOf`).
  Sans tenue = costume de classe d'origine. `CosmeticService` pose la tenue de la classe jouée à la place du costume (même pose
  et même mise à l'échelle, logique déplacée dans `Shared/Util/CostumeFit`, partagée avec l'aperçu 3D), au spawn, au respawn, au
  changement de classe et quand l'équipement change (combat et lobby). Attribut `OutfitId` sur le personnage.
- **Modèles** : Blender (`assets/tenues/blender`), même format que les costumes de classe (pièces par partie R15, attributs
  `Part` / `Offset` / `Flow`), pièces rigides d'une même partie / couleur fusionnées ; rangés dans `Assets/Costumes/<ItemId>`.
- **Achats** : pièces = `Purchase` (prix lu dans `ItemConfig`, solde, possession, distance au PNJ, une seule mise à jour) ;
  Robux = `RequestOutfitRobux` (vérifie objet, possession, distance, ID ≠ 0) puis `PromptProductPurchase` côté client ; le serveur
  accorde dans **l'unique** `ProcessReceipt` (dans `ShopService`, désormais `RunOn = "Any"`), reçu idempotent (`PurchaseId` gardé
  dans `data.receipts`, 100 derniers) et profil sauvegardé avant `PurchaseGranted`.
- **Profil v4** : migration [3] ajoute `receipts`. Un serveur publié en v3 refusera ces profils : republier le jeu entier.
- **PNJ** : `Interieur/PNJ_Kimono` (rig R15 ancré derrière le Comptoir, tag `KS_OutfitShopNpc`), ProximityPrompt « Parcourir les
  tenues » / « Kimono », 10 studs, sans ligne de vue, appui immédiat ; réglages dans `Shared/Config/OutfitShopConfig`.

## D-047 — Menus sans saut ni attaque, titre au centre, effets portés par l'arme (CRATE-004)
- **Date** : 2026-12-12 · **Statut** : Appliquée à la demande de Colin (place v221) · `InventoryController` (Hugo) **à relire par Hugo**
- **Entrées** : Inventaire / Boutique visibles ou `KS_CrateReveal` présent → attribut joueur `KS_MenuNoInput` ; `InputController` ignore attaques et capacités, saut bloqué (ContextActionService prioritaire + Jumping désactivé localement), `ParkourController` ignore double saut, wall jump et vol plané.
- **Effets** : un effet équipé n'est plus posé sur la HumanoidRootPart quand une arme est portée ; `Combat/EquippedEffectController` (client) copie les émetteurs de l'effet (`EffectId`) sur l'arme 3e personne et l'arme FPS. Textures de particules faites dans Blender (`blender/effect_textures.py`), ids dans `luau/studio/CreateCrateCosmetics.luau`.
- **Ouverture** : effet montré sur l'arme équipée (`weaponItemId` passé par l'inventaire), émetteurs sur trajectoires Blender (`EffectShowcase`, unités = longueur de l'arme) ; titre en carte au centre de l'écran.
- Sources Studio : `assets/caisses/studio_export/crate004/` ; copies d'avant dans `ServerStorage/_Backup_CRATE004`.

## D-046 — Une caisse par sorte d'objet, pity par caisse, nouveaux titres et effets (CRATE-003)
- **Date** : 2026-12-11 · **Statut** : Appliquée à la demande de Colin (place v218), **à valider par Hugo** (ItemConfig, ShopController, AdminCommandService)
- **Contexte** : Colin veut une caisse par arme (Katana, Éventail, Sarbacane, Shuriken), une pour les titres et une pour les effets.
- **Décision** :
  - 7 caisses à 300 pièces : `crate_ronin` (toutes armes), `crate_katana`, `crate_eventail`, `crate_sarbacane`, `crate_shuriken`,
    `crate_titres`, `crate_effets`. Chaque caisse a sa couleur (`color`), sa sorte (`kind` = weapon / title / effect),
    son onglet (`shortName`) et **sa propre pity** (`pityGroup` = id de la caisse, compteurs non partagés).
  - 5 raretés depuis D-041 : Commun, Rare, Épique, Légendaire, Mythique. Pity Rare ajoutée (moyenne 2,2, garantie à la 4e).
    Taux affichés identiques pour les 7 caisses : 54,55 / 32,98 / 10,48 / 1,66 / 0,33 %. Garanties : Rare 4e, Épique 10e,
    Légendaire 72e, Mythique 420e.
  - Contenu : skins de chaque arme sauf l'Obsidienne (récompense du niveau 20) ; **15 nouveaux titres** (3 par rareté) et
    **9 nouveaux effets** de particules (2 par rareté, 1 en Mythique), non vendus à l'unité. Les titres et effets de niveau
    et de saison (Apprenti, Sensei, Foudre, Vétéran, Champion) restent exclusifs.
  - Ouverture : la caisse prend sa couleur ; un titre s'affiche en texte face caméra, un effet en orbe avec ses particules.
  - Admin : `/caisses <n> [caisse] [pseudo]`.
- **Conséquences** : copies Studio dans `assets/caisses/studio_export/` ; anciennes versions dans `ServerStorage/_Backup_CRATE003`.

## D-045 — Caisses de skins : taux, pity, ouverture animée dans Blender
- **Date** : 2026-12-06 · **Statut** : Appliquée à la demande de Colin (place v191), **à valider par Hugo** (profil v3, remotes, boutique, inventaire)
- **Contexte** : demande de Colin : acheter des caisses, les garder dans l'inventaire, les ouvrir, toujours obtenir un skin
  d'arme (katana, éventail, shuriken, sarbacane), Mythique ≈ 1 sur 300, animations d'ouverture faites dans Blender.
- **Décision (côté Colin, prête)** :
  - 4 raretés = celles des 16 skins COS-004 : `Rare` (Commun / Rare), `Epique`, `Legendaire`, `Mythique`. Une caisse
    `crate_ronin` contient les 16 skins (un par arme et par rareté).
  - Tirage : `p_T(n) = 1` si `n >= hardPity`, sinon `min(1, base + max(0, n - softStart) × softStep)`, un seul nombre
    aléatoire, `P(T ou mieux) = max(p_T, palier au-dessus)`. Moyennes visées : Mythique **300** (garanti au 420e),
    Légendaire ou mieux 50 (72e), Épique ou mieux 8 (10e). `base` calibrée par `tools/calibrate.py`, vérifié par
    simulation (4,5 M d'ouvertures). Taux affichés : 87,51 / 10,49 / 1,67 / 0,33 %.
  - Source des taux : `assets/caisses/config/crate_config.json` → `Shared/Config/CrateConfig` généré. Prix dans `ItemConfig`.
  - Animation : `assets/caisses/blender/` (bpy 5.3). Données cuites image par image → `Assets/VFX/CrateReveal/CrateAnimData`,
    jouées par `CrateReveal` dans une scène locale (pas d'animation à publier).
- **Proposé à Hugo** (`assets/caisses/hugo/PROPOSITION.md`) : `inventory.crates`, `crateState` dans le profil ;
  `Progression/CrateService` ; remotes `BuyCrate`, `OpenCrate`, `GetCrateOdds` ; achat et ouverture chacun dans un seul
  `DataService.Update` ; verrou + 1 s entre deux ouvertures ; doublon = pièces rendues ; taux affichés avant achat ;
  `PolicyService.ArePaidRandomItemsRestricted` respecté.
- **Conséquences** : contrat Progression à passer en v1.11 si Hugo accepte. Les 16 skins sont déjà dans `ItemConfig` (COS-005).
## D-044 — Animations liées au skin : gerbes d'effets synchronisées, traînées et lueur aux couleurs du skin
- **Date** : 2026-12-08 · **Statut** : Acceptée (demande de Hugo) · IA de Hugo
- **Effets synchronisés** : aux moments forts des inspections (lancer, rattrapage, grand mouvement de caméra, rotation rapide) et à
  l'impact des attaques, l'arme émet une gerbe de particules du skin (flammes pour Homura, pétales pour Lotus, etc.). Les clés
  reçoivent un champ `Burst` (posé automatiquement au chargement des chorégraphies et sur la clé d'impact des attaques stylées).
- **Traînées** : la traînée de lame prend les couleurs du skin ; elle s'allume aussi pendant les phases où l'arme vole en inspection.
- **Aura renforcée** pendant l'inspection (débit x3,5), remise à la normale ensuite.
- **Lueur discrète** ajoutée aux skins Communs et Rares (12 skins qui n'avaient pas d'aura), aux couleurs de leur matière.
- **Code** : `SkinFxController` (Colors, BurstOn, SetBoost, nouvelles entrées FX) et `FirstPersonController` (Burst, traînée colorée,
  boost). Aucun changement de timing de jeu. Testé en FPS : Homura, Lotus, Shirasaya, attaque ; aucune erreur. Place v212.

## D-043 — Inspections spectaculaires : l'arme vole, lévite, orbite (30 chorégraphies vérifiées en FPS)
- **Date** : 2026-12-07 · **Statut** : Acceptée (demande de Hugo) · IA de Hugo
- **Moteur** (`FirstPersonController`) : nouvelles clés F / FB / FS / FR = arme **libre** placée dans le repère de la caméra (centre de
  l'arme, poids par rapport à la main, rotation autour de son centre). Permet de lancer, faire léviter, graviter, passer d'une main à l'autre.
- **30 inspections** (`FirstPersonController/Choreo`) : 4 armes de base + 26 skins, de 3,5 à 6 s, toutes différentes et liées au thème
  (Katana de base lancé en l'air et rattrapé + chiburi ; Clair de lune en orbite ; Obsidienne qui s'écrase et lévite ; Oni arraché de la main
  et tournoyant ; Homura qui trace un huit enflammé ; Tenkū en orbite puis météore ; shuriken jonglé d'une main à l'autre ; Braise brûlante
  qui saute de main en main puis boomerang ; Fūma qui vrombit ; Lotus en feuille morte ; Éclipse rappelée par à-coups magnétiques ; éventail
  de base en boomerang ; Karasu qui bat des ailes ; Raijin frappé comme un tambour ; Fūjin en spirale ; sarbacane en moulinet ; Vipère qui
  ondule et mord ; Mukade qui rampe le long de l'écran…). Lisibilité : main droite baissée quand l'arme vole, distances minimales à la caméra.
- **Attaques / lancers / tirs** : geste d'accompagnement propre au skin APRÈS l'impact (visuel, interrompu par l'attaque suivante) ;
  les durées avant l'impact ne changent pas (cadence et hitbox identiques).
- **Vérification** : chaque inspection figée à un instant clé et regardée en vue FPS en Studio (Katana 10/10, Shuriken 8, Éventail 6,
  Sarbacane 6 : 25 captures, 5 corrigées : bras qui masquaient l'arme, shurikens trop petits).
- Animations procédurales (même système que tout le jeu), pas de fichier Blender.

## D-042 — Gestuelle unique par skin (inspections, frappes, lancers, tirs)
- **Date** : 2026-12-07 · **Statut** : Acceptée (demande de Hugo, carte blanche) · IA de Hugo
- **Inspections** : une chorégraphie écrite pour chacun des 24 skins (`FirstPersonController`, `ACTIONS.<Classe>.Inspect_<ItemId>`), selon son thème
  (Lotus tournoie au bout du doigt, Fūma vrombit, Oni frappe le sol, Tenkū flotte en orbite, Raijin frappe l'éventail comme un tambour, Vipère
  ondule et mord…). Garde-fou `safeArm` : les bras restent dans le cadre.
- **Attaques, lancers, tirs** (`SKIN_STYLE`) : la chorégraphie de base est transformée selon le caractère du skin (amplitude, angle de frappe,
  roulis du poignet, poussée, hauteur, secousse de caméra, courbes d'accélération). **Les durées des clés ne changent jamais** : l'impact reste
  calé sur la hitbox serveur, cadence et équilibrage identiques. Concerne Attack1-4, HeavySlash, Throw, ThrowTriple, Shoot (vue FPS).
- Les animations restent procédurales (même système que tout le jeu, pas de fichier Blender) ; la vue troisième personne garde les mouvements
  de corps communs.

## D-041 — Skins : bug Éventail / Sarbacane, rareté Commun, projectiles au skin, particules, inspections
- **Date** : 2026-12-07 · **Statut** : Acceptée (demande de Hugo, qui autorise son IA dans les dossiers de Colin pour ce chantier) · IA de Hugo · **à relire par Colin**
- **Bug corrigé** (`Combat/CosmeticService`) : seuls Katana et Shuriken avaient un emplacement de skin ; l'Éventail et la Sarbacane gardaient
  toujours l'arme de base. Les 4 classes sont maintenant gérées.
- **Rareté Commun** séparée de Rare (`CrateConfig`, rangs 1 à 5) ; 4 skins Communs sobres (`blender/common_skins_ks.py`) : Lame de fer brut,
  Shuriken de fer brut, Éventail de bois, Bambou simple (`Assets/Cosmetics/skin_*_tetsu|ita|take`, uniquement dans les caisses).
  Pity Rare (garanti au plus tard à la 4e caisse). Taux affichés recalculés par simulation de 300 000 ouvertures : Commun 50,57 %,
  Rare 36,93 %, Épique 10,49 %, Légendaire 1,67 %, Mythique 0,33 %. **Colin** : reporter ces valeurs dans `assets/caisses/config/crate_config.json`
  (`CrateConfig` est normalement généré). `CrateReveal` : la rareté Commun reprend la mise en scène Rare (texte et couleur propres).
- **Projectiles** (`Combat/VFXController`) : shurikens lancés et plantés = modèle du skin équipé du tireur ; fléchettes aux couleurs du skin
  de sarbacane (tige, plume, poison, traînée), en vol et plantées.
- **Particules** (`Combat/SkinFxController`) : aura sur l'arme des skins Épiques, Légendaires et Mythiques (braises d'Homura, étoiles de Tenkū,
  éclairs de Raijin, plumes noires de Karasu, pétales de Lotus…), en troisième personne et en vue FPS ; bouffée à chaque attaque ; gerbe aux
  couleurs du skin à l'impact (coups au corps à corps et projectiles), éclat de flammes + lumière pour Homura.
- **Inspections** : armes de base refaites (Katana : moulinet en deux tours puis chiburi ; Shuriken : jonglage puis roulé entre les doigts ;
  Sarbacane : moulinet de bâton puis mise en joue ; Éventail : tourbillons et fermeture sèche). Inspections propres aux 4 skins Communs
  (`ACTIONS.<Classe>.Inspect_<ItemId>`). Les 16 autres skins gardent leurs inspections propres de Colin (`Animations/WeaponSkins`).
- **Pas fait** : retravailler les 16 skins de Colin dans Blender (leurs fichiers sources ne sont pas sur le PC de Hugo).

## D-040 — Panneau des coéquipiers, boutique en caisses uniquement avec aperçus 3D, inventaire en 3D avec arme de base
- **Date** : 2026-12-07 · **Statut** : Acceptée (demande de Hugo) · IA de Hugo
- **Coéquipiers** (`UI/TeamHudController`) : pendant les manches, panneau au-dessus de la tête de chaque allié (icône + nom de classe, pseudo,
  barre de vie colorée et PV en chiffres, visible à travers les murs, 260 studs max). Construit par le client de chaque joueur pour ses seuls
  alliés et rangé dans son PlayerGui : rien n'est répliqué, un adversaire ne peut jamais le voir.
- **Boutique** (`UI/ShopController`, `Progression/ShopService`) : seules les caisses se vendent (le serveur refuse tout autre achat, le catalogue
  ne contient que les caisses ; les prix des skins dans ItemConfig ne servent plus). Page simplifiée : modèle 3D de la caisse qui tourne, prix,
  achat ×1 / ×5 / ×10, « Voir les skins » (tous les skins de la caisse en 3D, du plus rare au plus courant, « possédé » indiqué) et « Taux de drop »
  (uniquement le taux global par rareté, `CrateConfig.DisplayOdds`, + garanties de la pity).
- **Inventaire** (`UI/InventoryController`) : chaque skin en 3D avec cadre et badge de rareté, trié du plus rare au plus courant ; l'**arme de
  base** de chaque classe est toujours en premier (`Assets/Cosmetics/_Default<Classe>`) : « Équiper » retire le skin de l'emplacement.
  Caisses non ouvertes : aperçu 3D + bouton Ouvrir.
- **Aperçus 3D** : bibliothèque `UI/ViewportPreview` (cadrage automatique, armes couchées en diagonale, objets plats vus de face, rotation
  continue ou au survol).
- **Effets et titres** : plus en vente non plus (boutique = caisses uniquement) ; toujours donnés par les niveaux et les saisons.

## D-039 — Déplacements plus vifs, sang réaliste, bandeau des équipes, attaque lourde du Katana, projectiles plus rapides
- **Date** : 2026-12-07 · **Statut** : Acceptée (demande de Hugo) · IA de Hugo (chantier combat D-022) · **à relire par Colin** (MovementService, CombatService, Abilities/Katana, InputController, configs des classes)
- **Déplacements** (`CombatConfig.Movement`) : marche 16 -> 18, course 26 -> 30 ; glissade 16 studs en 0,6 s -> 28 studs en 0,75 s (recharge 1 s),
  avec lignes de vent à l'écran et champ de vision élargi pendant toute la glissade (`ParkourController`). **Accroupi** : même touche que la
  glissade (C / Ctrl gauche / R3) maintenue sans courir -> vitesse `CrouchSpeed` = 9 fixée par le serveur (`MovementService.SetCrouch`, remote
  `Combat/Crouch`), caméra abaissée, posture accroupie vue par tous (attribut `KS_Crouching`, `BodyMotionController`).
- **Katana** : coups normaux plus rapides (Windup 0,09, Recovery 0,14, Cooldown 0,4 ; dégâts 32 inchangés). **Attaque lourde chargée** : maintenir
  l'attaque -> coup normal puis charge (capacité `Charge`, état Attacking, joueur ralenti à 7, attribut `KS_Charging`) ; relâcher (`HeavySlash`)
  après 0,4 s frappe à 46-72 dégâts selon la charge (pleine à 1,1 s), portée 11,5, arc 120°, petit bond avant, recharge 1,1 s ; relâcher trop tôt
  annule ; à 2,2 s la frappe part seule. Événements `ChargeStart` / `HeavySlash` / `ChargeCancel`. Vue FPS et corps : poses procédurales (pas
  d'animation Blender nécessaire : toutes les animations du jeu sont procédurales).
- **Shuriken** : tir simple 0,28 -> 0,2 s, vitesse 260 -> 340 ; triple tir 0,65 -> 0,5 s, vitesse 230 -> 300 ; état après lancer 0,15 -> 0,1 s.
  **Sarbacane** : fléchette 420 -> 620 studs/s.
- **Sang** (`blender/blood2_ks.py`, `ScreenEffectsConfig`) : écran = 3 niveaux d'éclaboussures sur les bords (sous 80 %, 55 %, 30 % de vie),
  éclaboussure à chaque coup reçu (taille selon les dégâts) qui coule et s'efface, battement de cœur à basse vie (`DamageScreenController`).
  Personnages (vus par tous, `Combat/BloodFxController`) : taches de sang sur le corps, une de plus sous chaque seuil de vie ; gouttes au sol
  derrière un joueur blessé (< 60 %) qui bouge ; gouttes recyclées (70 au plus), effacées après 7 s.
- **Bandeau des équipes** (`UI/TeamHudController`) pendant les manches : ton équipe à gauche, adversaires à droite, avatar + icône de classe
  + barre de vie ; éliminé = portrait grisé, tête de mort, trait rouge (remis à zéro à chaque manche) ; score et manche au centre (le score de
  `CombatUIController` est masqué).

## D-038 — Centre d'entraînement enrichi (kit 3 Blender), murs du Village alignés, animation guerrière de l'écran de chargement
- **Date** : 2026-12-06 · **Statut** : Acceptée (demande de Hugo) · IA de Hugo
- **Kit 3 Blender** (`blender/arena3_ks.py` -> `ServerStorage/ArenaKit/Kit3`, modèle 127646838832440) : `Hangar` (ouvert devant, toit de tuiles,
  mur du fond en planches), `Makiwara` (mannequin d'entraînement), `Nobori` (bannière, couleur de l'étoffe `Cloth` modifiable),
  `Jinmaku` (rideau de camp avec emblèmes), `Brasero` (feu + lumière), `BottePaille`, `TenteCamp`.
- **Centre d'entraînement** : hangars refaits (le camp A apparaît dedans), bannières indigo côté A et cramoisies côté B, dojo de plein air
  (sol de sable, rideaux de camp, 6 mannequins, braseros, râtelier), zone de frappe au sud-ouest, tentes des deux camps, braseros, lanternes
  devant le QG, buissons et pins le long de la palissade.
- **Murs extérieurs** : les murs `StoneWall` du kit avaient une rotation interne de 15° (effet en dents de scie). Village : enceinte refaite en
  4 côtés droits et continus (8 segments par côté, dossier `Perimeter`) avec un pilier à chaque coin ; Port : murs remis droits.
- **Écran de chargement** (`LoadingScreenGui`) : le logo s'abat sur l'écran (choc, flash, tremblement, gerbe d'étincelles), puis en boucle un
  coup de sabre le fend en deux (les moitiés glissent puis se ressoudent) et un double battement de tambour fait pulser la lueur rouge ;
  braises qui montent en permanence, kanji 戦 (guerre) en filigrane.

## D-037 — Level design retravaillé, bordures naturelles, Centre d'entraînement remplace l'Entrepôt abandonné, logo officiel
- **Date** : 2026-12-06 · **Statut** : Acceptée (demande de Hugo) · IA de Hugo
- **Accès** : aucune entrée de bâtiment bloquée. `ArenaBuilder:clearDoors()` retire tout décor (hors portes cassables) posé devant une ouverture de porte.
- **Rivières naturelles** (`ArenaBuilder:stream()`, courbe Catmull-Rom : lit de galets, eau, berges en pierre) : elles longent ou contournent la carte
  au lieu de la couper en deux, avec ponts et gués. Forêt : ruisseau sinueux à l'est ; Village : ruisseau à l'ouest + mare + pont.
- **Bordures naturelles** : murs, falaises, rochers, bambous, palissades, clôtures. Les murs invisibles (`ArenaBuilder:limit()`, dossier `Bounds`)
  sont posés exactement sur ces décors (plus de mur invisible au milieu du vide), plafond invisible au-dessus.
- **Port d'Umibe agrandi** (~220 × 200) : beaucoup plus de terre (maisons ouvertes, marché, étals, caisses, champs, chemins, végétation, quais),
  crique au nord-est avec pontons et barques.
- **Entrepôt abandonné (« Urbex », `Ruine`) supprimé** (carte, kit `ArenaKit/Ruin`, sauvegarde, `MapConfig`). Remplacé par le
  **Centre d'entraînement** (`ServerStorage/Maps/Entrainement`, ~200 × 185, kanji 練, couleur orange) : palissade, hangars, stand de tir avec cibles,
  parcours d'obstacles avec 2 tours et passerelle, maison tactique aux portes cassables, camp nord avec dojo. Spawns asymétriques.
  `MapConfig.Order = { "Foret", "Village", "Entrainement", "Port" }`.
- **Logo officiel** : image `rbxassetid://100147825845712` (préparée par `blender/logo_ks.py` : blanc papier sur fond transparent), dans l'attribut
  `LogoImage` de `ReplicatedFirst/LoadingScreenGui` ; affiché sur l'écran de chargement et en haut du menu principal (`MainMenuController`).

## D-036 — Skins d'Éventail et de Sarbacane, 16 skins COS-004 en vente (COS-005)
- **Date** : 2026-12-06 · **Statut** : Acceptée (Hugo, demande de Colin) · systèmes de Hugo (`ItemConfig`, `InventoryService`, profil, menus)
- **Nouveaux types** `FanSkin` et `BlowgunSkin`, emplacements équipés `fanSkin` et `blowgunSkin` (`ItemConfig.Slots` ; `InventoryService.Equip`,
  `Unequip`, `GetEquipped` et le remote `Unequip` les acceptent ; profil : `inventory.equipped.fanSkin / blowgunSkin`, sans migration, champs optionnels).
- **Rareté** `Mythique` ajoutée (`RarityOrder`, couleur rouge dans Inventaire / Boutique). Noms de rareté accentués comme les autres objets (Épique, Légendaire).
- **16 skins en vente** (l'Éventail et la Sarbacane sont jouables depuis D-027) : Rare 500, Épique 1000, Légendaire 2000, Mythique 3500 pièces.
  Katana : Shirasaya de cerisier, Kiba de l'Oni, Homura la lame brisée, Tenkū la lame céleste ; Shuriken : Hira-shuriken d'argent, Fūma démoniaque,
  Lotus tournoyant, Éclipse noire ; Éventail : Tessen laqué, Aile du tengu corbeau, Roue du Raijin, Fūjin l'œil du typhon ; Sarbacane : Fukiya de
  bambou noble, Crochet de la vipère, Souffle de jade, Ōmukade le mille-pattes céleste.
- **Pour Colin** : brancher `SLOT_BY_CLASS` (Fan = `fanSkin`, Blowgun = `blowgunSkin`) dans `CosmeticService`.
## D-035 — Arènes refaites (intérieurs ouverts, verticalité, asymétrie), changement de côté à chaque manche, serveurs de match allégés, écran de chargement
- **Date** : 2026-12-06 · **Statut** : Acceptée (demande de Hugo) · IA de Hugo · **à relire par Colin** (RoundService : spawns)
- **Kit 2 Blender** (`blender/arena2_ks.py`, `ServerStorage/ArenaKit/Kit2`) : `OpenHouse1` (maison basse ouverte, 2 portes en façade, 1 à l'arrière,
  cloison intérieure, tatamis, toit praticable), `OpenHouse2` (étage + escalier intérieur + balcon), `Watchtower` (tour de guet, trappe + échelle),
  `Footbridge` / `FootbridgeLong` et `Barricade` (destructibles), `RockLedge(B)` (rochers à paliers). Ouvertures de porte = 4,6 × 7 studs :
  `ArenaBuilder:house()` y pose des `WoodDoor` / `Shoji` destructibles (casser = ouvrir un passage), `:tower()` (échelle grimpable), `:bridge()`.
- **4 arènes reconstruites** (~170 × 170) : plus aucun bâtiment fermé. Spawns non symétriques, chaque camp a son décor :
  Forêt (camp de chasseurs + tour au sud / sanctuaire au nord, falaise et bosquet dense à l'ouest, ruisseau à l'est, 2 affûts reliés par une passerelle) ;
  Village (rue marchande avec 2 maisons à étage reliées par une passerelle au sud / cour du puits fermée au nord, tour de guet, ruelles, barricades) ;
  Entrepôt (cour de chargement dehors au sud / bureaux sur 2 niveaux avec portes au nord, mezzanine à l'ouest, plancher effondré à l'est, passerelles cassables) ;
  Port (village sur la terre au sud / plate-forme sur pilotis avec entrepôt au nord, pontons et passerelles au centre, échelles pour sortir de l'eau).
- **Changement de côté** (`RoundService.spawnCFrame`) : manches impaires = spawns de son équipe, manches paires = spawns adverses.
- **Serveurs de match** (`Core/MatchWorldService`, rôle Match seulement) : au démarrage, tout le lobby est supprimé du Workspace (île, entraînement,
  décors, terrain vidé), ainsi que les kits et sauvegardes de ServerStorage ; salle d'attente (spawn) pendant le vote ; après le vote, seule la carte
  votée reste (`KeepOnlyMap`). `ReplicatedStorage.KS_MatchWorldReady` quand c'est prêt. En Studio (rôle Studio) : rien n'est supprimé.
- **Écran de chargement** (`ReplicatedFirst/LoadingScreenGui` + `LoadingScreen`) : style encre / rouge, logo au centre (**attribut `LogoImage`** du
  module = id de l'image du logo ; sans logo, titre calligraphié), ensō qui tourne, barre de progression, astuces. Au lancement et pendant les
  téléportations (`TeleportService:SetTeleportGui`, repris à l'arrivée) ; le serveur de match prévient avant le retour au lobby (`SearchState.toLobby`).

## D-034 — Vote de carte, 4 arènes Blender, objets destructibles, mise en scène des manches, écrans de fin
- **Date** : 2026-12-06 · **Statut** : Acceptée (demande de Hugo) · IA de Hugo (chantier combat D-022) · **à relire par Colin** (RoundService, capacités, CombatUI)
- **Vote de carte** (`Competitive/MapVoteService`, appelé par `MatchService` avant `RoundService.StartMatch`) : 15 s, chaque joueur du match vote
  (et peut changer d'avis), votes visibles en direct (avatars + pseudos sur chaque carte). Carte la plus votée ; égalité = tirage parmi
  les cartes en tête ; aucun vote = tirage. Tout le monde a voté = fin 3 s plus tard. Remotes `Competitive/MapVote` (S→C), `Competitive/CastVote` (C→S).
  Client : `UI/MapVoteController` (plein écran, aperçus = captures Studio envoyées en images). Réglages : `Shared/Config/MapConfig`.
- **4 arènes** (`ServerStorage/Maps/Foret`, `Village`, `Ruine`, `Port`, ~120 × 120 studs, murs invisibles, `SpawnA1..3` / `SpawnB1..3`) :
  Forêt de cèdres (collines, falaise, cèdres serrés, rochers, sanctuaire), Village de Hanazono (rue pavée, ruisseau, maisons, toits accessibles
  par échelles, cours intérieures), Entrepôt abandonné (2 niveaux, mezzanines, passerelle cassée, couloirs, gravats), Port d'Umibe (quais,
  pontons, barques, cabanes, eau jusqu'à la taille). Modèles faits dans Blender (`blender/arena_ks.py`, 37 modèles, une pièce par matériau
  comme les kits de Colin) dans `ServerStorage/ArenaKit/<Thème>` ; construction par code avec `ServerStorage/MapTools/ArenaBuilder`.
  Toutes les arènes sont au même endroit (centre 0, 150, 1500) : une seule est chargée à la fois. Dojo reste la carte de secours.
- **Objets destructibles** (`Combat/DestructibleService`, tag `KS_Destructible`, attributs `Kind` = Wood | Jar | Paper, `MaxHealth`) :
  caisses, jarres, shōji, portes en bois, barrières, tonneaux, paravents. Touchés par le sabre (arc), la projection, les shurikens, les
  fléchettes et l'onde de l'Éventail (`ctx.Destructibles` dans les capacités). Cassés = invisibles et traversables ; éclats, poussière et son
  chez chaque client (`Combat/DestructibleFxController`, remote `Combat/Destructible`). Tout est remis à neuf au début de chaque manche.
- **Manches** (`RoundService`) : fondu au noir avant chaque apparition (`RoundEvent.transition`), remise à neuf de la carte, puis décompte.
  Client `UI/RoundFxController` : « 3, 2, 1 » (kanji, ensō, taiko), « COMBAT ! » (choc de lames, tremblement), bannière de fin de manche,
  musique de combat dans le SoundGroup `KS_Musique` (réglage Musique des Paramètres). Le bandeau de `CombatUIController` est désactivé.
- **Fin de match** (`UI/MatchSummaryController`) : plein écran, grand kanji (勝 / 敗 / 引), score animé, manches une par une, statistiques
  (éliminations, morts, dégâts), récompenses, Ranked ou déblocage, sons victoire / défaite, compte à rebours du retour au lobby.
  `MatchSummary` contient en plus `rounds`, `stats`, `mapId`.
- **Sons** (`blender/sfx3_ks.py`) : atlas 3 `81662551782454` (taiko, choc, casses, vote, victoire, défaite, interface) et musique
  `103654470889584`. **À autoriser pour l'expérience** ; sinon sons de secours publics (tambour APM, casses Pro Sound Effects, musique APM).
- **Interface** : sons de survol / clic et petit rebond sur tous les boutons `UIKit`, `UIKit.Sound`, `UIKit.Pop` ; le HUD glisse en réapparaissant.

## D-033 — Matchmaking fiable à 2 joueurs, menu principal en hub, barre de file d'attente
- **Date** : 2026-12-06 · **Statut** : Acceptée (demande de Hugo) · systèmes de Hugo (matchmaking, menus) + 1 ligne dans `TrainingService` (Colin)
- **Bug du test à 2** : dans Studio, une partie trouvée n'était jamais lancée (la téléportation n'existe pas dans Studio : le serveur
  annonçait seulement « Match trouvé »). Maintenant `MatchService.StartLocalMatch(spec)` (Studio seulement) joue le match sur le serveur
  de test : attribut joueur `KS_InMatch`, `LobbyService` « InMatch », sortie de l'entraînement, `RoundService.StartMatch`, résultats
  appliqués comme en vrai (profils `_Studio`), puis réapparition au lobby. Test à 2 : Studio > Test > Serveur et clients (2 joueurs).
- **Tickets fantômes** : chaque ticket a un battement `seenAt` (toutes les 8 s, `GameConfig.Matchmaking.HeartbeatSec`). Un ticket sans
  battement depuis 30 s (`StaleTicketSec` : serveur arrêté, playtest coupé) est ignoré puis retiré : avant, il pouvait être apparié avec
  un vrai joueur, qui partait seul en match (annulé faute d'adversaire). Deux tickets d'un même joueur ne vont jamais dans le même match.
- **Téléportation** : un échec signalé après coup par Roblox (`TeleportInitFailed`) rend le joueur disponible et le prévient (avant :
  bloqué en « Téléportation »). Le verrou du serveur élu est rendu à l'arrêt.
- **`StartSearch(mode?, format?)`** : la carte cliquée dans le menu règle le mode et le format du groupe (`PartyService.Configure`,
  mêmes règles que `PartyAction`) puis lance la recherche. Sans argument : comme avant.
- **Menu principal (hub)** (`UI/MainMenuController`) : plein écran encre + flou, titre calligraphié, JOUER, INVENTAIRE, BOUTIQUE, PROFIL,
  CLASSEMENT, Paramètres, Fermer ; carte du joueur (niveau, pièces, rang, classe favorite, changer de classe). Chaque entrée ouvre sa page
  (glissement, en-tête kanji + titre, « Retour », Échap / Retour arrière / B). Entrée en cascade, survol (contour, zoom, trait de pinceau).
  Le bouton du HUD devient « Menu principal » [M] ; le HUD se cache quand le menu est ouvert.
- **Jouer = sélection des modes** (`UI/LobbyController`) : 6 cartes (Unranked / Ranked × 1v1 / 2v2 / 3v3) ; un clic lance la recherche.
  Ranked verrouillé (progression affichée), groupe trop grand, chef seulement. Groupe, invitations et classe restent sur la page.
- **Barre de file d'attente** (`UI/MatchmakingController`, `KS_QueueBar`) : en haut de l'écran dès que la recherche démarre (le menu se
  ferme) : mode, chrono en direct `00:00`, « Annuler » + touche X (manette : Select). États Trouvé / Téléportation / Match lancé.
- **Profil** : classe favorite = classe la plus jouée en match (`stats.classGames`, ajouté aux anciens profils par `reconcile`).

## D-032 — Nuit moins lumineuse, pluie plus rare, même météo partout, commandes admin d'ambiance
- **Date** : 2026-12-06 · **Statut** : Acceptée (demande de Colin) · combat / map (Colin) : `EnvironmentService`, `EnvironmentController`, `EnvironmentConfig`
- **Nuit** : ambiances de nuit plus sombres (luminosité 1,2 → 0,75, exposition 0,32 → 0,05, bloom 0,9 → 0,4, lumière bleutée de lune). Lanternes : `NightBoost` 1,8 → 0,6, portée × 0,8 (`RangeMul`), papier néon assombri (`NeonDim`). Lumières d'intérieur (`KS_Interior`) × 0,55 la nuit (`InteriorNight`), 1 le jour. Lune de sang moins éclatante.
- **Pluie** : tirage toutes les 300 s, chance 0,08 (environ 5 % du temps au lieu d'environ 23 %).
- **Même météo partout** : la salle d'entraînement du lobby n'est plus une « zone d'arène » (`EnvironmentConfig.Arena.IncludeTraining = false`) : même pluie, même nuit, même lune que le reste de la map. Les serveurs de match (`KS_Arena`) gardent la visibilité imposée.
- **Commandes admin** (chat, `TextChatCommand` créées par `EnvironmentService`) : `/heure 22` (ou `22:30`, `auto`), `/meteo pluie | clair | auto`, `/lune rouge | normale | auto`, `/env`. Admins : `EnvironmentConfig.Admin.UserIds` (Colin) + propriétaire du jeu ; tout le monde en test Studio. Le serveur vérifie l'admin, limite à 1 commande/s, valide les arguments.
  Le choix vaut pour **tous les serveurs** (MessagingService `ks_env_admin`) et pour ceux qui démarrent ensuite (MemoryStore, même nom), pendant 1 h (`OverrideSeconds`), puis retour au cycle normal partout au même instant. Réponse dans le chat via l'attribut joueur `KS_EnvMsg`.
- **Conséquence pour Hugo** : rien à changer. Pour être admin, ajouter ton UserId dans `EnvironmentConfig.Admin.UserIds`.

## D-031 — Couleurs de classe dans le menu K et le HUD, HUD plus petit, chiffres de dégâts par classe
- **Date** : 2026-12-06 · **Statut** : Acceptée (demande de Colin) · combat (Colin) + 3 lignes dans les menus de Hugo (accord D-029)
- **Menu K** : le cercle (enso) autour de chaque kanji prend l'accent de sa classe (`ClassPresentation.Accent` : Katana rouge, Ninja violet, Sarbacane vert, Éventail bleu). Le cercle de classe du `KS_Hud` aussi.
- **HUD** : `KS_Hud` et le HUD de combat (`CombatUIController`) réduits (`UIScale` 0,88). Nom de l'arme en bas à gauche retiré (`classText` caché).
- **Dégâts** : `DamagePop.Show` pose l'attribut `ClassId` (classe de l'attaquant) sur `KS_DamagePop`. `DamagePopController` prend police, couleurs et taille dans `TrainingDummyConfig.DamagePop.Classes` :
  Katana = Sarpanch Heavy, blanc → rouge ; Éventail = Kalam Bold, bleu ciel → bleu ; Sarbacane = Creepster, vert acide → vert (poison : vert toxique, contour violet) ; Ninja = Permanent Marker, lilas → violet. Le K.O. garde la couleur de la classe. Sans classe : couleurs d'avant.

## D-030 — Souris libre dans les menus, compétences partout dans le lobby, classe K à l'entraînement, ragdoll des mannequins
- **Date** : 2026-12-06 · **Statut** : Acceptée (demande de Colin) · combat (Colin) + 2 lignes dans les menus de Hugo (accord D-029)
- **Souris** : nouveau `Combat/MenuMouseController` (client, Priority 46). Un menu est ouvert quand un bouton `Modal` est affiché
  (ScreenGui active, tous les parents visibles). Menu ouvert : `MouseBehavior.Default` + curseur visible, appliqué après la caméra
  à chaque image. Plus aucun menu : retour au verrouillage au centre, curseur caché en 1re personne (le réticule le remplace).
  Avant, la souris était bien libérée par le Modal, mais le curseur restait caché par `CrosshairController`. Tout nouveau menu doit avoir un bouton Modal.
- **Compétences partout** : `CombatConfig.Training.CombatEverywhere = true`. Sur le serveur lobby, tout joueur qui a une classe
  (attribut `LobbyClass`, menu K) devient combattant de l'équipe `Training` partout (plus seulement dans une salle). Pas de PvP au lobby
  (même équipe), les mannequins restent les seules cibles. `false` = ancien comportement (salles seulement).
- **Classe K à l'entraînement** : `TrainingService.Enter` remet aussi `LobbyClass` à la nouvelle classe. Avant, `LoadoutService`
  ne changeait `LobbyClass` que hors entraînement, et la boucle de `TrainingService` remettait l'ancienne classe une seconde après (bloqué en Katana).
- **Menus** : `MainMenuController` et `HudController` ne se cachent plus pour le combat du lobby (équipe `Training…`), seulement pour un vrai combat.
- **Ragdoll des mannequins** : les `AlignOrientation` (« Redresse », « RedresseTorse ») avaient pour cible l'orientation de la pièce,
  alors que leur attache est tournée autrement (kit Blender, face -Z). Au lancement, le ressort faisait pivoter chaque mannequin
  de 90° à 180° (mesuré : 179° dans `TrainingArena`, 131° au temple 3v3) : il tournait le dos au joueur, et tombait donc du mauvais côté.
  `DummyRagdoll.Setup` prend maintenant comme cible l'orientation de repos de l'attache (mesuré après : 0° pour les 11 mannequins).

## D-029 — Plus de socles de classe, 1re personne avec la classe du menu K, Éventail calé sur le vent, chiffres de dégâts style BD
- **Date** : 2026-12-06 · **Statut** : Acceptée (demande de Colin ; menus et HUD : accord de Hugo relayé par Colin) · combat (Colin) + menus (Hugo)
- **Socles retirés** : les 12 socles (`TrainingArena`, `D_Temple3v3/SalleEntrainement`, `C_Dojo2v2/DojoEntrainement/SalleEntrainement2`)
  sont rangés dans `ServerStorage/Backup_MAP006/Socles`. `TrainingService` : un joueur qui entre dans une zone `KS_TrainingArena`
  devient combattant avec la classe de son personnage (attribut `LobbyClass`, choisie au menu K, D-028). Changer de classe au menu K
  dans la zone change la classe d'entraînement. `CombatConfig.Training.PadHeight` supprimé.
- **1re personne** : `FirstPersonController` passe en 1re personne verrouillée dès que le personnage a `ClassId` **ou** `LobbyClass`
  (lobby compris). Le curseur est libéré par un bouton `Modal` visible (ce que fait déjà le menu des classes) : tout menu ouvert doit en avoir un.
- **Éventail** : l'onde ne touche plus que ce qui est à ±`Gust.HitDepth` (1,6 studs) du front du vent (avant : toute cible devant
  l'onde, à n'importe quelle distance, dans la largeur). Les dégâts suivent donc la portée (`Gust.Range`) et la durée de l'animation.
- **Chiffres de dégâts** : `Combat/DamageService/DamagePop` (serveur) est appelé par `DamageService.ApplyDamage` (joueurs) et par
  `TrainingService.HitDummy` (mannequins), le client anime (`Combat/DamagePopController`). Types : `Hit` (jaune → orange),
  `Big` (≥ 30), `Crit` (tir à la tête, rouge, « ! »), `Poison` (vert toxique, contour violet), « K.O. ! ». Seul l'attaquant voit le chiffre.
  `TrainingService.HitDummy(model, amount, attacker, kind?)` et nouveau `TrainingService.PoisonDummy(model, attacker, cfg)` (Sarbacane :
  poison aussi sur les mannequins, ticks sans pousser le ragdoll). Réglages `TrainingDummyConfig.DamagePop`.
- **Menu de partie** (`UI/MainMenuController`, Hugo, avec son accord) : ne s'ouvre plus à la connexion ni après un combat.
  Il s'ouvre par le bouton « Lancer une partie » du HUD, la touche M ou un autel. Bouton « Fermer » ajouté, bouton `Modal` (souris libre).
  Thème `UIKit.Theme` passé à la palette du menu des classes (encre, papier, rouge cramoisi `#C41824`, bords 1,5, coins 6) ;
  boutons en police Black et majuscules (`UIKit.Upper`, accents gérés), contour rouge et léger zoom au survol. Tous les menus de Hugo suivent.
- **HUD minimal du lobby** (`UI/HudController`, Priority 48) : carte « Classe [K] » cliquable (menu des classes), « Lancer une partie » [M],
  « Paramètres » [P]. Masqué en combat / entraînement et sur un serveur de match. En 1re personne, **maintenir Alt** libère la souris pour cliquer.
- **Paramètres** (`UI/SettingsController` + `Progression/SettingsService`, `Shared/Config/SettingsConfig`) : anti-lag (ombres, post-effets,
  particules du décor ; attribut joueur `KS_AntiLag`), volume SFX (SoundGroup `KS_SFX`), volume musique (SoundGroup `KS_Musique`).
  Sauvegardés dans le profil : `settings.antiLag`, `settings.sfx`, `settings.music` (bornés par le serveur).
- **Codes récompense** (`Progression/CodeService`, `Shared/Config/CodeConfig`) : champ texte + « Valider » dans Paramètres.
  Le serveur décide de tout : code inconnu ou déjà pris = « Code invalide ou déjà utilisé ». Codes pris dans `redeemedCodes[code] = os.time()`.
  Codes actuels : `KATANA` (100 pièces), `BIENVENUE` (250 pièces). Ajouter un code = une ligne dans `CodeConfig.Codes`.
- **Nouveaux remotes** `Remotes/Progression` : `GetSettings`, `SaveSettings`, `RedeemCode` (voir API_CONTRACTS).

## D-028 — Menu « Choisissez votre voie », sauvegarde de la classe, réticules par classe
- **Date** : 2026-12-06 · **Statut** : Acceptée (demande de Hugo) · systèmes de Hugo (profil, menus)
- **Profil v2** : nouveau champ `classChosen` (DataService.CURRENT_VERSION = 2). Migration 1 -> 2 : les profils existants passent à
  `true` (anciens joueurs : leur dernière classe est rechargée, pas de menu). Nouveau profil : `false`.
- **Nouveau joueur** : le menu plein écran s'ouvre à la connexion, ne se ferme pas avant un choix, contrôles du personnage coupés.
- **Choix / changement** (`Remotes/Progression/SelectClass`, LoadoutService) : `ClassService.SetClass` (refus pendant une manche),
  puis `classChosen = true` et `lastClassId` dans la sauvegarde ; application immédiate : costume et arme dans le lobby (attribut
  `LobbyClass`, purement visuel), changement sur place à l'entraînement (`TrainingService.Enter`).
- **Rouvrir le menu** : touche K (manette : croix gauche) partout, ou bouton « Changer de classe » de la page Jouer.
  Mention permanente : le choix n'est pas définitif.
- **Présentation** : `Shared/Config/ClassPresentation` (titres, kanji, rôle, notes de 1 à 5, icônes).
- **Réticules** (`CrosshairController`) : Katana = point + chevron, Shuriken = trait horizontal, Sarbacane = croix (se resserre en
  visée), Éventail = petit cercle. En visée, la sarbacane est exactement dans l'axe du regard.

## D-027 — Deux nouvelles classes (Sarbacane, Éventail), Katana plus rapide, costumes Blender des quatre classes
- **Date** : 2026-12-05 · **Statut** : Acceptée (demande de Hugo) · chantier D-022 (IA de Hugo) · **à relire par Colin** (nouvelles classes dans ses dossiers)
- **Katana** : dégâts 30 -> 32, préparation 0,15 -> 0,12 s, récupération 0,25 -> 0,2 s, cooldown 0,6 -> 0,52 s (~+23 % de dégâts
  par seconde, toujours 4 coups pour 100 PV). Animations FPS / corps et effet de coupe calés automatiquement sur `Windup`.
- **Sarbacane** (`Shared/Classes/Blowgun`, `Abilities/Blowgun`) : fléchette 34 corps / 68 tête, vitesse 420, portée 320, légère chute ;
  poison 2 PV toutes les 0,5 s pendant 4 s (16 au total), **sans cumul** (une nouvelle fléchette remet la durée à zéro) ;
  une fléchette par chargement, rechargement automatique de 2,4 s après chaque tir ; mise en joue (clic droit) = zoom visuel.
  **Grenade de soin** (E, cooldown 18 s) : lancée en cloche, s'ouvre au premier contact, soigne **tous** les combattants vivants
  dans 12 studs (alliés, ennemis, lanceur) de exactement 25 % de leur vie max, sans dépasser le max (`DamageService.Heal`).
- **Éventail** (`Shared/Classes/Fan`, `Abilities/Fan`) : onde de vent 26 dégâts, cooldown 1,15 s, 30 studs, 75 studs/s, largeur
  7,2 studs, horizontale, arrêtée par les murs, chaque cible touchée une fois, 3 variantes (horizontale, diagonale, grand balayage) ;
  une parade la bloque sans étourdir. **Propulsion** (E, cooldown 7 s) : +26 studs de hauteur (marge accordée par le serveur,
  `MovementService.GrantVertical`). **Vol plané** (passif, maintenir saut en l'air) : chute plafonnée à 8 studs/s, jamais de montée,
  vitesse horizontale max 18 ; le serveur pose `KS_Gliding` (remote `Glide`).
- **VisÃ©e de l’onde** (2026-12-05, demande de Hugo) : l’onde part vers l’endroit regardÃ©, haut et bas compris ; si elle touche le sol
  (ou un plafond), elle le rase et continue Ã  l’horizontale (Ã©vÃ©nement `GustTurn = { id, pos, dir }`).
- **Dash** toujours exclusif au Katana ; esquive, course, glissade, double saut, wall jump communs aux quatre classes.
- **Costumes** : modélisés et texturés dans Blender (`blender/costumes_ks.py`), une pièce par partie du corps, adaptés à la taille de
  chaque avatar (`Assets/Costumes/<Classe>`, attributs `Part` / `Offset` / `Flow`) ; tissus flottants animés par `ClothController`.
- **Animations** : les animations Roblox doivent appartenir au compte qui possède le jeu (Colin) ; elles sont donc faites en
  images-clés dans le code (vue FPS + corps entier), comme les précédentes. Les modèles, textures, icônes et sons sont faits dans Blender.

## D-026 — Corrections du gameplay : Shuriken rééquilibré, glissade, parade complète, sang à l'écran, poussière, sons
- **Date** : 2026-12-05 · **Statut** : Acceptée (demande de Hugo) · chantier D-022 (IA de Hugo)
- **Shuriken** : tir simple 20/50 -> **14 corps / 34 tête**. Triple tir = arme de courte portée : **13 / 26 par shuriken** à moins de
  10 studs, puis baisse progressive avec la distance parcourue par chaque projectile jusqu'à 25 % à 45 studs ; dispersion 7° -> 10° ;
  toujours 3 munitions sur 12. Valeurs dans `Shared/Classes/Shuriken` (`ThrowTriple.Falloff`).
- **Glissade (slide)**, toutes classes, lobby compris : touche C / Ctrl gauche (manette R3), seulement en courant, au sol et à plus de
  18 studs/s. Le serveur déplace le joueur (16 studs en 0,6 s, ralentissement progressif, arrêt avant les murs), recharge 1,1 s.
  Valeurs : `CombatConfig.Movement.Slide*`.
- **Parade** : contre le sabre, 0 dégât et attaquant étourdi **1 s** (oiseaux, choc de lames). Contre un shuriken (chaque projectile du
  triple tir séparément), 0 dégât et le shuriken est **renvoyé** vers le lanceur avec les mêmes dégâts, sans étourdissement ; un
  projectile renvoyé ne peut pas être renvoyé à nouveau. Tout est décidé par le serveur (`DamageService.IsParrying`).
- **Barre de vie supprimée** (HUD et barre Roblox) : bords de l'écran couverts de sang selon la vie perdue (rien à pleine vie),
  pulsation sous 30 %, flash rouge quand on est touché. Réglages dans `Shared/Config/ScreenEffectsConfig` (intensité, effets réduits,
  attribut joueur `KS_ReducedEffects`). Le système de vie n'est pas modifié.
- **Traînées blanches supprimées** : poussière au sol (pas, course, saut, atterrissage, glissade, esquive), couleur prise sur le sol.
- **Sons** : l'atlas de Hugo n'est pas autorisé pour l'expérience de Colin ; le jeu détecte l'échec et utilise une banque publique
  (Pro Sound Effects) préchargée. Pour les sons maison : autoriser l'audio 91174464297526 pour l'univers 10781226846.

## D-025 — Ambiance dynamique de la map (jour/nuit, lune de sang, pluie) et limites invisibles
- **Date** : 2026-12-05 · **Statut** : Acceptée côté Colin (MAP-005) · **à valider par Hugo** : nouveau fichier `Shared/Config/EnvironmentConfig` dans son dossier Config
- **Heure commune** : le serveur calcule l'heure à partir de `Workspace:GetServerTimeNow()` (journée de 24 min, réglable). Tous les serveurs (lobby, matchs, entraînement) ont donc la même heure, sans MessagingService.
- **Lune de sang et pluie** : tirées au hasard mais de façon déterministe (graine = numéro de nuit ou de créneau), donc identiques sur tous les serveurs. **Purement visuelles** : aucun effet sur dégâts, vitesses, physique, cooldowns ou équilibrage.
- **Arènes lisibles** : dans un serveur de match (`KS_Arena`) ou dans `TrainingArena`, lumière minimale imposée, brume plafonnée, pluie coupée, lune de sang atténuée.
- **Contrat** (lecture seule pour les autres systèmes) : attributs de `Lighting` `KS_DayLength`, `KS_ClockOffset`, `KS_BloodMoon` / `KS_BloodMoonSince`, `KS_Rain` / `KS_RainSince`, `KS_Arena` ; attributs `KS_ZoneCenter` / `KS_ZoneSize` posés par le serveur sur `TrainingArena` et sur les arènes (`MapId`). Tests Studio côté serveur : `KS_ForceClock`, `KS_ForceRain`, `KS_ForceBloodMoon`, `KS_ForceDayLength`.
- **Limites** : murs invisibles `Workspace/KS_Limites` (CanCollide + CanQuery, pour que le dash et l'esquive s'arrêtent dessus). Un wall jump sur ces murs renvoie vers l'intérieur ; plafond à 1 070 studs.
- **Conséquence pour Hugo** : rien à changer dans ses systèmes. Si tu préfères que `EnvironmentConfig` soit ailleurs, dis-le à Colin.

## D-024 — Projection traversante, invisibilité du Shuriken, mode test Studio, costumes, déplacements partout
- **Date** : 2026-12-05 · **Statut** : Acceptée (demande de Hugo) · chantier D-022 (IA de Hugo)
- **Projection du Katana** : traverse les ennemis et les mannequins (groupes de collision `KS_Bodies` / `KS_Dashing`), jamais les murs
  (trajectoire arrêtée avant toute structure, mannequins exclus du raycast) ; dégâts `Dash.Damage` = 20 une seule fois par cible et par
  activation, détection continue le long du segment parcouru à chaque image (`Dash.HitRadius` = 3,5). Événement `DashHit`.
- **Portée du sabre** : 9 → 9,7 studs (+8 %), dégâts inchangés.
- **Invisibilité partielle (Shuriken, `Vanish`)** : 5 s, cooldown 14 s, transparence 0,82 vue par les autres (0,5 pour ses propres bras),
  durée contrôlée par le serveur (attribut `KS_Camo`), hitbox, collisions et vulnérabilité inchangées ; fin forcée à la mort et au
  changement de classe. **À décider par Hugo** : `BreakOnAttack` (un lancer met-il fin au camouflage ? false pour l'instant).
- **Mode test Studio** : `CombatConfig.StudioLobbyCombat` (true) n'agit que si `RunService:IsStudio()` : chaque joueur a sa propre équipe
  d'entraînement et reste combattant dans tout le lobby. Rien n'est enregistré (pas de stats, récompenses, classement, progression).
- **Déplacements identiques partout** : course, double saut et wall jump aussi dans le lobby (hors serveur de match) ; même animation du
  corps partout. Caméra : 3e personne au lobby, 1re personne en combat et entraînement.
- **Costumes de classe** (`CosmeticService`) : samouraï (Katana) et ninja (Shuriken), ajoutés par-dessus l'avatar (visage et vêtements visibles).
- **Inspection visible par les autres** : remote `Inspect` (1/s), rejouée à tous.

## D-023 — Dégâts par zone du Shuriken, Katana plus fort, combo de 4 coups, sons et modèle importés
- **Date** : 2026-12-05 · **Statut** : Acceptée (demande de Hugo, 2026-12-05) · chantier D-022 (IA de Hugo)
- **Équilibrage** (valeurs dans `Shared/Classes`) : Katana `Slash.Damage` 20 → **30**, `Range` 7 → **9** studs, **ligne de vue**
  obligatoire (raycast serveur tête → cible, pas de coup à travers les murs). Shuriken : **tête 50 / corps 20** par shuriken
  (tir simple et triple) → avec 100 PV, **2 têtes ou 5 corps** éliminent. La zone est décidée par le serveur (pièce `Head`
  réellement touchée par le raycast ; les accessoires sont traversés pour éviter les faux tirs à la tête).
- **Combo** : le serveur numérote les coups de sabre (1 à 4, remis à 1 après 1,1 s sans attaque) et l'envoie à tous
  (`CombatEvent Slash`) ; vue FPS et corps vu par les autres jouent le même coup.
- **Corps** : mouvements procéduraux du corps (`BodyMotionController`) sur les articulations R15 (Motor6D ou AnimationConstraint) ;
  les animations Attack (Katana), Dodge et Dash de Colin ne sont plus jouées pour ne pas se superposer.
- **Modèle du shuriken** : cette fois importé depuis Blender (envoyé avec le compte de Hugo, maillages utilisables dans le jeu).
  Remplace la note de D-022. Ancien modèle en pièces gardé dans `ServerStorage/_KS_OldShurikens`.
- **Sons** : créés par synthèse (`blender/sfx_ks.py` sur le PC de Hugo), regroupés dans **un seul fichier audio** (atlas) envoyé
  avec le compte de Hugo ; chaque son = une zone (`Sound.PlaybackRegion`). L'expérience doit avoir la permission d'utiliser
  cet audio (accordée par Hugo). Pour Colin : le jeu doit être republié.

## D-022 — Combat en première personne, parade, nouveau tir du Shuriken, déplacements avancés
- **Date** : 2026-12-05 · **Statut** : Acceptée (Hugo, 2026-12-05) · plan détaillé : `docs/PLAN_COMBAT_FPS.md`
- **Qui** : Hugo a décidé que **son IA réalise tout le chantier**, y compris dans les dossiers de combat de Colin
  (`ServerScriptService/Combat`, `Shared/Classes`, `CombatConfig`, `Remotes/Combat`, `StarterPlayerScripts/Combat`,
  `StarterGui/CombatHUD`, `Assets/Animations`, `Assets/VFX`, `Assets/Cosmetics`). Pendant le chantier (tâches FPS-*),
  l'IA de Colin ne modifie pas ces fichiers ; elle peut relire et commenter dans `TASKS.md`. Colin garde la validation
  du combat (CLAUDE.md §3) et l'équilibrage.
- **Règles de jeu** :
  1. Combat et entraînement **en première personne** : bras, mains et arme visibles par le joueur ; touche d'inspection
     (animation différente Katana / Shuriken, purement visuelle).
  2. **Parade** (Katana) au lieu du blocage maintenu : 0,5 s, joueur immobile, katana gris ; un coup reçu pendant la parade
     ne fait aucun dégât et **étourdit l'attaquant 1 s** (oiseaux au-dessus de la tête) ; cooldown appliqué dans tous les cas.
  3. **Dash** du Katana beaucoup plus long (valeur dans la config), effets de vitesse et traînée.
  4. **Esquive** (les deux classes) : légère transparence avec fondu d'entrée et de sortie, effet de vitesse discret.
  5. **Shuriken** : deux commandes (tir simple = 1 munition ; triple tir = 3 munitions, 3 projectiles en éventail),
     chargeur de **12**, rechargement automatique à 0, tirs bloqués pendant le rechargement. Projectiles = modèles 3D qui
     tournent, plus rapides, arrêtés par les murs et les ennemis ; collisions et dégâts décidés par le serveur.
  6. **Déplacements communs** (toutes les classes) : course (touche dédiée), saut avec montée / descente / atterrissage,
     double saut, wall jump limité (pas de sauts infinis). Le dash long reste au Katana seul.
  7. Animations : provisoires d'abord ; définitives après les vidéos de référence de Hugo. Publication depuis le compte
     propriétaire du jeu (Colin).
- **Modèle du shuriken** : construit en pièces Roblox dans Studio plutôt qu'importé depuis Blender, car un maillage importé avec le compte de Hugo pourrait ne pas être autorisé dans le jeu de Colin. Blender reste prévu pour les animations (publiées par Colin).
- **Contrats** : `UseAbility` → Katana `Slash`, `Parry`, `Dodge`, `Dash` ; Shuriken `ThrowSingle`, `ThrowTriple`, `Dodge`.
  `SetBlocking` est retiré. Voir `API_CONTRACTS.md` (mis à jour au fil des lots).

## D-021 — Données de Studio séparées des données du vrai jeu
- **Date** : 2026-12-05 · **Statut** : Acceptée (Hugo, 2026-12-05)
- **Contexte** : bug signalé par Hugo et Colin en jouant dans le navigateur : « Impossible de charger tes données », expulsion. Cause vérifiée : le vrai profil de Hugo était encore verrouillé par une session de test Studio (`studio-…`, 288 s plus tôt). Le vrai jeu respecte ce verrou jusqu'à 330 s, donc il expulse le joueur.
- **Décision** : en Studio, tous les noms de stockage et de messages reçoivent le suffixe `_Studio` (`PlayerData_v1_Studio`, `ProfilePatches_v1_Studio`, files `mm_*_Studio`, sujets MessagingService, classements `Ranked_Studio_…`). Un playtest ne lit, n'écrit ni ne verrouille plus jamais un vrai profil. `GameConfig.StudioSuffix` donne le suffixe.
- **Aussi** : `MaxLoadAttempts` passe de 6 à 12 (~50 s) pour laisser au serveur précédent le temps de libérer le verrou après une téléportation (invitation entre serveurs, retour du match).
- **Conséquences** : les profils de test Studio repartent de zéro, les vrais profils ne sont plus touchés par les tests. Pour tester avec un vrai profil, il faut le jeu publié.

## D-020 — Jeu en paysage uniquement, version compacte sur téléphone
- **Date** : 2026-12-05 · **Statut** : Acceptée (Hugo, 2026-12-05) · Colin : à confirmer pour le HUD de combat
- **Décision** : `StarterGui.ScreenOrientation = LandscapeSensor` (le mode portrait n'est pas proposé sur mobile : jeu de combat). Menus : sous 500 px de hauteur, `UIKit` prend une référence 900×500 (tout est plus grand), la navigation défile et la page Jouer est resserrée.
- **Conséquences** : le HUD de combat (Colin) n'a pas à gérer le portrait. Si Colin préfère autoriser le portrait, repasser à `Sensor` et adapter les deux interfaces.

## D-019 — Animations de combat et skins de katana (Colin)
- **Date** : 2026-12-05 · **Statut** : Acceptée (Colin, 2026-12-05) — dossiers de Colin seulement, aucun contrat changé
- **Contexte** : ANIM-001 et COS-002. Les joueurs sont en R15.
- **Décision** :
  1. Animations rangées dans `Assets/Animations/<Katana|Shuriken|Common>/<Nom>` (objet Animation avec l'ID publié) ; la source éditable est à côté, en KeyframeSequence `<Nom>_R15`. Noms lus par `AnimationController` : `Attack`, `Block`, `Dash` (Katana) ; `Throw`, `ThrowTriple`, `Reload` (Shuriken) ; `Dodge`, `Stunned`, `Death`, `Run`, `RunR6` (Common).
  2. `AnimationController` ignore une Animation sans ID, et garde `Death` figée sur la dernière pose.
  3. Nouveau `StarterPlayerScripts/Combat/MovementController` (client, visuel seulement) : remplace la marche / course du script `Animate` par `Common/Run`, et ajoute des traînées de flou (`Assets/VFX/RunBlur`) sur bras et jambes au-dessus de 10 studs/s.
  4. Les skins de katana existants gardent leur ItemId mais changent de modèle (voir COS-002). Les anciens modèles sont dans `ServerStorage/_KS_OldKatanas`.
- **Conséquences** : rien à changer côté Hugo, sauf COS-003 (`skin_katana_or` dans `ItemConfig`). Les animations sont publiées sur le compte de Colin : si le jeu passe sous un groupe, il faudra les republier sous ce groupe.

## D-001 — Deux développeurs, répartition de CLAUDE.md
- **Date** : 2026-12-05 · **Statut** : Acceptée
- **Contexte** : le prompt initial prévoyait 3 développeurs (IA principale + 2 collaborateurs).
- **Décision** : l'équipe compte 2 développeurs, Hugo (systèmes, données, menus) et Colin (gameplay, combat, visuel, map). `CLAUDE.md` §3-4 fait foi.
- **Conséquences** : les tâches « interface et progression » du collaborateur 2 vont à Hugo, sauf le HUD de combat (Colin).

## D-002 — Pas de Rojo : scripts directement dans Studio via le MCP
- **Date** : 2026-12-05 · **Statut** : Acceptée
- **Contexte** : place partagée en Team Create, édition par les IA via le MCP Studio.
- **Décision** : les scripts vivent dans Studio, Git ne contient que `CLAUDE.md` et `docs/`. Conflits évités par la propriété des dossiers.
- **Conséquences** : pas de branches par développeur ni de Pull Requests pour l'instant. Si passage à Rojo / Script Sync : une branche par développeur + PR + validation avant fusion.

## D-003 — Serveur autoritaire, un seul DataService
- **Date** : 2026-12-05 · **Statut** : Acceptée (CLAUDE.md §5-6)
- **Décision** : le serveur décide de tout ; seul DataService accède aux DataStores ; toutes les valeurs dans les modules Config.

## D-004 — Services en ModuleScripts `Init` / `Start`, un bootstrap par côté
- **Date** : 2026-12-05 · **Statut** : Acceptée (CLAUDE.md §7)
- **Décision** : `ServerMain` et `ClientMain` découvrent automatiquement les modules des dossiers ; chaque développeur ajoute ses services sans toucher au bootstrap.

## D-005 — Matchmaking : file MemoryStore + serveur lobby élu
- **Date** : 2026-12-05 · **Statut** : Acceptée (Hugo, 2026-12-05)
- **Contexte** : le matchmaking doit être global (interserveurs).
- **Décision** : files `MemoryStoreSortedMap` par mode et format (clé de tri = MMR), un serveur lobby élu par verrou MemoryStore fait l'appariement, fiche du match dans MemoryStore, MessagingService pour prévenir, TeleportService (serveur réservé) pour envoyer. `TeleportData` ne contient que le `matchId`.
- **Alternatives** : chaque serveur apparie ses propres joueurs (pas global) ; service externe (hors Roblox, refusé).
- **Conséquences** : tests réels uniquement sur le jeu publié avec plusieurs comptes ; surveiller les quotas MemoryStore.

## D-006 — Une seule place pour le lobby et les matchs
- **Date** : 2026-12-05 · **Statut** : Acceptée (Hugo, 2026-12-05) · remplace la suggestion de CLAUDE.md §10
- **Contexte** : CLAUDE.md §10 suggère une place lobby et une place match. Sans Rojo ni Packages, deux places obligent à recopier chaque script à la main dans les deux.
- **Décision proposée** : une seule place ; les matchs tournent sur des serveurs réservés de cette même place ; `ServerService` détecte le rôle au démarrage et `ServerMain` ne démarre que les services utiles (`RunOn`).
- **Alternatives** : deux places + Packages Roblox pour partager le code (plus de complexité, mises à jour de packages à publier).
- **Conséquences** : la place contient à la fois le lobby et les arènes (arènes rangées dans `ServerStorage/Maps`, clonées sur les serveurs de match).
- **Avis de Colin (2026-12-05)** : favorable. Les services de combat démarrent aussi sur un serveur lobby (`RunOn = "Any"`) pour l'arène d'entraînement ; RoundService en `RunOn = "Match"`, sauf en Studio (mode test `"studio-test"`).

## D-007 — Propriétaire de l'expérience
- **Date** : 2026-12-05 · **Statut** : Proposée
- **Contexte** : la place `82701005902580` appartient à un compte utilisateur (« lebosseabab »). Team Create fonctionne avec une place personnelle, mais les revenus, les droits API et la transmission sont plus simples avec un groupe Roblox.
- **Décision proposée** : garder la place actuelle pour le développement ; envisager un groupe Roblox commun avant la publication publique.
- **Conséquences** : à vérifier par Hugo : quel compte possède la place, et Colin a-t-il les droits d'édition.
- **Constat du 2026-12-05** : Team Create est déjà actif (la sauvegarde de la place part en Team Create).
- **Réponse de Hugo (2026-12-05)** : « lebosseabab » est le compte de **Colin** (propriétaire de l'expérience) ; Hugo travaille avec le compte « princesse_hugo » (collaborateur Team Create).
  Conséquences : les réglages de l'expérience réservés au propriétaire (Game Settings > Security, dont « Enable Studio Access to API Services »,
  publication, monétisation) se font depuis le compte de Colin ou après qu'il a donné les droits nécessaires à Hugo.
  Statut : place gardée telle quelle pour le développement ; le passage à un groupe Roblox commun reste à décider avant la publication publique.

## D-008 — Dossiers non listés dans CLAUDE.md §4
- **Date** : 2026-12-05 · **Statut** : Acceptée (Hugo, 2026-12-05) · lignes ajoutées à `CLAUDE.md` §4
- **Décision proposée** :
  - `StarterPlayerScripts/ClientMain` → Hugo (bootstrap client)
  - `ReplicatedFirst` (écran de chargement) → Hugo
  - `ServerStorage/Maps` (arènes de match) → Colin
  - `ReplicatedStorage/Assets/Cosmetics` (modèles de skins) → Colin ; catalogue `ItemConfig` → Hugo
  - `Lighting` → Colin (avec Workspace)
- **Conséquences** : une fois acceptée, ajouter ces lignes au tableau de `CLAUDE.md` §4.
- **Avis de Colin (2026-12-05)** : favorable pour `ServerStorage/Maps`, `Assets/Cosmetics` et `Lighting`.

## D-009 — Règles anti-abus du déblocage Ranked
- **Date** : 2026-12-05 · **Statut** : Acceptée (Hugo, 2026-12-05) · valeurs dans `GameConfig.RankedUnlock`
- **Décision proposée** : seules comptent les victoires de **match** (pas de manche) Unranked terminées normalement (`reason = "Completed"` ou forfait de l'adversaire après au moins une manche jouée), durée minimale configurable, adversaires réels, et au plus N victoires comptées contre le même adversaire par jour (N dans `GameConfig`).
- **Conséquences** : `MatchService` transmet `MatchResult` à `RankedService.RegisterWin`.

## D-010 — Algorithme MMR
- **Date** : 2026-12-05 · **Statut** : Acceptée (Hugo, 2026-12-05) · coefficients ajustables pendant RANK-001 / MMR-001
- **Décision proposée** : MMR caché Unranked de type Glicko simplifié (note 1500, incertitude 350 qui diminue avec les matchs) ; MMR Ranked de type Elo avec gain / perte ajusté par l'écart d'équipe, départ du Ranked à partir du MMR caché Unranked du même format (amorçage doux). Équipes : moyenne des notes des membres, avec un bonus de groupe configurable.
- **Conséquences** : tous les coefficients dans `GameConfig` / `RankConfig`.

## D-011 — Contrat MatchService ↔ RoundService
- **Date** : 2026-12-05 · **Statut** : Acceptée (Colin et Hugo, 2026-12-05) · intégrée dans `API_CONTRACTS.md` v1.0 avec D-012
- **Décision proposée** : `MatchService` fournit une `MatchSpec` et appelle `RoundService.StartMatch` ; `RoundService` gère toutes les manches et émet `MatchEnded(MatchResult)` une seule fois ; `MatchService` applique les résultats de façon idempotente. Détails : `API_CONTRACTS.md` §3.

## D-012 — Précisions de Colin sur le contrat MatchService ↔ RoundService (relecture ORG-003)
- **Date** : 2026-12-05 · **Statut** : Acceptée (Hugo, 2026-12-05), les 8 points tels que proposés (reconnexion : réintégration à la manche suivante) · reportée dans `API_CONTRACTS.md` v1.0
- **Contexte** : relecture de `API_CONTRACTS.md` v0.1 §3, §4, §6 par Colin. Points non définis dans le contrat.
- **Décision proposée** :
  1. **Fin de manche au temps** (`reason = "Timeout"`) : l'équipe avec le plus de PV restants au total gagne la manche. Égalité parfaite = manche nulle (`winnerTeam = nil`), non comptée, rejouée. Au-delà de `CombatConfig.MaxDrawRounds` manches nulles, match nul (`MatchResult.winnerTeam = nil`, `reason = "Completed"`).
  2. **Carte** : RoundService clone `ServerStorage/Maps/<mapId>` au `StartMatch`, lit les points d'apparition (attributs `TeamId`, `Slot`) et appelle `CombatService.SpawnFighter`. `mapId` nil ou inconnu → carte par défaut de `CombatConfig`. Nouvelle méthode `RoundService.GetAvailableMaps(): { string }` pour que MatchService choisisse.
  3. **Classe** : MatchService remplit `MatchPlayer.classId` avec `lastClassId` ; si `nil`, RoundService prend `ClassService.GetClass(player)`, sinon `CombatConfig.DefaultClass`. Changement de classe autorisé seulement pendant la phase `RoundEnd`.
  4. **Statistiques** : DamageService compte `damageDealt` (dégâts réellement infligés, hors part bloquée), `kills`, `deaths` ; RoundService les recopie dans `MatchResult.playerStats`.
  5. **Reconnexion** : un joueur attendu (`IsExpectedPlayer`) qui revient pendant le match réintègre son équipe à la manche suivante. Alternative si Hugo préfère : renvoi au lobby.
  6. **`AbortMatch`** n'émet `MatchEnded` que si le match n'est pas déjà terminé.
  7. **`GetMatchState`** renvoie en plus `countdown: number?`.
  8. **`SetBlocking`** sans effet (ignoré, journalisé) pour une classe qui ne bloque pas.
- **Ordre des tâches (demande de Colin)** : avancer ROUND-001 juste après COMBAT-006 dans `TEAM_ASSIGNMENTS.md` (critique, bloque MATCH-001).
- **Conséquences** : contrats v1.0 = v0.1 + ces précisions. D-005, D-007, D-009, D-010 : hors combat, Colin laisse Hugo trancher.

## D-018 — Joueurs qui quittent un match en cours
- **Date** : 2026-12-05 · **Statut** : Acceptée (Hugo, 2026-12-05)
- **Décision** : un joueur parti avant la fin du match (et absent au moment du résultat) compte **toujours une défaite**, même si son équipe gagne : statistiques (match joué, défaite, manches, éliminations / morts) et MMR caché ou Ranked calculés comme une défaite depuis l'instantané pris à son arrivée. Il ne reçoit ni XP, ni pièces, ni victoire de déblocage du Ranked.
- **Mise en œuvre** : `DataService.QueuePatch` (MATCH-003) : la mise à jour est appliquée sur le serveur où son profil est ouvert, sinon à sa prochaine connexion ; jamais d'écrasement d'un profil ouvert ailleurs.
- **Conséquences** : quitter n'évite plus une défaite Ranked. Un joueur qui revient pendant le match (reconnexion D-012 §5) est présent à la fin et compte normalement.

## D-017 — Interfaces construites par code
- **Date** : 2026-12-05 · **Statut** : Acceptée (Hugo, 2026-12-05)
- **Décision** :
  1. Les menus sont créés **par code** dans `PlayerGui` par les contrôleurs de `StarterPlayerScripts/UI` (pas d'instances posées à la main dans `StarterGui/Menus`, qui reste disponible pour des assets). Avantage : tout est relu et modifié via le MCP, sans risque de désynchronisation.
  2. Thème et composants uniques dans `UI/UIKit` ; mise en page pensée pour 1280×720 puis `UIScale` (0,5 à 1,6).
  3. Le menu ne s'affiche pas sur un serveur de match (attribut `KS_ServerRole` sur ReplicatedStorage, posé par ServerService).
  4. Les pages Classement, Profil, Inventaire, Boutique, Paramètres affichent « Bientôt disponible » en attendant leurs tâches.
- **Conséquences** : Colin peut utiliser `UIKit` en lecture pour le HUD de combat (`StarterGui/CombatHUD` reste à lui).

## D-015 — Détails du matchmaking (MM-001 à MM-003)
- **Date** : 2026-12-05 · **Statut** : Acceptée (Hugo, 2026-12-05)
- **Décision** :
  1. Fenêtre de MMR : `InitialMMRWindow + WindowGrowthPerSec × attente`, plafonnée. Deux tickets ne sont appariés que si l'écart tient dans **les deux** fenêtres : un nouveau ticket n'est pas jeté contre n'importe qui sous prétexte qu'un autre attend depuis longtemps (protection des débutants).
  2. Le plus ancien ticket sert d'ancre ; parmi les 10 candidats les plus proches, on cherche les deux équipes complètes dont les moyennes de MMR sont les plus proches. Les groupes ne sont jamais séparés. MMR d'un groupe = moyenne + 25 par membre supplémentaire.
  3. Le serveur d'un ticket apprend l'affectation par MessagingService **et** en interrogeant `mm_assign` toutes les 2 s (MessagingService n'est pas garanti).
  4. En attendant RankedService (RANK-001), le mode Ranked utilise le MMR caché Unranked pour apparier.
  5. V1 : pas de remise en file automatique après un échec de téléportation ; le joueur est prévenu et relance.
  6. Toute modification de la composition du groupe pendant la recherche l'annule.

## D-014 — Règles des groupes (SOC-002)
- **Date** : 2026-12-05 · **Statut** : Acceptée (Hugo, 2026-12-05)
- **Décision** :
  1. Chaque joueur présent a **toujours** un groupe (seul au départ, il en est le chef) : un joueur solo et un groupe passent par le même chemin dans le matchmaking.
  2. Seul le chef invite, expulse, nomme un autre chef (`Promote`), choisit le mode et le format.
  3. Taille max 3 (`GameConfig.Party.MaxSize`) ; le format monte automatiquement à la taille du groupe (2 joueurs → 2v2) et ne peut pas être réglé en dessous.
  4. Accepter une invitation fait quitter le groupe actuel ; le départ du chef nomme le premier membre restant.
  5. Pendant une recherche, mode / format / invitations bloqués ; quitter ou expulser reste possible (le matchmaking annule la recherche).
  6. V1 : on invite n'importe quel joueur **du même serveur** (pas seulement les amis) ; invitations d'amis sur un autre serveur en SOC-003. Invitations valables 60 s.
  7. Le Ranked n'est pas vérifié par PartyService : c'est MatchmakingService qui refuse la recherche si un membre ne l'a pas débloqué (MM-001).

## D-013 — Détails d'implémentation des fondations (Phase 2)
- **Date** : 2026-12-05 · **Statut** : Acceptée (Hugo, 2026-12-05)
- **Décision** :
  1. Les Remotes sont créés **par le serveur, à la demande**, via `Net.Event` / `Net.Function` dans `ReplicatedStorage/Remotes/<Catégorie>`. Le client les attend (30 s max). Chaque propriétaire déclare les Remotes de sa catégorie dans ses propres services (Colin : `Combat`).
  2. Types partagés en deux modules : `Shared/Types/GameTypes` (match, groupe, ticket, énumérations) et `Shared/Types/PlayerDataTypes` (profil).
  3. `ServerService` expose `GetPrivateServerId()` au lieu de `GetMatchId()` : `MatchService` retrouve le `matchId` dans MemoryStore à partir de cet identifiant (le client ne fournit jamais le `matchId`).
  4. Les fonctions des services s'appellent **sans `self`** (`DataService.GetData(player)`, `Init()`, `Start()`) ; champ optionnel `Priority` pour l'ordre de chargement dans un dossier.
  5. DataService passe en **mode mémoire** en Studio quand l'accès aux API n'est pas activé : rien n'est sauvegardé, avertissement dans l'Output.

## D-016 — Extensions de l'API de CombatService (Colin)
> Numérotée D-014 par Colin à l'origine ; renumérotée D-016 par Hugo car D-014 existait déjà (règles des groupes).
- **Date** : 2026-12-05 · **Statut** : Acceptée (Hugo, 2026-12-05) — reportée dans `API_CONTRACTS.md` §4 (v1.3) ; type `PlayerState` ajouté à `Shared/Types/GameTypes`
- **Décision proposée** :
  1. `CombatService.SpawnFighter(player, classId, spawnCFrame, teamId: TeamId?)` : 4e argument **optionnel** pour empêcher le tir ami (les appels à 3 arguments restent valides).
  2. Nouvelles méthodes internes au combat : `IsCombatEnabled()`, `GetFighter(player)`, `SendEvent(payload, to?)`, `SendRoundEvent(payload)`.
  3. `DamageService.GetStats()` / `ResetStats()` (stats par `userId`, recopiées par RoundService dans `MatchResult.playerStats`).
  4. Type `PlayerState` provisoirement exporté par `StateService` en attendant son ajout dans `Shared/Types/GameTypes` (Hugo).
- **Conséquences** : aucun changement pour MatchService ; seul RoundService (Colin) utilise ces ajouts.

