--!strict
-- ReplicatedStorage/Shared/Util/CrateRoll — CRATE-001 (IA de Colin ; dossier Shared/Util = Hugo : à poser avec son accord)
-- Tirage d'une caisse : fonction PURE (aucun service, aucun DataStore), appelée par le serveur seulement.
-- Même algorithme que assets/caisses/tools/crate_model.py (outils de calibrage et de simulation) : changer les deux.
--
-- Formule (taux dans CrateConfig, générés depuis config/crate_config.json) :
--   pour chaque palier T avec pity (Mythique, Legendaire, Epique), n = ouvertures depuis le dernier T-ou-mieux, celle-ci comprise ;
--   p_T(n) = 1 si n >= hardPity, sinon min(1, base + max(0, n - softStart) * softStep)
--   un seul nombre u dans [0, 1[ ; P(T ou mieux) = max(p_T(n), P(palier au-dessus ou mieux)) ;
--   palier = le plus rare T tel que u < P(T ou mieux), sinon Commun / Rare. Puis un skin au hasard (uniforme) dans la réserve.
--   Une caisse donne TOUJOURS un skin : si la réserve d'un palier est vide, on prend le palier non vide suivant.

local CrateConfig = require(script.Parent.Parent.Config.CrateConfig) -- adapter le chemin à l'emplacement retenu

export type Counters = { [string]: number } -- palier -> ouvertures depuis le dernier palier-ou-mieux
export type RollResult = { itemId: string, rarity: string, counters: Counters }

local CrateRoll = {}

local rankOf: { [string]: number } = {}
local lowest: string = ""
local lowestRank = math.huge
for _, r in CrateConfig.Rarities do
	rankOf[r.id] = r.rank
	if r.rank < lowestRank then
		lowest, lowestRank = r.id, r.rank
	end
end
local byRankDesc: { string } = {}
for _, r in CrateConfig.Rarities do
	table.insert(byRankDesc, r.id)
end
table.sort(byRankDesc, function(a, b)
	return rankOf[a] > rankOf[b]
end)
-- paliers avec pity d'une caisse, du plus rare au moins rare (chaque caisse a sa pity, calibrée pour sa réserve)
local function pityOrder(crate: any): { string }
	local out = {}
	for _, id in byRankDesc do
		if crate.pity[id] then
			table.insert(out, id)
		end
	end
	return out
end

-- Probabilité d'obtenir le palier (ou mieux) à la n-ième ouverture depuis le dernier (n >= 1), pour une caisse.
function CrateRoll.Chance(crateId: string, tier: string, n: number): number
	local crate = CrateConfig.Crates[crateId]
	local t = crate and crate.pity[tier]
	if not t then
		return 0
	end
	if n >= t.hardPity then
		return 1
	end
	return math.min(1, t.base + math.max(0, n - t.softStart) * t.softStep)
end

function CrateRoll.RankOf(rarity: string): number
	return rankOf[rarity] or 0
end

-- counters : copie lue dans le profil (jamais modifiée). rng : Random du serveur (graine fixe dans les tests).
function CrateRoll.Roll(crateId: string, counters: Counters?, rng: Random): RollResult?
	local crate = CrateConfig.Crates[crateId]
	if not crate then
		return nil
	end
	local c: Counters = counters or {}
	local u = rng:NextNumber()
	local chosen, cum = lowest, 0
	local order = pityOrder(crate)
	for _, tier in order do
		cum = math.max(cum, CrateRoll.Chance(crateId, tier, (c[tier] or 0) + 1))
		if u < cum then
			chosen = tier
			break
		end
	end
	-- repli : une caisse donne toujours un skin
	local idx = table.find(byRankDesc, chosen) or 1
	for _ = 1, #byRankDesc do
		local pool = crate.pool[byRankDesc[idx]]
		if pool and #pool > 0 then
			break
		end
		idx = idx % #byRankDesc + 1
	end
	chosen = byRankDesc[idx]
	local pool = crate.pool[chosen]
	if not pool or #pool == 0 then
		return nil -- caisse sans aucun skin : config invalide (vérifiée par CrateRoll.Validate)
	end
	local itemId = pool[math.floor(rng:NextNumber() * #pool) + 1]
	local nextCounters: Counters = {}
	for _, tier in order do
		nextCounters[tier] = if rankOf[chosen] >= rankOf[tier] then 0 else (c[tier] or 0) + 1
	end
	return { itemId = itemId, rarity = chosen, counters = nextCounters }
end

-- Taux à afficher avant l'achat (moyennes à long terme, pity comprise), lus dans CrateConfig.Crates[id].displayOdds.
function CrateRoll.GetOdds(crateId: string): { { rarity: string, label: string, percent: number, items: { { itemId: string, percent: number } } } }?
	local crate = CrateConfig.Crates[crateId]
	if not crate then
		return nil
	end
	local out = {}
	for _, id in byRankDesc do
		local pool = crate.pool[id] or {}
		local pct = crate.displayOdds[id] or 0
		local items = {}
		for _, itemId in pool do
			table.insert(items, { itemId = itemId, percent = if #pool > 0 then pct / #pool else 0 })
		end
		table.insert(out, { rarity = id, label = CrateConfig.RarityById[id].label, percent = pct, items = items })
	end
	return out
end

-- Vérifie la config (à appeler une fois au démarrage du serveur) : renvoie la liste des problèmes.
function CrateRoll.Validate(): { string }
	local problems = {}
	for crateId, crate in CrateConfig.Crates do
		local total = 0
		for tier, pool in crate.pool do
			if not rankOf[tier] then
				table.insert(problems, `{crateId} : rareté inconnue {tier}`)
			end
			total += #pool
		end
		if total == 0 then
			table.insert(problems, `{crateId} : aucune récompense`)
		end
		for tier, t in crate.pity do
			if t.softStart >= t.hardPity or t.base <= 0 or t.base > 1 then
				table.insert(problems, `{crateId} : pity {tier} invalide`)
			end
		end
	end
	return problems
end

return CrateRoll
