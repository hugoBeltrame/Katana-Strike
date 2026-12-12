--!strict
-- StarterPlayerScripts/Combat/ParkourController — FPS-003 / FPS-004 (chantier D-022, IA de Hugo)
-- Déplacements communs, identiques PARTOUT (lobby, entraînement, combat ; D-024) :
--   * course : maintenir Maj gauche (manette : L3, mobile : bouton) -> Remotes/Combat/SetSprint ; la vitesse est
--     fixée par le serveur (MovementService), le client ne change jamais WalkSpeed lui-même ;
--   * double saut et wall jump : appui sur saut en l'air. Le client applique l'impulsion tout de suite (réactivité)
--     et prévient le serveur (Remotes/Combat/AirJump) qui vérifie compteurs et mur : un saut refusé n'a pas de
--     marge et le joueur est replacé par l'anti-téléportation. Compteurs réinitialisés au sol.
-- Valeurs : CombatConfig.Movement.

local ContextActionService = game:GetService("ContextActionService")
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local UserInputService = game:GetService("UserInputService")
local Workspace = game:GetService("Workspace")

local Shared = ReplicatedStorage:WaitForChild("Shared")
local CombatConfig = require(Shared:WaitForChild("Config"):WaitForChild("CombatConfig"))
local FirstPersonController = require(script.Parent.FirstPersonController)

local player = Players.LocalPlayer
local MOVE = CombatConfig.Movement
local SPRINT_ACTION = "KS_Sprint"
local SLIDE_ACTION = "KS_Slide" -- D-026 : glissade (C / Ctrl gauche, manette : R3), seulement en courant
local AIR_DELAY = 0.12 -- temps minimal en l'air avant un saut en l'air (évite de doubler le saut normal)

local ParkourController = { Priority = 35 }

local remotes: { [string]: RemoteEvent } = {}
local fighting = false
local sprintHeld = false
local doubleJumps = 0
local wallJumps = 0
local lastWall: BasePart? = nil
local airborneSince: number? = nil
local lastAirJump = 0

local function character(): (Model?, Humanoid?, BasePart?)
	local c = player.Character
	local h = c and c:FindFirstChildOfClass("Humanoid")
	local r = c and c:FindFirstChild("HumanoidRootPart") :: BasePart?
	return c, h, r
end

local function sendSprint(on: boolean)
	if remotes.SetSprint then
		remotes.SetSprint:FireServer(on)
	end
end

-- D-039 : accroupissement (touche de glissade maintenue quand on ne court pas)
local crouching = false
local function setCrouch(on: boolean)
	if on == crouching then
		return
	end
	crouching = on
	if remotes.Crouch then
		remotes.Crouch:FireServer(on)
	end
	local _, humanoid = character()
	if humanoid then
		local TweenService = game:GetService("TweenService")
		TweenService:Create(humanoid, TweenInfo.new(0.14, Enum.EasingStyle.Quad, Enum.EasingDirection.Out), { CameraOffset = if on then Vector3.new(0, -1.7, 0) else Vector3.zero }):Play()
	end
end

local function onSprint(_name: string, state: Enum.UserInputState): Enum.ContextActionResult
	if state == Enum.UserInputState.Begin then
		sprintHeld = true
		setCrouch(false)
		sendSprint(true)
	elseif state == Enum.UserInputState.End or state == Enum.UserInputState.Cancel then
		sprintHeld = false
		sendSprint(false)
	end
	return Enum.ContextActionResult.Pass
end

-- Mur le plus proche (même logique que le serveur)
local function findWall(root: BasePart, c: Model): (BasePart?, Vector3?)
	local params = RaycastParams.new()
	params.FilterType = Enum.RaycastFilterType.Exclude
	params.FilterDescendantsInstances = { c, Workspace.CurrentCamera :: Instance }
	params.IgnoreWater = true
	local best: RaycastResult? = nil
	for _, d in { root.CFrame.LookVector, -root.CFrame.LookVector, root.CFrame.RightVector, -root.CFrame.RightVector } do
		local flat = Vector3.new(d.X, 0, d.Z)
		if flat.Magnitude > 1e-3 then
			local hit = Workspace:Raycast(root.Position, flat.Unit * MOVE.WallJumpRange, params)
			if hit and math.abs(hit.Normal.Y) < 0.35 and hit.Instance:IsA("BasePart") and (not best or hit.Distance < best.Distance) then
				best = hit
			end
		end
	end
	if best then
		return best.Instance :: BasePart, best.Normal
	end
	return nil, nil
end

