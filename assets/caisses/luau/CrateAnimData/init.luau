--!strict
-- FICHIER GÉNÉRÉ par assets/caisses/blender/crate_export.py depuis ks_caisses.blend (Blender). Ne pas modifier à la main.
-- ReplicatedStorage/Assets/VFX/CrateReveal/CrateAnimData (Colin). Une rareté par ModuleScript enfant.
local data = {
	version = 1,
	fps = 30,
	revealSize = 2.6,
	rest = {
		Body = {0.0,0.775,0.0,-0.7071,0.0,0.0,0.7071},
		Inner = {0.0,0.81,0.0,-0.7071,0.0,0.0,0.7071},
		Trim = {0.0,0.775,0.0,-0.7071,0.0,0.0,0.7071},
		Legs = {0.0,0.075,0.0,-0.7071,0.0,0.0,0.7071},
		Lid = {0.0,1.585,0.0,-0.7071,0.0,0.0,0.7071},
		LidTrim = {0.0,1.652,0.0,-0.7071,0.0,0.0,0.7071},
		Lock = {0.0,1.291,0.885,-0.7071,0.0,0.0,0.7071},
		SealTop = {0.62,1.516,0.609,-0.7071,0.0,0.0,0.7071},
		SealBottom = {0.62,1.07,0.835,-0.7071,0.0,0.0,0.7071},
		Glow = {0.0,1.15,0.0,-0.7071,0.0,0.0,0.7071},
		Core = {0.0,0.0,0.0,-0.7071,0.0,0.0,0.7071},
		Ring = {0.0,0.0,0.0,-0.7071,0.0,0.0,0.7071},
		Rays = {0.0,0.0,0.0,-0.7071,0.0,0.0,0.7071},
		Stage = {0.0,-0.06,0.0,-0.7071,0.0,0.0,0.7071},
		StageRing = {0.0,0.0,0.0,-0.7071,0.0,0.0,0.7071},
	},
	parents = {
		Body = "CrateRoot",
		Inner = "CrateRoot",
		Trim = "CrateRoot",
		Legs = "CrateRoot",
		Lid = "CrateRoot",
		LidTrim = "CrateRoot",
		Lock = "CrateRoot",
		SealTop = "CrateRoot",
		SealBottom = "CrateRoot",
		Glow = "CrateRoot",
		Core = nil,
		Ring = nil,
		Rays = nil,
		Stage = nil,
		StageRing = nil,
	},
	looks = {
		Body = {
			rgb = {70,14,18},
			material = "SmoothPlastic",
			fx = false,
			material_name = "Laque",
		},
		Inner = {
			rgb = {110,14,22},
			material = "Fabric",
			fx = false,
			material_name = "Velours",
		},
		Trim = {
			rgb = {232,182,86},
			material = "Metal",
			fx = false,
			material_name = "Or",
		},
		Legs = {
			rgb = {48,30,22},
			material = "Wood",
			fx = false,
			material_name = "BoisSombre",
		},
		Lid = {
			rgb = {70,14,18},
			material = "SmoothPlastic",
			fx = false,
			material_name = "Laque",
		},
		LidTrim = {
			rgb = {232,182,86},
			material = "Metal",
			fx = false,
			material_name = "Or",
		},
		Lock = {
			rgb = {232,182,86},
			material = "Metal",
			fx = false,
			material_name = "Or",
		},
		SealTop = {
			rgb = {240,228,200},
			material = "Fabric",
			fx = false,
			material_name = "Washi",
		},
		SealBottom = {
			rgb = {240,228,200},
			material = "Fabric",
			fx = false,
			material_name = "Washi",
		},
		Glow = {
			rgb = {255,255,255},
			material = "Neon",
			fx = true,
			material_name = "Lumiere_Neon",
		},
		Core = {
			rgb = {255,255,255},
			material = "Neon",
			fx = true,
			material_name = "Noyau_Neon",
		},
		Ring = {
			rgb = {255,255,255},
			material = "Neon",
			fx = true,
			material_name = "Lumiere_Neon",
		},
		Rays = {
			rgb = {255,255,255},
			material = "Neon",
			fx = true,
			material_name = "Rayons_Neon",
		},
		Stage = {
			rgb = {30,30,36},
			material = "Slate",
			fx = false,
			material_name = "PierreScene",
		},
		StageRing = {
			rgb = {232,182,86},
			material = "Metal",
			fx = false,
			material_name = "Or",
		},
	},
	tierColors = {
		Rare = {110,170,235},
		Epique = {170,90,235},
		Legendaire = {245,180,50},
		Mythique = {235,50,70},
	},
}
local clips = {}
for _, child in script:GetChildren() do
	if child:IsA("ModuleScript") then
		clips[child.Name] = require(child) :: any
	end
end
data.clips = clips
return data :: any
