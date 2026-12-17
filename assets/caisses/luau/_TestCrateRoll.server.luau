--!strict
-- _TestCrateRoll — CRATE-001/003. Test à lancer en Studio (Run, ou via le MCP), puis à supprimer.
-- Vérifie CrateRoll pour CHAQUE caisse avec le vrai Random de Roblox (graine fixe) : mêmes contrôles que tools/simulate.py.
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local CrateRoll = require(ReplicatedStorage.Shared.Util.CrateRoll)
local CrateConfig = require(ReplicatedStorage.Shared.Config.CrateConfig)

local PLAYERS, ROLLS = 40, 5000 -- 200 000 ouvertures par caisse
local fails = 0
local function check(ok: boolean, msg: string)
	if not ok then
		fails += 1
	end
	print((if ok then "[OK]    " else "[ÉCHEC] ") .. msg)
end

check(#CrateRoll.Validate() == 0, "config valide : " .. table.concat(CrateRoll.Validate(), " ; "))

for crateId, crate in CrateConfig.Crates do
	print("--- " .. crate.name .. " (" .. crateId .. ")")
	local rng = Random.new(7)
	local count: { [string]: number } = {}
	local gapsSum: { [string]: number }, gapsN: { [string]: number }, gapMax: { [string]: number } = {}, {}, {}
	local empty = 0
	for _ = 1, PLAYERS do
		local counters: CrateRoll.Counters = {}
		local last: { [string]: number } = {}
		for i = 1, ROLLS do
			local res = CrateRoll.Roll(crateId, counters, rng)
			if not res then
				empty += 1
				continue
			end
			counters = res.counters
			count[res.rarity] = (count[res.rarity] or 0) + 1
			for tier in crate.pity do
				if CrateRoll.RankOf(res.rarity) >= CrateRoll.RankOf(tier) then
					local gap = i - (last[tier] or 0)
					gapsSum[tier] = (gapsSum[tier] or 0) + gap
					gapsN[tier] = (gapsN[tier] or 0) + 1
					gapMax[tier] = math.max(gapMax[tier] or 0, gap)
					last[tier] = i
				end
			end
		end
	end
	check(empty == 0, "chaque ouverture donne un objet")
	for tier, t in crate.pity do
		local mean = gapsSum[tier] / gapsN[tier]
		local tol = if t.targetMean >= 200 then 0.07 else 0.05
		check(math.abs(mean - t.targetMean) / t.targetMean < tol, `{tier} ou mieux : moyenne {string.format("%.1f", mean)} (visé {t.targetMean})`)
		check(gapMax[tier] <= t.hardPity, `{tier} : écart max {gapMax[tier]} <= {t.hardPity}`)
	end
	local total = PLAYERS * ROLLS
	for id, pct in crate.displayOdds do
		print(`  {id} : {string.format("%.2f", (count[id] or 0) / total * 100)} % observé, {pct} % affiché`)
	end
end
print(if fails == 0 then "_TestCrateRoll : TOUT OK" else `_TestCrateRoll : {fails} ÉCHEC(S)`)