local function onJumpRequest()
	if not fighting then
		return
	end
	-- Inventaire / Boutique / ouverture de caisse (InputController) : Espace ne fait pas sauter
	if Players.LocalPlayer:GetAttribute("KS_MenuNoInput") == true then
		return
	end
	local c, humanoid, root = character()
	if not c or not humanoid or not root or humanoid.Health <= 0 or humanoid.WalkSpeed <= 0 then
		return
	end
	local now = os.clock()
	if humanoid.FloorMaterial ~= Enum.Material.Air or not airborneSince or now - airborneSince < AIR_DELAY or now - lastAirJump < 0.2 then
		return
	end
	local v = root.AssemblyLinearVelocity
	-- Wall jump prioritaire si un mur est proche (et pas le même que le précédent)
	local wall, normal = findWall(root, c)
	if wall and normal and wall ~= lastWall and wallJumps < MOVE.MaxWallJumps then
		wallJumps += 1
		lastWall = wall
		lastAirJump = now
		local push = Vector3.new(normal.X, 0, normal.Z).Unit * MOVE.WallJumpPush
		humanoid:ChangeState(Enum.HumanoidStateType.Jumping)
		root.AssemblyLinearVelocity = Vector3.new(push.X, MOVE.WallJumpVelocity, push.Z)
		remotes.AirJump:FireServer("Wall")
		FirstPersonController.PlayAction("WallJump")
		FirstPersonController.SetFovKick(8, 0.3)
		return
	end
	if doubleJumps < MOVE.MaxDoubleJumps then
		doubleJumps += 1
		lastAirJump = now
		humanoid:ChangeState(Enum.HumanoidStateType.Jumping)
		root.AssemblyLinearVelocity = Vector3.new(v.X, MOVE.DoubleJumpVelocity, v.Z)
		remotes.AirJump:FireServer("Double")
		FirstPersonController.PlayAction("DoubleJump")
		FirstPersonController.SetFovKick(5, 0.25)
	end
end

-- D-026 : demande de glissade (le serveur vérifie course, sol, vitesse, recharge et murs)
local function onSlide(_name: string, state: Enum.UserInputState): Enum.ContextActionResult
	if state == Enum.UserInputState.End or state == Enum.UserInputState.Cancel then
		setCrouch(false)
		return Enum.ContextActionResult.Pass
	end
	if state ~= Enum.UserInputState.Begin then
		return Enum.ContextActionResult.Pass
	end
	local c, humanoid, root = character()
	if not c or not humanoid or not root or humanoid.FloorMaterial == Enum.Material.Air then
		return Enum.ContextActionResult.Pass
	end
	-- D-039 : sans course (ou trop lent) = accroupi tant que la touche est maintenue
	local v = root.AssemblyLinearVelocity
	if not sprintHeld or Vector3.new(v.X, 0, v.Z).Magnitude < MOVE.SlideMinSpeed then
		setCrouch(true)
		return Enum.ContextActionResult.Pass
	end
	if remotes.Slide then
		local dir = humanoid.MoveDirection
		remotes.Slide:FireServer(if dir.Magnitude > 0.1 then dir.Unit else nil)
	end
	return Enum.ContextActionResult.Pass
end

-- D-039 : lignes de vent à l'écran pendant la glissade. Traits clairs qui partent du centre vers les bords, recyclés
-- (24 cadres au plus, une seule interface réutilisée) ; tout disparaît à la fin.
local speedGui: ScreenGui? = nil
local speedUntil = 0
local speedConn: RBXScriptConnection? = nil
type Streak = { f: Frame, a: number, r: number, v: number, len: number }
local streaks: { Streak } = {}
local function speedLines(duration: number)
	speedUntil = os.clock() + duration
	if not speedGui then
		local pg = player:FindFirstChildOfClass("PlayerGui")
		if not pg then
			return
		end
		local gui = Instance.new("ScreenGui")
		gui.Name = "KS_SpeedLines"
		gui.IgnoreGuiInset = true
		gui.ResetOnSpawn = false
		gui.DisplayOrder = 2
		gui.Parent = pg
		speedGui = gui
		for i = 1, 24 do
			local f = Instance.new("Frame")
			f.AnchorPoint = Vector2.new(0.5, 0.5)
			f.BorderSizePixel = 0
			f.BackgroundColor3 = Color3.fromRGB(240, 244, 255)
			f.BackgroundTransparency = 1
			local g = Instance.new("UIGradient")
			g.Transparency = NumberSequence.new({ NumberSequenceKeypoint.new(0, 1), NumberSequenceKeypoint.new(0.6, 0.2), NumberSequenceKeypoint.new(1, 1) })
			g.Parent = f
			f.Parent = gui
			table.insert(streaks, { f = f, a = 0, r = 2, v = 0, len = 0 })
		end
	end
	local gui = speedGui :: ScreenGui
	gui.Enabled = true
	if speedConn then
		return
	end
	local RunService = game:GetService("RunService")
	speedConn = RunService.RenderStepped:Connect(function(dt)
		local now = os.clock()
		local fading = now > speedUntil
		local fadeK = if fading then math.clamp(1 - (now - speedUntil) / 0.25, 0, 1) else 1
		local size = gui.AbsoluteSize
		local half = math.max(size.X, size.Y) * 0.5
		for _, s in streaks do
			if s.r > 1.15 then
				if fading then
					s.f.BackgroundTransparency = 1
					continue
				end
				-- nouveau trait : angle au hasard, départ entre 35 et 60 % du rayon (le centre reste lisible)
				s.a = math.random() * math.pi * 2
				s.r = 0.35 + math.random() * 0.25
				s.v = 1.6 + math.random() * 1.4
				s.len = 0.12 + math.random() * 0.16
			end
			s.r += s.v * dt
			local cx, cy = math.cos(s.a), math.sin(s.a)
			s.f.Position = UDim2.fromOffset(size.X / 2 + cx * s.r * half, size.Y / 2 + cy * s.r * half)
			s.f.Size = UDim2.fromOffset(s.len * half, 3)
			s.f.Rotation = math.deg(s.a)
			s.f.BackgroundTransparency = 1 - 0.8 * fadeK * math.clamp((s.r - 0.35) * 3, 0, 1)
		end
		if fading and fadeK <= 0 then
			gui.Enabled = false
			for _, s in streaks do
				s.r = 2
			end
			if speedConn then
				speedConn:Disconnect()
				speedConn = nil
			end
		end
	end)
