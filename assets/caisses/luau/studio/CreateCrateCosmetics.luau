--!strict
-- CreateCrateCosmetics — CRATE-003 (Colin). À lancer UNE fois dans la barre de commande de Studio (contexte édition).
-- 1. Crée les 9 effets de particules de la Caisse des Effets : ReplicatedStorage/Assets/Cosmetics/<effect_id>
--    = Folder de ParticleEmitter (+ PointLight), même format que effect_sakura (CosmeticService les pose sur la HumanoidRootPart).
-- 2. Crée les modèles des 6 caisses (copies de Crates/crate_ronin, laque de chaque caisse) dans Assets/Cosmetics/Crates/<id>.
-- Relancer remplace les objets du même nom.
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local cos = ReplicatedStorage.Assets.Cosmetics

local T = {
	sparkle = "rbxasset://textures/particles/sparkles_main.dds",
	smoke = "rbxasset://textures/particles/smoke_main.dds",
	fire = "rbxasset://textures/particles/fire_main.dds",
}
local function rgb(r: number, g: number, b: number): Color3
	return Color3.fromRGB(r, g, b)
end
local function cs(a: Color3, b: Color3?): ColorSequence
	return ColorSequence.new(a, b or a)
end
local function ns(...: number): NumberSequence
	local k = {}
	local a = { ... }
	for i = 1, #a, 2 do
		table.insert(k, NumberSequenceKeypoint.new(a[i], a[i + 1]))
	end
	return NumberSequence.new(k)
end
local function em(p: any): ParticleEmitter
	local e = Instance.new("ParticleEmitter")
	e.Name = p.name or "Particles"
	e.Texture = T[p.tex]
	e.Rate = p.rate
	e.Lifetime = NumberRange.new(p.life[1], p.life[2])
	e.Size = p.size
	e.Transparency = p.transp or ns(0, 1, 0.15, 0.2, 0.8, 0.4, 1, 1)
	e.Color = p.color
	e.Speed = NumberRange.new(p.speed[1], p.speed[2])
	e.SpreadAngle = Vector2.new(p.spread or 180, p.spread or 180)
	e.Acceleration = p.accel or Vector3.zero
	e.LightEmission = p.light or 0.3
	e.LightInfluence = p.influence or 0.5
	e.Rotation = NumberRange.new(0, 360)
	e.RotSpeed = NumberRange.new(-(p.rot or 60), p.rot or 60)
	e.Drag = p.drag or 0
	e.Shape = Enum.ParticleEmitterShape.Box
	e.ShapeStyle = Enum.ParticleEmitterShapeStyle.Volume
	e.EmissionDirection = Enum.NormalId.Top
	e.Orientation = Enum.ParticleOrientation.FacingCamera
	return e
end
local function light(color: Color3, b: number, range: number): PointLight
	local l = Instance.new("PointLight")
	l.Color = color
	l.Brightness = b
	l.Range = range
	l.Shadows = false
	return l
end

local effects: { [string]: { Instance } } = {
	effect_poussiere = { em({ tex = "smoke", rate = 3, life = { 1.5, 2.5 }, size = ns(0, 0.4, 1, 1.2), color = cs(rgb(196, 178, 146)), speed = { 0.3, 0.8 }, accel = Vector3.new(0, 0.4, 0), light = 0, influence = 1, transp = ns(0, 1, 0.2, 0.75, 1, 1) }) },
	effect_lucioles = { em({ tex = "sparkle", rate = 4, life = { 2, 3.5 }, size = ns(0, 0, 0.2, 0.18, 0.8, 0.18, 1, 0), color = cs(rgb(210, 255, 120), rgb(160, 230, 90)), speed = { 0.2, 0.6 }, accel = Vector3.new(0, 0.3, 0), light = 1, influence = 0, rot = 20 }) },
	effect_rosee = { em({ tex = "sparkle", rate = 6, life = { 1, 1.8 }, size = ns(0, 0.18, 1, 0), color = cs(rgb(170, 220, 255), rgb(110, 170, 255)), speed = { 0.5, 1.2 }, accel = Vector3.new(0, -3, 0), light = 0.6, influence = 0.2 }) },
	effect_brume = { em({ tex = "smoke", rate = 5, life = { 2, 3 }, size = ns(0, 0.6, 1, 2.2), color = cs(rgb(235, 240, 250)), speed = { 0.2, 0.5 }, accel = Vector3.new(0, 0.15, 0), light = 0.1, influence = 1, transp = ns(0, 1, 0.3, 0.82, 1, 1) }) },
	effect_kitsunebi = {
		em({ tex = "fire", rate = 8, life = { 0.6, 1.1 }, size = ns(0, 0.5, 1, 0), color = cs(rgb(120, 200, 255), rgb(40, 90, 255)), speed = { 0.6, 1.4 }, accel = Vector3.new(0, 2, 0), light = 1, influence = 0, rot = 30 }),
		light(rgb(90, 160, 255), 1, 8),
	},
	effect_momiji = { em({ tex = "sparkle", rate = 6, life = { 1.8, 2.8 }, size = ns(0, 0.32, 1, 0.25), color = cs(rgb(255, 120, 40), rgb(200, 30, 20)), speed = { 0.4, 1 }, accel = Vector3.new(0.4, -1.4, 0), light = 0.2, influence = 0.6, rot = 140 }) },
	effect_hinotama = {
		em({ tex = "fire", rate = 12, life = { 0.5, 0.9 }, size = ns(0, 0.7, 1, 0), color = cs(rgb(255, 210, 90), rgb(255, 70, 20)), speed = { 0.8, 1.6 }, accel = Vector3.new(0, 3, 0), light = 1, influence = 0, rot = 40 }),
		em({ name = "Braises", tex = "sparkle", rate = 6, life = { 0.8, 1.4 }, size = ns(0, 0.12, 1, 0), color = cs(rgb(255, 200, 80)), speed = { 1, 2.5 }, accel = Vector3.new(0, 2, 0), light = 1, influence = 0 }),
		light(rgb(255, 140, 60), 1.4, 10),
	},
	effect_yuki = {
		em({ tex = "sparkle", rate = 10, life = { 2, 3 }, size = ns(0, 0.16, 1, 0.1), color = cs(rgb(255, 255, 255), rgb(190, 230, 255)), speed = { 0.3, 0.7 }, accel = Vector3.new(0, -1, 0), light = 0.8, influence = 0.2, rot = 90 }),
		em({ name = "Givre", tex = "smoke", rate = 2, life = { 1.5, 2.5 }, size = ns(0, 0.5, 1, 1.6), color = cs(rgb(200, 235, 255)), speed = { 0.1, 0.3 }, light = 0.3, influence = 0.5, transp = ns(0, 1, 0.3, 0.85, 1, 1) }),
		light(rgb(170, 220, 255), 0.8, 8),
	},
	effect_ryujin = {
		em({ tex = "fire", rate = 16, life = { 0.6, 1.1 }, size = ns(0, 0.9, 1, 0), color = cs(rgb(255, 220, 110), rgb(230, 30, 50)), speed = { 1, 2 }, accel = Vector3.new(0, 3.5, 0), light = 1, influence = 0, rot = 60 }),
		em({ name = "Ecailles", tex = "sparkle", rate = 10, life = { 1, 1.8 }, size = ns(0, 0.2, 0.5, 0.25, 1, 0), color = cs(rgb(255, 215, 90), rgb(255, 90, 60)), speed = { 1.5, 3 }, accel = Vector3.new(0, 1.5, 0), light = 1, influence = 0, rot = 180 }),
		light(rgb(255, 80, 60), 1.8, 12),
	},
}
for id, list in effects do
	local old = cos:FindFirstChild(id)
	if old then
		old:Destroy()
	end
	local f = Instance.new("Folder")
	f.Name = id
	for _, o in list do
		o.Parent = f
	end
	f.Parent = cos
