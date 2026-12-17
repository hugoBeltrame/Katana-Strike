--!strict
-- ReplicatedStorage/Shared/Config/EnvironmentConfig (Colin, MAP-005)
-- Réglages de l'environnement : cycle jour/nuit, ambiances, lune de sang, pluie, lucioles, vent, sons, qualité.
-- Purement visuel et sonore : rien ici ne change les dégâts, les déplacements ou l'équilibrage.
local C = {}

C.Cycle = {
	DayLengthSeconds = 1440, -- durée réelle d'une journée complète (24 h de jeu), en secondes. 1440 = 24 min.
	ClockOffset = 9, -- décale le cycle (heures). L'heure est commune à tous les serveurs.
	UpdateInterval = 0.1, -- secondes entre deux mises à jour de l'heure par le serveur
	NightStart = 19.0, -- début de la nuit (lanternes, lucioles, lune de sang possibles)
	NightEnd = 5.8, -- fin de la nuit
}

-- Ambiances clés, mélangées progressivement selon l'heure (ClockTime 0 à 24).
-- B = Brightness, Amb = Ambient, Out = OutdoorAmbient, Top = ColorShift_Top, Exp = ExposureCompensation,
-- AD/AH/AG = densité/brume/éblouissement de l'Atmosphere, AC/ADc = couleur/décroissance de l'Atmosphere,
-- CB/CC/CS/CT = luminosité/contraste/saturation/teinte de l'étalonnage, Bl = Bloom, R = SunRays.
local function rgb(r: number, g: number, b: number): Color3
	return Color3.fromRGB(r, g, b)
end
C.Keys = {
	{ t = 0.0, B = 0.75, Amb = rgb(40, 46, 74), Out = rgb(70, 82, 126), Top = rgb(110, 130, 190), Exp = 0.05, AD = 0.32, AH = 1.0, AG = 0.0, AC = rgb(96, 114, 168), ADc = rgb(34, 44, 84), CB = 0.0, CC = 0.1, CS = -0.12, CT = rgb(205, 218, 255), Bl = 0.4, R = 0.0 },
	{ t = 4.9, B = 0.8, Amb = rgb(44, 50, 78), Out = rgb(76, 88, 130), Top = rgb(122, 142, 198), Exp = 0.06, AD = 0.34, AH = 1.3, AG = 0.0, AC = rgb(120, 136, 186), ADc = rgb(50, 60, 104), CB = 0.0, CC = 0.08, CS = -0.1, CT = rgb(210, 220, 255), Bl = 0.45, R = 0.0 },
	{ t = 6.0, B = 1.7, Amb = rgb(116, 96, 96), Out = rgb(176, 136, 124), Top = rgb(255, 172, 112), Exp = 0.15, AD = 0.42, AH = 2.4, AG = 0.6, AC = rgb(255, 204, 176), ADc = rgb(184, 132, 140), CB = 0.02, CC = 0.06, CS = 0.04, CT = rgb(255, 236, 220), Bl = 0.7, R = 0.12 },
	{ t = 7.6, B = 2.4, Amb = rgb(122, 116, 110), Out = rgb(150, 146, 140), Top = rgb(255, 230, 200), Exp = 0.0, AD = 0.3, AH = 1.2, AG = 0.2, AC = rgb(212, 222, 236), ADc = rgb(150, 162, 186), CB = 0.0, CC = 0.05, CS = 0.08, CT = rgb(255, 250, 242), Bl = 0.5, R = 0.06 },
	{ t = 12.0, B = 2.8, Amb = rgb(126, 126, 126), Out = rgb(140, 140, 140), Top = rgb(255, 250, 240), Exp = -0.05, AD = 0.26, AH = 0.8, AG = 0.1, AC = rgb(200, 215, 236), ADc = rgb(140, 160, 192), CB = 0.0, CC = 0.05, CS = 0.12, CT = rgb(255, 255, 255), Bl = 0.45, R = 0.04 },
	{ t = 16.4, B = 2.5, Amb = rgb(128, 120, 112), Out = rgb(150, 140, 132), Top = rgb(255, 232, 205), Exp = 0.0, AD = 0.3, AH = 1.1, AG = 0.3, AC = rgb(226, 218, 214), ADc = rgb(162, 150, 170), CB = 0.0, CC = 0.06, CS = 0.12, CT = rgb(255, 246, 232), Bl = 0.55, R = 0.08 },
	{ t = 18.2, B = 1.7, Amb = rgb(120, 98, 104), Out = rgb(178, 140, 136), Top = rgb(255, 172, 122), Exp = 0.1, AD = 0.36, AH = 2.0, AG = 0.7, AC = rgb(248, 190, 164), ADc = rgb(172, 92, 132), CB = 0.02, CC = 0.1, CS = 0.12, CT = rgb(255, 222, 206), Bl = 0.8, R = 0.15 },
	{ t = 19.4, B = 1.0, Amb = rgb(60, 52, 86), Out = rgb(96, 80, 136), Top = rgb(162, 116, 196), Exp = 0.1, AD = 0.36, AH = 1.8, AG = 0.2, AC = rgb(162, 132, 192), ADc = rgb(92, 72, 132), CB = 0.0, CC = 0.08, CS = 0.0, CT = rgb(230, 222, 255), Bl = 0.55, R = 0.05 },
	{ t = 21.0, B = 0.75, Amb = rgb(40, 46, 74), Out = rgb(70, 82, 126), Top = rgb(110, 130, 190), Exp = 0.05, AD = 0.32, AH = 1.0, AG = 0.0, AC = rgb(96, 114, 168), ADc = rgb(34, 44, 84), CB = 0.0, CC = 0.1, CS = -0.12, CT = rgb(205, 218, 255), Bl = 0.4, R = 0.0 },
}