end

-- Caméra abaissée pendant sa propre glissade (CameraOffset du Humanoid, en douceur)
local function lowerCamera(duration: number)
	local _, humanoid = character()
	if not humanoid then
		return
	end
	local TweenService = game:GetService("TweenService")
	TweenService:Create(humanoid, TweenInfo.new(0.12, Enum.EasingStyle.Quad, Enum.EasingDirection.Out), { CameraOffset = Vector3.new(0, -1.5, 0) }):Play()
	task.delay(math.max(duration - 0.15, 0.1), function()
		TweenService:Create(humanoid, TweenInfo.new(0.25, Enum.EasingStyle.Quad, Enum.EasingDirection.InOut), { CameraOffset = Vector3.zero }):Play()
	end)
end

local function setFighting(on: boolean)
	if on == fighting then
		return
	end
	fighting = on
	if on then
		ContextActionService:BindAction(SPRINT_ACTION, onSprint, true, Enum.KeyCode.LeftShift, Enum.KeyCode.ButtonL3)
		ContextActionService:SetTitle(SPRINT_ACTION, "Course")
		ContextActionService:SetPosition(SPRINT_ACTION, UDim2.new(1, -170, 1, -150))
		ContextActionService:BindAction(SLIDE_ACTION, onSlide, true, Enum.KeyCode.C, Enum.KeyCode.LeftControl, Enum.KeyCode.ButtonR3)
		ContextActionService:SetTitle(SLIDE_ACTION, "Glisser")
		ContextActionService:SetPosition(SLIDE_ACTION, UDim2.new(1, -240, 1, -150))
		if sprintHeld then
			sendSprint(true)
		end
	else
		ContextActionService:UnbindAction(SPRINT_ACTION)
		ContextActionService:UnbindAction(SLIDE_ACTION)
		sprintHeld = false
		setCrouch(false)
	end
	doubleJumps, wallJumps, lastWall = 0, 0, nil
end

local function watch(c: Model)
	local function refresh()
		-- D-024 : course, double saut et wall jump aussi dans le lobby (le serveur accepte hors match)
		setFighting(true)
	end
	c:GetAttributeChangedSignal("ClassId"):Connect(refresh)
	refresh()
	local humanoid = c:WaitForChild("Humanoid", 10) :: Humanoid?
	if humanoid then
		humanoid:GetPropertyChangedSignal("FloorMaterial"):Connect(function()
			if humanoid.FloorMaterial == Enum.Material.Air then
				airborneSince = airborneSince or os.clock()
			else
				airborneSince = nil
				doubleJumps, wallJumps, lastWall = 0, 0, nil
			end
		end)
	end
end

