# ARSENAL-001 — changements faits dans Studio (pour Hugo)

Les scripts vivent dans Studio (pas de Rojo). Voici **tout** ce que l'IA de Colin a changé pour l'arsenal (D-050),
avec l'accord de Colin pour les dossiers de Hugo. Copies d'avant : `ServerStorage/_Backup_ARSENAL`
(`ItemConfig`, `CrateConfig`, `ShopService`, `ShopController`, `SkinFxController`).

| Où | Quoi |
|---|---|
| `ReplicatedStorage/Assets/Cosmetics/<ItemId>` (Colin) | 96 modèles d'armes (attributs `ItemId`, `ClassId`, `Rarity`, `Arsenal = true`) |
| `ReplicatedStorage/Shared/Config/ItemConfig` (Hugo) | bloc entre `-- ARSENAL-001 début` et `-- ARSENAL-001 fin` dans `Items` = `assets/arsenal/luau/ItemConfig_arsenal.luau` (96 lignes, `price = nil`, `arsenal = true` ; Divin : `productId`, 0 = pas encore en vente) |
| `ReplicatedStorage/Shared/Config/CrateConfig` (Hugo/Colin) | régénéré = `assets/caisses/luau/CrateConfig.luau` : les 80 armes non Divin ajoutées à la caisse du Ronin et à la caisse de leur classe ; taux par rareté et pity **inchangés** |
| `ServerScriptService/Progression/ShopService` (Hugo) | voir ci-dessous (achat Robux des armes Divines) |
| `StarterPlayerScripts/UI/ShopController` (Hugo) | onglet « Divin » (voir ci-dessous) |
| `StarterPlayerScripts/Combat/SkinFxController` (Colin) | auras par rareté pour l'arsenal = `assets/arsenal/luau/SkinFxController_arsenal.luau` |
| `ServerStorage/MapTools/WeaponImporter` (outil) | = `assets/arsenal/studio/WeaponImporter.luau` |

## ShopService (serveur)
- Nouveau `ShopService.CheckRobuxWeapon(player, itemId) -> (ok, productId?, raison?)` : objet = skin d'arme
  (`KatanaSkin` / `ShurikenSkin` / `FanSkin` / `BlowgunSkin`) de rareté `Divin` avec `productId` ; refusé si `productId` ≤ 0
  (« Bientôt disponible »), profil non chargé ou arme déjà possédée.
- Nouveau remote `Progression/RequestWeaponRobux` (Function, `T.string(64)`, 2/s) → `{ ok, productId, reason }`.
- `ProcessReceipt` (inchangé, toujours le seul du jeu) accorde l'arme par `ItemConfig.ItemForProduct` ; seul le message
  de réussite change : « Équipe-la dans l'inventaire » pour une arme, « au marchand Kimono » pour une tenue.
- Rien d'autre (achats en pièces, caisses, tenues : inchangés).

## ShopController (client)
- Onglet « Divin » ajouté après les caisses (s'il existe au moins une arme Divine) : aperçu 3D de l'arme choisie à
  gauche, liste des 16 armes à droite (nom, classe, bouton « 399 R$ » / « Possédée » / « Bientôt »).
- Achat : `RequestWeaponRobux` puis `MarketplaceService:PromptProductPurchase` ; la page se reconstruit quand le profil
  change (« Possédée » après l'achat). Texte du haut adapté à l'onglet Divin.
- `refresh()` ignore l'onglet Divin (pas de prix en pièces).

## Ce qui n'a PAS changé
- Aucune valeur de combat (dégâts, cadence, portée, hitbox) : les armes sont des cosmétiques (règle d'`ItemConfig`).
- `InventoryService`, `DataService`, profil : aucun changement de schéma (`inventory.owned` comme avant).
- `CrateService`, `CosmeticService` : inchangés (les armes passent par les emplacements de skin existants).
