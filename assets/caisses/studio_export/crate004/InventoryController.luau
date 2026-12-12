--!strict
-- InventoryController : page « Inventaire » : objets possédés par catégorie, équiper / retirer.
-- Propriétaire : Hugo · Tâche : UI-008 · Le serveur valide tout (Remotes/Progression/Equip, Unequip).
-- API : InventoryController.ItemCard(parent, itemId, order) -> Frame, InventoryController.Categories,
--       InventoryController.RarityColor(rarity) -> Color3, InventoryController.RarityBadge(parent, rarity) -> Frame
-- CRATE-002 : section « Caisses » (quantité + bouton Ouvrir -> Remotes/Progression/OpenCrate puis Assets/VFX/CrateReveal).
-- D-040 (IA de Hugo) : chaque skin est montré avec son vrai modèle 3D (ViewportPreview) et un badge de rareté ; l'arme de
-- base de chaque classe est toujours là en premier (« Arme de base ») : l'équiper = retirer le skin de l'emplacement.

local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Shared = ReplicatedStorage:WaitForChild("Shared")
local Net = require(Shared:WaitForChild("Util"):WaitForChild("Net"))
local ItemConfig = require(Shared:WaitForChild("Config"):WaitForChild("ItemConfig"))
local UIKit = require(script.Parent.UIKit)
local ViewportPreview = require(script.Parent.ViewportPreview)
local MainMenuController = require(script.Parent.MainMenuController)
local PlayerStateController = require(script.Parent.PlayerStateController)
local NotificationController = require(script.Parent.NotificationController)
local Theme = UIKit.Theme

local InventoryController = { Priority = 70 }

-- classId = arme de base de la catégorie (modèle Assets/Cosmetics/_Default<classId>)
InventoryController.Categories = {
	{ type = "KatanaSkin", name = "KATANA", classId = "Katana", baseName = "Katana d'origine" },
	{ type = "ShurikenSkin", name = "SHURIKEN", classId = "Shuriken", baseName = "Shuriken d'origine" },
	{ type = "FanSkin", name = "ÉVENTAIL", classId = "Fan", baseName = "Éventail d'origine" }, -- D-036
	{ type = "BlowgunSkin", name = "SARBACANE", classId = "Blowgun", baseName = "Sarbacane d'origine" }, -- D-036
	{ type = "Effect", name = "EFFETS" },
	{ type = "Title", name = "TITRES" },
}

local RARITY_COLORS: { [string]: Color3 } = {
	Commun = Color3.fromRGB(150, 156, 172),
	Base = Color3.fromRGB(150, 156, 172),
	Rare = Color3.fromRGB(95, 160, 255),
	["Épique"] = Color3.fromRGB(180, 110, 240),
	Epique = Color3.fromRGB(180, 110, 240),
	["Légendaire"] = Color3.fromRGB(242, 193, 78),
	Legendaire = Color3.fromRGB(242, 193, 78),
	Mythique = Color3.fromRGB(230, 60, 70), -- D-036
}
local RARITY_RANK: { [string]: number } = { Commun = 1, Rare = 2, ["Épique"] = 3, ["Légendaire"] = 4, Mythique = 5 }

function InventoryController.RarityColor(rarity: string?): Color3
	return RARITY_COLORS[rarity or "Commun"] or Theme.TextMuted
end

-- Pastille de rareté (texte en majuscules sur fond de la couleur de rareté)
function InventoryController.RarityBadge(parent: Instance, rarity: string, position: UDim2?): Frame
	local color = InventoryController.RarityColor(rarity)
	local badge = Instance.new("Frame")
	badge.Name = "Rarity"
	badge.BackgroundColor3 = color
	badge.BackgroundTransparency = 0.15
	badge.BorderSizePixel = 0
	badge.AutomaticSize = Enum.AutomaticSize.X
	badge.Size = UDim2.fromOffset(0, 18)
	badge.Position = position or UDim2.fromOffset(8, 8)
	badge.ZIndex = 4
	UIKit.Corner(badge, UDim.new(0, 4))
	UIKit.Padding(badge, 0, 7)
	local label = UIKit.Label({ Text = UIKit.Upper(rarity), TextSize = 11, Font = Theme.FontBlack, Color = Color3.fromRGB(14, 12, 14), Size = UDim2.fromScale(0, 1), Parent = badge })
	label.AutomaticSize = Enum.AutomaticSize.X
	label.ZIndex = 5
	badge.Parent = parent
	return badge
end

local CARD = Vector2.new(200, 196)

