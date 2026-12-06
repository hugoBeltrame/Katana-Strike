--!strict
-- StarterPlayer/StarterPlayerScripts/Combat/WeaponSkinAnimator (propriétaire : Colin) — COS-004
-- Animations propres aux skins d'armes (Equip, Idle en boucle, Attack, Inspect) : elles bougent les OS de l'arme
-- (Bone.Transform) par rapport à la main, en plus des animations de bras / de corps déjà en place.
-- Purement visuel et local : ne touche ni aux dégâts, ni à la hitbox, ni aux états, ni aux remotes (lecture seule).
--
-- Données : ReplicatedStorage/Assets/Animations/WeaponSkins/<ItemId>/<Equip|Idle|Attack|Inspect>
--   * KeyframeSequence (poses par os, tirée des FBX COS-004) : jouée ici, image par image (aucun asset à publier) ;
--   * ou Animation avec un AnimationId publié : jouée par un Animator (si un jour les anims sont publiées).
-- Un skin sans ce dossier (armes par défaut, katanas COS-002) ne joue rien : comportement inchangé.
--
-- Branchement (automatique, contrôleur chargé par ClientMain) :
--   * arme du viewmodel 1re personne (Camera/KS_Viewmodel/Weapon) et armes tenues par les personnages
--     (<Character>/KS_Cosmetic/Weapon), ItemId lu dans l'attribut WeaponSkin posé par CosmeticService ;
--   * Equip à l'apparition de l'arme, puis Idle en boucle ;
--   * Attack sur CombatEvent Slash / Throw / Dart / GustCast du porteur ;
--   * Inspect : touche d'inspection (FirstPersonConfig.InspectKeys) pour soi, CombatEvent Inspect pour les autres.
-- API : WeaponSkinAnimator.Attach(weapon, itemId) -> Handle? ; handle:Play(name) ; handle:Stop() ; handle:Destroy()
--       WeaponSkinAnimator.PlayFor(userId, name) ; WeaponSkinAnimator.HasAnimations(itemId)

local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local UserInputService = game:GetService("UserInputService")
local Workspace = game:GetService("Workspace")

export type AnimName = "Equip" | "Idle" | "Attack" | "Inspect"

type Track = { duration: number, loop: boolean, bones: { [string]: { times: { number }, poses: { CFrame } } } }
type Clip = { kind: "data", track: Track } | { kind: "asset", anim: Animation }

export type Handle = {
	Play: (self: Handle, name: AnimName) -> (),
	Stop: (self: Handle) -> (),
	Destroy: (self: Handle) -> (),
}

local WeaponSkinAnimator = { Priority = 60 }

local ANIM_NAMES: { AnimName } = { "Equip", "Idle", "Attack", "Inspect" }
local ATTACK_KINDS = { Slash = true, Throw = true, Dart = true, GustCast = true }
local BLEND = 0.12

local player = Players.LocalPlayer
local compiled: { [string]: { [string]: Clip }? } = {}

---------------------------------------------------------------------------
-- Données
---------------------------------------------------------------------------
local function animationFolder(itemId: string): Instance?
	local assets = ReplicatedStorage:FindFirstChild("Assets")
	local animations = assets and assets:FindFirstChild("Animations")
	local skins = animations and animations:FindFirstChild("WeaponSkins")
	return skins and skins:FindFirstChild(itemId)
end

local function compileSequence(seq: KeyframeSequence): Track
	local bones: { [string]: { times: { number }, poses: { CFrame } } } = {}
	local keyframes = seq:GetKeyframes() :: { any }
	table.sort(keyframes, function(a, b)
		return a.Time < b.Time
	end)
	local duration = 0
	for _, kf in keyframes do
		local keyframe = kf :: Keyframe
		duration = math.max(duration, keyframe.Time)
		for _, pose in keyframe:GetDescendants() do
			if pose:IsA("Pose") then
				local entry = bones[pose.Name]
				if not entry then
					entry = { times = {}, poses = {} }
					bones[pose.Name] = entry
				end
				table.insert(entry.times, keyframe.Time)
				table.insert(entry.poses, pose.CFrame)
			end
		end
	end
	return { duration = duration, loop = seq.Loop, bones = bones }
end

