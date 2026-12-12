--!strict
-- ServerScriptService/Combat/AdminCommandService (Colin) : commandes admin de TEST dans le chat.
--   /coins <n> [pseudo]     ajoute n pièces (1..EnvironmentConfig.AdminGive.MaxCoins)
--   /armes [pseudo]         donne tous les skins d'armes (katana, shuriken, éventail, sarbacane)
--   /tout [pseudo]          donne tous les cosmétiques de ItemConfig (skins, effets, titres ; pas les caisses)
--   /caisses <n> [caisse] [pseudo]  ajoute n caisses (1..MaxCrates) ; caisse = katana, eventail, sarbacane, shuriken,
--                           titres, effets, ronin ou id complet (crate_…) ; sans caisse : AdminGive.CrateId
--   /pity [pseudo]          affiche les compteurs de pity des caisses
--   /admin                  aide
-- Admins = EnvironmentConfig.Admin (même liste que /heure, /meteo, D-032). Tout est vérifié côté serveur :
-- la commande d'un non-admin est ignorée. Une seule DataService.Update par commande, puis ForceSave.
-- Réponse : Remotes/Core/Notify (petit message en haut de l'écran).

local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local ServerScriptService = game:GetService("ServerScriptService")
local TextChatService = game:GetService("TextChatService")

local Config = require(ReplicatedStorage.Shared.Config.EnvironmentConfig)
local ItemConfig = require(ReplicatedStorage.Shared.Config.ItemConfig)
local Log = require(ReplicatedStorage.Shared.Util.Log)
local Net = require(ReplicatedStorage.Shared.Util.Net)
local DataService = require(ServerScriptService.Core.DataService)

local log = Log.new("AdminCommandService")
local A = Config.Admin
local G = Config.AdminGive
local STUDIO = RunService:IsStudio()

local AdminCommandService = {
	RunOn = "Any",
	Priority = 200,
}

local notify: RemoteEvent? = nil
local lastUse: { [Player]: number } = {}

local function isAdmin(player: Player): boolean
	if STUDIO and A.StudioEveryone == true then
		return true
	end
	if table.find(A.UserIds, player.UserId) then
		return true
	end
	if A.Creator == true then
		if game.CreatorType == Enum.CreatorType.User and player.UserId == game.CreatorId then
			return true
		end
		if game.CreatorType == Enum.CreatorType.Group then
			local ok, rank = pcall(player.GetRankInGroup, player, game.CreatorId)
			if ok and typeof(rank) == "number" and rank >= A.GroupMinRank then
				return true
			end
		end
	end
	return false
end

local function tell(player: Player, text: string, success: boolean?)
	local remote = notify
	if remote and player.Parent == Players then
		remote:FireClient(player, { kind = if success then "Success" else "Admin", text = text })
	end
end

-- joueur du serveur dont le pseudo (ou nom affiché) commence par `name` ; sinon l'admin lui-même
local function findTarget(admin: Player, name: string?): Player?
	if not name or name == "" then
		return admin
	end
	local query = string.lower(name)
	for _, p in Players:GetPlayers() do
		if string.lower(p.Name) == query or string.lower(p.DisplayName) == query then
			return p
		end
	end
	for _, p in Players:GetPlayers() do
		if string.sub(string.lower(p.Name), 1, #query) == query or string.sub(string.lower(p.DisplayName), 1, #query) == query then
			return p
		end
	end
	return nil
end

-- caisse désignée par un mot : id complet, id sans « crate_ », ou nom court (accents ignorés)
local function plain(s: string): string
	s = string.lower(s)
	for a, b in { ["é"] = "e", ["è"] = "e", ["ê"] = "e", ["à"] = "a", ["ô"] = "o", ["û"] = "u", ["î"] = "i" } do
		s = string.gsub(s, a, b)
	end
	return s
end
local function findCrate(word: string?): string?
	if not word then
		return nil
	end
	local w = plain(word)
	for id, item in ItemConfig.Items do
		if item.type == "Crate" then
			local short = string.gsub(id, "^crate_", "")
			if w == id or w == short or w == plain(item.name) then
				return id
			end
		end
	end
	return nil
end

local function parseCount(arg: string?, max: number): number?
	local n = tonumber(arg or "")
	if not n or n ~= math.floor(n) or n < 1 or n > max then
		return nil
	end
	return n
end

-- une seule mise à jour du profil, puis sauvegarde
local function apply(target: Player, mutator: (data: any) -> ()): boolean
	if not DataService.IsLoaded(target) then
		return false
	end
	local ok = DataService.Update(target, mutator :: any)
	if ok then
		task.spawn(DataService.ForceSave, target)
	end
	return ok
end

local function giveItems(target: Player, types: { string }?): (boolean, number)
	local added = 0
	local ok = apply(target, function(data)
		added = 0
		for itemId, item in ItemConfig.Items do
			local wanted = if types then table.find(types, item.type) ~= nil else item.type ~= "Crate"
			if wanted and not data.inventory.owned[itemId] then
				data.inventory.owned[itemId] = true
				added += 1
			end
		end
	end)
	return ok, added
end

local HELP = "Admin : /coins <n> · /armes · /tout · /caisses <n> [katana|eventail|sarbacane|shuriken|titres|effets|ronin] · /pity (pseudo en option à la fin)"

local function handle(player: Player, command: string, args: { string })
	local t = os.clock()
	if t - (lastUse[player] or -math.huge) < G.Cooldown then
		return
	end
	lastUse[player] = t

	if command == "Help" then
		tell(player, HELP)
		return
	end

	local needsCount = command == "Coins" or command == "Crates"
	local targetName = if needsCount then args[2] else args[1]
	local crateId = G.CrateId
	if command == "Crates" then
		local chosen = findCrate(args[2])
		if chosen then
			crateId = chosen
			targetName = args[3]
		end
	end
	local target = findTarget(player, targetName)
	if not target then
		tell(player, `Joueur introuvable sur ce serveur : {targetName}`)
		return
	end
	local who = if target == player then "" else ` à {target.Name}`

	if command == "Coins" then
		local n = parseCount(args[1], G.MaxCoins)
		if not n then
			tell(player, `Usage : /coins <1 à {G.MaxCoins}> [pseudo]`)
			return
		end
		local total = 0
		if apply(target, function(data)
			data.coins += n
			total = data.coins
		end) then
			log.Info(`{player.Name} donne {n} pièces{who}`)
			tell(player, `+{n} pièces{who} (total {total})`, true)
		else
			tell(player, "Profil pas encore chargé, réessaie.")
		end
	elseif command == "Weapons" or command == "All" then
		local ok, added = giveItems(target, if command == "Weapons" then G.WeaponSkinTypes else nil)
		if ok then
			log.Info(`{player.Name} donne {added} objet(s){who} ({command})`)
			tell(player, if added > 0 then `{added} objet(s) ajouté(s){who}` else `Tout est déjà possédé{who}`, true)
		else
			tell(player, "Profil pas encore chargé, réessaie.")
		end
	elseif command == "Crates" then
		local n = parseCount(args[1], G.MaxCrates)
		if not n then
			tell(player, `Usage : /caisses <1 à {G.MaxCrates}> [pseudo]`)
			return
		end
		if not ItemConfig.Items[crateId] then
			tell(player, `Caisse inconnue dans ItemConfig : {crateId}`)
			return
		end
		local total = 0
		if apply(target, function(data)
			data.inventory.crates = data.inventory.crates or {}
			total = (data.inventory.crates[crateId] or 0) + n
			data.inventory.crates[crateId] = total
		end) then
			log.Info(`{player.Name} donne {n} × {crateId}{who}`)
			tell(player, `+{n} {ItemConfig.Items[crateId].name}{who} (total {total})`, true)
		else
			tell(player, "Profil pas encore chargé, réessaie.")
		end
	elseif command == "Pity" then
		local data = DataService.GetData(target) :: any
		if not data then
			tell(player, "Profil pas encore chargé, réessaie.")
			return
		end
		local parts = {}
		for group, state in data.crateState or {} do
			if group ~= "history" and type(state) == "table" then
				local c = state.counters or {}
				table.insert(parts, `{group} : {state.opened or 0} ouvertes · Mythique {c.Mythique or 0} · Légendaire {c.Legendaire or 0} · Épique {c.Epique or 0}`)
			end
		end
		tell(player, if #parts > 0 then `Pity{who} — ` .. table.concat(parts, " | ") else `Aucune caisse ouverte{who}`)
	end
end

function AdminCommandService.Init()
	notify = Net.Event("Core", "Notify")
end

function AdminCommandService.Start()
	local folder = TextChatService:FindFirstChild("KS_AdminCommands")
	if not folder then
		folder = Instance.new("Folder")
		folder.Name = "KS_AdminCommands"
		folder.Parent = TextChatService
	end
	for name, aliases in G.Commands do
		local cmd = Instance.new("TextChatCommand")
		cmd.Name = "KS_Give_" .. name
		cmd.PrimaryAlias = aliases[1]
		cmd.SecondaryAlias = aliases[2] or ""
		pcall(function()
			(cmd :: any).AutocompleteVisible = false
		end)
		cmd.Triggered:Connect(function(source: TextSource, text: string)
			local player = Players:GetPlayerByUserId(source.UserId)
			if not player or not isAdmin(player) then
				return
			end
			if typeof(text) ~= "string" or #text > 80 then
				return
			end
			local args = {}
			for word in string.gmatch(text, "%S+") do
				table.insert(args, word)
			end
			table.remove(args, 1) -- la commande elle-même
			local ok, err = pcall(handle, player, name, args)
			if not ok then
				log.Error("commande admin en erreur :", err)
			end
		end)
		cmd.Parent = folder
	end
	Players.PlayerRemoving:Connect(function(player)
		lastUse[player] = nil
	end)
end

return AdminCommandService
