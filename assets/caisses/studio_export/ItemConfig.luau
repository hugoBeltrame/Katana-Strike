--!strict
-- ItemConfig : catalogue des cosmétiques (identifiants uniques, type, prix, rareté, visuel).
-- Propriétaire : Hugo · Tâche : INV-001 · Visuels : ReplicatedStorage/Assets/Cosmetics/<id> (Colin, COS-001)
-- RÈGLE : un cosmétique ne change JAMAIS une valeur de combat (hitbox, portée, vitesse, dégâts).
--
-- type : "KatanaSkin" | "ShurikenSkin" | "FanSkin" | "BlowgunSkin" | "Effect" | "Title" | "Crate" (D-036 : FanSkin / BlowgunSkin ;
--        CRATE-002 : "Crate" = caisse de skins, achetée et ouverte par CrateService, jamais dans inventory.owned)
-- price : prix en pièces dans la boutique ; nil = pas en vente (récompense de niveau ou de saison uniquement).
-- D-040 : la boutique ne vend plus QUE les caisses (ShopService refuse tout autre type) ; le prix des skins reste ici
--         à titre de valeur indicative, il n'est plus utilisé pour un achat.
-- Ajouter un objet = ajouter une entrée ici (et son visuel dans Assets/Cosmetics), rien d'autre.

local function deepFreeze<T>(t: T): T
	for _, value in t :: any do
		if type(value) == "table" and not table.isfrozen(value) then
			deepFreeze(value)
		end
	end
	return table.freeze(t :: any) :: any
end