-- Arènes de combat : la nuit et la météo varient, mais la visibilité reste bonne et égale pour tous.
C.Arena = {
	MinBrightness = 1.9,
	MinOutdoor = rgb(132, 132, 150),
	MinAmbient = rgb(96, 96, 112),
	MaxAtmosphereDensity = 0.26,
	MinExposure = 0.15,
	-- D-032 : la salle d'entraînement du lobby a la même météo et la même nuit que le reste de la map.
	-- Seuls les serveurs de match (KS_Arena) et les arènes (MapId) gardent la visibilité imposée.
	IncludeTraining = false,
	BloodMoonStrength = 0.45, -- lune de sang atténuée en combat
	RainStrength = 0.0, -- pas de pluie dans les arènes (visibilité)
}

C.BloodMoon = {
	Chance = 0.15, -- probabilité qu'une nuit soit une nuit de lune de sang (rare)
	StartClock = 20.0, -- elle apparaît après cette heure...
	EndClock = 4.6, -- ...et a disparu avant celle-ci
	FadeSeconds = 45, -- durée d'apparition / de disparition (secondes réelles)
	AtmosphereColor = rgb(150, 44, 40),
	AtmosphereDecay = rgb(90, 14, 22),
	AtmosphereDensity = 0.4,
	Tint = rgb(255, 186, 180),
	Outdoor = rgb(118, 46, 50), -- D-032 : nuit rouge moins éclatante
	Ambient = rgb(72, 26, 34),
	Top = rgb(255, 90, 70),
	MoonColors = { rgb(255, 128, 88), rgb(196, 44, 28) }, -- dégradé du disque rouge
	HaloColor = rgb(255, 70, 40),
	MoonDistance = 900, -- disque rouge local, placé dans la direction de la lune (par-dessus la lune du ciel)
	MoonDiameter = 300, -- taille du halo en studs à cette distance (le disque fait 62 %)
}

C.Rain = {
	CheckEverySeconds = 300, -- le serveur tire au sort une averse toutes les N secondes
	Chance = 0.08, -- D-032 : pluie plus rare (environ 5 % du temps, avant environ 23 %)
	MinDuration = 120,
	MaxDuration = 260,
	FadeSeconds = 25,
	DropRate = { Low = 400, Medium = 1200, High = 2000 }, -- gouttes par seconde (réparties sur plusieurs émetteurs de 400 max)
	SplashRate = { Low = 0, Medium = 25, High = 50 },
	CloudCover = 0.86,
	CloudDensity = 0.7,
	CloudColor = rgb(110, 116, 126),
	Darken = 0.65, -- luminosité multipliée par cette valeur sous la pluie
	ExtraAtmosphere = 0.16,
	WetSpecular = 1.0, -- surfaces plus brillantes (effet mouillé)
	RoofCheckInterval = 0.25, -- vérifie s'il y a un toit au-dessus de la caméra
	RoofHeight = 80,
	WindBoost = 1.8,
}

-- Commandes admin dans le chat (D-032, EnvironmentService) : /heure, /meteo, /lune, /env.
-- Le choix vaut pour tous les serveurs pendant OverrideSeconds, puis le cycle normal reprend.
C.Admin = {
	UserIds = { 1132115506 }, -- comptes admin (Colin). Hugo : ajouter ton UserId ici.
	Creator = true, -- le propriétaire du jeu (ou du groupe, rang >= GroupMinRank) est admin
	GroupMinRank = 254,
	StudioEveryone = true, -- en test Studio, tout le monde est admin
	OverrideSeconds = 3600, -- durée d'un choix admin (secondes réelles)
	Cooldown = 1, -- secondes minimum entre deux commandes d'un même admin
	Commands = {
		Clock = { "/heure", "/time" },
		Weather = { "/meteo", "/weather" },
		Moon = { "/lune", "/moon" },
		Env = { "/env" },
	},
}

