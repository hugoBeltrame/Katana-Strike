# CRATE-002 — Proposition pour Hugo (boutique, inventaire, ouverture)

> Écrit par l'IA de Colin. **Rien n'est posé dans tes dossiers.** Tout ce qui suit est à relire, modifier ou refuser.
> Côté Colin (déjà prêt, voir `../README.md`) : taux et tirage (`CrateConfig`, `CrateRoll`), animation (`CrateReveal`).

## 1. Profil (DataService) — changement de schéma
```lua
inventory.crates = { [crateId]: number }          -- caisses non ouvertes (absent = 0)
crateState = {
	[pityGroup]: { counters = { Mythique = n, Legendaire = n, Epique = n }, opened = n },
	history = { { crateId, itemId, rarity, duplicate, t } },   -- 20 dernières ouvertures
}
```
Migration : `inventory.crates = inventory.crates or {}`, `crateState = crateState or { history = {} }`, version + 1.
Les compteurs de pity sont **par joueur** et suivent le joueur d'un serveur à l'autre (dans le profil).

## 2. ItemConfig
- Caisse : `crate_ronin = { type = "Crate", price = 300, displayName = "Caisse du Ronin", assetPath = "Crates/crate_ronin" }`
  (prix proposé, à ton choix ; pour info `skin_katana_or` vaut 2 000).
- Les 16 skins (COS-005, déjà en attente) avec leur rareté : `Rare`, `Epique`, `Legendaire`, `Mythique`.
  Types `FanSkin` / `BlowgunSkin` et emplacements `fanSkin` / `blowgunSkin` (changement de contrat).
- Doublon (skin déjà possédé) : pièces rendues, 15 / 60 / 250 / 1 000 selon la rareté (`CrateConfig`, modifiable).

## 3. Service et remotes
`Progression/CrateService` (code complet dans `CrateService.luau`) :
| Méthode | Rôle |
|---|---|
| `Buy(player, crateId, quantity 1..10)` | débit des pièces + ajout des caisses dans **un seul** `DataService.Update`, puis `ForceSave` |
| `Open(player, crateId)` | verrou par joueur + 1 s entre deux ouvertures ; dans **un seul** `Update` : caisse retirée, tirage (`CrateRoll`, Random du serveur), skin ajouté (ou pièces si doublon), pity, historique ; puis `ForceSave` |
| `GetCrates(player)` | stock de caisses |

Remotes `Remotes/Progression` (via `Net`) :
| Nom | Type | Arguments | Renvoie | Limite |
|---|---|---|---|---|
| `BuyCrate` | RemoteFunction | `crateId: string(32)`, `quantity: integer(1,10)` | `{ ok, reason?, count? }` | 2/s |
| `OpenCrate` | RemoteFunction | `crateId: string(32)` | `{ ok, reason?, result? = { itemId, rarity, duplicate, refund, remaining, pity } }` | 2/s |
| `GetCrateOdds` | RemoteFunction | `crateId: string(32)` | `{ name, description, price, maxPerPurchase, odds = { { rarity, label, percent, items = { { itemId, percent } } } }, pity }` | 2/s |

`ShopService.Purchase(player, "crate_ronin")` peut simplement appeler `CrateService.Buy(player, id, 1)`.
Le profil public (`ProfileUpdated`) devrait inclure `inventory.crates` pour l'inventaire.

## 4. Règles Roblox (objets aléatoires payants)
- Les taux sont **affichés avant l'achat** (`GetCrateOdds`) : par rareté et par skin.
- `PolicyService:GetPolicyInfoForPlayerAsync(player).ArePaidRandomItemsRestricted` : achat et ouverture refusés si vrai
  (`CrateConfig.RespectPaidRandomItemsPolicy = true`). Les pièces ne s'achètent pas en Robux aujourd'hui, mais le
  contrôle évite un oubli le jour où ça changera.

## 5. Interfaces (tes contrôleurs)
**Boutique** : carte « Caisse du Ronin » avec prix, boutons ×1 / ×5 / ×10, bouton « Taux » qui affiche `GetCrateOdds`
(obligatoire avant achat), refus affiché tel quel (« Il te manque X pièces »).

**Inventaire** : onglet « Caisses » avec la quantité (×3), bouton « Ouvrir » désactivé pendant l'appel :
```lua
local CrateReveal = require(ReplicatedStorage.Assets.VFX.CrateReveal)
openButton.Active = false
local res = Net.Function("Progression", "OpenCrate"):InvokeServer("crate_ronin")
if res and res.ok then
	local r = res.result
	local item = ItemConfig[r.itemId]
	local handle = CrateReveal.Play({
		itemId = r.itemId, rarity = r.rarity, crateId = r.crateId,
		displayName = item and item.displayName or r.itemId,
		duplicateText = r.duplicate and `Déjà possédé : +{r.refund} pièces` or nil,
	})
	handle.Finished:Wait()
	-- rafraîchir l'inventaire (quantité = r.remaining, nouveau skin)
else
	Notify(res and res.reason or "Ouverture impossible")
end
openButton.Active = true
```
Le résultat est déjà enregistré quand l'animation démarre : fermer le jeu pendant l'animation ne fait rien perdre.

## 6. Ce qu'il faut à Colin de ton côté
Ton accord sur : le schéma (1), les remotes (3), l'emplacement de `CrateConfig` (`Shared/Config`, proposé à Colin pour les
taux, le prix restant dans ton `ItemConfig`) et de `CrateRoll` (`Shared/Util`, ou `Shared/Classes`… à toi de dire).
