--!strict
-- ReplicatedStorage/Assets/VFX/CrateReveal — CRATE-001 (propriétaire : Colin). Client seulement, purement visuel.
-- Joue l'animation d'ouverture d'une caisse faite dans Blender (assets/caisses/blender), image par image :
--   * CrateAnimData (enfant, généré par crate_export.py) : poses de la caisse, des effets, de l'arme et de la caméra,
--     couleurs et lumières, événements (paliers, ouverture, révélation) ;
--   * modèle Assets/Cosmetics/Crates/<crateId> (Caisse_Ronin.fbx préparé par PrepareCrate) ;
--   * skin révélé : clone de Assets/Cosmetics/<itemId> (modèles COS-004), mis à l'échelle et orienté par sa boîte.
-- La scène est créée localement loin au-dessus de la carte (rien n'est répliqué), la caméra passe en Scriptable puis
-- est rendue telle quelle. Les étincelles sont des ParticleEmitter (les étincelles de la vidéo Blender n'existent qu'en vidéo).
--
-- Le RÉSULTAT vient du serveur (Progression/OpenCrate) : ce module ne tire rien, il ne fait que montrer itemId / rarity.
-- API :
--   local handle = CrateReveal.Play({ itemId = "skin_katana_tenku", rarity = "Mythique", crateId = "crate_ronin",
--                                     displayName = "Tenkū, la Lame Céleste", duplicateText = nil, onEvent = fn?,
--                                     weaponItemId = "skin_katana_homura" -- effet seulement : l'arme équipée })
--   handle:Skip()      -- saute à la pose finale (2e clic)
--   handle:Close()     -- ferme et rend la caméra
--   handle.Finished    -- RBXScriptSignal (BindableEvent.Event), déclenché à la fermeture
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local UserInputService = game:GetService("UserInputService")
local Workspace = game:GetService("Workspace")

local data = require(script:WaitForChild("CrateAnimData")) :: any
-- trajectoires des émetteurs d'un effet autour de l'arme (générées dans Blender par blender/effect_showcase.py)
local showcase = require(script:WaitForChild("EffectShowcase")) :: any

local CrateReveal = {}

local STAGE_CF = CFrame.new(0, 4000, 0)
-- Les pistes des pièces de la caisse sont « root⁻¹ × monde » converties par to_roblox (qui ajoute la rotation de repère C
-- à gauche). Pour revenir au monde : root × C⁻¹ × piste. C = Blender -> Roblox = -90° autour de X. (corrigé en Studio)
local ROOT_BASIS_INV = CFrame.new(0, 0, 0, -0.7071068, 0, 0, 0.7071068):Inverse()
local LABEL = { Commun = "COMMUN", Rare = "RARE", Epique = "ÉPIQUE", Legendaire = "LÉGENDAIRE", Mythique = "MYTHIQUE" }
local EFFECT_FALLBACK_WEAPON = "skin_katana_tetsu" -- arme montrée avec un effet si l'arme équipée est inconnue
-- débit de chaque trajectoire (multiplie le Rate d'origine de l'effet, réparti sur les émetteurs)
local EFFECT_TRACKS = { SpiralA = 0.9, SpiralB = 0.9, Edge = 0.5, Tip = 0.6, Ring = 0.25 }
local SFX_FOLDER = "CrateSounds" -- facultatif : ReplicatedStorage/Assets/Sounds/CrateSounds/<événement> (Sound)

export type Options = {
	itemId: string,
	rarity: string,
	crateId: string?,
	displayName: string?,
	duplicateText: string?,
	weaponItemId: string?, -- effet : skin d'arme équipé (Assets/Cosmetics/<id>) sur lequel montrer l'effet
	onEvent: ((name: string, ev: any) -> ())?,
}
type EffectFx = { track: string, holder: BasePart, ringAngle: number?, rates: { [ParticleEmitter]: number }, lights: { [Light]: number } }
export type Handle = {
	Skip: (self: Handle) -> (),
	Close: (self: Handle) -> (),
	Finished: RBXScriptSignal,
}

local function toSRGB(c: number): number
	c = math.clamp(c, 0, 1)
	return if c <= 0.0031308 then 12.92 * c else 1.055 * c ^ (1 / 2.4) - 0.055
end
local function color(r: number, g: number, b: number): Color3
	return Color3.new(toSRGB(r), toSRGB(g), toSRGB(b))
end
local function tierColor(rarity: string): Color3
	if rarity == "Commun" then
		return Color3.fromRGB(165, 170, 182) -- D-041
	end
	local c = data.tierColors[rarity] or { 255, 255, 255 }
	return Color3.fromRGB(c[1], c[2], c[3])
end

local mirror = false
local function cf(arr: { number }, i: number): CFrame
	local o = (i - 1) * 7
	local x, y, z, qx, qy, qz, qw = arr[o + 1], arr[o + 2], arr[o + 3], arr[o + 4], arr[o + 5], arr[o + 6], arr[o + 7]
	if mirror then
		x, qy, qz = -x, -qy, -qz
	end
	return CFrame.new(x, y, z, qx, qy, qz, qw)
end
-- échantillon (CFrame) d'une piste compacte (7 nombres = constante) au temps « image » f (1..N, fractionnaire)
local function sampleCF(arr: { number }, f: number): CFrame
	local n = #arr // 7
	if n <= 1 then
		return cf(arr, 1)
	end
	local i = math.clamp(math.floor(f), 1, n)
	local j = math.min(i + 1, n)
	return cf(arr, i):Lerp(cf(arr, j), math.clamp(f - i, 0, 1))
end
local function sampleN(arr: { number }, stride: number, f: number, k: number): number
	local n = #arr // stride
	if n <= 1 then
		return arr[k]
	end
	local i = math.clamp(math.floor(f), 1, n)
	local j = math.min(i + 1, n)
	local a = math.clamp(f - i, 0, 1)
	return arr[(i - 1) * stride + k] * (1 - a) + arr[(j - 1) * stride + k] * a
end

local function playSound(name: string)
	local assets = ReplicatedStorage:FindFirstChild("Assets")
	local sounds = assets and assets:FindFirstChild("Sounds")
	local folder = sounds and sounds:FindFirstChild(SFX_FOLDER)
	local s = folder and folder:FindFirstChild(name)
	if s and s:IsA("Sound") then
		local c = s:Clone()
		c.Parent = Workspace.CurrentCamera
		c:Play()
		c.Ended:Once(function()
			c:Destroy()
		end)
	end
end

local function makeEmitter(parent: Instance, col: Color3): ParticleEmitter
	local e = Instance.new("ParticleEmitter")
	e.Color = ColorSequence.new(Color3.new(1, 0.95, 0.85), col)
	e.LightEmission = 1
	e.LightInfluence = 0
	e.Size = NumberSequence.new({ NumberSequenceKeypoint.new(0, 0.18), NumberSequenceKeypoint.new(1, 0) })
	e.Transparency = NumberSequence.new({ NumberSequenceKeypoint.new(0, 0), NumberSequenceKeypoint.new(1, 1) })
	e.Lifetime = NumberRange.new(0.6, 1.5)
	e.Speed = NumberRange.new(4, 11)
	e.SpreadAngle = Vector2.new(55, 55)
	e.Acceleration = Vector3.new(0, -14, 0)
	e.Drag = 1.2
	e.Rate = 0
	e.Squash = NumberSequence.new(-1.2)
	e.Parent = parent
	return e
end

function CrateReveal.Play(opts: Options): Handle
	-- D-041 : la rareté Commun reprend la mise en scène du palier Rare (couleur et texte propres)
	local clip = data.clips[opts.rarity] or (if opts.rarity == "Commun" then data.clips.Rare else nil)
	assert(clip, "CrateReveal : rareté inconnue " .. tostring(opts.rarity))
	local crateId = opts.crateId or "crate_ronin"
	local assets = ReplicatedStorage:WaitForChild("Assets")
	-- toutes les caisses utilisent le même modèle Blender (crate_ronin) sauf si un modèle propre existe ; la laque prend
	-- la couleur de la caisse (CrateConfig.Crates[id].color)
	local cratesFolder = assets:WaitForChild("Cosmetics"):WaitForChild("Crates")
	local template = (cratesFolder:FindFirstChild(crateId) or cratesFolder:WaitForChild("crate_ronin")) :: Model
	mirror = template:GetAttribute("MirrorX") == true

	local finished = Instance.new("BindableEvent")
	local stage = Instance.new("Folder")
	stage.Name = "KS_CrateReveal"
	stage.Parent = Workspace

	-- caisse + effets
	local model = template:Clone()
	model:PivotTo(STAGE_CF)
	model.Parent = stage
	local parts: { [string]: BasePart } = {}
	local offsets: { [string]: CFrame } = {}
	local baseSize: { [string]: Vector3 } = {}
	for name in data.rest do
		local p = model:FindFirstChild(name) :: BasePart
		parts[name] = p
		local rel = STAGE_CF:ToObjectSpace(p.CFrame)
		offsets[name] = cf(data.rest[name], 1):Inverse() * rel
		baseSize[name] = p.Size
	end

	local crateCfg: any = nil
	pcall(function()
		local shared = ReplicatedStorage:FindFirstChild("Shared")
		local cfgModule = shared and shared:FindFirstChild("Config") and shared.Config:FindFirstChild("CrateConfig")
		crateCfg = cfgModule and (require(cfgModule) :: any).Crates[crateId]
	end)
	if crateCfg and crateCfg.color then
		for _, n in { "Body", "Lid" } do
			if parts[n] then
				parts[n].Color = crateCfg.color
			end
		end
	end

	-- objet révélé : arme (modèle) ; pour un EFFET, l'arme équipée du joueur portant l'effet (trajectoires faites dans
	-- Blender : EffectShowcase) ; pour un TITRE, une carte au centre de l'écran (voir titleCard plus bas)
	local cosmetics = assets:WaitForChild("Cosmetics")
	local weaponTemplate = cosmetics:FindFirstChild(opts.itemId)
	local hasParts = weaponTemplate ~= nil and weaponTemplate:IsA("Model") and weaponTemplate:FindFirstChildWhichIsA("BasePart", true) ~= nil
	local isTitle = (crateCfg and crateCfg.kind == "title") or (not hasParts and string.sub(opts.itemId, 1, 6) == "title_")
	local isEffect = not isTitle and ((crateCfg and crateCfg.kind == "effect") or (not hasParts and string.sub(opts.itemId, 1, 7) == "effect_"))
	local effectTemplate: Instance? = nil
	if isTitle then
		weaponTemplate = nil
	elseif isEffect then
		effectTemplate = weaponTemplate
		-- arme équipée (opts.weaponItemId, fourni par l'inventaire), sinon une lame simple
		local w = opts.weaponItemId and cosmetics:FindFirstChild(opts.weaponItemId) or nil
		if not (w and w:IsA("Model") and w:FindFirstChildWhichIsA("BasePart", true)) then
			w = cosmetics:FindFirstChild(EFFECT_FALLBACK_WEAPON)
		end
		weaponTemplate = w
	end
	local weapon: Model? = nil
	local weaponFit: CFrame = CFrame.identity -- pivot de l'arme par rapport à son « repère de boîte » aligné
	local weaponScale0 = 1
	local weaponOrigScale = 1
	if weaponTemplate and weaponTemplate:IsA("Model") then
		local w = weaponTemplate:Clone()
		for _, d in w:GetDescendants() do
			if d:IsA("BaseScript") then
				d:Destroy()
			elseif d:IsA("BasePart") then
				d.Anchored = true
				d.CanCollide = false
				d.CanQuery = false
				d.CanTouch = false
			end
		end
		local bbCF, bbSize = w:GetBoundingBox()
		local axes = {
			{ v = bbCF.XVector, s = bbSize.X },
			{ v = bbCF.YVector, s = bbSize.Y },
			{ v = bbCF.ZVector, s = bbSize.Z },
		}
		table.sort(axes, function(a, b)
			return a.s > b.s
		end)
		-- repère de boîte : X = axe moyen (droite), Y = axe fin (vers -caméra), Z = axe long (haut) comme WeaponAnchor
		local zAxis, xAxis = axes[1].v, axes[2].v
		local yAxis = zAxis:Cross(xAxis)
		local boxFrame = CFrame.fromMatrix(bbCF.Position, xAxis, yAxis, zAxis)
		weaponFit = boxFrame:ToObjectSpace(w:GetPivot())
		weaponOrigScale = w:GetScale()
		weaponScale0 = weaponOrigScale * (data.revealSize / axes[1].s)
		w.Parent = stage
		weapon = w
	elseif not isTitle then
		warn("CrateReveal : modèle introuvable Assets/Cosmetics/" .. opts.itemId)
	end
	local lastScale = -1
	local weaponShown = true

	-- effet sur l'arme : un porteur invisible par trajectoire (+ 6 pour l'anneau), chacun avec une copie des émetteurs
	local effectFx: { EffectFx }? = nil
	if isEffect and effectTemplate then
		local list: { EffectFx } = {}
		local function add(track: string, ringAngle: number?, withLight: boolean)
			local h = Instance.new("Part")
			h.Anchored, h.CanCollide, h.CanQuery, h.CanTouch, h.Transparency = true, false, false, false, 1
			h.Size = Vector3.one * 0.15
			h.Parent = stage
			local fx: EffectFx = { track = track, holder = h, ringAngle = ringAngle, rates = {}, lights = {} }
			local share = EFFECT_TRACKS[track] or 0.5
			for _, d in (effectTemplate :: Instance):GetDescendants() do
				if d:IsA("ParticleEmitter") then
					local c = d:Clone()
					c.Enabled = true
					c.Rate = 0
					c.LockedToPart = false
					c.Parent = h
					fx.rates[c] = d.Rate * share
				elseif d:IsA("Light") and withLight then
					local c = d:Clone()
					c.Parent = h
					fx.lights[c] = d.Brightness * 1.5
				end
			end
			table.insert(list, fx)
		end
		add("SpiralA", nil, false)
		add("SpiralB", nil, false)
		add("Edge", nil, false)
		add("Tip", nil, true)
		for j = 0, showcase.ringCount - 1 do
			add("Ring", 2 * math.pi * j / showcase.ringCount, false)
		end
		effectFx = list
	end

	-- lumières (PointLight dans les pièces Glow et Core)
	local crateLight = Instance.new("PointLight")
	crateLight.Range = 14
	crateLight.Shadows = false
	crateLight.Parent = parts.Glow
	local revealHolder = Instance.new("Part")
	revealHolder.Anchored, revealHolder.CanCollide, revealHolder.Transparency = true, false, 1
	revealHolder.Size = Vector3.one * 0.2
	revealHolder.CFrame = STAGE_CF * CFrame.new(0, 3.6, 2.2)
	revealHolder.Parent = stage
	local revealLight = Instance.new("PointLight")
	revealLight.Range = 12
	revealLight.Parent = revealHolder

	-- fond sombre derrière la scène
	local backdrop = Instance.new("Part")
	backdrop.Anchored, backdrop.CanCollide, backdrop.CastShadow = true, false, false
	backdrop.Material = Enum.Material.SmoothPlastic
	backdrop.Color = Color3.fromRGB(12, 12, 22)
	backdrop.Size = Vector3.new(400, 400, 1)
	backdrop.CFrame = STAGE_CF * CFrame.new(0, 0, -40)
	backdrop.Parent = stage

	-- étincelles
	local tColor = tierColor(opts.rarity)
	local sparkHolder = Instance.new("Part")
	sparkHolder.Anchored, sparkHolder.CanCollide, sparkHolder.Transparency = true, false, 1
	sparkHolder.Size = Vector3.new(2, 0.2, 1.4)
	sparkHolder.Parent = stage
	local sparks = makeEmitter(sparkHolder, tColor) -- émet vers le haut (+Y) de sparkHolder
	local rank = ({ Rare = 1, Epique = 2, Legendaire = 3, Mythique = 4 } :: any)[opts.rarity] or 1

	-- présentation de l'arme (mêmes effets que la vidéo Blender) : braises qui montent, lucioles autour de l'arme,
	-- reflet qui glisse le long de la lame, étoile à la pointe
	local embers = makeEmitter(sparkHolder, tColor)
	embers.Color = ColorSequence.new(tColor)
	embers.Speed = NumberRange.new(1.5, 3)
	embers.SpreadAngle = Vector2.new(20, 20)
	embers.Acceleration = Vector3.new(0, 0.4, 0)
	embers.Drag = 0
	embers.Lifetime = NumberRange.new(1.4, 2.4)
	embers.Size = NumberSequence.new({ NumberSequenceKeypoint.new(0, 0.07), NumberSequenceKeypoint.new(1, 0) })
	embers.Squash = NumberSequence.new(0)
	local auraHolder = Instance.new("Part")
	auraHolder.Anchored, auraHolder.CanCollide, auraHolder.Transparency = true, false, 1
	auraHolder.Shape = Enum.PartType.Ball
	auraHolder.Size = Vector3.one * 3.2
	auraHolder.Parent = stage
	local aura = makeEmitter(auraHolder, tColor)
	aura.Color = ColorSequence.new(tColor)
	aura.Shape = Enum.ParticleEmitterShape.Sphere
	aura.ShapeStyle = Enum.ParticleEmitterShapeStyle.Surface
	aura.ShapeInOut = Enum.ParticleEmitterShapeInOut.Outward
	aura.Speed = NumberRange.new(0.2, 0.6)
	aura.Acceleration = Vector3.zero
	aura.Drag = 0
	aura.Lifetime = NumberRange.new(1.5, 2.5)
	aura.RotSpeed = NumberRange.new(-90, 90)
	aura.Size = NumberSequence.new({ NumberSequenceKeypoint.new(0, 0), NumberSequenceKeypoint.new(0.3, 0.14), NumberSequenceKeypoint.new(1, 0) })
	aura.Squash = NumberSequence.new(0)
	local flareFx = makeEmitter(auraHolder, Color3.new(1, 1, 1))
	flareFx.Color = ColorSequence.new(Color3.new(1, 1, 1), tColor)
	flareFx.Speed = NumberRange.new(0)
	flareFx.Lifetime = NumberRange.new(0.45)
	flareFx.Acceleration = Vector3.zero
	flareFx.Size = NumberSequence.new({ NumberSequenceKeypoint.new(0, 0.2), NumberSequenceKeypoint.new(0.3, 0.9 + 0.15 * rank), NumberSequenceKeypoint.new(1, 0) })
	flareFx.Squash = NumberSequence.new(0)
	flareFx.RotSpeed = NumberRange.new(200)
	flareFx.LockedToPart = true
	local glintHolder = Instance.new("Part")
	glintHolder.Anchored, glintHolder.CanCollide, glintHolder.Transparency = true, false, 1
	glintHolder.Size = Vector3.one * 0.1
	glintHolder.Parent = stage
	local glint = Instance.new("PointLight")
	glint.Range = 4
	glint.Brightness = 0
	glint.Color = Color3.fromRGB(255, 250, 240)
	glint.Parent = glintHolder
	local glintStart, glintDur = -1, 1
	flareFx.Parent = glintHolder -- l'étoile part de la pointe, à la fin du reflet

	-- caméra + post-effets
	local camera = Workspace.CurrentCamera
	local savedType, savedCF, savedFov = camera.CameraType, camera.CFrame, camera.FieldOfView
	camera.CameraType = Enum.CameraType.Scriptable
	local bloom = Instance.new("BloomEffect")
	bloom.Intensity, bloom.Size, bloom.Threshold = 0.8, 28, 0.92
	bloom.Parent = camera
	local cc = Instance.new("ColorCorrectionEffect")
	cc.Parent = camera

	-- interface : flash, nom, rareté, « clic pour passer »
	local gui = Instance.new("ScreenGui")
	gui.Name = "KS_CrateRevealUI"
	gui.IgnoreGuiInset = true
	gui.DisplayOrder = 50
	gui.ResetOnSpawn = false
	local flash = Instance.new("Frame")
	flash.Size = UDim2.fromScale(1, 1)
	flash.BackgroundColor3 = Color3.new(1, 1, 1)
	flash.BackgroundTransparency = 1
	flash.BorderSizePixel = 0
	flash.Parent = gui
	local function label(text: string, y: number, size: number, col: Color3): TextLabel
		local l = Instance.new("TextLabel")
		l.AnchorPoint = Vector2.new(0.5, 0.5)
		l.Position = UDim2.fromScale(0.5, y)
		l.Size = UDim2.fromScale(0.9, size)
		l.BackgroundTransparency = 1
		l.Font = Enum.Font.GothamBlack
		l.TextScaled = true
		l.Text = text
		l.TextColor3 = col
		l.TextTransparency = 1
		local stroke = Instance.new("UIStroke")
		stroke.Thickness = 2
		stroke.Transparency = 1
		stroke.Parent = l
		l.Parent = gui
		return l
	end
	local rarityLabel = label(LABEL[opts.rarity] or opts.rarity, 0.12, 0.07, tColor)
	local nameLabel = label(opts.displayName or opts.itemId, 0.86, 0.06, Color3.new(1, 1, 1))
	local dupLabel = label(opts.duplicateText or "", 0.92, 0.035, Color3.fromRGB(230, 220, 190))
	local hint = label("Clique pour passer", 0.965, 0.025, Color3.fromRGB(200, 200, 200))
	if isTitle or isEffect then
		nameLabel.Text = if isEffect then "Effet : " .. (opts.displayName or opts.itemId) else ""
	end

	-- TITRE : carte au centre de l'écran (pop, bandeau lumineux, lignes qui s'étirent, reflet qui balaie le texte)
	local titleCard: ((tt: number, final: boolean) -> ())? = nil
	if isTitle then
		local card = Instance.new("Frame")
		card.Name = "TitleCard"
		card.AnchorPoint = Vector2.new(0.5, 0.5)
		card.Position = UDim2.fromScale(0.5, 0.47)
		card.Size = UDim2.fromScale(0.86, 0.34)
		card.BackgroundTransparency = 1
		card.Parent = gui
		local scale = Instance.new("UIScale")
		scale.Scale = 0
		scale.Parent = card
		local band = Instance.new("Frame") -- bandeau lumineux derrière le texte
		band.AnchorPoint = Vector2.new(0.5, 0.5)
		band.Position = UDim2.fromScale(0.5, 0.56)
		band.Size = UDim2.fromScale(1, 0.62)
		band.BorderSizePixel = 0
		band.BackgroundColor3 = tColor
		band.Parent = card
		local bandGrad = Instance.new("UIGradient")
		bandGrad.Transparency = NumberSequence.new({
			NumberSequenceKeypoint.new(0, 1),
			NumberSequenceKeypoint.new(0.5, 0.45),
			NumberSequenceKeypoint.new(1, 1),
		})
		bandGrad.Parent = band
		local function line(y: number): Frame
			local l = Instance.new("Frame")
			l.AnchorPoint = Vector2.new(0.5, 0.5)
			l.Position = UDim2.fromScale(0.5, y)
			l.Size = UDim2.new(0, 0, 0, 3)
			l.BorderSizePixel = 0
			l.BackgroundColor3 = tColor:Lerp(Color3.new(1, 1, 1), 0.35)
			local g = Instance.new("UIGradient")
			g.Transparency = NumberSequence.new({
				NumberSequenceKeypoint.new(0, 1),
				NumberSequenceKeypoint.new(0.5, 0),
				NumberSequenceKeypoint.new(1, 1),
			})
			g.Parent = l
			l.Parent = card
			return l
		end
		local lineTop, lineBottom = line(0.25), line(0.87)
		local kicker = Instance.new("TextLabel")
		kicker.AnchorPoint = Vector2.new(0.5, 0.5)
		kicker.Position = UDim2.fromScale(0.5, 0.12)
		kicker.Size = UDim2.fromScale(0.6, 0.16)
		kicker.BackgroundTransparency = 1
		kicker.Font = Enum.Font.GothamBold
		kicker.TextScaled = true
		kicker.Text = "N O U V E A U   T I T R E"
		kicker.TextColor3 = tColor:Lerp(Color3.new(1, 1, 1), 0.4)
		kicker.TextTransparency = 1
		kicker.Parent = card
		local main = Instance.new("TextLabel")
		main.AnchorPoint = Vector2.new(0.5, 0.5)
		main.Position = UDim2.fromScale(0.5, 0.56)
		main.Size = UDim2.fromScale(0.95, 0.5)
		main.BackgroundTransparency = 1
		main.Font = Enum.Font.GothamBlack
		main.TextScaled = true
		main.Text = "« " .. (opts.displayName or opts.itemId) .. " »"
		main.TextColor3 = Color3.new(1, 1, 1)
		main.TextTransparency = 1
		main.Parent = card
		local mainStroke = Instance.new("UIStroke")
		mainStroke.Color = tColor:Lerp(Color3.new(0, 0, 0), 0.35)
		mainStroke.Thickness = 3
		mainStroke.Transparency = 1
		mainStroke.Parent = main
		local shine = Instance.new("UIGradient") -- reflet : bande claire qui traverse le texte
		shine.Color = ColorSequence.new({
			ColorSequenceKeypoint.new(0, tColor:Lerp(Color3.new(1, 1, 1), 0.55)),
			ColorSequenceKeypoint.new(0.45, tColor:Lerp(Color3.new(1, 1, 1), 0.55)),
			ColorSequenceKeypoint.new(0.5, Color3.new(1, 1, 1)),
			ColorSequenceKeypoint.new(0.55, tColor:Lerp(Color3.new(1, 1, 1), 0.55)),
			ColorSequenceKeypoint.new(1, tColor:Lerp(Color3.new(1, 1, 1), 0.55)),
		})
		shine.Rotation = 15
		shine.Parent = main
		titleCard = function(tt: number, final: boolean)
			local since = tt - clip.revealStart
			if final then
				since = math.max(since, 1.2)
			end
			if since < 0 then
				scale.Scale = 0
				return
			end
			local u = math.clamp(since / 0.55, 0, 1)
			local c1, c3 = 1.70158, 2.70158 -- easeOutBack : grossit un peu trop puis se pose
			scale.Scale = 1 + c3 * (u - 1) ^ 3 + c1 * (u - 1) ^ 2
			local fade = math.clamp(since / 0.3, 0, 1)
			main.TextTransparency = 1 - fade
			mainStroke.Transparency = 1 - fade
			kicker.TextTransparency = 1 - math.clamp((since - 0.25) / 0.4, 0, 1)
			local w = math.clamp((since - 0.15) / 0.6, 0, 1)
			w = 1 - (1 - w) ^ 3
			lineTop.Size = UDim2.new(0.8 * w, 0, 0, 3)
			lineBottom.Size = UDim2.new(0.8 * w, 0, 0, 3)
			band.BackgroundTransparency = 1 - fade * (0.75 + 0.25 * math.sin(since * 2.4))
			shine.Offset = Vector2.new(-1 + 2 * ((since * 0.45) % 1), 0) -- un passage toutes les 2,2 s
		end
	end
	hint.TextTransparency = 0.4
	-- pendant la révélation : autres interfaces masquées, bras / arme 1re personne (Camera.KS_Viewmodel) invisibles
	local playerGui = Players.LocalPlayer:WaitForChild("PlayerGui")
	local hiddenGuis: { ScreenGui } = {}
	for _, g in playerGui:GetChildren() do
		if g:IsA("ScreenGui") and g.Enabled then
			g.Enabled = false
			table.insert(hiddenGuis, g)
		end
	end
	-- flou des menus (ex. Lighting.KS_MenuBlur) coupé pendant la révélation, remis à la fermeture
	local hiddenBlurs: { BlurEffect } = {}
	for _, e in game:GetService("Lighting"):GetChildren() do
		if e:IsA("BlurEffect") and e.Enabled then
			e.Enabled = false
			table.insert(hiddenBlurs, e)
		end
	end
	-- la vue FPS suit la caméra jusque dans la scène de la caisse : ses pièces sont rendues invisibles ET ses particules /
	-- lumières (aura du skin, effet équipé) coupées pendant la révélation, puis remises dans leur état d'origine
	local vmFx: { [Instance]: boolean } = {}
	local function setViewmodelHidden(hidden: boolean)
		local vm = camera:FindFirstChild("KS_Viewmodel")
		if vm then
			for _, d in vm:GetDescendants() do
				if d:IsA("BasePart") then
					d.LocalTransparencyModifier = if hidden then 1 else 0
				elseif hidden and (d:IsA("ParticleEmitter") or d:IsA("Light") or d:IsA("Beam") or d:IsA("Trail")) then
					if vmFx[d] == nil then
						vmFx[d] = (d :: any).Enabled
						if d:IsA("ParticleEmitter") then
							d:Clear() -- particules déjà émises
						end
					end
					(d :: any).Enabled = false
				end
			end
		end
		if not hidden then
			for d, was in vmFx do
				if d.Parent then
					(d :: any).Enabled = was
				end
			end
			table.clear(vmFx)
		end
	end
	gui.Parent = playerGui

	-- lecture
	local fps = data.fps
	local t = 0
	local closed = false
	local evIndex = 1
	local events = table.clone(clip.events)
	table.sort(events, function(a, b) -- le faux arrêt du Mythique est déclaré après les paliers
		return a.t < b.t
	end)
	local flashT = -10
	local hold = clip.holdStart
	local loopLen = clip.duration - hold
	local conn: RBXScriptConnection? = nil
	local inputConn: RBXScriptConnection? = nil
	local handle = {} :: any

	local function fire(ev: any)
		if ev.name == "charge" then
			sparks.Color = ColorSequence.new(Color3.new(1, 0.95, 0.85), tierColor(ev.tier))
			sparks:Emit(4 * (ev.level or 1))
			playSound("Charge" .. tostring(ev.level or 1))
		elseif ev.name == "climax" then
			sparks.Color = ColorSequence.new(Color3.new(1, 0.95, 0.85), tColor)
			sparks:Emit(ev.burst or 40)
			flashT = t
			playSound("Open_" .. (if opts.rarity == "Commun" then "Rare" else opts.rarity))
		elseif ev.name == "fakeout" then
			playSound("Fakeout")
		elseif ev.name == "reveal" then
			playSound("Reveal_" .. (if opts.rarity == "Commun" then "Rare" else opts.rarity))
			embers.Rate = 4 + 4 * rank
		elseif ev.name == "showcase" then
			aura.Rate = 6 + 5 * rank
			playSound("Showcase")
		elseif ev.name == "glint" then
			glintStart, glintDur = ev.t, ev.duration or 1
			playSound("Glint")
		elseif ev.name == "flare" then
			flareFx:Emit(1)
		end
		if opts.onEvent then
			task.spawn(opts.onEvent, ev.name, ev)
		end
	end

	local function render()
		local tt = t
		if tt > clip.duration then
			tt = hold + ((tt - hold) % loopLen)
		end
		local f = tt * fps + 1
		local root = STAGE_CF * sampleCF(clip.tracks.CrateRoot, f)
		sparkHolder.CFrame = root * CFrame.new(0, 1.5, 0)
		for name, p in parts do
			local track = clip.tracks[name]
			local pose: CFrame
			if track then
				pose = sampleCF(track, f)
			else
				pose = cf(data.rest[name], 1)
			end
			local parentCF = if data.parents[name] == "CrateRoot" then root * ROOT_BASIS_INV else STAGE_CF
			p.CFrame = parentCF * pose * offsets[name]
			local sc = clip.scales[name]
			if sc then
				local s = math.max(sampleN(sc, 1, f, 1), 0.001)
				p.Size = baseSize[name] * s
			end
			local fx = clip.fx[name]
			if fx then
				local r, g, b = sampleN(fx, 5, f, 1), sampleN(fx, 5, f, 2), sampleN(fx, 5, f, 3)
				local power, alpha = sampleN(fx, 5, f, 4), sampleN(fx, 5, f, 5)
				p.Color = color(r, g, b)
				p.Transparency = 1 - math.clamp(alpha * math.clamp(power / 3, 0.25, 1), 0, 1)
			end
		end
		-- arme ; caisse d'effets : l'arme équipée reste cachée tant que la caisse n'est pas ouverte (révélation)
		if weapon and isEffect then
			local shown = t >= clip.duration or tt >= clip.revealStart
			if shown ~= weaponShown then
				weaponShown = shown
				weapon.Parent = if shown then stage else nil
			end
		end
		if weapon and (not isEffect or weaponShown) then
			local anchor = STAGE_CF * sampleCF(clip.tracks.WeaponAnchor, f)
			local s = math.max(sampleN(clip.scales.WeaponAnchor, 1, f, 1), 0.001)
			local scale = weaponScale0 * s
			if math.abs(scale - lastScale) > 1e-4 then
				weapon:ScaleTo(math.max(scale, 0.01))
				lastScale = scale
			end
			-- repère de boîte de l'arme = WeaponAnchor ; le pivot garde son décalage, mis à l'échelle
			weapon:PivotTo(anchor * CFrame.new(weaponFit.Position * (scale / weaponOrigScale)) * weaponFit.Rotation)
		end
		local anchorCF = STAGE_CF * sampleCF(clip.tracks.WeaponAnchor, f)
		auraHolder.CFrame = CFrame.new(anchorCF.Position)
		if effectFx then -- effet : émetteurs sur les trajectoires Blender, dans le repère de boîte de l'arme (unités L)
			local L = data.revealSize * math.max(sampleN(clip.scales.WeaponAnchor, 1, f, 1), 0.01)
			local since = tt - clip.revealStart
			if t >= clip.duration then
				since = math.max(since, showcase.intro)
			end
			local k = (math.floor(math.max(since, 0) * showcase.fps) % showcase.frames) + 1
			local gain = if since < 0 then 0 else 1 + (showcase.introGain - 1) * (1 - math.clamp(since / showcase.intro, 0, 1)) ^ 2
			for _, fx in effectFx do
				local e = showcase.emitters[fx.track]
				local o = (k - 1) * 3
				local pos = Vector3.new(e.pos[o + 1], e.pos[o + 2], e.pos[o + 3])
				if fx.ringAngle then
					pos = CFrame.Angles(0, 0, fx.ringAngle) * pos
				end
				fx.holder.CFrame = anchorCF * CFrame.new(pos * L)
				local m = gain * e.intensity[k]
				for em, rate in fx.rates do
					em.Rate = rate * m
				end
				for li, b in fx.lights do
					li.Brightness = b * math.min(m, 2)
				end
			end
		end
		if titleCard then
			titleCard(tt, t >= clip.duration)
		end
		local gu = math.clamp((tt - glintStart) / glintDur, 0, 1)
		if glintStart >= 0 and gu > 0 and gu < 1 then
			local e = gu * gu * (3 - 2 * gu)
			glintHolder.CFrame = anchorCF * CFrame.new(0, -0.35, -1.4 + 2.8 * e) -- axe long = ZVector de l'ancre, -Y = vers la caméra
			glint.Brightness = 8 * math.sin(math.pi * gu)
		else
			glint.Brightness = 0
		end
		-- caméra
		local cam = clip.camera
		local n = #cam // 8
		local i = math.clamp(math.floor(f), 1, n)
		local j = math.min(i + 1, n)
		local a = math.clamp(f - i, 0, 1)
		local function camCF(k: number): CFrame
			local o = (k - 1) * 8
			local x, y, z, qx, qy, qz, qw = cam[o + 1], cam[o + 2], cam[o + 3], cam[o + 4], cam[o + 5], cam[o + 6], cam[o + 7]
			if mirror then
				x, qy, qz = -x, -qy, -qz
			end
			return CFrame.new(x, y, z, qx, qy, qz, qw)
		end
		camera.CFrame = STAGE_CF * camCF(i):Lerp(camCF(j), a)
		camera.FieldOfView = cam[(i - 1) * 8 + 8] * (1 - a) + cam[(j - 1) * 8 + 8] * a
		-- lumières
		local L = clip.lights.CrateLight
		crateLight.Color = color(sampleN(L, 4, f, 1), sampleN(L, 4, f, 2), sampleN(L, 4, f, 3))
		crateLight.Brightness = math.clamp(sampleN(L, 4, f, 4) / 350, 0, 10)
		local R = clip.lights.RevealLight
		revealLight.Color = color(sampleN(R, 4, f, 1), sampleN(R, 4, f, 2), sampleN(R, 4, f, 3))
		revealLight.Brightness = math.clamp(sampleN(R, 4, f, 4) / 100, 0, 6)
		-- flash + teinte
		local since = t - flashT
		flash.BackgroundColor3 = Color3.new(1, 1, 1):Lerp(tColor, math.clamp(since / 0.25, 0, 1))
		flash.BackgroundTransparency = if since < 0.6 then math.clamp(since / 0.6, 0, 1) ^ 0.6 else 1
		cc.TintColor = Color3.new(1, 1, 1):Lerp(tColor, if since < 1.2 then 0.25 * (1 - since / 1.2) else 0)
		cc.Brightness = if since < 0.4 then 0.25 * (1 - since / 0.4) else 0
		-- textes à la révélation
		local u = math.clamp((tt - clip.revealStart - 0.6) / 0.5, 0, 1)
		if t >= clip.duration then
			u = 1
		end
		for _, l in { rarityLabel, nameLabel, dupLabel } do
			l.TextTransparency = 1 - u
			local st = l:FindFirstChildOfClass("UIStroke")
			if st then
				st.Transparency = 1 - u * 0.8
			end
		end
		rarityLabel.Size = UDim2.fromScale(0.9, 0.07 * (1 + 0.25 * (1 - u)))
	end

	function handle.Skip(_self: any)
		if t < hold then
			t = hold
			-- événements sautés : on ne garde que les effets de l'ouverture
			while evIndex <= #events and events[evIndex].t <= hold do
				local ev = events[evIndex]
				if ev.name == "climax" or ev.name == "reveal" or ev.name == "showcase" then
					fire(ev)
				end
				evIndex += 1
			end
		else
			handle:Close()
		end
	end

	function handle.Close(_self: any)
		if closed then
			return
		end
		closed = true
		if conn then
			conn:Disconnect()
		end
		if inputConn then
			inputConn:Disconnect()
		end
		setViewmodelHidden(false)
		for _, e in hiddenBlurs do
			if e.Parent then
				e.Enabled = true
			end
		end
		for _, g in hiddenGuis do
			if g.Parent then
				g.Enabled = true
			end
		end
		camera.CameraType = savedType
		camera.CFrame = savedCF
		camera.FieldOfView = savedFov
		bloom:Destroy()
		cc:Destroy()
		gui:Destroy()
		stage:Destroy()
		finished:Fire()
		finished:Destroy()
	end
	handle.Finished = finished.Event

	conn = RunService.RenderStepped:Connect(function(dt)
		t += dt
		while evIndex <= #events and events[evIndex].t <= t do
			fire(events[evIndex])
			evIndex += 1
		end
		render()
		setViewmodelHidden(true)
	end)
	inputConn = UserInputService.InputBegan:Connect(function(input, processed)
		if processed then
			return
		end
		local kind = input.UserInputType
		if kind == Enum.UserInputType.MouseButton1 or kind == Enum.UserInputType.Touch or input.KeyCode == Enum.KeyCode.Space then
			handle:Skip()
		end
	end)
	render()
	return handle :: Handle
end

return CrateReveal