local Items = {
	-- Skins de katana
	skin_katana_crimson = { type = "KatanaSkin", classId = "Katana", name = "Lame pourpre", rarity = "Rare", price = 400 },
	skin_katana_moonlight = { type = "KatanaSkin", classId = "Katana", name = "Clair de lune", rarity = "Épique", price = 900 },
	skin_katana_obsidian = { type = "KatanaSkin", classId = "Katana", name = "Obsidienne", rarity = "Légendaire", price = nil },
	skin_katana_or = { type = "KatanaSkin", classId = "Katana", name = "Lame d'or", rarity = "Légendaire", price = 2000 }, -- COS-003 (modèle de Colin)
	-- Skins de shuriken
	skin_shuriken_jade = { type = "ShurikenSkin", classId = "Shuriken", name = "Étoile de jade", rarity = "Rare", price = 400 },
	skin_shuriken_ember = { type = "ShurikenSkin", classId = "Shuriken", name = "Braise", rarity = "Épique", price = 900 },
	-- COS-004 / COS-005 (D-036) : 16 skins Blender de Colin, modèles dans Assets/Cosmetics/<id>, animations dans Assets/Animations/WeaponSkins
	skin_katana_shirasaya = { type = "KatanaSkin", classId = "Katana", name = "Shirasaya de cerisier", rarity = "Rare", price = 500 },
	skin_katana_oni = { type = "KatanaSkin", classId = "Katana", name = "Kiba de l'Oni", rarity = "Épique", price = 1000 },
	skin_katana_homura = { type = "KatanaSkin", classId = "Katana", name = "Homura, la lame brisée", rarity = "Légendaire", price = 2000 },
	skin_katana_tenku = { type = "KatanaSkin", classId = "Katana", name = "Tenkū, la lame céleste", rarity = "Mythique", price = 3500 },
	skin_shuriken_hira = { type = "ShurikenSkin", classId = "Shuriken", name = "Hira-shuriken d'argent", rarity = "Rare", price = 500 },
	skin_shuriken_fuma = { type = "ShurikenSkin", classId = "Shuriken", name = "Fūma démoniaque", rarity = "Épique", price = 1000 },
	skin_shuriken_lotus = { type = "ShurikenSkin", classId = "Shuriken", name = "Lotus tournoyant", rarity = "Légendaire", price = 2000 },
	skin_shuriken_eclipse = { type = "ShurikenSkin", classId = "Shuriken", name = "Éclipse noire", rarity = "Mythique", price = 3500 },
	skin_fan_tessen = { type = "FanSkin", classId = "Fan", name = "Tessen laqué", rarity = "Rare", price = 500 },
	skin_fan_karasu = { type = "FanSkin", classId = "Fan", name = "Aile du tengu corbeau", rarity = "Épique", price = 1000 },
	skin_fan_raijin = { type = "FanSkin", classId = "Fan", name = "Roue du Raijin", rarity = "Légendaire", price = 2000 },
	skin_fan_fujin = { type = "FanSkin", classId = "Fan", name = "Fūjin, l'œil du typhon", rarity = "Mythique", price = 3500 },
	skin_blowgun_bambou = { type = "BlowgunSkin", classId = "Blowgun", name = "Fukiya de bambou noble", rarity = "Rare", price = 500 },
	skin_blowgun_vipere = { type = "BlowgunSkin", classId = "Blowgun", name = "Crochet de la vipère", rarity = "Épique", price = 1000 },
	skin_blowgun_jade = { type = "BlowgunSkin", classId = "Blowgun", name = "Souffle de jade", rarity = "Légendaire", price = 2000 },
	skin_blowgun_mukade = { type = "BlowgunSkin", classId = "Blowgun", name = "Ōmukade, le mille-pattes céleste", rarity = "Mythique", price = 3500 },
	-- D-041 (IA de Hugo) : 4 skins de rareté Commun, sobres (blender/common_skins_ks.py), uniquement dans les caisses
	skin_katana_tetsu = { type = "KatanaSkin", classId = "Katana", name = "Lame de fer brut", rarity = "Commun", price = nil },
	skin_shuriken_tetsu = { type = "ShurikenSkin", classId = "Shuriken", name = "Shuriken de fer brut", rarity = "Commun", price = nil },
	skin_fan_ita = { type = "FanSkin", classId = "Fan", name = "Éventail de bois", rarity = "Commun", price = nil },
	skin_blowgun_take = { type = "BlowgunSkin", classId = "Blowgun", name = "Bambou simple", rarity = "Commun", price = nil },
	-- Effets visuels
	effect_sakura = { type = "Effect", name = "Pétales de sakura", rarity = "Épique", price = 1200 },
	effect_thunder = { type = "Effect", name = "Foudre", rarity = "Légendaire", price = nil },
	-- Titres
	title_apprenti = { type = "Title", name = "Apprenti", rarity = "Commun", price = nil },
	title_ronin = { type = "Title", name = "Rōnin", rarity = "Rare", price = 300 },
	title_sensei = { type = "Title", name = "Sensei", rarity = "Épique", price = nil },
	-- Récompenses de saison (RankConfig.SeasonRewards)
	title_s1_veteran = { type = "Title", name = "Vétéran · Saison 1", rarity = "Rare", price = nil },
	title_s1_champion = { type = "Title", name = "Champion · Saison 1", rarity = "Légendaire", price = nil },
	-- Caisses de skins (CRATE-002) : taux et réserve dans Shared/Config/CrateConfig, modèle dans Assets/Cosmetics/Crates/<id>
	crate_ronin = { type = "Crate", name = "Caisse du Ronin", rarity = "Rare", price = 300, assetPath = "Crates/crate_ronin" },
	-- Caisses par arme (Colin, 2026-12-11) : contenu dans CrateConfig.Crates, modèles dans Assets/Cosmetics/Crates/<id>
	crate_katana = { type = "Crate", name = "Caisse du Katana", rarity = "Rare", price = 300, assetPath = "Crates/crate_katana" },
	crate_eventail = { type = "Crate", name = "Caisse de l'Éventail", rarity = "Rare", price = 300, assetPath = "Crates/crate_eventail" },
	crate_sarbacane = { type = "Crate", name = "Caisse de la Sarbacane", rarity = "Rare", price = 300, assetPath = "Crates/crate_sarbacane" },
	crate_shuriken = { type = "Crate", name = "Caisse du Shuriken", rarity = "Rare", price = 300, assetPath = "Crates/crate_shuriken" },
	crate_titres = { type = "Crate", name = "Caisse des Titres", rarity = "Rare", price = 300, assetPath = "Crates/crate_titres" },
	crate_effets = { type = "Crate", name = "Caisse des Effets", rarity = "Rare", price = 300, assetPath = "Crates/crate_effets" },
	-- Titres des caisses (Colin, 2026-12-11) : uniquement dans crate_titres (les titres de niveau et de saison restent exclusifs)
	title_ashigaru = { type = "Title", name = "Ashigaru", rarity = "Commun", price = nil },
	title_kohai = { type = "Title", name = "Kōhai", rarity = "Commun", price = nil },
	title_vagabond = { type = "Title", name = "Vagabond", rarity = "Commun", price = nil },
	title_kenshi = { type = "Title", name = "Kenshi", rarity = "Rare", price = nil },
	title_shinobi = { type = "Title", name = "Shinobi", rarity = "Rare", price = nil },
	title_yojimbo = { type = "Title", name = "Yōjinbō", rarity = "Rare", price = nil },
	title_hatamoto = { type = "Title", name = "Hatamoto", rarity = "Épique", price = nil },
	title_kage = { type = "Title", name = "Ombre de la lune", rarity = "Épique", price = nil },
	title_tengu = { type = "Title", name = "Disciple du Tengu", rarity = "Épique", price = nil },
	title_daimyo = { type = "Title", name = "Daimyō", rarity = "Légendaire", price = nil },
	title_kensei = { type = "Title", name = "Kensei", rarity = "Légendaire", price = nil },
	title_oni_gari = { type = "Title", name = "Chasseur d'Oni", rarity = "Légendaire", price = nil },
	title_shogun = { type = "Title", name = "Shōgun", rarity = "Mythique", price = nil },
	title_kami = { type = "Title", name = "Main des Kami", rarity = "Mythique", price = nil },
	title_ryu = { type = "Title", name = "Fils du Dragon", rarity = "Mythique", price = nil },
	-- Effets des caisses (Colin, 2026-12-11) : particules dans Assets/Cosmetics/<id>, uniquement dans crate_effets
	effect_poussiere = { type = "Effect", name = "Poussière de route", rarity = "Commun", price = nil },
	effect_lucioles = { type = "Effect", name = "Lucioles", rarity = "Commun", price = nil },
	effect_rosee = { type = "Effect", name = "Gouttes de rosée", rarity = "Rare", price = nil },
	effect_brume = { type = "Effect", name = "Brume du matin", rarity = "Rare", price = nil },
	effect_kitsunebi = { type = "Effect", name = "Kitsune-bi", rarity = "Épique", price = nil },
	effect_momiji = { type = "Effect", name = "Feuilles d'érable", rarity = "Épique", price = nil },
	effect_hinotama = { type = "Effect", name = "Hinotama", rarity = "Légendaire", price = nil },
	effect_yuki = { type = "Effect", name = "Neige éternelle", rarity = "Légendaire", price = nil },
	effect_ryujin = { type = "Effect", name = "Souffle de Ryūjin", rarity = "Mythique", price = nil },
}

-- Emplacement d'équipement de chaque type (clé dans PlayerData.inventory.equipped).
local Slots = {
	KatanaSkin = "katanaSkin",
	ShurikenSkin = "shurikenSkin",
	FanSkin = "fanSkin", -- D-036
	BlowgunSkin = "blowgunSkin", -- D-036
	Effect = "effect",
	Title = "title",
}

return deepFreeze({
	Items = Items,
	Slots = Slots,
	RarityOrder = { "Commun", "Rare", "Épique", "Légendaire", "Mythique" },
})