---------------------------------------------------------------------------
-- D-027 : vol plané de l'Éventail (maintenir saut en l'air) : la chute est plafonnée à Glide.FallSpeed, jamais de
-- montée (on ne touche à la vitesse verticale que lorsqu'elle descend), vitesse horizontale plafonnée. Fonctionne après
-- un saut, un double saut, un wall jump, la propulsion ou une chute. Le serveur pose KS_Gliding (vu par les autres).
---------------------------------------------------------------------------
local ClassRegistry = require(Shared:WaitForChild("Classes"):WaitForChild("ClassRegistry"))
local RunService = game:GetService("RunService")
local gliding = false

local function jumpHeld(humanoid: Humanoid): boolean
	if Players.LocalPlayer:GetAttribute("KS_MenuNoInput") == true then
		return false -- menu Inventaire / Boutique ouvert
	end
	if UserInputService:IsKeyDown(Enum.KeyCode.Space) then
		return true
	end
	local ok, down = pcall(function()
		return UserInputService:IsGamepadButtonDown(Enum.UserInputType.Gamepad1, Enum.KeyCode.ButtonA)
	end)
	if ok and down then
		return true
	end
	return UserInputService.TouchEnabled and humanoid.Jump
end

local function setGliding(on: boolean)
	if on == gliding then
		return
	end
	gliding = on
	if remotes.Glide then
		remotes.Glide:FireServer(on)
	end
	FirstPersonController.SetGliding(on)
end

local function glideStep()
	local c, humanoid, root = character()
	local cls = c and c:GetAttribute("ClassId")
	local def: any = if typeof(cls) == "string" then ClassRegistry.Get(cls) else nil
	local glide = def and def.Glide
	if not c or not humanoid or not root or not glide or humanoid.Health <= 0 then
		setGliding(false)
		return
	end
	local inAir = humanoid.FloorMaterial == Enum.Material.Air
	local airTime = if airborneSince then os.clock() - airborneSince else 0
	local v = root.AssemblyLinearVelocity
	local want = inAir and airTime >= glide.MinAirTime and jumpHeld(humanoid) and v.Y < 2
	setGliding(want)
	if want then
		local flat = Vector3.new(v.X, 0, v.Z)
		if flat.Magnitude > glide.HorizontalSpeed then
			flat = flat.Unit * glide.HorizontalSpeed
		end
		local vy = if v.Y < -glide.FallSpeed then -glide.FallSpeed else v.Y
		root.AssemblyLinearVelocity = Vector3.new(flat.X, vy, flat.Z)
	end
end

function ParkourController.IsGliding(): boolean
	return gliding
end

function ParkourController.Init() end

function ParkourController.Start()
	local folder = ReplicatedStorage:WaitForChild("Remotes"):WaitForChild("Combat")
	remotes.SetSprint = folder:WaitForChild("SetSprint", 30) :: RemoteEvent
	remotes.AirJump = folder:WaitForChild("AirJump", 30) :: RemoteEvent
	remotes.Slide = folder:WaitForChild("Slide", 30) :: RemoteEvent
	remotes.Glide = folder:WaitForChild("Glide", 30) :: RemoteEvent
	remotes.Crouch = folder:WaitForChild("Crouch", 30) :: RemoteEvent
	local ce = folder:WaitForChild("CombatEvent", 30) :: RemoteEvent
	ce.OnClientEvent:Connect(function(p: any)
		if type(p) ~= "table" then
			return
		end
		if p.kind == "Slide" and p.userId == player.UserId then
			local duration = if type(p.duration) == "number" then p.duration else 0.75
			lowerCamera(duration)
			FirstPersonController.PlayAction("Slide")
			-- D-039 : effet de vitesse pendant toute la glissade (lignes de vent + champ de vision élargi)
			FirstPersonController.SetFovKick(12, duration)
			speedLines(duration)
		elseif p.kind == "UpdraftGranted" and type(p.velocity) == "number" then
			-- D-027 : propulsion accordée par le serveur : le client applique la vitesse (il pilote sa physique)
			local _, humanoid, root = character()
			if humanoid and root then
				humanoid:ChangeState(Enum.HumanoidStateType.Jumping)
				local v = root.AssemblyLinearVelocity
				root.AssemblyLinearVelocity = Vector3.new(v.X * 0.6, math.min(p.velocity, 160), v.Z * 0.6)
				airborneSince = os.clock()
			end
		elseif p.kind == "Knockback" and typeof(p.velocity) == "Vector3" then
			-- D-027 : légère poussée d'une onde de vent (amplitude décidée par le serveur, plafonnée ici)
			local _, _, root = character()
			if root and p.velocity.Magnitude < 60 then
				root.AssemblyLinearVelocity += p.velocity + Vector3.new(0, 6, 0)
			end
		end
	end)
	RunService.Heartbeat:Connect(glideStep)
	UserInputService.JumpRequest:Connect(onJumpRequest)
	player.CharacterAdded:Connect(function(c)
		fighting = false
		watch(c)
	end)
	if player.Character then
		task.spawn(watch, player.Character)
	end
end

return ParkourController