local function clipsFor(itemId: string): { [string]: Clip }?
	local cached = compiled[itemId]
	if cached ~= nil then
		return cached
	end
	local folder = animationFolder(itemId)
	if not folder then
		return nil -- pas mis en cache : le dossier peut arriver plus tard (réplication)
	end
	local clips: { [string]: Clip } = {}
	for _, name in ANIM_NAMES do
		local child = folder:FindFirstChild(name)
		if child and child:IsA("Animation") and child.AnimationId ~= "" then
			clips[name] = { kind = "asset", anim = child }
		elseif child and child:IsA("KeyframeSequence") then
			clips[name] = { kind = "data", track = compileSequence(child) }
		end
	end
	compiled[itemId] = clips
	return clips
end

function WeaponSkinAnimator.HasAnimations(itemId: string): boolean
	local clips = clipsFor(itemId)
	return clips ~= nil and next(clips) ~= nil
end

local function sample(entry: { times: { number }, poses: { CFrame } }, t: number): CFrame
	local times, poses = entry.times, entry.poses
	local n = #times
	if n == 0 then
		return CFrame.identity
	end
	if t <= times[1] then
		return poses[1]
	end
	if t >= times[n] then
		return poses[n]
	end
	-- recherche dichotomique du segment
	local lo, hi = 1, n
	while hi - lo > 1 do
		local mid = (lo + hi) // 2
		if times[mid] <= t then
			lo = mid
		else
			hi = mid
		end
	end
	local span = times[hi] - times[lo]
	local alpha = if span > 0 then (t - times[lo]) / span else 0
	return poses[lo]:Lerp(poses[hi], alpha)
end

---------------------------------------------------------------------------
-- Lecture
---------------------------------------------------------------------------
type State = {
	weapon: Model,
	itemId: string,
	clips: { [string]: Clip },
	bones: { [string]: Bone },
	scale: number,
	current: string?,
	time: number,
	from: { [string]: CFrame }?, -- pose de départ pour le fondu
	blend: number,
	animator: Animator?,
	tracks: { [string]: AnimationTrack },
	dead: boolean,
}

local active: { [State]: boolean } = {}

local function poseOf(state: State, name: string, t: number): { [string]: CFrame }
	local out: { [string]: CFrame } = {}
	local clip = state.clips[name]
	if clip and clip.kind == "data" then
		for boneName, entry in clip.track.bones do
			local cf = sample(entry, t)
			out[boneName] = if state.scale ~= 1 then cf.Rotation + cf.Position * state.scale else cf
		end
	end
	return out
end

local function apply(state: State, pose: { [string]: CFrame })
	for boneName, bone in state.bones do
		local cf = pose[boneName]
		if cf then
			bone.Transform = cf
		end
	end
end

local function stepState(state: State, dt: number)
	local name = state.current
	if not name then
		return
	end
	local clip = state.clips[name]
	if not clip or clip.kind ~= "data" then
		return
	end
	local track = clip.track
	state.time += dt
	if state.time >= track.duration then
		if track.loop and track.duration > 0 then
			state.time %= track.duration
		elseif name ~= "Idle" then
			-- fin d'une action : retour à l'Idle avec un fondu
			state.from = poseOf(state, name, track.duration)
			state.blend = 0
			state.current = if state.clips.Idle then "Idle" else nil
			state.time = 0
			name = state.current
			if not name then
				return
			end
		end
	end
	local pose = poseOf(state, name :: string, state.time)
	local from = state.from
	if from then
		state.blend = math.min(1, state.blend + dt / BLEND)
		for boneName, cf in pose do
			local start = from[boneName]
			if start then
				pose[boneName] = start:Lerp(cf, state.blend)
			end
		end
		if state.blend >= 1 then
			state.from = nil
		end
	end
	apply(state, pose)
end

local function currentPose(state: State): { [string]: CFrame }
	local out: { [string]: CFrame } = {}
	for boneName, bone in state.bones do
		out[boneName] = bone.Transform
	end
	return out
end

