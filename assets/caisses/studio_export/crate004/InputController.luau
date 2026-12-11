--!strict
-- StarterPlayerScripts/Combat/InputController (propriétaire : Colin) — VFX-001
-- Entrées de combat : clavier / souris, manette, tactile (boutons ContextActionService).
-- Le client n'envoie que des intentions (capacité, direction, visée) : le serveur décide de tout.
-- D-022 (IA de Hugo) : Katana = Attaque / Parade (appui) / Esquive / Projection ;
-- Shuriken = Tir simple (clic gauche) / Triple tir (clic droit) / Esquive / Recharge. Visée = regard de la caméra.

local ContextActionService = game:GetService("ContextActionService")
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local Workspace = game:GetService("Workspace")

local ClassRegistry = require(ReplicatedStorage:WaitForChild("Shared"):WaitForChild("Classes"):WaitForChild("ClassRegistry"))

local player = Players.LocalPlayer

-- Touches par action (affichage et liaisons). Pas de valeur de gameplay ici.
local BINDINGS = {
	Attack = { Enum.UserInputType.MouseButton1, Enum.KeyCode.ButtonR2 },
	Parry = { Enum.UserInputType.MouseButton2, Enum.KeyCode.F, Enum.KeyCode.ButtonL2 },
	Triple = { Enum.UserInputType.MouseButton2, Enum.KeyCode.F, Enum.KeyCode.ButtonL2 },
	Dodge = { Enum.KeyCode.Q, Enum.KeyCode.ButtonB },
	Dash = { Enum.KeyCode.E, Enum.KeyCode.ButtonY },
	Vanish = { Enum.KeyCode.E, Enum.KeyCode.ButtonY }, -- D-024 : invisibilité du Shuriken (même touche que la projection du Katana)
	Reload = { Enum.KeyCode.R, Enum.KeyCode.ButtonX },
	-- D-027 : Sarbacane (mise en joue maintenue, grenade de soin) et Éventail (propulsion aérienne)
	Aim = { Enum.UserInputType.MouseButton2, Enum.KeyCode.ButtonL2 },
	Heal = { Enum.KeyCode.E, Enum.KeyCode.ButtonY },
	Updraft = { Enum.KeyCode.E, Enum.KeyCode.ButtonY },
}

local FirstPerson: any = nil
local function firstPerson(): any
	if FirstPerson == nil then
		local m = script.Parent:FindFirstChild("FirstPersonController")
		FirstPerson = if m then require(m) else false
	end
	return FirstPerson or nil
end
local ACTION_PREFIX = "KS_Combat_"

