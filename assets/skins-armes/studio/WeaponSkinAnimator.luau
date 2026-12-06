--!strict
-- COS-004 · Brouillon (non testé en Studio) : animations propres à l'arme (Equip, Idle, Attack, Inspect).
-- Destination prévue : StarterPlayer/StarterPlayerScripts/Combat/WeaponSkinAnimator (dossier de Colin), ModuleScript.
-- Les animations bougent les os DE L'ARME par rapport à la main ; elles s'ajoutent aux animations de bras existantes.
-- Purement visuel, côté client : ne touche ni aux dégâts, ni à la hitbox, ni aux états.
--
-- Données attendues : ReplicatedStorage/Assets/Animations/WeaponSkins/<ItemId>/<Equip|Idle|Attack|Inspect> (Animation).
-- Un skin sans ce dossier (ex. katanas COS-002) ne joue rien : comportement actuel inchangé.
--
-- Usage (contrôleur client) :
--   local handle = WeaponSkinAnimator.Attach(weaponModel, itemId) -- quand CosmeticService a posé l'arme (attribut WeaponSkin)
--   handle:Play("Attack") ; handle:Destroy() au retrait de l'arme / à la mort.

local ReplicatedStorage = game:GetService("ReplicatedStorage")

export type AnimName = "Equip" | "Idle" | "Attack" | "Inspect"

export type Handle = {
	Play: (self: Handle, name: AnimName) -> (),
	Stop: (self: Handle, name: AnimName?) -> (),
	Destroy: (self: Handle) -> (),
}

local WeaponSkinAnimator = {}

local function getAnimationFolder(itemId: string): Folder?
	local assets = ReplicatedStorage:FindFirstChild("Assets")
	local animations = assets and assets:FindFirstChild("Animations")
	local skins = animations and animations:FindFirstChild("WeaponSkins")
	local folder = skins and skins:FindFirstChild(itemId)
	if folder and folder:IsA("Folder") then
		return folder
	end
	return nil
end

function WeaponSkinAnimator.HasAnimations(itemId: string): boolean
	return getAnimationFolder(itemId) ~= nil
end

function WeaponSkinAnimator.Attach(weapon: Model, itemId: string): Handle?
	local folder = getAnimationFolder(itemId)
	if not folder then
		return nil
	end

	local controller = weapon:FindFirstChildOfClass("AnimationController") or Instance.new("AnimationController")
	controller.Parent = weapon
	local animator = controller:FindFirstChildOfClass("Animator") or Instance.new("Animator")
	animator.Parent = controller

	local tracks: { [string]: AnimationTrack } = {}
	for _, name in { "Equip", "Idle", "Attack", "Inspect" } do
		local anim = folder:FindFirstChild(name)
		if anim and anim:IsA("Animation") and anim.AnimationId ~= "" then
			local track = animator:LoadAnimation(anim)
			track.Looped = name == "Idle"
			track.Priority = if name == "Idle" then Enum.AnimationPriority.Idle else Enum.AnimationPriority.Action
			tracks[name] = track
		end
	end

	local connections: { RBXScriptConnection } = {}
	local self = {} :: Handle

	function self:Stop(name: AnimName?)
		for key, track in tracks do
			if name == nil or key == name then
				track:Stop(0.1)
			end
		end
	end

	function self:Play(name: AnimName)
		local track = tracks[name]
		if not track then
			return
		end
		if name ~= "Idle" then
			-- Une action à la fois : Equip / Attack / Inspect s'interrompent, puis retour à l'Idle.
			for key, other in tracks do
				if key ~= "Idle" and key ~= name then
					other:Stop(0.1)
				end
			end
		end
		track:Play(0.1)
	end

	function self:Destroy()
		for _, c in connections do
			c:Disconnect()
		end
		table.clear(connections)
		for _, track in tracks do
			track:Stop(0)
			track:Destroy()
		end
		table.clear(tracks)
	end

	-- Equip puis Idle en boucle.
	local equip = tracks.Equip
	if equip then
		table.insert(connections, equip.Stopped:Connect(function()
			local idle = tracks.Idle
			if idle and not idle.IsPlaying then
				idle:Play(0.15)
			end
		end))
		equip:Play(0)
	elseif tracks.Idle then
		tracks.Idle:Play(0)
	end
	table.insert(connections, weapon.AncestryChanged:Connect(function(_, parent)
		if parent == nil then
			self:Destroy()
		end
	end))

	return self
end

return WeaponSkinAnimator
