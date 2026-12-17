--!strict
-- StarterPlayerScripts/Combat/EquippedEffectController (Colin) — CRATE-004
-- L'effet équipé (caisse des Effets, effets de niveau) est montré SUR L'ARME équipée, vu par tous (calculé sur chaque
-- client, purement visuel) : arme portée (Character/KS_Cosmetic/Weapon) et, pour le joueur local en 1re personne,
-- arme de la vue FPS (Camera/KS_Viewmodel/Weapon). L'effet vient de l'attribut EffectId du personnage (CosmeticService).
-- Les émetteurs de Assets/Cosmetics/<EffectId> (textures faites dans Blender, blender/effect_textures.py) sont copiés
-- sur la pièce principale de l'arme, émis sur toute sa longueur, à une taille adaptée à l'arme.

local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local Workspace = game:GetService("Workspace")

local EquippedEffectController = { Priority = 63 }

local SIZE_SCALE = 0.55 -- particules plus petites que sur le corps (l'arme est fine)
local RATE_SCALE = 1.4 -- un peu plus dense : la zone d'émission est plus petite
local LIGHT_RANGE_SCALE = 0.6
local TAG = "KS_EquipFx"

type Applied = { effect: string, objects: { Instance } }
local applied: { [Instance]: Applied } = {}

local function cosmetics(): Instance?
	local assets = ReplicatedStorage:FindFirstChild("Assets")
	return assets and assets:FindFirstChild("Cosmetics")
end

-- la plus grande pièce visible de l'arme (lame, brins de l'éventail, tube de la sarbacane)
local function mainPart(weapon: Instance): BasePart?
	local best, vol = nil, 0
	for _, d in weapon:GetDescendants() do
		if d:IsA("BasePart") and d.Transparency < 0.9 and d.Name ~= "Handle" and d.Name ~= "RootPart" then
			local v = d.Size.X * d.Size.Y * d.Size.Z
			if v > vol then
				best, vol = d, v
			end
		end
	end
	return best
end

local function scaleSeq(seq: NumberSequence, k: number): NumberSequence
	local keys = {}
	for _, kp in seq.Keypoints do
		table.insert(keys, NumberSequenceKeypoint.new(kp.Time, kp.Value * k, kp.Envelope * k))
	end
	return NumberSequence.new(keys)
end

local function clear(weapon: Instance)
	local a = applied[weapon]
	if a then
		for _, o in a.objects do
			o:Destroy()
		end
		applied[weapon] = nil
	end
end

local function apply(weapon: Instance, effectId: string?)
	local current = applied[weapon]
	if current and current.effect == effectId then
		return
	end
	clear(weapon)
	local folder = cosmetics()
	local source = effectId and folder and folder:FindFirstChild(effectId)
	local part = source and mainPart(weapon)
	if not source or not part or not effectId then
		return
	end
	local objects = {}
	for _, d in source:GetDescendants() do
		if d:IsA("ParticleEmitter") then
			local e = d:Clone()
			e.Name = TAG
			e.Shape = Enum.ParticleEmitterShape.Box -- boîte de la pièce = toute la longueur de l'arme
			e.ShapeStyle = Enum.ParticleEmitterShapeStyle.Volume
			e.Size = scaleSeq(d.Size, SIZE_SCALE)
			e.Speed = NumberRange.new(d.Speed.Min * 0.6, d.Speed.Max * 0.6)
			e.Rate = d.Rate * RATE_SCALE
			e.Parent = part
			table.insert(objects, e)
		elseif d:IsA("PointLight") then
			local l = d:Clone()
			l.Name = TAG
			l.Range = d.Range * LIGHT_RANGE_SCALE
			l.Parent = part
			table.insert(objects, l)
		end
	end
	applied[weapon] = { effect = effectId, objects = objects }
end

local function effectOf(character: Model?): string?
	local e = character and character:GetAttribute("EffectId")
	return if typeof(e) == "string" and e ~= "" then e else nil
end

local function refresh()
	local cam = Workspace.CurrentCamera
	local vm = cam and cam:FindFirstChild("KS_Viewmodel")
	local vw = vm and vm:FindFirstChild("Weapon")
	local localPlayer = Players.LocalPlayer
	for _, p in Players:GetPlayers() do
		local c = p.Character
		local cos = c and c:FindFirstChild("KS_Cosmetic")
		local weapon = cos and cos:FindFirstChild("Weapon")
		if weapon then
			-- joueur local en 1re personne : l'effet va sur l'arme de la vue FPS (pas en double sur l'arme cachée)
			if p == localPlayer and vw then
				apply(weapon, nil)
			else
				apply(weapon, effectOf(c))
			end
		end
	end
	if vw then
		apply(vw, effectOf(localPlayer.Character))
	end
	for w in applied do
		if not w.Parent then
			applied[w] = nil
		end
	end
end

function EquippedEffectController.Init() end

function EquippedEffectController.Start()
	local acc = 0
	RunService.Heartbeat:Connect(function(dt)
		acc += dt
		if acc >= 0.5 then
			acc = 0
			refresh()
		end
	end)
end

return EquippedEffectController