local function playOn(state: State, name: AnimName)
	local clip = state.clips[name]
	if not clip or state.dead then
		return
	end
	if clip.kind == "asset" then
		local animator = state.animator
		if not animator then
			local controller = state.weapon:FindFirstChildOfClass("AnimationController") or Instance.new("AnimationController")
			controller.Parent = state.weapon
			animator = controller:FindFirstChildOfClass("Animator") or Instance.new("Animator")
			animator.Parent = controller
			state.animator = animator
		end
		local track = state.tracks[name]
		if not track then
			track = (animator :: Animator):LoadAnimation(clip.anim)
			track.Looped = name == "Idle"
			track.Priority = if name == "Idle" then Enum.AnimationPriority.Idle else Enum.AnimationPriority.Action
			state.tracks[name] = track
			if name ~= "Idle" then
				track.Stopped:Connect(function()
					local idle = state.tracks.Idle
					if idle and not idle.IsPlaying and not state.dead then
						idle:Play(BLEND)
					end
				end)
			end
		end
		for key, other in state.tracks do
			if key ~= name and key ~= "Idle" then
				other:Stop(BLEND)
			end
		end
		track:Play(BLEND)
		return
	end
	state.weapon:SetAttribute("KS_SkinAnim", name) -- repère de debug (dernière animation lancée)
	if state.current ~= nil then
		state.from = currentPose(state)
		state.blend = 0
	end
	state.current = name
	state.time = 0
end

local function newHandle(state: State): Handle
	local handle = {} :: any
	function handle.Play(_self: Handle, name: AnimName)
		playOn(state, name)
	end
	function handle.Stop(_self: Handle)
		state.current = nil
		for _, track in state.tracks do
			track:Stop(BLEND)
		end
		for _, bone in state.bones do
			bone.Transform = CFrame.identity
		end
	end
	function handle.Destroy(_self: Handle)
		if state.dead then
			return
		end
		state.dead = true
		active[state] = nil
		for _, track in state.tracks do
			track:Stop(0)
			track:Destroy()
		end
		table.clear(state.tracks)
	end
	return handle :: Handle
end

function WeaponSkinAnimator.Attach(weapon: Model, itemId: string): Handle?
	local clips = clipsFor(itemId)
	if not clips or next(clips) == nil then
		return nil
	end
	local bones: { [string]: Bone } = {}
	for _, d in weapon:GetDescendants() do
		if d:IsA("Bone") then
			bones[d.Name] = d
		end
	end
	local state: State = {
		weapon = weapon,
		itemId = itemId,
		clips = clips,
		bones = bones,
		scale = weapon:GetScale(),
		current = nil,
		time = 0,
		from = nil,
		blend = 1,
		animator = nil,
		tracks = {},
		dead = false,
	}
	active[state] = true
	local handle = newHandle(state)
	weapon.AncestryChanged:Connect(function(_, parent)
		if parent == nil then
			handle:Destroy()
		end
	end)
	if clips.Equip then
		playOn(state, "Equip")
	elseif clips.Idle then
		playOn(state, "Idle")
	end
	return handle
end

---------------------------------------------------------------------------
-- Branchement automatique
---------------------------------------------------------------------------
type Slot = { weapon: Model, handle: Handle }
local viewSlot: Slot? = nil
local bodySlots: { [Model]: Slot } = {}

local function itemOf(character: Model?): string?
	local skin = character and character:GetAttribute("WeaponSkin")
	return if typeof(skin) == "string" then skin else nil
end

local function release(slot: Slot?)
	if slot then
		slot.handle:Destroy()
	end
end

local function refreshView()
	local camera = Workspace.CurrentCamera
	local holder = camera and camera:FindFirstChild("KS_Viewmodel")
	local weapon = holder and holder:FindFirstChild("Weapon")
	if viewSlot and viewSlot.weapon == weapon then
		return
	end
	release(viewSlot)
	viewSlot = nil
	local itemId = itemOf(player.Character)
	if weapon and weapon:IsA("Model") and itemId then
		local handle = WeaponSkinAnimator.Attach(weapon, itemId)
		if handle then
			viewSlot = { weapon = weapon, handle = handle }
		end
	end
end

local function refreshBody(character: Model)
	local holder = character:FindFirstChild("KS_Cosmetic")
	local weapon = holder and holder:FindFirstChild("Weapon")
	local slot = bodySlots[character]
	if slot and slot.weapon == weapon then
		return
	end
	release(slot)
	bodySlots[character] = nil
	local itemId = itemOf(character)
	if weapon and weapon:IsA("Model") and itemId then
		local handle = WeaponSkinAnimator.Attach(weapon, itemId)
		if handle then
			bodySlots[character] = { weapon = weapon, handle = handle }
		end
	end
