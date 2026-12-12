--!strict
-- ARS-001 · Crée les KeyframeSequence des armes de l'arsenal depuis les JSON de `assets/arsenal/vague*/_studio_anims/<ItemId>.json`
-- (générés par scripts/studio/extract.py + anim_json.py, même chaîne que COS-004). À lancer via le MCP Studio.
-- Remplir JSON_BY_ITEM avec le contenu des fichiers (une entrée par arme), puis exécuter.
-- Repère (constaté en COS-004) : position (-x, y, -z) × 100, quaternion (-qx, qy, -qz, qw) -> Pose.CFrame.
-- Résultat : ReplicatedStorage/Assets/Animations/WeaponSkins/<ItemId>/<Equip|Idle|Attack|Inspect> (KeyframeSequence),
-- lu par StarterPlayerScripts/Combat/WeaponSkinAnimator. Dossier de Colin. Rien n'est publié.

local HttpService = game:GetService("HttpService")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local JSON_BY_ITEM: { [string]: string } = {
	-- skin_katana_bokken = [[{...}]],
}

local ANIMS = { "Equip", "Idle", "Attack", "Inspect" }

local function folderFor(itemId: string): Folder
	local assets = ReplicatedStorage:WaitForChild("Assets")
	local animations = assets:FindFirstChild("Animations") or Instance.new("Folder")
	animations.Name = "Animations"
	animations.Parent = assets
	local skins = animations:FindFirstChild("WeaponSkins") or Instance.new("Folder")
	skins.Name = "WeaponSkins"
	skins.Parent = animations
	local old = skins:FindFirstChild(itemId)
	if old then
		old:Destroy()
	end
	local f = Instance.new("Folder")
	f.Name = itemId
	f.Parent = skins
	return f
end

local function build(itemId: string, data: any): string
	local folder = folderFor(itemId)
	local counts = {}
	for _, animName in ANIMS do
		local a = data[animName]
		if a == nil then
			continue
		end
		local seq = Instance.new("KeyframeSequence")
		seq.Name = animName
		seq.Loop = a.loop == true
		seq.Priority = Enum.AnimationPriority.Action
		local times: { number } = a.t
		for i, t in times do
			local kf = Instance.new("Keyframe")
			kf.Time = t
			local poses: { [string]: Pose } = {}
			local function poseOf(bone: string): Pose
				local existing = poses[bone]
				if existing then
					return existing
				end
				local p = Instance.new("Pose")
				p.Name = bone
				p.Weight = 1
				local rows = a.k[bone]
				if rows then
					local o = (i - 1) * 7
					p.CFrame = CFrame.new(-rows[o + 1] * 100, rows[o + 2] * 100, -rows[o + 3] * 100,
						-rows[o + 4], rows[o + 5], -rows[o + 6], rows[o + 7])
				end
				local parentName = a.parent[bone]
				if parentName ~= nil and parentName ~= bone then
					p.Parent = poseOf(parentName)
				else
					p.Parent = kf
				end
				poses[bone] = p
				return p
			end
			for bone in a.k do
				poseOf(bone)
			end
			kf.Parent = seq
		end
		seq.Parent = folder
		table.insert(counts, string.format("%s %d img", animName, #times))
	end
	return itemId .. " : " .. table.concat(counts, ", ")
end

local report = {}
for itemId, json in JSON_BY_ITEM do
	local ok, res = pcall(function()
		return build(itemId, HttpService:JSONDecode(json))
	end)
	table.insert(report, if ok then res else ("ERREUR " .. itemId .. " : " .. tostring(res)))
	task.wait()
end
print("[ARS-001] " .. table.concat(report, "\n[ARS-001] "))
return table.concat(report, "\n")