-- Commandes admin de test (AdminCommandService, Colin) : se donner pièces, skins, caisses. Mêmes admins que C.Admin.
-- Écritures via DataService (vrai profil : en Studio aussi, le DataStore du jeu est utilisé).
C.AdminGive = {
	MaxCoins = 1000000, -- /coins n : 1..MaxCoins
	MaxCrates = 1000, -- /caisses n : 1..MaxCrates
	CrateId = "crate_ronin", -- caisse donnée par /caisses
	WeaponSkinTypes = { "KatanaSkin", "ShurikenSkin", "FanSkin", "BlowgunSkin" }, -- /armes
	Cooldown = 1, -- secondes minimum entre deux commandes d'un même admin
	Commands = {
		Coins = { "/coins", "/pieces" },
		Weapons = { "/armes", "/skins" },
		All = { "/tout" },
		Crates = { "/caisses", "/crates" },
		Pity = { "/pity" },
		Help = { "/admin" },
	},
}

C.Wind = {
	Direction = Vector3.new(0.85, 0, 0.5),
	Speed = 9, -- workspace.GlobalWind : herbe du terrain et particules
}

C.Lanterns = {
	OnBelow = 0.35, -- une lanterne s'allume quand le facteur de nuit dépasse ce seuil (+ un petit décalage aléatoire)
	Stagger = 0.35, -- étalement des allumages (lanternes progressives)
	Fade = 0.2,
	NightBoost = 0.6, -- D-032 : multiplie la luminosité d'origine des lanternes la nuit (avant 1.8, trop fort)
	RangeMul = 0.8, -- portée des lanternes la nuit (× portée d'origine) : flaques de lumière, pas tout le décor éclairé
	NeonDim = 0.3, -- assombrit le papier lumineux (néon) la nuit, pour moins d'éblouissement avec le bloom
	InteriorNight = 0.55, -- lumières d'intérieur (KS_Interior) : × luminosité d'origine la nuit, 1 le jour
	DayNeonColor = rgb(236, 226, 206), -- papier éteint le jour
}

C.Fireflies = {
	Rate = { Low = 0, Medium = 3, High = 6 },
	Spots = { -- en plus des bassins à koï (attribut KoiPond)
		Vector3.new(162, 5, -40), Vector3.new(170, 5, 60), Vector3.new(186, 5, -170), Vector3.new(222, 5, -268),
		Vector3.new(214, 5, 170), Vector3.new(-125, 14, -115), Vector3.new(-155, 14, -150),
	},
}

C.Sway = {
	Radius = 90, -- seuls les arbres proches bougent
	MaxParts = 260,
	Rate = 20, -- mises à jour par seconde
	Amplitude = 0.12, -- déplacement maximal du feuillage, en studs
	Speed = 1.3,
	-- noms (clé de matériau du kit Blender) des pièces de feuillage qui bougent ; jamais de pièce avec collisions
	Keys = { "Pink", "Pale", "Deep", "White", "Red", "Orange", "Amber", "Leaf", "LeafDark", "Needle", "NeedleLight", "Frond", "Bush", "Bloom" },
}

-- Sons d'ambiance. Tous les identifiants viennent de la bibliothèque sous licence de Roblox (Pro Sound Effects, APM).
-- Where : "Global" (non spatialisé) ou une liste de positions (spatialisé, le volume suit la distance).
C.Sounds = {
	BirdsDay = { Id = 9116969962, Volume = 0.35, Where = "Global", When = "Day" },
	WindLeaves = { Id = 9116258071, Volume = 0.22, Where = "Global", When = "Always" },
	CricketsNight = { Id = 9112764573, Volume = 0.4, Where = "Global", When = "Night" },
	Waterfall = { Id = 9120549564, Volume = 1.0, Where = { Vector3.new(212, 10, -306) }, Min = 12, Max = 170, When = "Always" },
	River = { Id = 9119647207, Volume = 0.6, Where = { Vector3.new(162, 3, -40), Vector3.new(176, 3, 70), Vector3.new(186, 3, -170), Vector3.new(220, 3, 180) }, Min = 8, Max = 75, When = "Always" },
	Bamboo = { Id = 9116258282, Volume = 0.5, Where = { Vector3.new(-125, 14, -120), Vector3.new(-160, 14, -150) }, Min = 10, Max = 80, When = "Always", Pitch = 0.85 },
	CaveDrips = { Id = 9120590261, Volume = 0.6, Where = "Cave", When = "Always" },
	Rain = { Id = 9112854469, Volume = 0.7, Where = "Global", When = "Rain" },
	Thunder = { Id = 9120018411, Volume = 0.45, Where = "Global", When = "Rain" },
	BloodMoon = { Id = 1837076244, Volume = 0.45, Where = "Global", When = "BloodMoon" },
}
C.SoundFade = 0.6 -- vitesse de fondu des sons (par seconde)

-- Grotte derrière la cascade (réverbération et sons)
C.Cave = {
	Center = Vector3.new(212, 10, -334),
	Radius = 22, -- couvre le passage et la salle, pas le bassin devant le rideau
	ExposureShift = -0.7, -- plus sombre dedans : cristaux et bougies ressortent
	Tint = Color3.fromRGB(222, 228, 255),
	FadeSpeed = 1.5, -- fondu d'entrée / sortie (par seconde)
}

-- Pétales de sakura qui tombent (LobbyAmbienceController, client). Uniquement autour des sakura proches de la caméra.
C.Petals = {
	Max = { Low = 30, Medium = 90, High = 160 }, -- pétales en l'air ou au sol en même temps
	Radius = 110, -- seuls les sakura à moins de cette distance de la caméra en lâchent
	Size = Vector3.new(0.34, 0.04, 0.26),
	Colors = { Color3.fromRGB(255, 196, 214), Color3.fromRGB(250, 178, 200), Color3.fromRGB(255, 222, 232), Color3.fromRGB(242, 160, 188) },
	FallSpeed = NumberRange.new(1.4, 2.4), -- studs par seconde
	Swing = 1.6, -- balancement latéral (studs par seconde)
	SwingFreq = 1.8,
	Spin = 2.5, -- rotation sur lui-même (radians par seconde)
	WindFactor = 0.12, -- part de Workspace.GlobalWind
	Drift = Vector3.new(0.6, 0, 0.3), -- dérive si aucun vent global n'est réglé
	MaxDrop = 60, -- hauteur maximale de chute (recherche du sol)
	GroundTime = NumberRange.new(3, 6), -- secondes posé au sol avant de s'effacer
	FadeTime = 1.5,
	StartDelay = 8, -- étalement des premiers pétales
	RescanEvery = 2, -- secondes entre deux recherches des sakura chargés
}

-- Cerisiers v4 (Blender, MAP-005) : réglage des modèles importés (K_sakura_v3) et remplacement des sakura du kit v2.
C.SakuraV3 = {
	-- hauteur de chaque modèle dans Blender (studs, racines comprises) : sert à corriger l'échelle de l'import FBX
	Heights = { SakuraYoshino = 29.23, SakuraShidare = 18.54, SakuraKanzan = 23.7, SakuraJeune = 16.37, SakuraBuisson = 6.94 },
	-- tronc solide : cylindre invisible (rayon, hauteur en studs à l'échelle 1) ; le reste de l'arbre est traversable
	Trunk = {
		SakuraYoshino = { Radius = 1.0, Height = 6 },
		SakuraShidare = { Radius = 1.0, Height = 8.5 },
		SakuraKanzan = { Radius = 0.9, Height = 4.5 },
		SakuraJeune = { Radius = 0.42, Height = 5 },
		SakuraBuisson = { Radius = 0.8, Height = 2 },
	},
	-- matière par nom de pièce : Bark (tronc, branches), Twig (rameaux), Blossom (cartes de fleurs texturées)
	Parts = {
		Bark = { Color = Color3.fromRGB(58, 46, 42), Material = Enum.Material.Wood, Shadow = true },
		Twig = { Color = Color3.fromRGB(78, 60, 54), Material = Enum.Material.Wood, Shadow = true },
		Blossom = { Color = Color3.fromRGB(255, 255, 255), Material = Enum.Material.SmoothPlastic, Shadow = false, Transparency = 0.02 }, -- 0.02 : sinon Roblox ignore la transparence de la texture
	},
	-- image des fleurs (SakuraFleurs.png) si l'import ne l'a pas posée : "rbxassetid://…" après envoi de l'image
	BlossomTexture = "",
	-- remplacement des sakura du kit v2 : chaque ancien modèle tire une variante dans sa liste
	Replace = {
		SakuraLarge = { "SakuraYoshino" },
		SakuraMedium = { "SakuraYoshino", "SakuraKanzan", "SakuraYoshino", "SakuraShidare" },
		SakuraSmall = { "SakuraJeune", "SakuraJeune", "SakuraBuisson" },
	},
	ScaleJitter = NumberRange.new(0.9, 1.1), -- variation de taille au hasard (× hauteur de l'ancien arbre)
	ScaleClamp = NumberRange.new(0.45, 1.6),
	Sink = 0.35, -- pied du tronc légèrement enfoncé dans le sol
	Seed = 3030,
}

-- Qualité graphique : choisie d'après le réglage graphique du joueur (Échap > Paramètres).
C.Quality = {
	LowMax = 3, -- niveaux 1 à 3 = Bas
	MediumMax = 6, -- 4 à 6 = Moyen, au-delà = Haut ; Automatique = Moyen
}

return C
