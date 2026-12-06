--!strict
-- ReplicatedStorage/Shared/Config/CrateConfig — CRATE-001. FICHIER GÉNÉRÉ par assets/caisses/tools/gen_luau.py
-- depuis assets/caisses/config/crate_config.json : modifier le JSON puis relancer calibrate.py, simulate.py, gen_luau.py.
-- Le prix des caisses n'est PAS ici : il est dans ItemConfig (Hugo), ItemId = id de la caisse, type "Crate".

export type Rarity = { id: string, rank: number, label: string, color: Color3, duplicateRefund: number }
export type Pity = { targetMean: number, softStart: number, softStep: number, hardPity: number, base: number }
export type Crate = { id: string, name: string, description: string, pityGroup: string, maxPerPurchase: number, pool: { [string]: { string } } }

local CrateConfig = {}

CrateConfig.Version = 1
-- Respecter PolicyService.ArePaidRandomItemsRestricted (obligatoire si la devise s'achète un jour en Robux)
CrateConfig.RespectPaidRandomItemsPolicy = true
CrateConfig.OpenCooldown = 1.0 -- secondes entre deux ouvertures (anti double clic, en plus du verrou serveur)
CrateConfig.HistorySize = 20 -- dernières ouvertures gardées dans le profil

CrateConfig.Rarities = {
	{ id = "Rare", rank = 1, label = "Commun / Rare", color = Color3.fromRGB(110, 170, 235), duplicateRefund = 15 },
	{ id = "Epique", rank = 2, label = "Épique", color = Color3.fromRGB(170, 90, 235), duplicateRefund = 60 },
	{ id = "Legendaire", rank = 3, label = "Légendaire", color = Color3.fromRGB(245, 180, 50), duplicateRefund = 250 },
	{ id = "Mythique", rank = 4, label = "Mythique", color = Color3.fromRGB(235, 50, 70), duplicateRefund = 1000 },
} :: { Rarity }

CrateConfig.RarityById = {} :: { [string]: Rarity }
for _, r in CrateConfig.Rarities do
	CrateConfig.RarityById[r.id] = r
end

-- p_T(n) = 1 si n >= hardPity, sinon min(1, base + max(0, n - softStart) * softStep) ; base calibrée pour targetMean
CrateConfig.Pity = {
	Mythique = { targetMean = 300, softStart = 350, softStep = 0.015, hardPity = 420, base = 0.00104678 },
	Legendaire = { targetMean = 50, softStart = 58, softStep = 0.06, hardPity = 72, base = 0.00575182 },
	Epique = { targetMean = 8, softStart = 8, softStep = 0.3, hardPity = 10, base = 0.0337267 },
} :: { [string]: Pity }

-- Taux affichés avant l'achat, en % (part à long terme, pity comprise ; tools/simulate.py)
CrateConfig.DisplayOdds = {
	Rare = 87.51,
	Epique = 10.49,
	Legendaire = 1.67,
	Mythique = 0.33,
} :: { [string]: number }

CrateConfig.Crates = {
	crate_ronin = {
		id = "crate_ronin",
		name = "Caisse du Ronin",
		description = "Un skin d'arme garanti : katana, éventail, shuriken ou sarbacane.",
		pityGroup = "skins_armes",
		maxPerPurchase = 10,
		pool = {
			Rare = { "skin_katana_shirasaya", "skin_fan_tessen", "skin_shuriken_hira", "skin_blowgun_bambou" },
			Epique = { "skin_katana_oni", "skin_fan_karasu", "skin_shuriken_fuma", "skin_blowgun_vipere" },
			Legendaire = { "skin_katana_homura", "skin_fan_raijin", "skin_shuriken_lotus", "skin_blowgun_jade" },
			Mythique = { "skin_katana_tenku", "skin_fan_fujin", "skin_shuriken_eclipse", "skin_blowgun_mukade" },
		},
	},
} :: { [string]: Crate }

-- Arme d'un skin (pour l'animation de révélation) : préfixe de l'ItemId
CrateConfig.WeaponOf = {
	{ prefix = "skin_katana_", weapon = "katana" },
	{ prefix = "skin_fan_", weapon = "eventail" },
	{ prefix = "skin_shuriken_", weapon = "shuriken" },
	{ prefix = "skin_blowgun_", weapon = "sarbacane" },
} :: { { prefix: string, weapon: string } }

return table.freeze(CrateConfig)
