--!strict
-- ServerScriptService/Progression/CrateService — CRATE-002. Propriétaire : Hugo (dossier Progression).
-- Écrit par l'IA de Colin (proposition hugo/PROPOSITION.md), posé avec l'accord de Colin le 06/12/2026 : à relire par Hugo.
-- Chargé par ServerMain (Progression, RunOn = "Lobby" comme ShopService).
--
-- Achat de caisses en pièces, stock dans le profil (avec quantité), ouverture sûre :
--   * tout se passe dans UN SEUL DataService.Update (débit + ajout ; ou retrait de la caisse + tirage + skin + pity),
--     donc pas d'état à moitié appliqué (le mutator est rejeté entier s'il lève une erreur) ;
--   * verrou par joueur + délai CrateConfig.OpenCooldown : un double clic n'ouvre qu'une caisse ;
--   * le tirage est fait par le serveur (CrateRoll + Random du serveur), le client ne reçoit que le résultat ;
--   * doublon : le skin est déjà possédé -> pièces rendues (CrateConfig.Rarities[].duplicateRefund), la caisse compte
--     quand même pour la pity ;
--   * PolicyService.ArePaidRandomItemsRestricted respecté (refus d'achat ET d'ouverture si restreint).
--
-- Profil (changement de schéma, version + migration dans DataService) :
--   inventory.crates = { [crateId]: number }                      -- caisses non ouvertes
--   crateState = { [pityGroup]: { counters = { [rarity]: number }, opened = number }, history = { {crateId, itemId, rarity, duplicate, t} } }
-- Prix : ItemConfig.Items[crateId] = { type = "Crate", name = "Caisse du Ronin", price = 300, assetPath = "Crates/crate_ronin" }

local PolicyService = game:GetService("PolicyService")
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local ServerScriptService = game:GetService("ServerScriptService")

local CrateService = {
	RunOn = "Lobby",
	Priority = 45, -- après ShopService (40)
}

local CrateConfig = require(ReplicatedStorage.Shared.Config.CrateConfig)
local ItemConfig = require(ReplicatedStorage.Shared.Config.ItemConfig).Items
local Log = require(ReplicatedStorage.Shared.Util.Log)
local DataService = require(ServerScriptService.Core.DataService)
local CrateRoll = require(ReplicatedStorage.Shared.Util.CrateRoll)
local Net = require(ReplicatedStorage.Shared.Util.Net)
local T = Net.T
local log = Log.new("CrateService")

local rng = Random.new()
local busy: { [Player]: boolean } = {}
local lastOpen: { [Player]: number } = {}
local restricted: { [Player]: boolean } = {}

export type OpenResult = {
	crateId: string,
	itemId: string,
	rarity: string,
	duplicate: boolean,
	refund: number,
	remaining: number,
	pity: { [string]: number }, -- compteurs après l'ouverture (affichage « Mythique garanti dans N »)
}

local function isRestricted(player: Player): boolean
	if not CrateConfig.RespectPaidRandomItemsPolicy then
		return false
	end
	local cached = restricted[player]
	if cached ~= nil then
		return cached
	end
	local ok, info = pcall(PolicyService.GetPolicyInfoForPlayerAsync, PolicyService, player)
	local value = (not ok) or (info and info.ArePaidRandomItemsRestricted) == true -- en cas d'erreur : prudence, refus
	if ok then
		restricted[player] = value
	end
	return value
end

-- Achat de `quantity` caisses. Renvoie (ok, reason?, newCount?)
function CrateService.Buy(player: Player, crateId: string, quantity: number): (boolean, string?, number?)
	local crate = CrateConfig.Crates[crateId]
	local item = ItemConfig[crateId]
	if not crate or not item or item.type ~= "Crate" or type(item.price) ~= "number" then
		return false, "Caisse inconnue"
	end
	if quantity ~= math.floor(quantity) or quantity < 1 or quantity > crate.maxPerPurchase then
		return false, "Quantité invalide"
	end
	if isRestricted(player) then
		return false, "Les caisses ne sont pas disponibles dans ton pays"
	end
	if busy[player] then
		return false, "Patiente un instant"
	end
	local cost = item.price * quantity
	local current = DataService.GetData(player)
	if not current then
		return false, "Profil pas encore chargé"
	end
	if current.coins < cost then
		return false, `Il te manque {cost - current.coins} pièces`
	end
	busy[player] = true
	local reason: string? = nil
	local newCount = 0
	local ok = DataService.Update(player, function(data)
		if data.coins < cost then
			reason = `Il te manque {cost - data.coins} pièces`
			error("insufficient") -- annule la mise à jour
		end
		data.coins -= cost
		data.inventory.crates = data.inventory.crates or {}
		newCount = (data.inventory.crates[crateId] or 0) + quantity
		data.inventory.crates[crateId] = newCount
	end)
	busy[player] = nil
	if not ok then
		return false, reason or "Achat impossible, réessaie"
	end
	log.Info(`{player.Name} achète {quantity} × {crateId} pour {cost} pièces`)
	task.spawn(DataService.ForceSave, player)
	return true, nil, newCount
end