end

local function watchCharacter(character: Model)
	local function refresh()
		task.defer(refreshBody, character)
	end
	character:GetAttributeChangedSignal("WeaponSkin"):Connect(refresh)
	character.ChildAdded:Connect(function(child)
		if child.Name == "KS_Cosmetic" then
			refresh()
			child.ChildAdded:Connect(refresh)
		end
	end)
	character.ChildRemoved:Connect(function(child)
		if child.Name == "KS_Cosmetic" then
			refresh()
		end
	end)
	character.AncestryChanged:Connect(function(_, parent)
		if parent == nil then
			release(bodySlots[character])
			bodySlots[character] = nil
		end
	end)
	refresh()
end

local function watchPlayer(p: Player)
	p.CharacterAdded:Connect(watchCharacter)
	if p.Character then
		watchCharacter(p.Character)
	end
end

local function watchCamera(camera: Camera?)
	if not camera then
		return
	end
	camera.ChildAdded:Connect(function(child)
		if child.Name == "KS_Viewmodel" then
			task.defer(refreshView)
		end
	end)
	camera.ChildRemoved:Connect(function(child)
		if child.Name == "KS_Viewmodel" then
			task.defer(refreshView)
		end
	end)
	refreshView()
end

-- Joue une animation sur toutes les armes animées d'un joueur (viewmodel compris pour soi).
function WeaponSkinAnimator.PlayFor(userId: number, name: AnimName)
	local p = Players:GetPlayerByUserId(userId)
	local character = p and p.Character
	if character then
		local slot = bodySlots[character]
		if slot then
			slot.handle:Play(name)
		end
	end
	if p == player and viewSlot then
		viewSlot.handle:Play(name)
	end
end

function WeaponSkinAnimator.Init() end

function WeaponSkinAnimator.Start()
	for _, p in Players:GetPlayers() do
		watchPlayer(p)
	end
	Players.PlayerAdded:Connect(watchPlayer)
	watchCamera(Workspace.CurrentCamera)
	Workspace:GetPropertyChangedSignal("CurrentCamera"):Connect(function()
		watchCamera(Workspace.CurrentCamera)
	end)

	RunService.RenderStepped:Connect(function(dt)
		for state in active do
			if state.weapon.Parent == nil then
				active[state] = nil
			else
				stepState(state, dt)
			end
		end
	end)

	-- Inspection locale (même touches que FirstPersonController, sans consommer l'entrée)
	local ok, CFG = pcall(function()
		return require(ReplicatedStorage:WaitForChild("Shared"):WaitForChild("Config"):WaitForChild("FirstPersonConfig")) :: any
	end)
	local inspectKeys: { [Enum.KeyCode]: boolean } = {}
	if ok and type(CFG) == "table" and type(CFG.InspectKeys) == "table" then
		for _, key in CFG.InspectKeys do
			inspectKeys[key] = true
		end
	end
	UserInputService.InputBegan:Connect(function(input, processed)
		if not processed and inspectKeys[input.KeyCode] then
			WeaponSkinAnimator.PlayFor(player.UserId, "Inspect")
		end
	end)

	-- Événements de combat (lecture seule)
	local remotes = ReplicatedStorage:WaitForChild("Remotes", 30)
	local combat = remotes and remotes:WaitForChild("Combat", 30)
	local event = combat and combat:WaitForChild("CombatEvent", 30)
	if event and event:IsA("RemoteEvent") then
		event.OnClientEvent:Connect(function(payload: any)
			if type(payload) ~= "table" or type(payload.userId) ~= "number" then
				return
			end
			if ATTACK_KINDS[payload.kind] and payload.mode ~= "Reflect" then
				WeaponSkinAnimator.PlayFor(payload.userId, "Attack")
			elseif payload.kind == "Inspect" and payload.userId ~= player.UserId then
				WeaponSkinAnimator.PlayFor(payload.userId, "Inspect")
			end
		end)
	end
end

return WeaponSkinAnimator
