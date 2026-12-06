--!strict
-- COS-004 · Rangement d'un skin d'arme importé (à lancer dans la barre de commande de Studio ou via le MCP Studio).
-- Usage : après « Import 3D » de <ItemId>.fbx, le modèle importé est dans Workspace. Mettre ITEM_ID puis exécuter.
-- Effet (dossiers de Colin seulement) :
--   * déplace le modèle vers ReplicatedStorage/Assets/Cosmetics/<ItemId> (remplace un ancien modèle du même nom) ;
--   * pièces : Anchored, CanCollide/CanTouch/CanQuery false, Massless ;
--   * matériaux dont le nom (ou celui du MeshPart / SurfaceAppearance) finit par « _Neon » → Enum.Material.Neon ;
--   * vérifie la pièce « Handle », compare la taille avec Assets/Cosmetics/_DefaultKatana et affiche un rapport.
-- Le miroir X n'est PAS corrigé automatiquement : regarder le rapport et la vue, comme pour COS-002.

local ITEM_ID = "skin_katana_shirasaya" -- à changer pour chaque skin

local ReplicatedStorage = game:GetService("ReplicatedStorage")

local cosmetics = ReplicatedStorage:WaitForChild("Assets"):WaitForChild("Cosmetics")

-- 1. Trouver le modèle importé : par nom exact, sinon le dernier Model de Workspace dont le nom contient l'ItemId.
local model: Instance? = workspace:FindFirstChild(ITEM_ID)
if not model then
	for _, child in workspace:GetChildren() do
		if child:IsA("Model") and string.find(child.Name, ITEM_ID, 1, true) then
			model = child
		end
	end
end
assert(model and model:IsA("Model"), "Modèle importé introuvable dans Workspace pour " .. ITEM_ID)
local m = model :: Model
m.Name = ITEM_ID

-- 2. Propriétés des pièces et matériaux Neon.
local partCount, neonCount = 0, 0
local handle: BasePart? = nil
for _, d in m:GetDescendants() do
	if d:IsA("BasePart") then
		partCount += 1
		d.Anchored = true
		d.CanCollide = false
		d.CanTouch = false
		d.CanQuery = false
		d.Massless = true
		d.CastShadow = true
		local isNeon = string.sub(d.Name, -5) == "_Neon"
		local surface = d:FindFirstChildOfClass("SurfaceAppearance")
		if d:IsA("MeshPart") and d.MaterialVariant ~= "" and string.sub(d.MaterialVariant, -5) == "_Neon" then
			isNeon = true
		end
		if surface and string.sub(surface.Name, -5) == "_Neon" then
			isNeon = true
		end
		if isNeon then
			d.Material = Enum.Material.Neon
			neonCount += 1
		end
		if d.Name == "Handle" then
			handle = d
		end
	end
end
assert(handle, "Pas de pièce « Handle » dans " .. ITEM_ID .. " : vérifier les noms à l'import")
m.PrimaryPart = handle

-- 3. Ranger (remplace l'ancien modèle).
local old = cosmetics:FindFirstChild(ITEM_ID)
if old then
	old:Destroy()
end
m.Parent = cosmetics

-- 4. Rapport : taille et orientation, à comparer avec _DefaultKatana.
local function describe(target: Model): string
	local _, size = target:GetBoundingBox()
	local primary = target.PrimaryPart or target:FindFirstChild("Handle")
	local look = if primary and primary:IsA("BasePart") then primary.CFrame.LookVector else Vector3.zero
	local right = if primary and primary:IsA("BasePart") then primary.CFrame.RightVector else Vector3.zero
	return string.format("taille %.2f × %.2f × %.2f studs · Handle look %s · right %s", size.X, size.Y, size.Z, tostring(look), tostring(right))
end

print(string.format("[COS-004] %s rangé : %d pièces, %d en Neon", ITEM_ID, partCount, neonCount))
print("[COS-004] " .. ITEM_ID .. " : " .. describe(m))
local default = cosmetics:FindFirstChild("_DefaultKatana")
if default and default:IsA("Model") then
	print("[COS-004] _DefaultKatana : " .. describe(default))
end
local bones = 0
for _, d in m:GetDescendants() do
	if d:IsA("Bone") then
		bones += 1
	end
end
print(string.format("[COS-004] %s : %d os (Root + pièces animées attendues, voir skins_meta.csv)", ITEM_ID, bones))
