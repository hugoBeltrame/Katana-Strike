-- Bloc ajouté dans StarterPlayer/StarterPlayerScripts/Combat/SkinFxController (après la table FX), ARSENAL-001.
-- Copie de référence pour GitHub (les scripts vivent dans Studio). Original : ServerStorage/_Backup_ARSENAL/SkinFxController.
-- ARSENAL-001 (D-068, IA de Colin) : les armes de l'arsenal (attribut Arsenal sur le modèle de Assets/Cosmetics) sans entrée
-- ci-dessus reçoivent une aura selon leur rareté (Épique et au-dessus), aux couleurs de leurs pièces Neon. Divin : plus dense,
-- plus lumineux, blanc nacré et or (D-048). Calculé une fois par skin, à la première demande (FX[skin]).
local RARITY_FX: { [string]: { rate: number, size: number, life: number, light: number, burst: number, rise: number } } = {
	Epique = { rate = 7, size = 0.15, life = 0.8, light = 0.7, burst = 16, rise = 0.4 },
	Legendaire = { rate = 13, size = 0.19, life = 1.0, light = 0.9, burst = 24, rise = 0.6 },
	Mythique = { rate = 20, size = 0.22, life = 1.1, light = 1, burst = 32, rise = 0.8 },
	Divin = { rate = 30, size = 0.26, life = 1.4, light = 1, burst = 46, rise = 1.2 },
}
local function arsenalFx(skin: string): Fx?
	local assets = ReplicatedStorage:FindFirstChild("Assets")
	local cosmetics = assets and assets:FindFirstChild("Cosmetics")
	local model = cosmetics and cosmetics:FindFirstChild(skin)
	if not model or model:GetAttribute("Arsenal") ~= true then
		return nil
	end
	local p = RARITY_FX[tostring(model:GetAttribute("Rarity"))]
	if not p then
		return nil
	end
	local colors: { Color3 } = {}
	if model:GetAttribute("Rarity") == "Divin" then
		colors = { C(255, 248, 225), C(246, 210, 120) }
	else
		for _, d in model:GetDescendants() do
			if d:IsA("BasePart") and d.Material == Enum.Material.Neon and #colors < 2 then
				table.insert(colors, d.Color)
			end
		end
		if #colors == 0 then
			colors = { C(255, 255, 255) }
		end
	end
	return { tex = TEX.Spark, colors = colors, rate = p.rate, size = p.size, life = p.life, speed = 0.4, rise = p.rise, light = p.light, burst = p.burst }
end
setmetatable(FX :: any, {
	__index = function(t: any, skin: any)
		if typeof(skin) ~= "string" then
			return nil
		end
		local fx = arsenalFx(skin)
		if fx then
			rawset(t, skin, fx)
		end
		return fx
	end,
})
