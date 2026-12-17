--!strict
-- PrepareCrate — CRATE-001. À lancer UNE fois dans la barre de commande de Studio (ou via le MCP) après l'Import 3D
-- de Caisse_Ronin.fbx. Prérequis : ReplicatedStorage/Assets/VFX/CrateReveal/CrateAnimData posé (ModuleScripts générés).
-- Ce que fait le script :
--   1. trouve le modèle importé (Workspace.Caisse_Ronin ou le premier modèle qui contient Body, Lid, Lock, Stage) ;
--   2. remet l'échelle en studs (l'import arrive ×100) ;
--   3. calcule la rotation / translation entre le repère des données Blender et le modèle importé (avec Body, Lid,
--      Lock, Stage, SealBottom) et pose le pivot du modèle sur l'origine des données. Détecte un éventuel miroir X
--      (attribut MirrorX) ;
--   4. remet couleurs et matériaux (perdus à l'import) depuis CrateAnimData.looks ; pièces ancrées, sans collision ;
--   5. range le modèle dans ReplicatedStorage/Assets/Cosmetics/Crates/crate_ronin.
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local CRATE_ID = "crate_ronin"
local data = require(ReplicatedStorage.Assets.VFX.CrateReveal.CrateAnimData) :: any

local model: Model? = workspace:FindFirstChild("Caisse_Ronin") :: Model?
if not model then
	for _, m in workspace:GetChildren() do
		if m:IsA("Model") and m:FindFirstChild("Body", true) and m:FindFirstChild("Lid", true) and m:FindFirstChild("Stage", true) then
			model = m
			break
		end
	end
end
assert(model, "PrepareCrate : modèle importé introuvable dans Workspace")
local crate = model :: Model
crate.Name = CRATE_ID

-- 1. pièces : on aplatit (l'importeur peut créer des sous-modèles) et on enlève les objets inutiles
local parts: { [string]: BasePart } = {}
for _, d in crate:GetDescendants() do
	if d:IsA("BasePart") and data.rest[d.Name] then
		parts[d.Name] = d
	end
end
for name in data.rest do
	assert(parts[name], "PrepareCrate : pièce manquante " .. name)
end
for _, p in parts do
	p.Parent = crate
end
for _, d in crate:GetChildren() do
	if not (d:IsA("BasePart") and data.rest[d.Name]) then
		d:Destroy()
	end
end

-- 2. échelle : la scène fait 6,4 studs de large dans Blender
local stageSize = math.max(parts.Stage.Size.X, parts.Stage.Size.Z, parts.Stage.Size.Y)
local factor = 6.4 / stageSize
if math.abs(factor - 1) > 0.05 then
	crate:ScaleTo(crate:GetScale() * factor)
	print(string.format("PrepareCrate : échelle ×%.4f", factor))
end

-- 3. alignement données -> modèle importé
local function restPos(name: string): Vector3
	local r = data.rest[name]
	local p = Vector3.new(r[1], r[2], r[3])
	if data.parents[name] == "CrateRoot" then
		return p -- CrateRoot est à l'origine au repos
	end
	return p
end
local function frame(a: Vector3, b: Vector3, c: Vector3): CFrame
	local x = (b - a).Unit
	local y = (c - a)
	y = (y - x * y:Dot(x)).Unit
	return CFrame.fromMatrix(a, x, y, x:Cross(y))
end
local fData = frame(restPos("Stage"), restPos("Lock"), restPos("Lid"))
local fModel = frame(parts.Stage.Position, parts.Lock.Position, parts.Lid.Position)
local dataToModel = fModel * fData:Inverse()
-- miroir ? la bande SealBottom est à +X dans les données
local predicted = dataToModel * restPos("SealBottom")
local mirrored = (predicted - parts.SealBottom.Position).Magnitude > 0.3
crate:SetAttribute("MirrorX", mirrored)
if mirrored then
	warn("PrepareCrate : le modèle est arrivé en miroir X (le lecteur corrige les animations).")
	local s = restPos("SealBottom")
	predicted = dataToModel * Vector3.new(-s.X, s.Y, s.Z)
end
local err = (predicted - parts.SealBottom.Position).Magnitude
print(string.format("PrepareCrate : alignement, écart résiduel %.3f stud(s)", err))
crate.WorldPivot = dataToModel -- origine des données = pivot du modèle
crate:PivotTo(CFrame.new(0, 50, 0))

-- 4. apparence
for name, p in parts do
	local look = data.looks[name]
	p.Anchored = true
	p.CanCollide = false
	p.CanQuery = false
	p.CanTouch = false
	p.Massless = true
	if look then
		p.Color = Color3.fromRGB(look.rgb[1], look.rgb[2], look.rgb[3])
		p.Material = (Enum.Material :: any)[look.material]
		p.CastShadow = not look.fx
		if look.fx then
			p.Transparency = 1
		end
	end
	if p:IsA("MeshPart") then
		(p :: MeshPart).DoubleSided = true
	end
end

-- 5. rangement
local assets = ReplicatedStorage:WaitForChild("Assets")
local cosmetics = assets:FindFirstChild("Cosmetics") or Instance.new("Folder", assets)
cosmetics.Name = "Cosmetics"
local crates = cosmetics:FindFirstChild("Crates") or Instance.new("Folder", cosmetics)
crates.Name = "Crates"
local old = crates:FindFirstChild(CRATE_ID)
if old then
	old:Destroy()
end
crate.Parent = crates
print("PrepareCrate : prêt dans ReplicatedStorage/Assets/Cosmetics/Crates/" .. CRATE_ID)
