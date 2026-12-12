# Arsenal (ARS-001, D-050)

96 armes cosmétiques : 4 classes × 6 raretés × 4 armes, livrées vague par vague (une rareté = 16 armes).
Cosmétique seulement : aucune valeur de combat ne change. Divin = Robux seulement (399 R$), jamais en caisse.

```
assets/arsenal/
├── <Classe>/<n_Rareté>/<ItemId>/      Katana | Eventail | Sarbacane | Ninja_Shuriken ; 1_Commun … 6_Divin
│     ├── <ItemId>.fbx                  modèle (rig + maillages, pose de repos) : le seul fichier à importer (Import 3D)
│     ├── <ItemId>_<Anim>.fbx           Equip, Idle, Attack, Inspect (source des JSON, pas à importer)
│     └── apercu.jpg
├── vagueN_<rareté>/
│     ├── skins_meta.json / .csv, WeaponSkinsStock.luau, _table.md   métadonnées
│     ├── ks_arsenal_<rareté>.blend                                  source Blender (rangée Classe > Rareté > Arme)
│     ├── _studio_colors.luau                                        couleurs + matières (déjà fusionnées dans PrepareWeaponSkin)
│     ├── _studio_anims/<ItemId>.json                                poses par os pour BuildWeaponSkinAnims
│     └── planche_vagueN_<rareté>.jpg
├── studio/BuildWeaponSkinAnims.luau    JSON -> KeyframeSequence (Assets/Animations/WeaponSkins/<ItemId>/<Anim>)
└── scripts/                            générateur Blender (bpy 5.3) : skinlib, wave_<rareté>.py, build_wave, export…
```

## Import Studio d'une vague
1. *Import 3D* → les 16 `<ItemId>.fbx` de la vague (Workspace).
2. `assets/skins-armes/studio/PrepareWeaponSkin.luau` via le MCP (échelle 0,01, rotation 180°, couleurs, `Handle`, rangement
   dans `Assets/Cosmetics/<ItemId>`).
3. `assets/arsenal/studio/BuildWeaponSkinAnims.luau` via le MCP, `JSON_BY_ITEM` rempli avec les fichiers `_studio_anims/*.json`.
4. Playtest : une arme par classe en main, les 4 animations, Output sans erreur.

## Régénérer une vague
```
python -m venv bvenv && bvenv/bin/pip install bpy==5.3.0
bvenv/bin/python scripts/build_wave.py --wave commun --out OUT
bvenv/bin/python scripts/export.py --blend OUT/ks_arsenal_commun.blend --out OUT/exp --arsenal
cp OUT/build_meta.json OUT/exp/ && python3 scripts/make_meta.py OUT/exp
bvenv/bin/python scripts/studio_colors.py --blend OUT/ks_arsenal_commun.blend --out OUT/exp/_studio_colors.luau
python3 ../skins-armes/scripts/studio/extract.py OUT/exp OUT/anims.json && python3 ../skins-armes/scripts/studio/anim_json.py OUT/anims.json OUT/exp/_studio_anims
```
Règle : un maillage ne porte jamais le nom d'un os (l'importeur Studio jette l'os).
