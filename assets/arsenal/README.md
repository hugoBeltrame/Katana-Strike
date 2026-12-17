# Arsenal (ARSENAL-001, D-068)

96 armes cosmétiques : 4 par rareté (Commun, Rare, Épique, Légendaire, Mythique, Divin) × 4 classes (Samouraï = Katana,
Ninja = Shuriken, Éventail = Fan, Sarbacane = Blowgun). Livrées par vagues de 16. Divin : Robux uniquement, jamais en caisse.

## Rangement
```
assets/arsenal/
├── blender/arsenal_lib.py      briques (lame, étoile, baleines, tube, tressage...) + export FBX / manifeste
├── blender/build_arsenal.py    construit et exporte (filtre par rareté / classe / ItemId)
├── blender/weapons_<classe>.py une fonction par arme, regroupées par rareté
├── export/<ItemId>.fbx/.json   modèle + manifeste (pièces : centre, taille, couleur, matière, repère Roblox)
├── export/asset_ids.json       ID des assets Model envoyés par Open Cloud (compte de Colin)
├── studio/WeaponImporter.luau  -> ServerStorage/MapTools/WeaponImporter
├── tools/register.py           caisses (crate_config.json) + bloc ItemConfig
└── luau/ItemConfig_arsenal.luau bloc posé dans ItemConfig.Items (repères ARSENAL-001 début / fin)
```

## Conventions (Blender, 1 unité = 1 stud)
Origine = point de prise, avant = +Y, haut = +Z. Katana : tranchant vers -Z, poignée y ∈ [-0.55, 0.55], lame jusqu'à
y ≈ 3.8. Ninja : à plat (plan XY), rayon ≤ 0.8 ; armes allongées `long=True` (Handle tournée de 180° en main). Éventail :
rivet à l'origine, ouvert à plat vers +Y. Sarbacane : main arrière à l'origine, tube jusqu'à y ≈ 3.1.
Rester dans ces gabarits : la hitbox du jeu ne dépend pas du modèle. Une matière = une MeshPart ; `Grip` = poignée.
Matière `Neon` = pièce lumineuse. Ne jamais donner à une pièce le nom d'une autre (piège de l'importeur, voir COS-004).

## Refaire une vague
```
/Applications/Blender.app/Contents/MacOS/Blender -b --python assets/arsenal/blender/build_arsenal.py -- $PWD/assets/arsenal/export Rare
# envoi Open Cloud de chaque FBX (assetType Model) -> asset_ids.json
# Studio : InsertService:LoadAsset(id) puis require(ServerStorage.MapTools.WeaponImporter)(modele, manifesteJson)
python3 assets/arsenal/tools/register.py
cd assets/caisses && python3 tools/calibrate.py && python3 tools/simulate.py && python3 tools/gen_luau.py
# Studio : CrateConfig = luau/CrateConfig.luau ; bloc ItemConfig = assets/arsenal/luau/ItemConfig_arsenal.luau
```
Test d'une arme en Studio : Script temporaire (serveur) qui appelle `InventoryService.Grant` puis `Equip`.
