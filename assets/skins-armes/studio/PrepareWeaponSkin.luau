--!strict
-- COS-004 · Rangement des skins d'armes importés (Import 3D de <ItemId>.fbx → Workspace), via le MCP Studio.
-- Sert aussi à l'arsenal (ARS-001, vagues de 16 armes) : la table COLORS reçoit chaque vague (assets/arsenal/vague*/_studio_colors.luau).
-- Traite tous les modèles « skin_* » trouvés dans Workspace (ou seulement ONLY si non vide). Dossiers de Colin seulement.
-- Constaté à l'import (Studio, 2026-12-06) :
--   * échelle ×100 (FBX en cm) → ScaleTo(0.01) ; l'arme fait alors la même taille que dans Blender (1 unité = 1 stud) ;
--   * le modèle arrive tourné de 180° autour de Y (lame vers +Z) : ce n'est PAS un miroir (gauche / droite justes) ;
--   * couleurs et matériaux perdus (tout en Plastic gris) → recolorés depuis les matériaux du FBX (table COLORS) ;
--   * rig : RootPart (os Root et enfants) + MeshParts skinnés + Motor6D / AnimationController / InitialPoses de l'importeur.
-- Effet :
--   * maillage « Handle » renommé « HandleMesh » ; nouvelle pièce invisible « Handle » au point de prise, orientée comme
--     la Handle de l'arme par défaut de la classe (Katana / Sarbacane : avant = -Z ; Shuriken : étoile dans le plan YZ ;
--     Éventail : lames vers +Z), PrimaryPart ;
--   * pièces ancrées, CanCollide / CanTouch / CanQuery false, Massless ; Motor6D, AnimationController, InitialPoses retirés ;
--   * matériaux « _Neon » (et émissifs forts) → Neon ; métal → Metal ; bois → Wood ; tissu / papier → Fabric ;
--   * attributs ItemId / ClassId ; rangé dans ReplicatedStorage/Assets/Cosmetics/<ItemId> (remplace l'ancien).

local ONLY: { string } = {} -- ex. { "skin_katana_oni" } ; vide = tous les skin_* de Workspace

local COLORS: { [string]: { [string]: { any } } } = {skin_katana_shirasaya={Blade={224,227,235,"M"},Handle={140,82,43,"W"},Root_bohi={64,66,77,"S"},Root_horn={20,15,13,"S"},Root_nacre={250,219,229,"S"},Root_silver={209,209,217,"M"}},skin_katana_oni={Blade={41,41,46,"M"},Handle={13,5,5,"F"},HornL_bone={219,204,173,"S"},HornL_iron={18,17,15,"M"},HornR_bone={219,204,173,"S"},HornR_iron={18,17,15,"M"},Root_bone={219,204,173,"S"},Root_diam={140,8,8,"S"},Root_eye={255,64,13,"N"},Root_iron={18,17,15,"M"},Root_vein={217,15,10,"N"}},skin_katana_homura={Blade={28,23,22,"S"},Embers_core={255,191,64,"N"},Flames_flame={255,84,10,"N"},Handle={77,10,5,"F"},Root_core={255,191,64,"N"},Root_gold={217,140,51,"M"},Root_hot={255,107,15,"N"},Shard1={28,23,22,"S"},Shard1_flame={255,84,10,"N"},Shard1_hot={255,107,15,"N"},Shard2={28,23,22,"S"},Shard2_flame={255,84,10,"N"},Shard2_hot={255,107,15,"N"},Shard3={28,23,22,"S"},Shard3_flame={255,84,10,"N"},Shard3_hot={255,107,15,"N"}},skin_katana_tenku={Blade={242,224,178,"M"},Core_crystal={115,191,255,"N"},Gem_crystal={115,191,255,"N"},Gem_gold={242,184,77,"M"},Halo_gold={242,184,77,"M"},Halo_star={255,247,217,"N"},Handle={235,235,242,"F"},OrbitA_moon={217,224,242,"M"},OrbitA_star={255,247,217,"N"},OrbitB_moon={217,224,242,"M"},OrbitB_star={255,247,217,"N"},Root_gold={242,184,77,"M"},Root_moon={217,224,242,"M"},Root_navy={13,18,51,"S"},Root_star={255,247,217,"N"}},skin_fan_tessen={Handle={8,6,6,"S"},Rib0_gold={229,173,71,"M"},Rib0_iron={46,46,51,"M"},Rib0_paper={237,227,204,"F"},Rib10_gold={229,173,71,"M"},Rib10_iron={46,46,51,"M"},Rib1_lacquer={8,6,6,"S"},Rib1_paper={237,227,204,"F"},Rib2_lacquer={8,6,6,"S"},Rib2_paper={237,227,204,"F"},Rib3_lacquer={8,6,6,"S"},Rib3_paper={237,227,204,"F"},Rib3_sun={191,15,13,"S"},Rib4_lacquer={8,6,6,"S"},Rib4_paper={237,227,204,"F"},Rib4_sun={191,15,13,"S"},Rib5_paper={237,227,204,"F"},Rib5_sun={191,15,13,"S"},Rib6_lacquer={8,6,6,"S"},Rib6_paper={237,227,204,"F"},Rib6_sun={191,15,13,"S"},Rib7_lacquer={8,6,6,"S"},Rib7_paper={237,227,204,"F"},Rib8_lacquer={8,6,6,"S"},Rib8_paper={237,227,204,"F"},Rib9_lacquer={8,6,6,"S"},Rib9_paper={237,227,204,"F"},Root_gold={229,173,71,"M"},Tassel_gold={229,173,71,"M"},Tassel_silk={153,13,15,"F"}},skin_fan_karasu={Feather0={20,22,26,"M"},Feather1={20,22,26,"M"},Feather2={20,22,26,"M"},Feather3={20,22,26,"M"},Feather4={20,22,26,"M"},Feather5={20,22,26,"M"},Feather6={20,22,26,"M"},Handle={31,13,10,"F"},Rib0_beak={26,26,28,"S"},Rib0_edge={140,145,158,"M"},Rib0_gold={217,158,56,"M"},Rib1_beak={26,26,28,"S"},Rib1_edge={140,145,158,"M"},Rib1_gold={217,158,56,"M"},Rib2_beak={26,26,28,"S"},Rib2_edge={140,145,158,"M"},Rib2_gold={217,158,56,"M"},Rib3_beak={26,26,28,"S"},Rib3_edge={140,145,158,"M"},Rib3_gold={217,158,56,"M"},Rib4_beak={26,26,28,"S"},Rib4_edge={140,145,158,"M"},Rib4_gold={217,158,56,"M"},Rib5_beak={26,26,28,"S"},Rib5_edge={140,145,158,"M"},Rib5_gold={217,158,56,"M"},Rib6_beak={26,26,28,"S"},Rib6_edge={140,145,158,"M"},Rib6_gold={217,158,56,"M"},Root_beak={26,26,28,"S"},Root_eye={229,178,26,"N"},Root_gold={217,158,56,"M"}},skin_fan_raijin={Bolts_bolt={140,191,255,"N"},Handle={26,26,46,"F"},Root_frame={31,26,23,"M"},Root_gold={229,178,64,"M"},Root_lacq={115,13,13,"S"},Tomoe_gold={229,178,64,"M"},Wheel_frame={31,26,23,"M"},Wheel_vane={191,199,217,"M"}},skin_fan_fujin={Eye_dark={8,10,15,"S"},Eye_eye={242,247,255,"S"},Eye_iris={51,229,255,"N"},HalfA_blade={209,235,242,"M"},HalfA_gold={235,191,89,"M"},HalfA_wind={140,255,235,"N"},HalfB_blade={209,235,242,"M"},HalfB_gold={235,191,89,"M"},HalfB_wind={140,255,235,"N"},Handle={38,166,140,"S"},RingA_gold={235,191,89,"M"},RingA_wind={140,255,235,"N"},RingB_gold={235,191,89,"M"},RingB_wind={140,255,235,"N"},Root_dark={8,10,15,"S"},Root_gold={235,191,89,"M"}},skin_blowgun_bambou={Dart_brass={217,166,77,"M"},Dart_fletch={242,235,217,"F"},Handle={199,158,77,"W"},Quiver_cord={140,20,20,"F"},Quiver_fletch={242,235,217,"F"},Quiver_node={153,115,46,"W"},Root_brass={217,166,77,"M"},Root_node={153,115,46,"W"},Root_rattan={13,8,5,"F"}},skin_blowgun_vipere={Dart_dark={10,18,10,"S"},Dart_venom={128,255,51,"N"},Handle={191,173,89,"S"},Head={31,77,31,"S"},HoodL_belly={191,173,89,"S"},HoodL_scale={31,77,31,"S"},HoodR_belly={191,173,89,"S"},HoodR_scale={31,77,31,"S"},Jaw_belly={191,173,89,"S"},Jaw_mouth={128,20,26,"S"},Jaw_venom={128,255,51,"N"},Root_dark={10,18,10,"S"},Root_eye={255,217,26,"N"},Root_fang={242,237,217,"S"},Tail_dark={10,18,10,"S"}},skin_blowgun_jade={Core_poison={115,255,89,"N"},Handle={235,184,77,"M"},Lotus_petal={217,242,224,"S"},Lotus_poison={115,255,89,"N"},Petal0_petal={217,242,224,"S"},Petal1_petal={217,242,224,"S"},Petal2_petal={217,242,224,"S"},Petal3_petal={217,242,224,"S"},Ring0_gold={235,184,77,"M"},Ring0_jade={31,153,107,"S"},Ring1_gold={235,184,77,"M"},Ring1_jade={31,153,107,"S"},Ring2_gold={235,184,77,"M"},Ring2_jade={31,153,107,"S"},Ring3_gold={235,184,77,"M"},Ring3_jade={31,153,107,"S"},Ring4_gold={235,184,77,"M"},Ring4_jade={31,153,107,"S"},Ring5_gold={235,184,77,"M"},Ring5_jade={31,153,107,"S"},Root_jadeD={13,82,56,"S"}},skin_blowgun_mukade={Handle={38,15,51,"F"},Head_eye={255,77,229,"N"},Head_gold={242,173,56,"M"},Head_shell={13,10,15,"S"},MandL_gold={242,173,56,"M"},MandR_gold={242,173,56,"M"},Root_leg={140,31,20,"S"},Root_venom={191,77,255,"N"},Seg0_gold={242,173,56,"M"},Seg0_leg={140,31,20,"S"},Seg0_shell={13,10,15,"S"},Seg0_venom={191,77,255,"N"},Seg1_gold={242,173,56,"M"},Seg1_leg={140,31,20,"S"},Seg1_shell={13,10,15,"S"},Seg1_venom={191,77,255,"N"},Seg2_gold={242,173,56,"M"},Seg2_leg={140,31,20,"S"},Seg2_shell={13,10,15,"S"},Seg2_venom={191,77,255,"N"},Seg3_gold={242,173,56,"M"},Seg3_leg={140,31,20,"S"},Seg3_shell={13,10,15,"S"},Seg3_venom={191,77,255,"N"},Seg4_gold={242,173,56,"M"},Seg4_leg={140,31,20,"S"},Seg4_shell={13,10,15,"S"},Seg4_venom={191,77,255,"N"},Seg5_gold={242,173,56,"M"},Seg5_leg={140,31,20,"S"},Seg5_shell={13,10,15,"S"},Seg5_venom={191,77,255,"N"},Seg6_gold={242,173,56,"M"},Seg6_leg={140,31,20,"S"},Seg6_shell={13,10,15,"S"},Seg6_venom={191,77,255,"N"},Seg7_gold={242,173,56,"M"},Seg7_leg={140,31,20,"S"},Seg7_shell={13,10,15,"S"},Seg7_venom={191,77,255,"N"},Seg8_gold={242,173,56,"M"},Seg8_leg={140,31,20,"S"},Seg8_shell={13,10,15,"S"},Seg8_venom={191,77,255,"N"}},skin_shuriken_hira={Handle={219,222,229,"M"},Ribbon_silk={26,31,89,"F"},Root_blued={31,41,77,"M"},Root_brass={217,166,77,"M"}},skin_shuriken_fuma={Blade0_edge={191,194,204,"M"},Blade0_iron={15,15,18,"M"},Blade0_steel={51,51,59,"M"},Blade1_edge={191,194,204,"M"},Blade1_iron={15,15,18,"M"},Blade1_steel={51,51,59,"M"},Blade2_edge={191,194,204,"M"},Blade2_iron={15,15,18,"M"},Blade2_steel={51,51,59,"M"},Blade3_edge={191,194,204,"M"},Blade3_iron={15,15,18,"M"},Blade3_steel={51,51,59,"M"},Handle={15,15,18,"M"},Root_edge={191,194,204,"M"},Root_seal={217,20,13,"N"},Root_wrap={77,13,13,"F"}},skin_shuriken_lotus={Core_core={255,115,191,"N"},Core_gold={242,191,77,"M"},Handle={38,26,31,"M"},LayerA_gold={242,191,77,"M"},LayerA_petal={242,191,209,"S"},LayerB_gold={242,191,77,"M"},LayerB_petal2={204,77,128,"S"}},skin_shuriken_eclipse={Corona_corona={242,184,77,"M"},Corona_obsidian={8,8,10,"S"},Halo_crys={153,128,255,"N"},Handle={0,0,0,"S"},Moon0_moon={191,204,242,"M"},Moon1_moon={191,204,242,"M"},Moon2_moon={191,204,242,"M"},Root_obsidian={8,8,10,"S"},Root_rim={255,217,128,"N"}},skin_blowgun_chene={Dart_dark={46,28,15,"S"},Dart_oak={143,97,51,"W"},Handle={143,97,51,"W"},Root_dark={46,28,15,"S"}},skin_blowgun_fer={Dart_iron={66,66,71,"M"},Dart_leather={71,38,20,"F"},Handle={66,66,71,"M"},Root_leather={71,38,20,"F"},Root_rivet={128,128,133,"M"}},skin_blowgun_pecheur={Dart_bamboo={184,153,82,"W"},Dart_white={242,242,235,"S"},Float_line={229,229,217,"F"},Float_red={204,31,26,"S"},Float_white={242,242,235,"S"},Handle={184,153,82,"W"},Root_cork={173,128,82,"W"},Root_line={229,229,217,"F"}},skin_blowgun_roseau={Dart_node={122,112,61,"W"},Dart_twine={153,128,89,"F"},Handle={168,158,97,"W"},Root_node={122,112,61,"W"},Root_twine={153,128,89,"F"}},skin_fan_gunbai={Cord_cord={217,184,77,"F"},Handle={128,84,46,"W"},Root_iron={36,36,38,"M"},Root_sun={191,26,20,"S"}},skin_fan_gunsen={Handle={46,46,51,"M"},Rib0_iron={46,46,51,"M"},Rib0_rivet={140,140,148,"M"},Rib1_iron={46,46,51,"M"},Rib1_rivet={140,140,148,"M"},Rib2_iron={46,46,51,"M"},Rib2_rivet={140,140,148,"M"},Rib3_iron={46,46,51,"M"},Rib3_rivet={140,140,148,"M"},Rib4_rivet={140,140,148,"M"},Rib5_iron={46,46,51,"M"},Rib5_rivet={140,140,148,"M"},Rib6_iron={46,46,51,"M"},Rib6_rivet={140,140,148,"M"},Rib7_iron={46,46,51,"M"},Rib7_rivet={140,140,148,"M"},Rib8_iron={46,46,51,"M"},Rib8_rivet={140,140,148,"M"},Root_rivet={140,140,148,"M"}},skin_fan_uchiwa={Handle={178,143,82,"W"},Root_rim={107,71,36,"F"},Root_straw={219,191,122,"F"}},skin_fan_washi={Handle={199,168,107,"W"},Rib0_bamboo={199,168,107,"W"},Rib0_paper={240,232,214,"F"},Rib1_bamboo={199,168,107,"W"},Rib1_paper={240,232,214,"F"},Rib2_bamboo={199,168,107,"W"},Rib2_paper={240,232,214,"F"},Rib3_bamboo={199,168,107,"W"},Rib3_ink={20,20,26,"F"},Rib4_paper={240,232,214,"F"},Rib5_bamboo={199,168,107,"W"},Rib5_paper={240,232,214,"F"},Rib6_bamboo={199,168,107,"W"},Rib6_paper={240,232,214,"F"},Rib7_bamboo={199,168,107,"W"},Root_horn={31,20,15,"S"}},skin_katana_bokken={Handle={184,140,87,"W"},Root_grain={153,110,64,"W"},Root_leather={51,26,13,"F"}},skin_katana_garnison={Blade={184,186,194,"M"},Handle={15,15,18,"F"},Root_diam={51,51,56,"F"},Root_iron={26,26,28,"M"}},skin_katana_naginata={Blade={178,181,189,"M"},Handle={92,51,26,"W"},Root_cord={140,26,20,"F"},Root_iron={31,31,33,"M"}},skin_katana_nodachi={Blade={173,176,184,"M"},Handle={82,56,36,"F"},Root_copper={184,107,64,"M"},Root_diam={46,31,20,"F"},Root_iron={36,33,31,"M"}},skin_shuriken_bo={Handle={61,61,66,"M"},Root_hemp={140,115,77,"F"},Tassel_cloth={115,15,13,"F"}},skin_shuriken_kunai={Handle={77,79,84,"M"},Root_cord={38,31,26,"F"},Root_edge={178,181,189,"M"}},skin_shuriken_senban={Handle={51,51,56,"M"},Root_edge={158,161,168,"M"},Root_hole={3,3,3,"S"}},skin_shuriken_tanto={Blade={168,171,178,"M"},Handle={82,51,31,"W"},Root_copper={178,107,64,"M"}}}

local MATERIAL = { M = Enum.Material.Metal, W = Enum.Material.Wood, F = Enum.Material.Fabric, N = Enum.Material.Neon, S = Enum.Material.SmoothPlastic }
local CLASS_OF = { katana = "Katana", fan = "Fan", blowgun = "Blowgun", shuriken = "Shuriken" }
-- orientation de la Handle par rapport au repère « avant = -Z, haut = +Y » de l'arme
local HANDLE_ROT: { [string]: CFrame } = {
	Katana = CFrame.identity,
	Blowgun = CFrame.identity,
	Shuriken = CFrame.Angles(0, 0, math.rad(90)),
	Fan = CFrame.Angles(0, math.rad(180), 0),
}

local cosmetics = game:GetService("ReplicatedStorage"):WaitForChild("Assets"):WaitForChild("Cosmetics")
local report = {}

local function prepare(m: Model)
	local itemId = m.Name
	local classId = CLASS_OF[string.match(itemId, "^skin_(%a+)_") or ""]
	assert(classId, "classe inconnue pour " .. itemId)
	local root = m:FindFirstChild("RootPart")
	assert(root and root:IsA("BasePart"), "RootPart absente dans " .. itemId)
	if m:GetScale() > 0.5 then
		m:ScaleTo(m:GetScale() * 0.01)
	end
	for _, d in m:GetDescendants() do
		if d:IsA("Motor6D") or d:IsA("AnimationController") or (d:IsA("Folder") and d.Name == "InitialPoses") then
			d:Destroy()
		end
	end
	local mesh = m:FindFirstChild("Handle")
	if mesh and mesh:IsA("MeshPart") then
		mesh.Name = "HandleMesh"
	end
	local old = m:FindFirstChild("Handle")
	if old then
		old:Destroy()
	end
	-- repère de l'arme : RootPart tourné de 180° (l'importeur livre la lame vers +Z)
	local frame = root.CFrame * CFrame.Angles(0, math.rad(180), 0)
	local handle = Instance.new("Part")
	handle.Name = "Handle"
	handle.Size = Vector3.new(0.1, 0.1, 0.1)
	handle.Transparency = 1
	handle.CFrame = frame * HANDLE_ROT[classId]
	handle.Parent = m
	m.PrimaryPart = handle
	m:PivotTo(CFrame.new(0, -50, 0))

	local colors = COLORS[itemId] or {}
	local parts, neon, missing = 0, 0, {}
	for _, d in m:GetDescendants() do
		if d:IsA("BasePart") then
			parts += 1
			d.Anchored = true
			d.CanCollide = false
			d.CanTouch = false
			d.CanQuery = false
			d.Massless = true
			d.CastShadow = d.Transparency < 1
			local key = if d.Name == "HandleMesh" then "Handle" else d.Name
			local c = colors[key]
			if c then
				d.Color = Color3.fromRGB(c[1], c[2], c[3])
				d.Material = MATERIAL[c[4]] or Enum.Material.SmoothPlastic
				if c[4] == "N" then
					neon += 1
				end
			elseif d:IsA("MeshPart") then
				table.insert(missing, d.Name)
			end
		end
	end
	m:SetAttribute("ItemId", itemId)
	m:SetAttribute("ClassId", classId)
	local prev = cosmetics:FindFirstChild(itemId)
	if prev then
		prev:Destroy()
	end
	m.Parent = cosmetics

	-- contrôle : boîte dans le repère de la Handle (à comparer avec _Default<Classe>)
	local mn, mx = Vector3.one * 1e9, -Vector3.one * 1e9
	local bones = 0
	for _, d in m:GetDescendants() do
		if d:IsA("BasePart") and d.Transparency < 1 then
			local rel = handle.CFrame:ToObjectSpace(d.CFrame)
			for _, sx in { -1, 1 } do
				for _, sy in { -1, 1 } do
					for _, sz in { -1, 1 } do
						local p = rel * (d.Size / 2 * Vector3.new(sx, sy, sz))
						mn = mn:Min(p)
						mx = mx:Max(p)
					end
				end
			end
		elseif d:IsA("Bone") then
			bones += 1
		end
	end
	table.insert(report, string.format("%s [%s] %d pièces, %d os, %d Neon, boîte min %s max %s%s", itemId, classId, parts, bones, neon,
		tostring(Vector3.new(math.round(mn.X * 100) / 100, math.round(mn.Y * 100) / 100, math.round(mn.Z * 100) / 100)),
		tostring(Vector3.new(math.round(mx.X * 100) / 100, math.round(mx.Y * 100) / 100, math.round(mx.Z * 100) / 100)),
		if #missing > 0 then " · SANS COULEUR : " .. table.concat(missing, ",") else ""))
end

local list = {}
for _, child in workspace:GetChildren() do
	if child:IsA("Model") and string.sub(child.Name, 1, 5) == "skin_" and (#ONLY == 0 or table.find(ONLY, child.Name)) then
		table.insert(list, child)
	end
end
for _, m in list do
	local ok, err = pcall(prepare, m)
	if not ok then
		table.insert(report, "ERREUR " .. m.Name .. " : " .. tostring(err))
	end
	task.wait()
end
print("[COS-004] " .. table.concat(report, "\n[COS-004] "))
return table.concat(report, "\n")