-- Carte d'objet : aperçu 3D (ou kanji pour effets / titres), cadre et halo de la couleur de rareté, nom, badge.
-- opts : { name = texte, rarity = texte, model = Instance (sinon modèle de l'objet), owned = false (grisée) }
function InventoryController.ItemCard(parent: Instance, itemId: string, order: number, opts: { [string]: any }?): Frame
	local o = opts or {}
	local item = ItemConfig.Items[itemId]
	local rarity = o.rarity or (item and item.rarity) or "Commun"
	local color = InventoryController.RarityColor(rarity)
	local card = UIKit.Panel({ Size = UDim2.fromOffset(CARD.X, CARD.Y), Color = Theme.PanelLight, LayoutOrder = order, Parent = parent, Name = itemId })
	local stroke = card:FindFirstChildOfClass("UIStroke")
	if stroke then
		stroke.Color = color
		stroke.Transparency = 0.25
		stroke.Thickness = 2
	end
	-- zone d'aperçu : dégradé de la couleur de rareté vers le fond
	local stage = Instance.new("Frame")
	stage.Name = "Stage"
	stage.BackgroundColor3 = color
	stage.BorderSizePixel = 0
	stage.Position = UDim2.fromOffset(6, 6)
	stage.Size = UDim2.new(1, -12, 0, 112)
	UIKit.Corner(stage, UDim.new(0, 5))
	local g = Instance.new("UIGradient")
	g.Rotation = 90
	g.Transparency = NumberSequence.new({ NumberSequenceKeypoint.new(0, 0.92), NumberSequenceKeypoint.new(1, 0.55) })
	g.Parent = stage
	stage.Parent = card
	local model = o.model or ViewportPreview.ItemModel(itemId)
	if model then
		ViewportPreview.Make(stage, model, { zIndex = 2, zoom = 1.05 })
	else
		local kanji = if item and item.type == "Title" then "称" elseif item and item.type == "Effect" then "彩" else "?"
		local k = UIKit.Label({ Text = kanji, TextSize = 54, Font = Theme.FontBlack, Color = color, Align = Enum.TextXAlignment.Center, Size = UDim2.fromScale(1, 1), Parent = stage })
		k.TextTransparency = 0.15
	end
	InventoryController.RarityBadge(card, rarity)
	UIKit.Label({ Text = o.name or (if item then item.name else itemId), TextSize = 14, Font = Theme.FontBold, Position = UDim2.fromOffset(10, 122), Size = UDim2.new(1, -20, 0, 18), Parent = card })
	if o.owned == false then
		local veil = Instance.new("Frame")
		veil.BackgroundColor3 = Color3.new(0, 0, 0)
		veil.BackgroundTransparency = 0.55
		veil.Size = UDim2.fromScale(1, 1)
		veil.ZIndex = 3
		UIKit.Corner(veil)
		veil.Parent = stage
	end
	return card
end

local function grid(parent: Instance, order: number): Frame
	local frame = Instance.new("Frame")
	frame.BackgroundTransparency = 1
	frame.Size = UDim2.new(1, 0, 0, 0)
	frame.AutomaticSize = Enum.AutomaticSize.Y
	frame.LayoutOrder = order
	frame.Parent = parent
	local layout = Instance.new("UIGridLayout")
	layout.CellSize = UDim2.fromOffset(CARD.X, CARD.Y)
	layout.CellPadding = UDim2.fromOffset(12, 12)
	layout.SortOrder = Enum.SortOrder.LayoutOrder
	layout.Parent = frame
	return frame
end

local function sectionTitle(list: Instance, text: string, order: number, sub: string?)
	local row = Instance.new("Frame")
	row.BackgroundTransparency = 1
	row.Size = UDim2.new(1, 0, 0, 28)
	row.LayoutOrder = order
	row.Parent = list
	local bar = Instance.new("Frame")
	bar.BackgroundColor3 = Theme.Accent
	bar.BorderSizePixel = 0
	bar.Size = UDim2.fromOffset(4, 18)
	bar.Position = UDim2.fromOffset(0, 5)
	bar.Parent = row
	UIKit.Label({ Text = text, TextSize = 16, Font = Theme.FontBlack, Position = UDim2.fromOffset(12, 3), Size = UDim2.new(0.5, 0, 0, 22), Parent = row })
	if sub then
		UIKit.Label({ Text = sub, TextSize = 12, Color = Theme.TextMuted, Align = Enum.TextXAlignment.Right, Position = UDim2.new(0.5, 0, 0, 6), Size = UDim2.new(0.5, -18, 0, 18), Parent = row })
	end
end

local content: ScrollingFrame? = nil
local remotes: any = nil

-- CRATE-002 : ouverture d'une caisse. Le résultat est déjà enregistré par le serveur quand l'animation démarre.
local opening = false
-- CRATE-004 : arme équipée pour la classe actuelle (sur laquelle CrateReveal montre un effet obtenu) ;
-- arme de base de la classe (Assets/Cosmetics/_Default<Classe>) si aucun skin n'est équipé
local CLASS_SLOT = { Katana = "katanaSkin", Shuriken = "shurikenSkin", Fan = "fanSkin", Blowgun = "blowgunSkin" }
local function equippedWeaponId(): string?
	local profile = PlayerStateController.Get()
	local character = game:GetService("Players").LocalPlayer.Character
	local classId = (character and character:GetAttribute("ClassId")) or (profile and profile.lastClassId) or "Katana"
	local slot = CLASS_SLOT[classId :: string]
	local equipped = profile and profile.inventory and profile.inventory.equipped or {}
	local skin = slot and equipped[slot]
	if type(skin) == "string" and skin ~= "" then
		return skin
	end
	return "_Default" .. tostring(classId)
end
local function openCrate(crateId: string)
	if opening then
		return
	end
	opening = true
	local ok, response = pcall(function()
		return remotes.OpenCrate:InvokeServer(crateId)
	end)
	if ok and type(response) == "table" and response.ok and type(response.result) == "table" then
		local result = response.result
		local item = ItemConfig.Items[result.itemId]
		local name = if item then item.name else result.itemId
		local played, err = pcall(function()
			local CrateReveal = require(ReplicatedStorage:WaitForChild("Assets"):WaitForChild("VFX"):WaitForChild("CrateReveal")) :: any
			local handle = CrateReveal.Play({
				itemId = result.itemId,
				rarity = result.rarity,
				crateId = result.crateId,
				displayName = name,
				duplicateText = if result.duplicate then `Déjà possédé : +{result.refund} pièces` else nil,
				weaponItemId = equippedWeaponId(), -- CRATE-004 : effet montré sur l'arme équipée
			})
			handle.Finished:Wait()
		end)
		if not played then
			warn("InventoryController : animation de caisse impossible :", err)
		end
		NotificationController.Show(if result.duplicate then `{name} (déjà possédé) : +{result.refund} pièces` else `{name} ajouté à ton inventaire !`, "Success")
	else
		NotificationController.Show(if ok and type(response) == "table" and response.reason then response.reason else "Ouverture impossible.")
	end
	opening = false
end
InventoryController.OpenCrate = openCrate

local function crateSection(list: Instance, crates: { [string]: number }, order: number): number
	local ids = {}
	for crateId, count in crates do
		if type(count) == "number" and count > 0 and ItemConfig.Items[crateId] then
			table.insert(ids, crateId)
		end
	end
	if #ids == 0 then
		return order
	end
	table.sort(ids)
	order += 1
	sectionTitle(list, "CAISSES À OUVRIR", order)
	order += 1
	local g = grid(list, order)
	for index, crateId in ids do
		local item = ItemConfig.Items[crateId]
		local card = UIKit.Panel({ Size = UDim2.fromOffset(CARD.X, CARD.Y), Color = Theme.PanelLight, LayoutOrder = index, Parent = g, Name = crateId })
		UIKit.Stroke(card, Theme.Gold, 2, 0.3)
		local stage = Instance.new("Frame")
		stage.BackgroundTransparency = 1
		stage.Position = UDim2.fromOffset(6, 4)
		stage.Size = UDim2.new(1, -12, 0, 98)
		stage.Parent = card
		ViewportPreview.Make(stage, ViewportPreview.ItemModel(crateId), { view = "front", rotate = "hover", speed = 60, zoom = 2 })
		UIKit.Label({ Text = item.name, TextSize = 14, Font = Theme.FontBold, Position = UDim2.fromOffset(10, 104), Size = UDim2.new(1, -70, 0, 18), Parent = card })
		UIKit.Label({ Text = `×{crates[crateId]}`, TextSize = 16, Font = Theme.FontBlack, Color = Theme.Gold, Align = Enum.TextXAlignment.Right, Position = UDim2.new(1, -62, 0, 103), Size = UDim2.fromOffset(52, 20), Parent = card })
		local button: any = nil
		button = UIKit.Button({
			Text = "Ouvrir",
			Style = "Primary",
			TextSize = 14,
			Size = UDim2.new(1, -20, 0, 34),
			Position = UDim2.new(0, 10, 1, -44),
			Parent = card,
			OnClick = function()
				if button then
					button:SetEnabled(false) -- désactivé pendant l'appel (le serveur a aussi un verrou)
				end
				openCrate(crateId)
				if button and button.Instance.Parent then
					button:SetEnabled(true)
				end
			end,
		})
	end
	return order
end

local function equipButton(card: Frame, isEquipped: boolean, onClick: () -> ())
	local b = UIKit.Button({
		Text = if isEquipped then "Équipé" else "Équiper",
		Style = if isEquipped then "Primary" else "Secondary",
		TextSize = 13,
		Size = UDim2.new(1, -20, 0, 32),
		Position = UDim2.new(0, 10, 1, -42),
		Parent = card,
		OnClick = onClick,
	})
	if isEquipped then
		b:SetEnabled(false)
		b.Instance.BackgroundColor3 = Theme.AccentDark
		b.Instance.TextColor3 = Theme.Text
	end
end

local function render()
	local list = content
	if not list then
		return
	end
	UIKit.Clear(list)
	local profile = PlayerStateController.Get()
	if not profile or not profile.inventory then
		return
	end
	local owned = profile.inventory.owned or {}
	local equipped = profile.inventory.equipped or {}
	local order = 0
	order = crateSection(list, profile.inventory.crates or {}, order) -- CRATE-002
	for _, category in InventoryController.Categories do
		local ids = {}
		for itemId in owned do
			local item = ItemConfig.Items[itemId]
			if item and item.type == category.type then
				table.insert(ids, itemId)
			end
		end
		-- tri : rareté décroissante puis nom
		table.sort(ids, function(a, b)
			local ia, ib = ItemConfig.Items[a], ItemConfig.Items[b]
			local ra, rb = RARITY_RANK[ia.rarity] or 0, RARITY_RANK[ib.rarity] or 0
			if ra ~= rb then
				return ra > rb
			end
			return ia.name < ib.name
		end)
		local slot = ItemConfig.Slots[category.type]
		if #ids == 0 and not category.classId then
			continue -- effets / titres : section cachée si vide
		end
		order += 1
		sectionTitle(list, category.name, order, `{#ids} skin{if #ids > 1 then "s" else ""} débloqué{if #ids > 1 then "s" else ""}`)
		order += 1
		local g = grid(list, order)
		local index = 0
		-- D-040 : arme de base, toujours disponible
		if category.classId then
			index += 1
			local isBase = equipped[slot] == nil
			local card = InventoryController.ItemCard(g, "_base_" .. category.classId, index, {
				name = category.baseName,
				rarity = "Base",
				model = ViewportPreview.DefaultModel(category.classId),
			})
			equipButton(card, isBase, function()
				remotes.Unequip:FireServer(slot)
			end)
		end
		for _, itemId in ids do
			index += 1
			local card = InventoryController.ItemCard(g, itemId, index)
			local isEquipped = equipped[slot] == itemId
			equipButton(card, isEquipped, function()
				remotes.Equip:FireServer(itemId)
			end)
		end
	end
end

function InventoryController.Init() end

function InventoryController.Start()
	if ReplicatedStorage:GetAttribute("KS_ServerRole") == "Match" then
		return
	end
	remotes = {
		Equip = Net.Event("Progression", "Equip"),
		Unequip = Net.Event("Progression", "Unequip"),
		OpenCrate = Net.Function("Progression", "OpenCrate"), -- CRATE-002
	}
	local page = MainMenuController.WaitForPage("Inventory")
	UIKit.Label({ Text = "Choisis l'apparence de chaque arme. L'arme de base reste toujours disponible.", TextSize = 15, Color = Theme.TextMuted, Size = UDim2.new(1, 0, 0, 36), Parent = page }) -- D-033 : le titre est dans l'en-tête du menu
	UIKit.Label({ Text = "Les skins s'obtiennent dans les caisses de la boutique. Ils ne changent jamais tes statistiques de combat.", TextSize = 13, Color = Theme.TextMuted, Position = UDim2.fromOffset(0, 38), Parent = page })
	content = UIKit.ScrollList({ Size = UDim2.new(1, 0, 1, -70), Position = UDim2.fromOffset(0, 66), Parent = page, Spacing = 10 })
	render()
	PlayerStateController.Changed:Connect(render)
end

return InventoryController
