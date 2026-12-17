--!strict
-- ServerStorage/MapTools/WeaponImporter (outil d'édition, ARSENAL-001) : range une arme Blender importée
-- (assets/arsenal/export/<ItemId>.fbx envoyé par Open Cloud puis InsertService:LoadAsset) dans
-- ReplicatedStorage/Assets/Cosmetics/<ItemId>, au format des skins (Handle invisible au point de prise, HandleMesh).
-- Usage (MCP / barre de commande) : require(game.ServerStorage.MapTools.WeaponImporter)(importedModel, manifestJson, wave?)
--   wave = true : modèle d'une vague entière (combine_wave.py), pièces nommées « <ItemId>__<pièce> » ; le modèle n'est pas détruit.
-- Constaté (2026-12-12) : tailles justes (échelle 1), orientation des MeshParts nulle, mais géométrie tournée de 180°
-- autour de Y et positions fausses : on reprend centre / taille / couleur / matière du manifeste (rien de deviné).

local HttpService = game:GetService("HttpService")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

-- orientation de la Handle par rapport au repère de l'arme (avant = -Z, haut = +Y), comme les armes par défaut
local HANDLE_ROT: { [string]: CFrame } = {
	Katana = CFrame.identity,
	Blowgun = CFrame.identity,
	Shuriken = CFrame.Angles(0, 0, math.rad(90)),
	Fan = CFrame.Angles(0, math.rad(180), 0),
}
local GEOMETRY_FIX = CFrame.Angles(0, math.rad(180), 0)

local function keyOf(name: string): string
	return name:match("^(.-)%.%d+$") or name
end

return function(imported: Instance, manifestJson: string, wave: boolean?): string
	local manifest = HttpService:JSONDecode(manifestJson)
	local itemId: string = manifest.itemId
	local classId: string = manifest.classId
	assert(HANDLE_ROT[classId], "classe inconnue : " .. tostring(classId))
	local byName: { [string]: MeshPart } = {}
	local prefix = itemId .. "__"
	for _, d in imported:GetDescendants() do
		if d:IsA("MeshPart") then
			if not wave then
				byName[keyOf(d.Name)] = d
			elseif string.sub(d.Name, 1, #prefix) == prefix then
				byName[keyOf(string.sub(d.Name, #prefix + 1))] = d
			end
		end
	end
	local frame = CFrame.new(0, -50, 0)
	local model = Instance.new("Model")
	model.Name = itemId
	local handle = Instance.new("Part")
	handle.Name = "Handle"
	handle.Size = Vector3.new(0.1, 0.1, 0.1)
	handle.Transparency = 1
	-- handleRotY (manifeste, degrés) : arme allongée du Ninja tournée dans son plan (pointe vers l'avant en main)
	handle.CFrame = frame * CFrame.Angles(0, math.rad(-(manifest.handleRotY or 0)), 0) * HANDLE_ROT[classId]
	handle.Parent = model
	model.PrimaryPart = handle
	local missing, neon = {}, 0
	for _, p in manifest.pieces do
		local part = byName[p.n]
		if not part then
			table.insert(missing, p.n)
			continue
		end
		part.Name = if p.n == "Grip" then "HandleMesh" else p.n
		part.Size = Vector3.new(p.size[1], p.size[2], p.size[3])
		part.CFrame = frame * CFrame.new(p.pos[1], p.pos[2], p.pos[3]) * GEOMETRY_FIX
		part.Color = Color3.fromRGB(p.c[1], p.c[2], p.c[3])
		local ok, material = pcall(function()
			return (Enum.Material :: any)[p.m]
		end)
		part.Material = if ok and material then material else Enum.Material.SmoothPlastic
		part.Transparency = p.t or 0
		if p.m == "Neon" then
			neon += 1
		end
		part.Parent = model
	end
	for _, d in model:GetDescendants() do
		if d:IsA("BasePart") then
			d.Anchored = true
			d.CanCollide = false
			d.CanTouch = false
			d.CanQuery = false
			d.Massless = true
			d.CastShadow = d.Transparency < 1
		end
	end
	model:SetAttribute("ItemId", itemId)
	model:SetAttribute("ClassId", classId)
	model:SetAttribute("Rarity", manifest.rarity)
	model:SetAttribute("Arsenal", true)
	local cosmetics = ReplicatedStorage:WaitForChild("Assets"):WaitForChild("Cosmetics")
	local old = cosmetics:FindFirstChild(itemId)
	if old then
		old:Destroy()
	end
	model.Parent = cosmetics
	if not wave then
		imported:Destroy()
	end
	return string.format("%s [%s/%s] %d pièces, %d Neon%s", itemId, classId, tostring(manifest.rarity), #manifest.pieces, neon,
		if #missing > 0 then " · MANQUANT : " .. table.concat(missing, ",") else "")
end
