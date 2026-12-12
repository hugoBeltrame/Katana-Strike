--!strict
-- ReplicatedStorage/Shared/Config/CrateConfig — CRATE-001. FICHIER GÉNÉRÉ par assets/caisses/tools/gen_luau.py
-- depuis assets/caisses/config/crate_config.json : modifier le JSON puis relancer calibrate.py, simulate.py, gen_luau.py.
-- Le prix des caisses n'est PAS ici : il est dans ItemConfig (Hugo), ItemId = id de la caisse, type "Crate".

export type Rarity = { id: string, rank: number, label: string, color: Color3, duplicateRefund: number }
export type Pity = { targetMean: number, softStart: number, softStep: number, hardPity: number, base: number }
export type Crate = { id: string, name: string, shortName: string?, description: string, kind: string, color: Color3, pityGroup: string, maxPerPurchase: number, pool: { [string]: { string } }, pity: { [string]: Pity }, displayOdds: { [string]: number } }

local CrateConfig = {}

CrateConfig.Version = 1
-- Respecter PolicyService.ArePaidRandomItemsRestricted (obligatoire si la devise s'achète un jour en Robux)
CrateConfig.RespectPaidRandomItemsPolicy = true
CrateConfig.OpenCooldown = 1.0 -- secondes entre deux ouvertures (anti double clic, en plus du verrou serveur)
CrateConfig.HistorySize = 20 -- dernières ouvertures gardées dans le profil

CrateConfig.Rarities = {
	{ id = "Commun", rank = 1, label = "Commun", color = Color3.fromRGB(165, 170, 182), duplicateRefund = 8 },
	{ id = "Rare", rank = 2, label = "Rare", color = Color3.fromRGB(95, 160, 255), duplicateRefund = 15 },
	{ id = "Epique", rank = 3, label = "Épique", color = Color3.fromRGB(170, 90, 235), duplicateRefund = 60 },
	{ id = "Legendaire", rank = 4, label = "Légendaire", color = Color3.fromRGB(245, 180, 50), duplicateRefund = 250 },
	{ id = "Mythique", rank = 5, label = "Mythique", color = Color3.fromRGB(235, 50, 70), duplicateRefund = 1000 },
} :: { Rarity }

CrateConfig.RarityById = {} :: { [string]: Rarity }
for _, r in CrateConfig.Rarities do
	CrateConfig.RarityById[r.id] = r
end

-- Modèles de pity (chaque caisse a sa propre copie calibrée dans Crates[id].pity, paliers présents seulement)
-- p_T(n) = 1 si n >= hardPity, sinon min(1, base + max(0, n - softStart) * softStep) ; base calibrée pour targetMean
CrateConfig.Pity = {
	Mythique = { targetMean = 300, softStart = 350, softStep = 0.015, hardPity = 420, base = 0.00104678 },
	Legendaire = { targetMean = 50, softStart = 58, softStep = 0.06, hardPity = 72, base = 0.00575182 },
	Epique = { targetMean = 8, softStart = 8, softStep = 0.3, hardPity = 10, base = 0.0337267 },
	Rare = { targetMean = 2.2, softStart = 2, softStep = 0.2, hardPity = 4, base = 0.4 },
} :: { [string]: Pity }

CrateConfig.Crates = {
	crate_ronin = {
		id = "crate_ronin",
		name = "Caisse du Ronin",
		shortName = "Ronin", -- onglet de la boutique
		description = "Un skin d'arme garanti : katana, éventail, shuriken ou sarbacane.",
		kind = "weapon", -- weapon | title | effect (animation de révélation)
		color = Color3.fromRGB(70, 14, 18), -- laque de la caisse
		pityGroup = "skins_armes",
		maxPerPurchase = 10,
		pool = {
			Commun = { "skin_katana_tetsu", "skin_fan_ita", "skin_shuriken_tetsu", "skin_blowgun_take", "skin_blowgun_cerisier", "skin_blowgun_chasse", "skin_blowgun_fer", "skin_blowgun_roseau", "skin_fan_bambou", "skin_fan_gunsen", "skin_fan_uchiwa", "skin_fan_washi", "skin_katana_ashigaru", "skin_katana_bokken", "skin_katana_minarai", "skin_katana_wakizashi", "skin_shuriken_bo", "skin_shuriken_happo", "skin_shuriken_juji", "skin_shuriken_kunai" },
			Rare = { "skin_katana_shirasaya", "skin_fan_tessen", "skin_shuriken_hira", "skin_blowgun_bambou" },
			Epique = { "skin_katana_oni", "skin_fan_karasu", "skin_shuriken_fuma", "skin_blowgun_vipere" },
			Legendaire = { "skin_katana_homura", "skin_fan_raijin", "skin_shuriken_lotus", "skin_blowgun_jade" },
			Mythique = { "skin_katana_tenku", "skin_fan_fujin", "skin_shuriken_eclipse", "skin_blowgun_mukade" },
		},
		pity = {
			Mythique = { targetMean = 300, softStart = 350, softStep = 0.015, hardPity = 420, base = 0.00104678 },
			Legendaire = { targetMean = 50, softStart = 58, softStep = 0.06, hardPity = 72, base = 0.00575182 },
			Epique = { targetMean = 8, softStart = 8, softStep = 0.3, hardPity = 10, base = 0.0337267 },
			Rare = { targetMean = 2.2, softStart = 2, softStep = 0.2, hardPity = 4, base = 0.34040416 },
		},
		displayOdds = { -- % affichés avant l'achat (simulate.py)
			Mythique = 0.33,
			Legendaire = 1.66,
			Epique = 10.48,
			Rare = 32.98,
			Commun = 54.55,
		},
	},
	crate_katana = {
		id = "crate_katana",
		name = "Caisse du Katana",
		shortName = "Katana", -- onglet de la boutique
		description = "Un skin de katana garanti.",
		kind = "weapon", -- weapon | title | effect (animation de révélation)
		color = Color3.fromRGB(18, 18, 22), -- laque de la caisse
		pityGroup = "crate_katana",
		maxPerPurchase = 10,
		pool = {
			Commun = { "skin_katana_tetsu", "skin_katana_ashigaru", "skin_katana_bokken", "skin_katana_minarai", "skin_katana_wakizashi" },
			Rare = { "skin_katana_shirasaya", "skin_katana_crimson" },
			Epique = { "skin_katana_oni", "skin_katana_moonlight" },
			Legendaire = { "skin_katana_homura", "skin_katana_or" },
			Mythique = { "skin_katana_tenku" },
		},
		pity = {
			Mythique = { targetMean = 300, softStart = 350, softStep = 0.015, hardPity = 420, base = 0.00104678 },
			Legendaire = { targetMean = 50, softStart = 58, softStep = 0.06, hardPity = 72, base = 0.00575182 },
			Epique = { targetMean = 8, softStart = 8, softStep = 0.3, hardPity = 10, base = 0.0337267 },
			Rare = { targetMean = 2.2, softStart = 2, softStep = 0.2, hardPity = 4, base = 0.34040416 },
		},
		displayOdds = { -- % affichés avant l'achat (simulate.py)
			Mythique = 0.33,
			Legendaire = 1.66,
			Epique = 10.48,
			Rare = 32.98,
			Commun = 54.55,
		},
	},
	crate_eventail = {
		id = "crate_eventail",
		name = "Caisse de l'Éventail",
		shortName = "Éventail", -- onglet de la boutique
		description = "Un skin d'éventail garanti.",
		kind = "weapon", -- weapon | title | effect (animation de révélation)
		color = Color3.fromRGB(46, 22, 78), -- laque de la caisse
		pityGroup = "crate_eventail",
		maxPerPurchase = 10,
		pool = {
			Commun = { "skin_fan_ita", "skin_fan_bambou", "skin_fan_gunsen", "skin_fan_uchiwa", "skin_fan_washi" },
			Rare = { "skin_fan_tessen" },
			Epique = { "skin_fan_karasu" },
			Legendaire = { "skin_fan_raijin" },
			Mythique = { "skin_fan_fujin" },
		},
		pity = {
			Mythique = { targetMean = 300, softStart = 350, softStep = 0.015, hardPity = 420, base = 0.00104678 },
			Legendaire = { targetMean = 50, softStart = 58, softStep = 0.06, hardPity = 72, base = 0.00575182 },
			Epique = { targetMean = 8, softStart = 8, softStep = 0.3, hardPity = 10, base = 0.0337267 },
			Rare = { targetMean = 2.2, softStart = 2, softStep = 0.2, hardPity = 4, base = 0.34040416 },
		},
		displayOdds = { -- % affichés avant l'achat (simulate.py)
			Mythique = 0.33,
			Legendaire = 1.66,
			Epique = 10.48,
			Rare = 32.98,
			Commun = 54.55,
		},
	},
	crate_sarbacane = {
		id = "crate_sarbacane",
		name = "Caisse de la Sarbacane",
		shortName = "Sarbacane", -- onglet de la boutique
		description = "Un skin de sarbacane garanti.",
		kind = "weapon", -- weapon | title | effect (animation de révélation)
		color = Color3.fromRGB(18, 58, 36), -- laque de la caisse
		pityGroup = "crate_sarbacane",
		maxPerPurchase = 10,
		pool = {
			Commun = { "skin_blowgun_take", "skin_blowgun_cerisier", "skin_blowgun_chasse", "skin_blowgun_fer", "skin_blowgun_roseau" },
			Rare = { "skin_blowgun_bambou" },
			Epique = { "skin_blowgun_vipere" },
			Legendaire = { "skin_blowgun_jade" },
			Mythique = { "skin_blowgun_mukade" },
		},
		pity = {
			Mythique = { targetMean = 300, softStart = 350, softStep = 0.015, hardPity = 420, base = 0.00104678 },
			Legendaire = { targetMean = 50, softStart = 58, softStep = 0.06, hardPity = 72, base = 0.00575182 },
			Epique = { targetMean = 8, softStart = 8, softStep = 0.3, hardPity = 10, base = 0.0337267 },
			Rare = { targetMean = 2.2, softStart = 2, softStep = 0.2, hardPity = 4, base = 0.34040416 },
		},
		displayOdds = { -- % affichés avant l'achat (simulate.py)
			Mythique = 0.33,
			Legendaire = 1.66,
			Epique = 10.48,
			Rare = 32.98,
			Commun = 54.55,
		},
	},
	crate_shuriken = {
		id = "crate_shuriken",
		name = "Caisse du Shuriken",
		shortName = "Shuriken", -- onglet de la boutique
		description = "Un skin de shuriken garanti.",
		kind = "weapon", -- weapon | title | effect (animation de révélation)
		color = Color3.fromRGB(26, 40, 64), -- laque de la caisse
		pityGroup = "crate_shuriken",
		maxPerPurchase = 10,
		pool = {
			Commun = { "skin_shuriken_tetsu", "skin_shuriken_bo", "skin_shuriken_happo", "skin_shuriken_juji", "skin_shuriken_kunai" },
			Rare = { "skin_shuriken_hira", "skin_shuriken_jade" },
			Epique = { "skin_shuriken_fuma", "skin_shuriken_ember" },
			Legendaire = { "skin_shuriken_lotus" },
			Mythique = { "skin_shuriken_eclipse" },
		},
		pity = {
			Mythique = { targetMean = 300, softStart = 350, softStep = 0.015, hardPity = 420, base = 0.00104678 },
			Legendaire = { targetMean = 50, softStart = 58, softStep = 0.06, hardPity = 72, base = 0.00575182 },
			Epique = { targetMean = 8, softStart = 8, softStep = 0.3, hardPity = 10, base = 0.0337267 },
			Rare = { targetMean = 2.2, softStart = 2, softStep = 0.2, hardPity = 4, base = 0.34040416 },
		},
		displayOdds = { -- % affichés avant l'achat (simulate.py)
			Mythique = 0.33,
			Legendaire = 1.66,
			Epique = 10.48,
			Rare = 32.98,
			Commun = 54.55,
		},
	},
	crate_titres = {
		id = "crate_titres",
		name = "Caisse des Titres",
		shortName = "Titres", -- onglet de la boutique
		description = "Un titre garanti, affiché sous ton pseudo.",
		kind = "title", -- weapon | title | effect (animation de révélation)
		color = Color3.fromRGB(96, 70, 18), -- laque de la caisse
		pityGroup = "crate_titres",
		maxPerPurchase = 10,
		pool = {
			Commun = { "title_ashigaru", "title_kohai", "title_vagabond" },
			Rare = { "title_kenshi", "title_shinobi", "title_yojimbo" },
			Epique = { "title_hatamoto", "title_kage", "title_tengu" },
			Legendaire = { "title_daimyo", "title_kensei", "title_oni_gari" },
			Mythique = { "title_shogun", "title_kami", "title_ryu" },
		},
		pity = {
			Mythique = { targetMean = 300, softStart = 350, softStep = 0.015, hardPity = 420, base = 0.00104678 },
			Legendaire = { targetMean = 50, softStart = 58, softStep = 0.06, hardPity = 72, base = 0.00575182 },
			Epique = { targetMean = 8, softStart = 8, softStep = 0.3, hardPity = 10, base = 0.0337267 },
			Rare = { targetMean = 2.2, softStart = 2, softStep = 0.2, hardPity = 4, base = 0.34040416 },
		},
		displayOdds = { -- % affichés avant l'achat (simulate.py)
			Mythique = 0.33,
			Legendaire = 1.66,
			Epique = 10.48,
			Rare = 32.98,
			Commun = 54.55,
		},
	},
	crate_effets = {
		id = "crate_effets",
		name = "Caisse des Effets",
		shortName = "Effets", -- onglet de la boutique
		description = "Un effet de particules garanti autour de ton personnage.",
		kind = "effect", -- weapon | title | effect (animation de révélation)
		color = Color3.fromRGB(16, 62, 70), -- laque de la caisse
		pityGroup = "crate_effets",
		maxPerPurchase = 10,
		pool = {
			Commun = { "effect_poussiere", "effect_lucioles" },
			Rare = { "effect_rosee", "effect_brume" },
			Epique = { "effect_kitsunebi", "effect_momiji" },
			Legendaire = { "effect_hinotama", "effect_yuki" },
			Mythique = { "effect_ryujin" },
		},
		pity = {
			Mythique = { targetMean = 300, softStart = 350, softStep = 0.015, hardPity = 420, base = 0.00104678 },
			Legendaire = { targetMean = 50, softStart = 58, softStep = 0.06, hardPity = 72, base = 0.00575182 },
			Epique = { targetMean = 8, softStart = 8, softStep = 0.3, hardPity = 10, base = 0.0337267 },
			Rare = { targetMean = 2.2, softStart = 2, softStep = 0.2, hardPity = 4, base = 0.34040416 },
		},
		displayOdds = { -- % affichés avant l'achat (simulate.py)
			Mythique = 0.33,
			Legendaire = 1.66,
			Epique = 10.48,
			Rare = 32.98,
			Commun = 54.55,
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