-- Ouverture d'une caisse possédée. Renvoie (ok, reason?, result?)
function CrateService.Open(player: Player, crateId: string): (boolean, string?, OpenResult?)
	local crate = CrateConfig.Crates[crateId]
	if not crate then
		return false, "Caisse inconnue"
	end
	if isRestricted(player) then
		return false, "Les caisses ne sont pas disponibles dans ton pays"
	end
	local current = DataService.GetData(player)
	if not current then
		return false, "Profil pas encore chargé"
	end
	if ((current.inventory :: any).crates or {})[crateId] == nil then
		return false, "Tu n'as pas cette caisse"
	end
	local now = os.clock()
	if busy[player] or now - (lastOpen[player] or 0) < CrateConfig.OpenCooldown then
		return false, "Ouverture déjà en cours"
	end
	busy[player] = true
	lastOpen[player] = now
	local result: OpenResult? = nil
	local reason: string? = nil
	local ok = DataService.Update(player, function(data)
		local crates = data.inventory.crates or {}
		local have = crates[crateId] or 0
		if have < 1 then
			reason = "Tu n'as pas cette caisse"
			error("no crate")
		end
		data.crateState = data.crateState or { history = {} }
		local group = data.crateState[crate.pityGroup] or { counters = {}, opened = 0 }
		local roll = CrateRoll.Roll(crateId, group.counters, rng)
		if not roll then
			reason = "Caisse vide (config)"
			error("bad config")
		end
		-- tout est appliqué ensemble : caisse retirée, pity, skin ou remboursement, historique
		crates[crateId] = if have - 1 > 0 then have - 1 else nil
		data.inventory.crates = crates
		group.counters = roll.counters
		group.opened += 1
		data.crateState[crate.pityGroup] = group
		local duplicate = data.inventory.owned[roll.itemId] == true
		local refund = 0
		if duplicate then
			refund = CrateConfig.RarityById[roll.rarity].duplicateRefund
			data.coins += refund
		else
			data.inventory.owned[roll.itemId] = true
		end
		local history = data.crateState.history or {}
		table.insert(history, 1, { crateId = crateId, itemId = roll.itemId, rarity = roll.rarity, duplicate = duplicate, t = os.time() })
		while #history > CrateConfig.HistorySize do
			table.remove(history)
		end
		data.crateState.history = history
		result = {
			crateId = crateId,
			itemId = roll.itemId,
			rarity = roll.rarity,
			duplicate = duplicate,
			refund = refund,
			remaining = have - 1,
			pity = roll.counters,
		}
	end)
	busy[player] = nil
	if not ok or not result then
		return false, reason or "Ouverture impossible, réessaie"
	end
	local r = result :: OpenResult
	log.Info(`{player.Name} ouvre {crateId} : {r.itemId} ({r.rarity}){if r.duplicate then ` doublon, +{r.refund} pièces` else ""}`)
	task.spawn(DataService.ForceSave, player)
	return true, nil, result
end

function CrateService.GetCrates(player: Player): { [string]: number }
	local data = DataService.GetData(player)
	return if data and (data.inventory :: any).crates then (data.inventory :: any).crates else {}
end

function CrateService.Init() end

function CrateService.Start()
	local problems = CrateRoll.Validate()
	assert(#problems == 0, "CrateConfig invalide : " .. table.concat(problems, " ; "))
	for crateId in CrateConfig.Crates do
		assert(ItemConfig[crateId] and ItemConfig[crateId].type == "Crate", `ItemConfig : caisse {crateId} manquante`)
	end

	Net.OnServerInvoke(Net.Function("Progression", "BuyCrate"), {
		rate = { 2, 1 },
		args = { T.string(32), T.integer(1, 10) },
	}, function(player: Player, crateId: string, quantity: number)
		local ok, reason, count = CrateService.Buy(player, crateId, quantity)
		return { ok = ok, reason = reason, count = count }
	end)

	Net.OnServerInvoke(Net.Function("Progression", "OpenCrate"), {
		rate = { 2, 1 },
		args = { T.string(32) },
	}, function(player: Player, crateId: string)
		local ok, reason, result = CrateService.Open(player, crateId)
		return { ok = ok, reason = reason, result = result }
	end)

	Net.OnServerInvoke(Net.Function("Progression", "GetCrateOdds"), {
		rate = { 2, 1 },
		args = { T.string(32) },
	}, function(_player: Player, crateId: string)
		local odds = CrateRoll.GetOdds(crateId)
		local item = ItemConfig[crateId]
		if not odds or not item then
			return nil
		end
		local crate = CrateConfig.Crates[crateId]
		return {
			crateId = crateId,
			name = crate.name,
			description = crate.description,
			price = item.price,
			maxPerPurchase = crate.maxPerPurchase,
			odds = odds,
			-- CRATE-003 : pity propre à chaque caisse ({ [rareté] = garanti au plus tard à la N-ième ouverture })
			pity = (function()
				local out = {}
				for tier, t in crate.pity do
					out[tier] = t.hardPity
				end
				return out
			end)(),
		}
	end)

	Players.PlayerRemoving:Connect(function(player)
		busy[player] = nil
		lastOpen[player] = nil
		restricted[player] = nil
	end)
end

return CrateService
