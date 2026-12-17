--!strict
-- ShopController : page « Boutique ».
-- Propriétaire : Hugo · Tâche : UI-009 · Le serveur fixe le prix et valide l'achat.
-- CRATE-002 : caisses de skins (achat ×1 / ×5 / ×10 via Remotes/Progression/BuyCrate, taux visibles avant l'achat).
-- D-040 (IA de Hugo) : boutique simplifiée, UNIQUEMENT des caisses (plus de vente directe de skins) :
--   * à gauche, le modèle 3D de la caisse qui tourne doucement ;
--   * à droite, nom, contenu, prix et achat ×1 / ×5 / ×10 ;
--   * « Voir les skins » : tous les skins de la caisse avec leur aperçu 3D, triés par rareté, « possédé » indiqué ;
--   * « Taux de drop » : seulement le taux global par rareté (plus de pourcentage par skin).
-- Taux et contenu : Shared/Config/CrateConfig (les mêmes valeurs que le serveur).

local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Shared = ReplicatedStorage:WaitForChild("Shared")
local Net = require(Shared:WaitForChild("Util"):WaitForChild("Net"))
local ItemConfig = require(Shared:WaitForChild("Config"):WaitForChild("ItemConfig"))
local CrateConfig = require(Shared:WaitForChild("Config"):WaitForChild("CrateConfig"))
local UIKit = require(script.Parent.UIKit)
local ViewportPreview = require(script.Parent.ViewportPreview)
local MainMenuController = require(script.Parent.MainMenuController)
local PlayerStateController = require(script.Parent.PlayerStateController)
local InventoryController = require(script.Parent.InventoryController)
local NotificationController = require(script.Parent.NotificationController)
local Theme = UIKit.Theme

local ShopController = { Priority = 75 }

local remotes: any = nil
local page: Frame? = nil
local coinsLabel: TextLabel? = nil
local buyButtons: { { button: any, quantity: number } } = {}
local priceLabel: TextLabel? = nil
local ownedLabel: TextLabel? = nil
local overlay: Frame? = nil
local buying = false
local selected: string? = nil

-- rareté de la caisse (CrateConfig) -> nom de rareté des objets (ItemConfig) et couleur
local TIER_ITEM_RARITY = { Commun = "Commun", Rare = "Rare", Epique = "Épique", Legendaire = "Légendaire", Mythique = "Mythique" }

local function crates(): { string }
	local list = {}
	for id, item in ItemConfig.Items do
		if item.type == "Crate" and item.price and CrateConfig.Crates[id] then
			table.insert(list, id)
		end
	end
	table.sort(list, function(a, b)
		local pa, pb = ItemConfig.Items[a].price or 0, ItemConfig.Items[b].price or 0
		if pa ~= pb then
			return pa < pb
		end
		if a == "crate_ronin" or b == "crate_ronin" then
			return a == "crate_ronin" -- la caisse générale en premier
		end
		-- puis les armes, les titres, les effets
		local KIND_ORDER = { weapon = 1, title = 2, effect = 3 }
		local ka = KIND_ORDER[(CrateConfig.Crates[a] :: any).kind] or 9
		local kb = KIND_ORDER[(CrateConfig.Crates[b] :: any).kind] or 9
		if ka ~= kb then
			return ka < kb
		end
		return a < b
	end)
	return list
end

-- CRATE-003 (Colin) : chaque caisse a SES taux affichés et SA pity (CrateConfig.Crates[id].displayOdds / .pity)
local function crateOdds(crate: any, tier: string): number
	local odds = crate.displayOdds or (CrateConfig :: any).DisplayOdds or {}
	return odds[tier] or 0
end
local function cratePity(crate: any): { [string]: any }
	return crate.pity or CrateConfig.Pity
end
-- nom des objets d'une caisse selon sa sorte (weapon | title | effect)
local function noun(crate: any, n: number): string
	local base = if crate.kind == "title" then "titre" elseif crate.kind == "effect" then "effet" else "skin"
	return if n > 1 then base .. "s" else base
end

local function formatPercent(p: number): string
	local text = string.format(if p < 1 then "%.2f" else "%.1f", p):gsub("%.", ",")
	return text .. " %"
end

local function coins(): number
	local profile = PlayerStateController.Get()
	return profile and profile.coins or 0
end

local function buyCrate(crateId: string, quantity: number)
	if buying then
		return
	end
	buying = true
	local ok, response = pcall(function()
		return remotes.BuyCrate:InvokeServer(crateId, quantity)
	end)
	buying = false
	local name = CrateConfig.Crates[crateId].name
	if ok and type(response) == "table" and response.ok then
		NotificationController.Show(`{name} ×{quantity} ajoutée à ton inventaire ! Ouvre-la depuis l'inventaire.`, "Success")
	else
		NotificationController.Show(if ok and type(response) == "table" and response.reason then response.reason else "Achat impossible.")
	end
end

local function refresh()
	local c = coins()
	if coinsLabel then
		coinsLabel.Text = `{c} pièces`
	end
	local id = selected
	if not id then
		return
	end
	local price = ItemConfig.Items[id].price or 0
	for _, b in buyButtons do
		local cost = price * b.quantity
		b.button:SetEnabled(c >= cost)
	end
	if ownedLabel then
		local profile = PlayerStateController.Get()
		local n = profile and profile.inventory and profile.inventory.crates and profile.inventory.crates[id] or 0
		ownedLabel.Text = if n > 0 then `Tu en as {n} à ouvrir dans l'inventaire` else ""
	end
end

---------------------------------------------------------------------------
-- Fenêtres (par-dessus la page) : liste des skins, taux de drop
---------------------------------------------------------------------------
local function closeOverlay()
	if overlay then
		overlay:Destroy()
		overlay = nil
	end
end

local function openOverlay(title: string, subtitle: string?): Frame
	closeOverlay()
	local root = page :: Frame
	local shade = Instance.new("TextButton")
	shade.Name = "KS_ShopOverlay"
	shade.Text = ""
	shade.AutoButtonColor = false
	shade.BackgroundColor3 = Color3.new(0, 0, 0)
	shade.BackgroundTransparency = 0.35
	shade.Size = UDim2.fromScale(1, 1)
	shade.ZIndex = 20
	shade.Parent = root
	local win = UIKit.Panel({ Size = UDim2.new(1, -40, 1, -24), Position = UDim2.fromScale(0.5, 0.5), AnchorPoint = Vector2.new(0.5, 0.5), Color = Theme.Panel, Transparency = 0.02, Parent = shade, Name = "Window" })
	win.ZIndex = 21
	UIKit.Stroke(win, Theme.Accent, 1.5, 0.3)
	UIKit.Label({ Text = title, TextSize = 22, Font = Theme.FontBlack, Position = UDim2.fromOffset(20, 14), Size = UDim2.new(1, -160, 0, 28), Parent = win })
	if subtitle then
		UIKit.Label({ Text = subtitle, TextSize = 13, Color = Theme.TextMuted, Position = UDim2.fromOffset(20, 44), Size = UDim2.new(1, -160, 0, 18), Parent = win })
	end
	UIKit.Button({ Name = "CloseButton", Text = "Fermer", Style = "Secondary", TextSize = 14, Size = UDim2.fromOffset(110, 36), Position = UDim2.new(1, -126, 0, 14), Parent = win, OnClick = closeOverlay })
	local body = Instance.new("Frame")
	body.Name = "Body"
	body.BackgroundTransparency = 1
	body.Position = UDim2.fromOffset(20, 72)
	body.Size = UDim2.new(1, -40, 1, -86)
	body.Parent = win
	overlay = shade
	UIKit.Pop(win, 0.04)
	return body
end

local function showSkins(crateId: string)
	local crate = CrateConfig.Crates[crateId]
	local count = 0
	for _, ids in crate.pool do
		count += #ids
	end
	local body = openOverlay(UIKit.Upper(`{noun(crate, 2)} de la caisse`), `{crate.name} · {count} {noun(crate, count)}, du plus rare au plus courant`)
	local list = UIKit.ScrollList({ Parent = body, Spacing = 10 })
	local profile = PlayerStateController.Get()
	local owned = profile and profile.inventory and profile.inventory.owned or {}
	local order = 0
	for i = #CrateConfig.Rarities, 1, -1 do
		local tier = CrateConfig.Rarities[i]
		local ids = crate.pool[tier.id]
		if not ids or #ids == 0 then
			continue
		end
		order += 1
		local head = Instance.new("Frame")
		head.BackgroundTransparency = 1
		head.Size = UDim2.new(1, 0, 0, 26)
		head.LayoutOrder = order
		head.Parent = list
		local bar = Instance.new("Frame")
		bar.BackgroundColor3 = tier.color
		bar.BorderSizePixel = 0
		bar.Size = UDim2.fromOffset(4, 18)
		bar.Position = UDim2.fromOffset(0, 4)
		bar.Parent = head
		UIKit.Label({ Text = UIKit.Upper(tier.label), TextSize = 15, Font = Theme.FontBlack, Color = tier.color, Position = UDim2.fromOffset(12, 2), Size = UDim2.fromOffset(300, 22), Parent = head })
		order += 1
		local grid = Instance.new("Frame")
		grid.BackgroundTransparency = 1
		grid.Size = UDim2.new(1, 0, 0, 0)
		grid.AutomaticSize = Enum.AutomaticSize.Y
		grid.LayoutOrder = order
		grid.Parent = list
		local layout = Instance.new("UIGridLayout")
		layout.CellSize = UDim2.fromOffset(200, 150)
		layout.CellPadding = UDim2.fromOffset(12, 12)
		layout.SortOrder = Enum.SortOrder.LayoutOrder
		layout.Parent = grid
		for index, itemId in ids do
			local card = InventoryController.ItemCard(grid, itemId, index, { rarity = TIER_ITEM_RARITY[tier.id] or ItemConfig.Items[itemId].rarity })
			card.Size = UDim2.fromOffset(200, 150)
			local item = ItemConfig.Items[itemId]
			local weapon = if item and item.classId then (({ Katana = "Katana", Shuriken = "Shuriken", Fan = "Éventail", Blowgun = "Sarbacane" }) :: any)[item.classId] else ""
			UIKit.Label({ Text = weapon, TextSize = 11, Color = Theme.TextMuted, Position = UDim2.fromOffset(10, 136), Size = UDim2.new(1, -20, 0, 12), Parent = card })
			if owned[itemId] then
				local tag = Instance.new("Frame")
				tag.BackgroundColor3 = Theme.Success
				tag.BorderSizePixel = 0
				tag.Size = UDim2.fromOffset(74, 18)
				tag.Position = UDim2.new(1, -82, 0, 8)
				tag.ZIndex = 4
				UIKit.Corner(tag, UDim.new(0, 4))
				tag.Parent = card
				local l = UIKit.Label({ Text = "POSSÉDÉ", TextSize = 11, Font = Theme.FontBlack, Color = Color3.fromRGB(10, 30, 18), Align = Enum.TextXAlignment.Center, Size = UDim2.fromScale(1, 1), Parent = tag })
				l.ZIndex = 5
			end
		end
	end
end

local function showOdds(crateId: string)
	local crate = CrateConfig.Crates[crateId]
	local body = openOverlay("TAUX DE DROP", `{crate.name} · chance d'obtenir chaque rareté à l'ouverture`)
	local list = UIKit.ScrollList({ Parent = body, Spacing = 12 })
	local order = 0
	for i = #CrateConfig.Rarities, 1, -1 do
		local tier = CrateConfig.Rarities[i]
		local p = crateOdds(crate, tier.id)
		if p <= 0 and not (crate.pool[tier.id] and #crate.pool[tier.id] > 0) then
			continue -- rareté absente de cette caisse
		end
		order += 1
		local row = UIKit.Panel({ Size = UDim2.new(1, -8, 0, 58), Color = Theme.PanelLight, LayoutOrder = order, Parent = list })
		local stroke = row:FindFirstChildOfClass("UIStroke")
		if stroke then
			stroke.Color = tier.color
			stroke.Transparency = 0.4
		end
		UIKit.Label({ Text = UIKit.Upper(tier.label), TextSize = 17, Font = Theme.FontBlack, Color = tier.color, Position = UDim2.fromOffset(16, 8), Size = UDim2.new(0.5, 0, 0, 22), Parent = row })
		local n = crate.pool[tier.id] and #crate.pool[tier.id] or 0
		UIKit.Label({ Text = `{n} {noun(crate, n)}`, TextSize = 12, Color = Theme.TextMuted, Position = UDim2.fromOffset(16, 32), Size = UDim2.new(0.5, 0, 0, 16), Parent = row })
		UIKit.Label({ Text = formatPercent(p), TextSize = 26, Font = Theme.FontBlack, Align = Enum.TextXAlignment.Right, Position = UDim2.new(0.5, 0, 0, 10), Size = UDim2.new(0.5, -16, 0, 34), Parent = row })
		-- barre proportionnelle (échelle racine pour que les petits taux restent visibles)
		local back = Instance.new("Frame")
		back.BackgroundColor3 = Color3.fromRGB(40, 38, 44)
		back.BorderSizePixel = 0
		back.Position = UDim2.new(0, 16, 1, -8)
		back.Size = UDim2.new(1, -32, 0, 3)
		back.Parent = row
		local fill = Instance.new("Frame")
		fill.BackgroundColor3 = tier.color
		fill.BorderSizePixel = 0
		fill.Size = UDim2.fromScale(math.clamp(math.sqrt(p / 100), 0.01, 1), 1)
		fill.Parent = back
	end
	order += 1
	local pity = cratePity(crate)
	local guarantees = {}
	for i = #CrateConfig.Rarities, 1, -1 do
		local tier = CrateConfig.Rarities[i]
		if pity[tier.id] then
			table.insert(guarantees, `{tier.label} au plus tard à la {pity[tier.id].hardPity}e caisse`)
		end
	end
	UIKit.Label({
		Text = `Garanties : {table.concat(guarantees, ", ")}. Un objet déjà possédé est remboursé en pièces.`,
		TextSize = 13, Color = Theme.TextMuted, Wrap = true, Size = UDim2.new(1, -8, 0, 40), LayoutOrder = order, Parent = list,
	})
end

---------------------------------------------------------------------------
-- Page
---------------------------------------------------------------------------
local function build(root: Frame)
	UIKit.Clear(root)
	buyButtons = {}
	local list = crates()
	local id = selected or list[1]
	selected = id
	UIKit.Label({ Text = "Les skins s'obtiennent uniquement en ouvrant des caisses.", TextSize = 15, Color = Theme.TextMuted, Size = UDim2.new(0.7, 0, 0, 30), Parent = root })
	coinsLabel = UIKit.Label({ Text = "", TextSize = 22, Font = Theme.FontBlack, Color = Theme.Gold, Align = Enum.TextXAlignment.Right, Size = UDim2.new(0.3, 0, 0, 30), Position = UDim2.fromScale(0.7, 0), Parent = root })
	if not id then
		UIKit.Label({ Text = "Aucune caisse en vente pour le moment.", TextSize = 15, Color = Theme.TextMuted, Position = UDim2.fromOffset(0, 50), Parent = root })
		return
	end
	local item = ItemConfig.Items[id]
	local crate = CrateConfig.Crates[id]
	local top = 40
	-- plusieurs caisses : onglets
	if #list > 1 then
		local seg = UIKit.Segmented({
			Options = (function()
				local o = {}
				for _, cid in list do
					local c = CrateConfig.Crates[cid]
					table.insert(o, { value = cid, text = c.shortName or c.name }) -- nom court : 5 caisses et plus sur une ligne
				end
				return o
			end)(),
			Parent = root,
			Size = UDim2.new(1, 0, 0, 36),
			OnSelect = function(v)
				selected = v
				build(root)
			end,
		})
		seg.Frame.Position = UDim2.fromOffset(0, top)
		seg.Set(id)
		top += 46
	end
	-- scène : la caisse en 3D qui tourne
	local stage = UIKit.Panel({ Size = UDim2.new(0.46, 0, 1, -top), Position = UDim2.fromOffset(0, top), Color = Theme.Panel, Parent = root, Name = "Stage" })
	UIKit.Stroke(stage, Theme.Gold, 1.5, 0.45)
	local glow = Instance.new("Frame")
	glow.BackgroundColor3 = Theme.Gold
	glow.BorderSizePixel = 0
	glow.Position = UDim2.fromOffset(0, 0)
	glow.Size = UDim2.fromScale(1, 1)
	UIKit.Corner(glow)
	local gg = Instance.new("UIGradient")
	gg.Rotation = 90
	gg.Transparency = NumberSequence.new({ NumberSequenceKeypoint.new(0, 1), NumberSequenceKeypoint.new(0.55, 0.92), NumberSequenceKeypoint.new(1, 0.7) })
	gg.Parent = glow
	glow.Parent = stage
	local kanji = UIKit.Label({ Text = "箱", TextSize = 160, Font = Theme.FontBlack, Color = Theme.Accent, Align = Enum.TextXAlignment.Center, Size = UDim2.fromScale(1, 1), Parent = stage })
	kanji.TextTransparency = 0.88
	ViewportPreview.Make(stage, ViewportPreview.ItemModel(id), { view = "front", rotate = "always", speed = 28, zIndex = 2, zoom = 2.1 })
	-- infos et achat
	local info = Instance.new("Frame")
	info.Name = "Info"
	info.BackgroundTransparency = 1
	info.Position = UDim2.new(0.49, 0, 0, top)
	info.Size = UDim2.new(0.51, 0, 1, -top)
	info.Parent = root
	UIKit.Label({ Text = UIKit.Upper(crate.name), TextSize = 30, Font = Theme.FontBlack, Size = UDim2.new(1, 0, 0, 36), Parent = info })
	local accent = Instance.new("Frame")
	accent.BackgroundColor3 = Theme.Accent
	accent.BorderSizePixel = 0
	accent.Position = UDim2.fromOffset(0, 40)
	accent.Size = UDim2.fromOffset(64, 3)
	accent.Parent = info
	UIKit.Label({ Text = crate.description, TextSize = 15, Color = Theme.TextMuted, Wrap = true, Position = UDim2.fromOffset(0, 52), Size = UDim2.new(1, 0, 0, 40), Parent = info })
	-- aperçu des raretés contenues (pastilles)
	local chips = Instance.new("Frame")
	chips.BackgroundTransparency = 1
	chips.Position = UDim2.fromOffset(0, 98)
	chips.Size = UDim2.new(1, 0, 0, 22)
	chips.Parent = info
	UIKit.List(chips, 6, Enum.FillDirection.Horizontal)
	for i = #CrateConfig.Rarities, 1, -1 do
		local tier = CrateConfig.Rarities[i]
		if not (crate.pool[tier.id] and #crate.pool[tier.id] > 0) then
			continue
		end
		local b = InventoryController.RarityBadge(chips, tier.label)
		b.BackgroundColor3 = tier.color
		b.LayoutOrder = #CrateConfig.Rarities - i
		b.Position = UDim2.new()
	end
	priceLabel = UIKit.Label({ Text = `{item.price} pièces la caisse`, TextSize = 20, Font = Theme.FontBlack, Color = Theme.Gold, Position = UDim2.fromOffset(0, 134), Size = UDim2.new(1, 0, 0, 26), Parent = info })
	local row = Instance.new("Frame")
	row.BackgroundTransparency = 1
	row.Position = UDim2.fromOffset(0, 168)
	row.Size = UDim2.new(1, 0, 0, 52)
	row.Parent = info
	local layout = UIKit.List(row, 8, Enum.FillDirection.Horizontal)
	layout.HorizontalFlex = Enum.UIFlexAlignment.Fill
	for index, quantity in { 1, 5, 10 } do
		if quantity <= crate.maxPerPurchase then
			local b = UIKit.Button({
				Text = `×{quantity} · {item.price * quantity}`,
				Style = if index == 1 then "Primary" else "Secondary",
				TextSize = 16,
				Size = UDim2.new(0, 10, 1, 0),
				LayoutOrder = index,
				Parent = row,
				OnClick = function()
					buyCrate(id, quantity)
				end,
			})
			table.insert(buyButtons, { button = b, quantity = quantity })
		end
	end
	ownedLabel = UIKit.Label({ Text = "", TextSize = 13, Color = Theme.Success, Position = UDim2.fromOffset(0, 226), Size = UDim2.new(1, 0, 0, 18), Parent = info })
	local row2 = Instance.new("Frame")
	row2.Name = "Actions"
	row2.BackgroundTransparency = 1
	row2.Position = UDim2.fromOffset(0, 252)
	row2.Size = UDim2.new(1, 0, 0, 44)
	row2.Parent = info
	local l2 = UIKit.List(row2, 8, Enum.FillDirection.Horizontal)
	l2.HorizontalFlex = Enum.UIFlexAlignment.Fill
	UIKit.Button({ Name = "SkinsButton", Text = `Voir les {noun(crate, 2)}`, Style = "Secondary", TextSize = 15, Size = UDim2.new(0, 10, 1, 0), LayoutOrder = 1, Parent = row2, OnClick = function()
		showSkins(id)
	end })
	UIKit.Button({ Name = "OddsButton", Text = "Taux de drop", Style = "Ghost", TextSize = 15, Size = UDim2.new(0, 10, 1, 0), LayoutOrder = 2, Parent = row2, OnClick = function()
		showOdds(id)
	end })
	UIKit.Label({ Text = "Les cosmétiques ne changent jamais tes statistiques de combat.", TextSize = 12, Color = Theme.TextMuted, Position = UDim2.fromOffset(0, 306), Size = UDim2.new(1, 0, 0, 16), Parent = info })
	refresh()
end

function ShopController.Init() end

function ShopController.Start()
	if ReplicatedStorage:GetAttribute("KS_ServerRole") == "Match" then
		return
	end
	remotes = {
		BuyCrate = Net.Function("Progression", "BuyCrate"), -- CRATE-002
	}
	local p = MainMenuController.WaitForPage("Shop")
	page = p
	build(p)
	PlayerStateController.Changed:Connect(refresh)
end

-- Pour les tests
function ShopController.ShowSkins()
	if selected then
		showSkins(selected)
	end
end
function ShopController.ShowOdds()
	if selected then
		showOdds(selected)
	end
end

return ShopController