end

-- CRATE-004 : textures faites dans Blender (blender/effect_textures.py), envoyées sur Roblox
local BLENDER_TEX = {
	flame = "rbxassetid://74025517160448", leaf = "rbxassetid://101622641941402", snow = "rbxassetid://107689404581751",
	drop = "rbxassetid://74027750500327", glow = "rbxassetid://137928642184459", mist = "rbxassetid://110535147263483",
	scale = "rbxassetid://126106782050311", star = "rbxassetid://90230122178220", petal = "rbxassetid://116399084122189",
}
-- effet -> { [nom de l'émetteur] = texture } ; "*" = les autres émetteurs (effect_sakura / effect_thunder : effets de niveau)
local TEX_MAP: { [string]: { [string]: string } } = {
	effect_poussiere = { ["*"] = "mist" }, effect_lucioles = { ["*"] = "glow" }, effect_rosee = { ["*"] = "drop" },
	effect_brume = { ["*"] = "mist" }, effect_kitsunebi = { ["*"] = "flame" }, effect_momiji = { ["*"] = "leaf" },
	effect_hinotama = { Braises = "star", ["*"] = "flame" }, effect_yuki = { Givre = "mist", ["*"] = "snow" },
	effect_ryujin = { Ecailles = "scale", ["*"] = "flame" }, effect_sakura = { ["*"] = "petal" }, effect_thunder = { ["*"] = "star" },
}
for id, map in TEX_MAP do
	local f = cos:FindFirstChild(id)
	if f then
		for _, e in f:GetDescendants() do
			if e:IsA("ParticleEmitter") then
				e.Texture = BLENDER_TEX[map[e.Name] or map["*"]]
			end
		end
	end
end

-- modèles des caisses : copie de crate_ronin, laque (Body, Lid), intérieur (Inner) et ferrures (shuriken : argent)
local crates = cos.Crates
local base = crates.crate_ronin
local models: { [string]: { lacquer: Color3, inner: Color3, trim: Color3? } } = {
	crate_katana = { lacquer = rgb(18, 18, 22), inner = rgb(90, 12, 20) },
	crate_eventail = { lacquer = rgb(46, 22, 78), inner = rgb(120, 60, 150) },
	crate_sarbacane = { lacquer = rgb(18, 58, 36), inner = rgb(40, 110, 60) },
	crate_shuriken = { lacquer = rgb(26, 40, 64), inner = rgb(40, 70, 120), trim = rgb(196, 202, 212) },
	crate_titres = { lacquer = rgb(96, 70, 18), inner = rgb(150, 110, 40) },
	crate_effets = { lacquer = rgb(16, 62, 70), inner = rgb(40, 130, 140) },
}
for id, d in models do
	local old = crates:FindFirstChild(id)
	if old then
		old:Destroy()
	end
	local m = base:Clone()
	m.Name = id
	for _, n in { "Body", "Lid" } do
		(m :: any)[n].Color = d.lacquer
	end
	(m :: any).Inner.Color = d.inner
	if d.trim then
		for _, n in { "Trim", "LidTrim", "Lock", "StageRing" } do
			(m :: any)[n].Color = d.trim
		end
	end
	m.Parent = crates
end
print("CreateCrateCosmetics : 9 effets et 6 modèles de caisses créés")