-- Pages de menu pendant lesquelles clic et Espace ne servent qu'à l'interface (pas d'attaque, pas de saut),
-- ainsi que l'animation d'ouverture d'une caisse (clic / Espace = passer).
local NO_COMBAT_PAGES = { Inventory = true, Shop = true }
local MainMenu: any = nil
local function mainMenu(): any
	if MainMenu == nil then
		local ui = script.Parent.Parent:FindFirstChild("UI")
		local m = ui and ui:FindFirstChild("MainMenuController")
		local ok, mod = pcall(function()
			return if m then require(m) else nil
		end)
		MainMenu = if ok and mod then mod else false
	end
	return MainMenu or nil
end
local function menuBlocksCombat(): boolean
	if Workspace:FindFirstChild("KS_CrateReveal") then
		return true
	end
	local mm = mainMenu()
	if mm and mm.IsVisible and mm.IsVisible() then
		local page = mm.GetPage and mm.GetPage()
		return page ~= nil and NO_COMBAT_PAGES[page] == true
	end
	return false
end

local InputController = {
	Priority = 10,
}

local remotes: { [string]: RemoteEvent } = {}
local bound: { string } = {}
local currentClass: string? = nil

local function rootPart(): BasePart?
	local character = player.Character
	local root = character and character:FindFirstChild("HumanoidRootPart")
	return if root and root:IsA("BasePart") then root else nil
end

-- Direction de visée : regard de la caméra (vue à la première personne, D-022)
local function aimDirection(): Vector3?
	local camera = Workspace.CurrentCamera
	if not camera or not rootPart() then
		return nil
	end
	return camera.CFrame.LookVector.Unit
end

-- Direction d'esquive : direction de déplacement actuelle (nil = recul décidé par le serveur)
local function moveDirection(): Vector3?
	local character = player.Character
	local humanoid = character and character:FindFirstChildOfClass("Humanoid")
	if humanoid and humanoid.MoveDirection.Magnitude > 0.1 then
		return humanoid.MoveDirection.Unit
	end
	return nil
end

local function use(abilityId: string, payload: { [string]: any }?)
	local remote = remotes.UseAbility
	if remote then
		remote:FireServer(abilityId, payload or {})
	end
end

-- D-039 : attaque lourde du Katana. Appui = coup normal tout de suite ; maintenu au-delà de CHARGE_DELAY = demande de
-- charge (renvoyée tant que le serveur ne l'a pas acceptée : le coup normal doit d'abord finir) ; relâché = frappe lourde.
local CHARGE_DELAY = 0.26
local attackHeld = false
local attackPressId = 0
local chargeActive = false

local function startChargeWatch()
	attackPressId += 1
	local id = attackPressId
	task.delay(CHARGE_DELAY, function()
		local tries = 0
		while attackHeld and attackPressId == id and not chargeActive and tries < 10 and currentClass == "Katana" do
			use("Charge")
			tries += 1
			task.wait(0.1)
		end
	end)
end

-- Exécute une action (appelé par les liaisons ; utilisable aussi par le HUD tactile et les tests)
function InputController.Fire(action: string, pressed: boolean)
	local class = currentClass and ClassRegistry.Get(currentClass)
	if not class then
		return
	end
	-- D-028 : pas d'action de combat pendant que le menu de choix de classe est ouvert
	local picker = player:FindFirstChild("PlayerGui") and player.PlayerGui:FindFirstChild("KS_ClassPicker")
	if picker and (picker :: ScreenGui).Enabled and pressed then
		return
	end
	-- Inventaire / Boutique ouverts (ou ouverture de caisse) : aucune action de combat
	if pressed and menuBlocksCombat() then
		return
	end
	if action == "Aim" then
		local fp = firstPerson()
		if fp and fp.SetAiming then
			fp.SetAiming(pressed)
		end
		return
	end
	if action == "Attack" and ClassRegistry.HasAbility(currentClass :: string, "Charge") then
		if pressed then
			attackHeld = true
			use("Slash")
			startChargeWatch()
		else
			attackHeld = false
			if chargeActive then
				chargeActive = false
				use("HeavySlash")
			end
		end
		return
	end
	if not pressed then
		return
	end
	if action == "Attack" then
		if ClassRegistry.HasAbility(currentClass :: string, "Slash") then
			use("Slash")
		elseif ClassRegistry.HasAbility(currentClass :: string, "ThrowSingle") then
			use("ThrowSingle", { aim = aimDirection() })
		elseif ClassRegistry.HasAbility(currentClass :: string, "Shoot") then
			use("Shoot", { aim = aimDirection() })
		elseif ClassRegistry.HasAbility(currentClass :: string, "Gust") then
			use("Gust", { aim = aimDirection() })
		end
	elseif action == "Heal" then
		if ClassRegistry.HasAbility(currentClass :: string, "HealGrenade") then
			use("HealGrenade", { aim = aimDirection() })
		end
	elseif action == "Updraft" then
		if ClassRegistry.HasAbility(currentClass :: string, "Updraft") then
			use("Updraft")
		end
	elseif action == "Parry" then
		if ClassRegistry.HasAbility(currentClass :: string, "Parry") then
			use("Parry")
		end
	elseif action == "Triple" then
		if ClassRegistry.HasAbility(currentClass :: string, "ThrowTriple") then
			use("ThrowTriple", { aim = aimDirection() })
		end
	elseif action == "Dodge" then
		use("Dodge", { dir = moveDirection() })
	elseif action == "Dash" then
		if ClassRegistry.HasAbility(currentClass :: string, "Dash") then
			use("Dash")
		end
	elseif action == "Vanish" then
		if ClassRegistry.HasAbility(currentClass :: string, "Vanish") then
			use("Vanish")
		end
	elseif action == "Reload" then
		if class.UsesAmmo and remotes.Reload then
			remotes.Reload:FireServer()
		end
	end
end

local function unbindAll()
	for _, name in bound do
		ContextActionService:UnbindAction(name)
	end
	table.clear(bound)
end

-- Actions disponibles pour la classe (Katana : pas de Reload ni de Triple ; Shuriken : pas de Parry ni de Dash)
function InputController.GetActions(classId: string): { string }
	local class = ClassRegistry.Get(classId)
	local list = { "Attack", "Dodge" }
	if ClassRegistry.HasAbility(classId, "Parry") then
		table.insert(list, "Parry")
	end
	if ClassRegistry.HasAbility(classId, "ThrowTriple") then
		table.insert(list, "Triple")
	end
	if ClassRegistry.HasAbility(classId, "Dash") then
		table.insert(list, "Dash")
	end
	if ClassRegistry.HasAbility(classId, "Vanish") then
		table.insert(list, "Vanish")
	end
	if ClassRegistry.HasAbility(classId, "Shoot") then
		table.insert(list, "Aim")
	end
	if ClassRegistry.HasAbility(classId, "HealGrenade") then
		table.insert(list, "Heal")
	end
	if ClassRegistry.HasAbility(classId, "Updraft") then
		table.insert(list, "Updraft")
	end
	if class and class.UsesAmmo then
		table.insert(list, "Reload")
	end
	return list
end

local function bindFor(classId: string?)
	unbindAll()
	currentClass = classId
	if not classId or not ClassRegistry.IsValid(classId) then
		return
	end
	for _, action in InputController.GetActions(classId) do
		local name = ACTION_PREFIX .. action
		ContextActionService:BindAction(name, function(_, state: Enum.UserInputState)
			if state == Enum.UserInputState.Begin then
				InputController.Fire(action, true)
			elseif state == Enum.UserInputState.End or state == Enum.UserInputState.Cancel then
				InputController.Fire(action, false)
			end
			return Enum.ContextActionResult.Pass
		end, action ~= "Attack", table.unpack(BINDINGS[action]))
		if action ~= "Attack" then
			ContextActionService:SetTitle(name, action)
		end
		table.insert(bound, name)
	end
end

function InputController.GetBoundActions(): { string }
	return table.clone(bound)
end

local function watchCharacter(character: Model)
	bindFor(character:GetAttribute("ClassId") :: string?)
	character:GetAttributeChangedSignal("ClassId"):Connect(function()
		bindFor(character:GetAttribute("ClassId") :: string?)
	end)
end

function InputController.Init() end

function InputController.Start()
	local folder = ReplicatedStorage:WaitForChild("Remotes"):WaitForChild("Combat")
	for _, name in { "UseAbility", "Reload" } do
		remotes[name] = folder:WaitForChild(name) :: RemoteEvent
	end
	-- D-039 : la charge acceptée par le serveur ; relâchée entre-temps = frappe (ou annulation) tout de suite
	local ce = folder:WaitForChild("CombatEvent") :: RemoteEvent
	ce.OnClientEvent:Connect(function(p: any)
		if type(p) ~= "table" or p.userId ~= player.UserId then
			return
		end
		if p.kind == "ChargeStart" then
			chargeActive = true
			if not attackHeld then
				chargeActive = false
				use("HeavySlash")
			end
		elseif p.kind == "HeavySlash" or p.kind == "ChargeCancel" then
			chargeActive = false
		end
	end)
	if player.Character then
		watchCharacter(player.Character)
	end
	player.CharacterAdded:Connect(watchCharacter)
	-- Inventaire / Boutique / ouverture de caisse : pas de saut (Espace). Attribut KS_MenuNoInput lu par ParkourController
	-- (double saut, wall jump, vol plané) ; le saut normal est coupé sur le Humanoid local.
	local blocked = false
	RunService.Heartbeat:Connect(function()
		local now = menuBlocksCombat()
		local humanoid = player.Character and player.Character:FindFirstChildOfClass("Humanoid")
		if now ~= blocked then
			blocked = now
			player:SetAttribute("KS_MenuNoInput", now)
			if humanoid then
				humanoid:SetStateEnabled(Enum.HumanoidStateType.Jumping, not now)
			end
		end
		if now and humanoid then
			humanoid.Jump = false
		end
	end)
	player.CharacterAdded:Connect(function(c)
		local humanoid = c:WaitForChild("Humanoid", 10) :: Humanoid?
		if humanoid and blocked then
			humanoid:SetStateEnabled(Enum.HumanoidStateType.Jumping, false)
		end
	end)
	player.CharacterRemoving:Connect(function()
		unbindAll()
		currentClass = nil
		local fp = firstPerson()
		if fp and fp.SetAiming then
			fp.SetAiming(false)
		end
	end)
end

return InputController
