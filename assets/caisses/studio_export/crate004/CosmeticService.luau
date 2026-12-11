--!strict
-- ServerScriptService/Combat/CosmeticService (propriétaire : Colin) — COS-001
-- Applique les cosmétiques équipés au spawn d'un combattant :
--   * arme de la classe (skin Katana ou Shuriken, sinon arme par défaut) tenue dans la main droite ;
--   * effet (particules) autour du personnage.
-- Modèles dans ReplicatedStorage/Assets/Cosmetics/<ItemId> (+ _DefaultKatana, _DefaultShuriken).
-- Sans impact sur le combat : pièces sans masse, sans collision, ignorées par les raycasts.
-- Lit InventoryService.GetEquipped (Hugo, contrat §InventoryService) ; rien n'est écrit.

local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local ServerScriptService = game:GetService("ServerScriptService")

local ItemConfig = require(ReplicatedStorage:WaitForChild("Shared"):WaitForChild("Config"):WaitForChild("ItemConfig"))

local CosmeticService = {}
CosmeticService.RunOn = "Any"
CosmeticService.Priority = 45

local FOLDER_NAME = "KS_Cosmetic"
-- Prise de l'arme dans la main (troisième personne). 2026-12-05 (IA de Hugo) : le shuriken était centré sur le bas de la main,
-- vertical et à moitié dans la main (clipping) ; il est maintenant tenu à plat, pincé au bout des doigts.
local GRIP_BY_CLASS: { [string]: CFrame } = {
	Shuriken = CFrame.new(0, -0.12, -0.32) * CFrame.Angles(0, 0, math.rad(90)),
	-- D-027 : sarbacane tenue par la bande arrière, tube vers l'avant ; éventail tenu par le rivet, lames vers le haut
	-- (la pose de tenue du corps lève l'avant-bras de 90° : le tube est donc tourné de -90° pour rester horizontal)
	Blowgun = CFrame.new(0, 0.05, -0.1) * CFrame.Angles(math.rad(-90), 0, 0),
	Fan = CFrame.new(0, 0.05, -0.05) * CFrame.Angles(math.rad(-75), 0, 0),
}
-- D-041 (IA de Hugo) : BUG corrigé : Éventail et Sarbacane manquaient ici, leurs skins n'étaient jamais appliqués
-- (toujours l'arme par défaut). Emplacement et type de skin déduits d'ItemConfig.Slots.
local SLOT_BY_CLASS: { [string]: string } = { Katana = "katanaSkin", Shuriken = "shurikenSkin", Fan = "fanSkin", Blowgun = "blowgunSkin" }
local SKIN_TYPE_BY_CLASS: { [string]: string } = { Katana = "KatanaSkin", Shuriken = "ShurikenSkin", Fan = "FanSkin", Blowgun = "BlowgunSkin" }

local InventoryService: any = nil
local CombatService: any = nil

local function cosmeticsFolder(): Instance?
	local assets = ReplicatedStorage:FindFirstChild("Assets")
	return assets and assets:FindFirstChild("Cosmetics")
end

local function handOf(character: Model): BasePart?
	return (character:FindFirstChild("RightHand") or character:FindFirstChild("Right Arm")) :: BasePart?
end

local function makeHarmless(inst: Instance)
	for _, d in inst:GetDescendants() do
		if d:IsA("BasePart") then
			d.Anchored = false
			d.Massless = true
			d.CanCollide = false
			d.CanQuery = false
			d.CanTouch = false
			d.CastShadow = false
		end
	end
	if inst:IsA("BasePart") then
		inst.Anchored = false
		inst.Massless = true
		inst.CanCollide = false
		inst.CanQuery = false
		inst.CanTouch = false
	end
end

function CosmeticService.Remove(player: Player)
	local character = player.Character
	local old = character and character:FindFirstChild(FOLDER_NAME)
	if old then
		local ref = old:FindFirstChild("EffectRef") :: ObjectValue?
		if ref and ref.Value then
			ref.Value.Parent = nil
		end
		old.Parent = nil
	end
	if character then
		character:SetAttribute("WeaponSkin", nil)
		character:SetAttribute("EffectId", nil)
	end
end

-- Vérifie qu'un objet de l'inventaire convient à cet emplacement / cette classe
local function validItem(itemId: any, expectedType: string, classId: string?): boolean
	if typeof(itemId) ~= "string" then
		return false
	end
	local def = ItemConfig.Items[itemId]
	if not def or def.type ~= expectedType then
		return false
	end
	if classId and def.classId and def.classId ~= classId then
		return false
	end
	return true
end

-- ===== Costumes de classe (D-024, IA de Hugo) =====
-- Équipements AJOUTÉS par-dessus l'avatar (le visage, la peau et les vêtements du joueur restent visibles) :
--   Katana = samouraï : épaulières laquées (sode), protections d'avant-bras (kote), ceinture et tassettes (kusazuri) ;
--   Shuriken = ninja : bandeau à plaque frontale, écharpe, brassards en tissu à plaques, ceinture à pochette, bandes aux jambes.
-- Pièces ajustées à la taille réelle des parties du corps, soudées, sans masse, sans collision, ignorées par les raycasts.
local COSTUME = {
	Lacquer = Color3.fromRGB(110, 20, 26), Gold = Color3.fromRGB(201, 160, 62), Iron = Color3.fromRGB(40, 40, 46),
	Indigo = Color3.fromRGB(34, 38, 62), Cloth = Color3.fromRGB(26, 26, 32), Wrap = Color3.fromRGB(210, 205, 192),
	Steel = Color3.fromRGB(150, 155, 165), Sash = Color3.fromRGB(120, 30, 36),
}

local function costumePart(holder: Instance, body: BasePart, name: string, size: Vector3, rel: CFrame, color: Color3, material: Enum.Material?, shape: string?): BasePart
	local p: BasePart
	if shape == "Wedge" then
		p = Instance.new("WedgePart")
	elseif shape == "Cyl" then
		local c = Instance.new("Part")
		c.Shape = Enum.PartType.Cylinder
		p = c
	elseif shape == "Ball" then
		local c = Instance.new("Part")
		c.Shape = Enum.PartType.Ball
		p = c
	else
		p = Instance.new("Part")
	end
	p.Name = name
	p.Size = size
	p.Color = color
	p.Material = material or Enum.Material.SmoothPlastic
	p.TopSurface = Enum.SurfaceType.Smooth
	p.BottomSurface = Enum.SurfaceType.Smooth
	p.CFrame = body.CFrame * rel
	local w = Instance.new("WeldConstraint")
	w.Part0 = body
	w.Part1 = p
	w.Parent = p
	p.Parent = holder
	return p
end

local function ang(x: number, y: number, z: number): CFrame
	return CFrame.Angles(math.rad(x), math.rad(y), math.rad(z))
end

-- D-026 : costumes refaits (plus de pièces, silhouettes lisibles de loin, détails métal / tissu / cordons).
-- Règles : le visage et la peau restent visibles (pas de casque ni de masque, plastron partiel), pièces fines collées
-- au corps et suivant chaque partie (aucune pièce ne relie deux parties : pas de déchirure pendant les animations).
local function buildSamurai(part: (string) -> BasePart?, folder: Instance)
	local C = COSTUME
	-- Plastron (dô) : trois lames laquées horizontales sur le bas de la poitrine, laçage doré, dos assorti, bretelles
	local ut = part("UpperTorso")
	if ut then
		local s = ut.Size
		local z = s.Z / 2
		for i = 0, 2 do
			local y = -s.Y * 0.38 + i * s.Y * 0.2
			costumePart(folder, ut, "DoFront" .. i, Vector3.new(s.X + 0.1 - i * 0.04, s.Y * 0.19, 0.1), CFrame.new(0, y, -z - 0.05) * ang(-4, 0, 0), C.Lacquer)
			costumePart(folder, ut, "DoLace" .. i, Vector3.new(s.X + 0.11 - i * 0.04, 0.035, 0.11), CFrame.new(0, y - s.Y * 0.085, -z - 0.055) * ang(-4, 0, 0), C.Gold, Enum.Material.Fabric)
			costumePart(folder, ut, "DoBack" .. i, Vector3.new(s.X + 0.1 - i * 0.04, s.Y * 0.19, 0.1), CFrame.new(0, y, z + 0.05) * ang(4, 0, 0), C.Lacquer)
		end
		costumePart(folder, ut, "MuneIta", Vector3.new(s.X * 0.55, s.Y * 0.12, 0.08), CFrame.new(0, s.Y * 0.05, -z - 0.05), C.Iron, Enum.Material.Metal)
		for _, side in { 1, -1 } do
			costumePart(folder, ut, "Strap" .. side, Vector3.new(0.22, 0.06, s.Z + 0.14), CFrame.new(side * s.X * 0.28, s.Y / 2 + 0.02, 0), C.Iron, Enum.Material.Metal)
			costumePart(folder, ut, "StrapCord" .. side, Vector3.new(0.05, s.Y * 0.42, 0.04), CFrame.new(side * s.X * 0.28, s.Y * 0.28, -z - 0.04), C.Gold, Enum.Material.Fabric)
		end
		costumePart(folder, ut, "Agemaki", Vector3.new(0.32, 0.22, 0.08), CFrame.new(0, s.Y * 0.2, z + 0.08), C.Sash, Enum.Material.Fabric)
	end
	for _, side in { "Right", "Left" } do
		local out = if side == "Right" then 1 else -1
		local ua = part(side .. "UpperArm")
		if ua then
			local s = ua.Size
			for i = 0, 3 do
				local y = s.Y * (0.38 - i * 0.2)
				local spread = 0.05 + i * 0.035
				costumePart(folder, ua, "Sode" .. i, Vector3.new(0.1, s.Y * 0.22, s.Z + 0.28 + i * 0.06), CFrame.new(out * (s.X / 2 + spread), y, 0) * ang(0, 0, out * -(10 + i * 3)), C.Lacquer)
				costumePart(folder, ua, "SodeTrim" .. i, Vector3.new(0.11, 0.04, s.Z + 0.3 + i * 0.06), CFrame.new(out * (s.X / 2 + spread + 0.01), y - s.Y * 0.1, 0) * ang(0, 0, out * -(10 + i * 3)), C.Gold, Enum.Material.Metal)
			end
			costumePart(folder, ua, "SodeCord", Vector3.new(0.06, 0.06, s.Z * 0.6), CFrame.new(out * (s.X / 2 + 0.04), s.Y * 0.5, 0), C.Sash, Enum.Material.Fabric)
		end
		local la = part(side .. "LowerArm")
		if la then
			local s = la.Size
			costumePart(folder, la, "KoteSleeve", Vector3.new(s.X + 0.05, s.Y * 0.8, s.Z + 0.05), CFrame.new(0, -s.Y * 0.05, 0), C.Indigo, Enum.Material.Fabric)
			for i = 0, 2 do
				costumePart(folder, la, "KotePlate" .. i, Vector3.new(s.X * 0.75, s.Y * 0.2, 0.07), CFrame.new(0, s.Y * (0.22 - i * 0.24), -s.Z / 2 - 0.06), C.Iron, Enum.Material.Metal)
			end
			costumePart(folder, la, "KoteTrim", Vector3.new(s.X + 0.08, 0.05, s.Z + 0.08), CFrame.new(0, -s.Y * 0.43, 0), C.Gold, Enum.Material.Metal)
		end
		local hand = part(side .. "Hand")
		if hand then
			local s = hand.Size
			costumePart(folder, hand, "Tekko", Vector3.new(s.X * 0.8, s.Y * 0.45, 0.06), CFrame.new(0, s.Y * 0.15, -s.Z / 2 - 0.03), C.Iron, Enum.Material.Metal)
		end
		local ul = part(side .. "UpperLeg")
		if ul then
			local s = ul.Size
			for i = 0, 2 do
				costumePart(folder, ul, "Haidate" .. i, Vector3.new(s.X + 0.06, s.Y * 0.18, 0.08), CFrame.new(0, s.Y * (0.05 - i * 0.2), -s.Z / 2 - 0.05) * ang(6, 0, 0), C.Lacquer)
				costumePart(folder, ul, "HaidateLace" .. i, Vector3.new(s.X + 0.07, 0.03, 0.09), CFrame.new(0, s.Y * (0.05 - i * 0.2) - s.Y * 0.08, -s.Z / 2 - 0.055) * ang(6, 0, 0), C.Gold, Enum.Material.Fabric)
			end
		end
		local ll = part(side .. "LowerLeg")
		if ll then
			local s = ll.Size
			costumePart(folder, ll, "SuneateCloth", Vector3.new(s.X + 0.05, s.Y * 0.7, s.Z + 0.05), CFrame.new(0, s.Y * 0.02, 0), C.Indigo, Enum.Material.Fabric)
			for i = -1, 1 do
				costumePart(folder, ll, "Suneate" .. i, Vector3.new(s.X * 0.22, s.Y * 0.62, 0.07), CFrame.new(i * s.X * 0.28, s.Y * 0.04, -s.Z / 2 - 0.05), C.Iron, Enum.Material.Metal)
			end
			costumePart(folder, ll, "SuneateTie", Vector3.new(s.X + 0.07, 0.05, s.Z + 0.07), CFrame.new(0, s.Y * 0.3, 0), C.Gold, Enum.Material.Fabric)
		end
	end
	local lt = part("LowerTorso")
	if lt then
		local s = lt.Size
		costumePart(folder, lt, "Obi", Vector3.new(s.X + 0.14, 0.24, s.Z + 0.14), CFrame.new(0, s.Y * 0.22, 0), C.Indigo, Enum.Material.Fabric)
		costumePart(folder, lt, "ObiKnot", Vector3.new(0.26, 0.2, 0.1), CFrame.new(-s.X * 0.3, s.Y * 0.2, -s.Z / 2 - 0.1), C.Indigo, Enum.Material.Fabric)
		local panels = { { x = -0.27, z = -1 }, { x = 0.27, z = -1 }, { x = 0, z = 1 } }
		for i, pnl in panels do
			local w = if pnl.z > 0 then s.X * 0.9 else s.X * 0.46
			for k = 0, 1 do
				local y = -s.Y * (0.15 + k * 0.42)
				costumePart(folder, lt, "Kusazuri" .. i .. k, Vector3.new(w, s.Y * 0.44, 0.08), CFrame.new(pnl.x * s.X, y, pnl.z * (s.Z / 2 + 0.07 + k * 0.05)) * ang(pnl.z * -(8 + k * 4), 0, 0), C.Lacquer)
				costumePart(folder, lt, "KusazuriTrim" .. i .. k, Vector3.new(w + 0.01, 0.04, 0.09), CFrame.new(pnl.x * s.X, y - s.Y * 0.2, pnl.z * (s.Z / 2 + 0.1 + k * 0.05)) * ang(pnl.z * -(8 + k * 4), 0, 0), C.Gold, Enum.Material.Metal)
			end
		end
		for _, side in { 1, -1 } do
			costumePart(folder, lt, "KusazuriSide" .. side, Vector3.new(0.08, s.Y * 0.8, s.Z * 0.8), CFrame.new(side * (s.X / 2 + 0.07), -s.Y * 0.32, 0) * ang(0, 0, side * 8), C.Lacquer)
		end
	end
end

local function buildNinja(part: (string) -> BasePart?, folder: Instance)
	local C = COSTUME
	local head = part("Head")
	if head then
		local s = head.Size
		costumePart(folder, head, "Hachimaki", Vector3.new(s.X + 0.06, s.Y * 0.16, s.Z + 0.06), CFrame.new(0, s.Y * 0.24, 0), C.Cloth, Enum.Material.Fabric)
		costumePart(folder, head, "Plate", Vector3.new(s.X * 0.46, s.Y * 0.15, 0.06), CFrame.new(0, s.Y * 0.24, -s.Z / 2 - 0.05), C.Steel, Enum.Material.Metal)
		costumePart(folder, head, "PlateMark", Vector3.new(s.X * 0.18, 0.03, 0.065), CFrame.new(0, s.Y * 0.24, -s.Z / 2 - 0.06) * ang(0, 0, 45), C.Iron, Enum.Material.Metal)
		costumePart(folder, head, "Knot", Vector3.new(0.18, 0.16, 0.12), CFrame.new(0, s.Y * 0.22, s.Z / 2 + 0.06), C.Cloth, Enum.Material.Fabric)
		for i, a in { -14, 14 } do
			costumePart(folder, head, "Tail" .. i, Vector3.new(0.13, 0.55, 0.04), CFrame.new(a / 140, s.Y * 0.02, s.Z / 2 + 0.16) * ang(-28, 0, a), C.Cloth, Enum.Material.Fabric)
			costumePart(folder, head, "TailEnd" .. i, Vector3.new(0.11, 0.45, 0.04), CFrame.new(a / 100, -s.Y * 0.38, s.Z / 2 + 0.33) * ang(-12, 0, a * 1.6), C.Cloth, Enum.Material.Fabric)
		end
	end
	local ut = part("UpperTorso")
	if ut then
		local s = ut.Size
		costumePart(folder, ut, "Scarf", Vector3.new(s.X * 0.66, 0.26, s.Z + 0.14), CFrame.new(0, s.Y / 2 - 0.04, 0), C.Indigo, Enum.Material.Fabric)
		costumePart(folder, ut, "ScarfRoll", Vector3.new(s.X * 0.6, 0.12, s.Z + 0.2), CFrame.new(0, s.Y / 2 + 0.1, 0), C.Indigo, Enum.Material.Fabric)
		costumePart(folder, ut, "ScarfTail", Vector3.new(0.3, 1.05, 0.05), CFrame.new(-s.X * 0.2, s.Y * 0.05, s.Z / 2 + 0.08) * ang(-8, 0, 7), C.Indigo, Enum.Material.Fabric)
		costumePart(folder, ut, "ScarfTailFront", Vector3.new(0.24, 0.6, 0.05), CFrame.new(s.X * 0.22, s.Y * 0.18, -s.Z / 2 - 0.06) * ang(6, 0, -5), C.Indigo, Enum.Material.Fabric)
		local diag = math.sqrt(s.X * s.X + s.Y * s.Y) * 0.95
		local tilt = math.deg(math.atan2(s.Y, s.X))
		costumePart(folder, ut, "Bandolier", Vector3.new(diag, 0.2, 0.06), CFrame.new(0, 0, -s.Z / 2 - 0.04) * ang(0, 0, -tilt), C.Sash, Enum.Material.Fabric)
		costumePart(folder, ut, "BandolierBack", Vector3.new(diag, 0.2, 0.06), CFrame.new(0, 0, s.Z / 2 + 0.04) * ang(0, 0, tilt), C.Sash, Enum.Material.Fabric)
		for i = -1, 1 do
			local along = CFrame.new(0, 0, -s.Z / 2 - 0.08) * ang(0, 0, -tilt) * CFrame.new(i * diag * 0.22, 0, 0)
			for k = 0, 1 do
				costumePart(folder, ut, "Star" .. i .. k, Vector3.new(0.24, 0.07, 0.03), along * ang(0, 0, 45 + k * 90), C.Steel, Enum.Material.Metal)
			end
		end
	end
	for _, side in { "Right", "Left" } do
		local out = if side == "Right" then 1 else -1
		local ua = part(side .. "UpperArm")
		if ua and side == "Left" then
			local s = ua.Size
			costumePart(folder, ua, "Kata", Vector3.new(0.1, s.Y * 0.34, s.Z + 0.18), CFrame.new(out * (s.X / 2 + 0.05), s.Y * 0.3, 0) * ang(0, 0, out * -12), C.Iron, Enum.Material.Metal)
			costumePart(folder, ua, "KataTrim", Vector3.new(0.11, 0.04, s.Z + 0.19), CFrame.new(out * (s.X / 2 + 0.06), s.Y * 0.14, 0) * ang(0, 0, out * -12), C.Sash, Enum.Material.Fabric)
		end
		local la = part(side .. "LowerArm")
		if la then
			local s = la.Size
			for i = 0, 3 do
				costumePart(folder, la, "Wrap" .. i, Vector3.new(s.X + 0.02, 0.07, s.Z + 0.02), CFrame.new(0, s.Y * (0.3 - i * 0.2), 0), C.Cloth, Enum.Material.Fabric)
			end
			costumePart(folder, la, "Bracer", Vector3.new(s.X * 0.72, s.Y * 0.55, 0.06), CFrame.new(0, -s.Y * 0.02, -s.Z / 2 - 0.05), C.Iron, Enum.Material.Metal)
			for i = -1, 1, 2 do
				costumePart(folder, la, "BracerRivet" .. i, Vector3.new(0.06, 0.06, 0.03), CFrame.new(i * s.X * 0.22, s.Y * 0.18, -s.Z / 2 - 0.08), C.Steel, Enum.Material.Metal)
			end
		end
		local hand = part(side .. "Hand")
		if hand then
			local s = hand.Size
			costumePart(folder, hand, "HandWrap", Vector3.new(s.X + 0.03, s.Y * 0.35, s.Z + 0.03), CFrame.new(0, s.Y * 0.2, 0), C.Wrap, Enum.Material.Fabric)
		end
		local ll = part(side .. "LowerLeg")
		if ll then
			local s = ll.Size
			for i = 0, 3 do
				costumePart(folder, ll, "LegWrap" .. i, Vector3.new(s.X + 0.03, 0.08, s.Z + 0.03), CFrame.new(0, s.Y * (0.28 - i * 0.19), 0), C.Wrap, Enum.Material.Fabric)
			end
		end
		local foot = part(side .. "Foot")
		if foot then
			local s = foot.Size
			costumePart(folder, foot, "Tabi", Vector3.new(s.X + 0.03, s.Y * 0.45, s.Z + 0.03), CFrame.new(0, s.Y * 0.25, 0), C.Indigo, Enum.Material.Fabric)
		end
		local ul = part(side .. "UpperLeg")
		if ul and side == "Right" then
			local s = ul.Size
			costumePart(folder, ul, "ThighStrap", Vector3.new(s.X + 0.05, 0.08, s.Z + 0.05), CFrame.new(0, s.Y * 0.05, 0), C.Cloth, Enum.Material.Fabric)
			costumePart(folder, ul, "ThighPouch", Vector3.new(0.12, s.Y * 0.35, s.Z * 0.6), CFrame.new(s.X / 2 + 0.07, s.Y * 0.05, 0), C.Cloth, Enum.Material.Fabric)
		end
	end
	local lt = part("LowerTorso")
	if lt then
		local s = lt.Size
		costumePart(folder, lt, "Sash", Vector3.new(s.X + 0.12, 0.24, s.Z + 0.12), CFrame.new(0, s.Y * 0.2, 0), C.Sash, Enum.Material.Fabric)
		costumePart(folder, lt, "SashKnot", Vector3.new(0.22, 0.2, 0.12), CFrame.new(s.X * 0.38, s.Y * 0.2, -s.Z / 2 - 0.08), C.Sash, Enum.Material.Fabric)
		for i, a in { -8, 10 } do
			costumePart(folder, lt, "SashTail" .. i, Vector3.new(0.14, 0.55, 0.04), CFrame.new(s.X * 0.38 + a / 120, -s.Y * 0.3, -s.Z / 2 - 0.1) * ang(4, 0, a), C.Sash, Enum.Material.Fabric)
		end
		costumePart(folder, lt, "Pouch", Vector3.new(0.35, 0.32, 0.2), CFrame.new(-s.X * 0.32, -s.Y * 0.05, s.Z / 2 + 0.1), C.Cloth, Enum.Material.Fabric)
		costumePart(folder, lt, "KunaiGrip", Vector3.new(0.08, 0.45, 0.08), CFrame.new(s.X * 0.2, s.Y * 0.1, s.Z / 2 + 0.08) * ang(0, 0, -25), C.Wrap, Enum.Material.Fabric)
		costumePart(folder, lt, "KunaiBlade", Vector3.new(0.05, 0.4, 0.12), CFrame.new(s.X * 0.2, s.Y * 0.1, s.Z / 2 + 0.08) * ang(0, 0, -25) * CFrame.new(0, -0.42, 0), C.Steel, Enum.Material.Metal)
	end
end

-- D-027 : costumes modélisés dans Blender (blender/costumes_ks.py), un modèle par classe dans Assets/Costumes/<ClassId>.
-- Chaque pièce garde la partie du corps à laquelle elle appartient (attribut Part), sa position par rapport au centre de
-- cette partie sur un mannequin R15 de référence (Offset) et s'adapte à la taille réelle de la partie de l'avatar
-- (proportions différentes d'un joueur à l'autre). Les pièces de tissu (Flow) sont soudées par un Weld réglable :
-- chaque client les fait flotter (ClothController).
local REF_SIZE: { [string]: Vector3 } = {
	Head = Vector3.new(1.2, 1.2, 1.2), UpperTorso = Vector3.new(2, 1.6, 1), LowerTorso = Vector3.new(2, 0.4, 1),
	RightUpperArm = Vector3.new(1, 1.17, 1), RightLowerArm = Vector3.new(1, 1.05, 1), RightHand = Vector3.new(1, 0.3, 1),
	LeftUpperArm = Vector3.new(1, 1.17, 1), LeftLowerArm = Vector3.new(1, 1.05, 1), LeftHand = Vector3.new(1, 0.3, 1),
	RightUpperLeg = Vector3.new(1, 1.22, 1), RightLowerLeg = Vector3.new(1, 1.19, 1), RightFoot = Vector3.new(1, 0.3, 1),
	LeftUpperLeg = Vector3.new(1, 1.22, 1), LeftLowerLeg = Vector3.new(1, 1.19, 1), LeftFoot = Vector3.new(1, 0.3, 1),
}

local function buildMeshCostume(character: Model, classId: string, folder: Instance): boolean
	local assets = ReplicatedStorage:FindFirstChild("Assets")
	local costumes = assets and assets:FindFirstChild("Costumes")
	local source = costumes and costumes:FindFirstChild(classId)
	if not source then
		return false
	end
	for _, piece in source:GetChildren() do
		local partName = piece:GetAttribute("Part")
		local offset = piece:GetAttribute("Offset")
		local ref = typeof(partName) == "string" and REF_SIZE[partName]
		local body = ref and character:FindFirstChild(partName :: string)
		if piece:IsA("BasePart") and typeof(offset) == "CFrame" and ref and body and body:IsA("BasePart") then
			local k = body.Size / ref
			local rot = offset.Rotation
			local function factor(axis: Vector3): number
				local w = rot:VectorToWorldSpace(axis)
				return math.abs(w.X) * k.X + math.abs(w.Y) * k.Y + math.abs(w.Z) * k.Z
			end
			local c = piece:Clone()
			c.Size = Vector3.new(piece.Size.X * factor(Vector3.xAxis), piece.Size.Y * factor(Vector3.yAxis), piece.Size.Z * factor(Vector3.zAxis))
			c.CFrame = body.CFrame * CFrame.new(offset.Position * k) * rot
			if piece:GetAttribute("Flow") == true then
				local w = Instance.new("Weld")
				w.Name = "FlowWeld"
				w.Part0 = body
				w.Part1 = c
				w.C0 = body.CFrame:ToObjectSpace(c.CFrame)
				w.Parent = c
			else
				local w = Instance.new("WeldConstraint")
				w.Part0 = body
				w.Part1 = c
				w.Parent = c
			end
			c.Parent = folder
		end
	end
	return true
end

local function buildCostume(character: Model, classId: string, holder: Instance)
	local function part(n: string): BasePart?
		local p = character:FindFirstChild(n)
		return if p and p:IsA("BasePart") then p else nil
	end
	local folder = Instance.new("Folder")
	folder.Name = "Costume"
	if buildMeshCostume(character, classId, folder) then
		-- costume Blender (D-027)
	elseif classId == "Katana" then
		buildSamurai(part, folder)
	elseif classId == "Shuriken" then
		buildNinja(part, folder)
	end
	makeHarmless(folder)
	for _, d in folder:GetDescendants() do
		if d:IsA("BasePart") then
			d.CastShadow = true
		end
	end
	folder.Parent = holder
end

-- Applique une liste d'objets équipés (utilisé par Apply et par les tests)
function CosmeticService.ApplyEquipped(player: Player, classId: string, equipped: { [string]: any }?): { weapon: string?, effect: string? }
	CosmeticService.Remove(player)
	local result: { weapon: string?, effect: string? } = { weapon = nil, effect = nil }
	local character = player.Character
	local folder = cosmeticsFolder()
	if not character or not folder then
		return result
	end
	local holder = Instance.new("Folder")
	holder.Name = FOLDER_NAME

	-- Arme
	local slot = SLOT_BY_CLASS[classId]
	local skinType = SKIN_TYPE_BY_CLASS[classId]
	local skinId = if slot and equipped then equipped[slot] else nil
	local weaponName: string? = nil
	if skinType and validItem(skinId, skinType, classId) and folder:FindFirstChild(skinId) then
		weaponName = skinId
	elseif folder:FindFirstChild("_Default" .. classId) then
		weaponName = "_Default" .. classId
	end
	local hand = handOf(character)
	if weaponName and hand then
		local model = (folder :: any)[weaponName]:Clone() :: Model
		local handle = model:FindFirstChild("Handle") :: BasePart?
		if handle then
			makeHarmless(model)
			local grip = GRIP_BY_CLASS[classId] or CFrame.identity
			model:PivotTo(hand.CFrame * CFrame.new(0, -hand.Size.Y / 2, 0) * grip * handle.CFrame:Inverse() * model:GetPivot())
			for _, d in model:GetDescendants() do
				if d:IsA("BasePart") and d ~= handle then
					if typeof(d:GetAttribute("FanBase")) == "CFrame" then
						-- D-027 : pièce d'éventail : Weld réglable (chaque client l'ouvre / la ferme localement, FanRig)
						local w = Instance.new("Weld")
						w.Name = "FanWeld"
						w.Part0 = handle
						w.Part1 = d
						w.C0 = handle.CFrame:ToObjectSpace(d.CFrame)
						w.Parent = d
					else
						local w = Instance.new("WeldConstraint")
						w.Part0 = handle
						w.Part1 = d
						w.Parent = handle
					end
				end
			end
			local grip = Instance.new("WeldConstraint")
			grip.Part0 = hand
			grip.Part1 = handle
			grip.Parent = handle
			model.Name = "Weapon"
			model.Parent = holder
			result.weapon = weaponName
		end
	end

	-- Effet
	local effectId = if equipped then equipped.effect else nil
	local root = character:FindFirstChild("HumanoidRootPart") :: BasePart?
	-- CRATE-004 : l'effet est montré SUR L'ARME équipée par Combat/EquippedEffectController (client, lit EffectId) ;
	-- plus d'attachment sur la HumanoidRootPart. Arme absente (aucune classe) : l'effet reste autour du personnage.
	local onWeapon = holder:FindFirstChild("Weapon") ~= nil
	if validItem(effectId, "Effect", nil) and folder:FindFirstChild(effectId) and onWeapon then
		result.effect = effectId
	elseif validItem(effectId, "Effect", nil) and folder:FindFirstChild(effectId) and root then
		local att = Instance.new("Attachment")
		att.Name = "KS_EffectAttachment"
		for _, e in (folder :: any)[effectId]:GetChildren() do
			if e:IsA("ParticleEmitter") or e:IsA("PointLight") then
				e:Clone().Parent = att
			end
		end
		att.Parent = root
		-- l'attachment vit dans la racine : référence gardée pour pouvoir le retirer
		local ref = Instance.new("ObjectValue")
		ref.Name = "EffectRef"
		ref.Value = att
		ref.Parent = holder
		result.effect = effectId
	end

	buildCostume(character, classId, holder)
	holder.Parent = character
	character:SetAttribute("WeaponSkin", result.weapon)
	character:SetAttribute("EffectId", result.effect)
	return result
end

function CosmeticService.Apply(player: Player, classId: string)
	local equipped: { [string]: any }? = nil
	if InventoryService and InventoryService.GetEquipped then
		local ok, value = pcall(InventoryService.GetEquipped, player)
		if ok and typeof(value) == "table" then
			equipped = value
		end
	end
	CosmeticService.ApplyEquipped(player, classId, equipped)
end

function CosmeticService.Init()
	local combat = script.Parent
	CombatService = require(combat:WaitForChild("CombatService")) :: any
	local progression = ServerScriptService:FindFirstChild("Progression")
	local inv = progression and progression:FindFirstChild("InventoryService")
	if inv then
		InventoryService = require(inv) :: any
	end
end

function CosmeticService.Start()
	-- Changement d'équipement pendant qu'on est combattant (entraînement, entre deux manches)
	if InventoryService and InventoryService.EquippedChanged then
		InventoryService.EquippedChanged:Connect(function(player: Player)
			local info = CombatService.GetFighter(player)
			if info then
				CosmeticService.Apply(player, info.classId)
			end
		end)
	end
	Players.PlayerRemoving:Connect(function(player)
		CosmeticService.Remove(player)
	end)
end

return CosmeticService
