--!strict
-- _TestCrateRoll — CRATE-001. Test à lancer en Studio (Run, ou via le MCP), puis à supprimer.
-- Vérifie CrateRoll avec le vrai Random de Roblox (graine fixe) : même contrôles que tools/simulate.py.
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local CrateRoll = require(ReplicatedStorage.Shared.Util.CrateRoll)
local CrateConfig = require(ReplicatedStorage.Shared.Config.CrateConfig)

local PLAYERS, ROLLS = 60, 6000 -- 360 000 ouvertures (quelques secondes)
local rng = Random.new(7)
local fails = 0
local function check(ok: boolean, msg: string)
	if not ok then
		fails += 1
	end
	print((if ok then "[OK]    " else "[ÉCHEC] ") .. msg)
end

check(#CrateRoll.Validate() == 0, "config valide : " .. table.concat(CrateRoll.Validate(), " ; "))

local count: { [string]: number } = {}
local gapsSum: { [string]: number }, gapsN: { [string]: number }, gapMax: { [string]: number } = {}, {}, {}
local firstMythSum, firstMythN = 0, 0
local empty = 0
for _ = 1, PLAYERS do
	local counters: CrateRoll.Counters = {}
	local last: { [string]: number } = {}
	local firstMyth: number? = nil
	for i = 1, ROLLS do
		local res = CrateRoll.Roll("crate_ronin", counters, rng)
		if not res then
			empty += 1
			continue
		end
		counters = res.counters
		count[res.rarity] = (count[res.rarity] or 0) + 1
		for tier in CrateConfig.Pity do
			if CrateRoll.RankOf(res.rarity) >= CrateRoll.RankOf(tier) then
				local gap = i - (last[tier] or 0)
				gapsSum[tier] = (gapsSum[tier] or 0) + gap
				gapsN[tier] = (gapsN[tier] or 0) + 1
				gapMax[tier] = math.max(gapMax[tier] or 0, gap)
				last[tier] = i
			end
		end
		if res.rarity == "Mythique" and not firstMyth then
			firstMyth = i
		end
	end
	if firstMyth then
		firstMythSum += firstMyth
		firstMythN += 1
	end
end

check(empty == 0, "chaque ouverture donne un skin")
for tier, t in CrateConfig.Pity do
	local mean = gapsSum[tier] / gapsN[tier]
	local tol = if tier == "Mythique" then 0.06 else 0.04
	check(math.abs(mean - t.targetMean) / t.targetMean < tol, `{tier} ou mieux : moyenne {string.format("%.1f", mean)} (visé {t.targetMean})`)
	check(gapMax[tier] <= t.hardPity, `{tier} : écart max {gapMax[tier]} <= {t.hardPity}`)
end
check(firstMythN == PLAYERS, `tous les joueurs ont eu un Mythique (premier en {string.format("%.1f", firstMythSum / firstMythN)} en moyenne)`)
local total = PLAYERS * ROLLS
for id, pct in CrateConfig.DisplayOdds do
	print(`  {id} : {string.format("%.2f", (count[id] or 0) / total * 100)} % observé, {pct} % affiché`)
end
print(if fails == 0 then "_TestCrateRoll : TOUT OK" else `_TestCrateRoll : {fails} ÉCHEC(S)`)
