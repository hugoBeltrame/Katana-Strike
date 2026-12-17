# Skins d'armes par rareté (COS-004) — stock Blender

16 skins d'armes faits dans Blender (bpy 5.3) : 4 classes × 4 raretés. Chaque skin a **sa propre géométrie**
(aucun recolor), son rig et **4 animations** : Equip, Idle (boucle), Attack, Inspect.
**Rien n'est branché** au jeu (ni HUD, ni inventaire, ni boutique, ni `ItemConfig`) : c'est un stock prêt à connecter.

## Rangement

```
combat/skins-armes/
├── README.md                    ce fichier
├── ks_skins_armes.blend         les 16 skins, collections KS_Skins_Armes > Classe > Rareté > Skin
├── skins_meta.json / .csv       métadonnées (nom, classe, rareté, os, animations, chemins)
├── WeaponSkinsStock.luau        mêmes métadonnées en module Luau (--!strict, gelé)
├── Katana/ Eventail/ Sarbacane/ Ninja_Shuriken/
│   └── 1_Commun-Rare/ 2_Epique/ 3_Legendaire/ 4_Mythique/
│       └── <ItemId>/
│           ├── <ItemId>.fbx             modèle (rig + maillages, pose de repos)
│           ├── <ItemId>_Equip.fbx       une animation par fichier
│           ├── <ItemId>_Idle.fbx
│           ├── <ItemId>_Attack.fbx
│           ├── <ItemId>_Inspect.fbx
│           └── apercu.jpg
├── rendus/                      planche par classe + planche générale
├── videos/                      une vidéo par classe : les 4 skins jouent Equip → Idle → Attack → Inspect
└── scripts/                     scripts de génération (tout se régénère)
```

Dans le `.blend`, chaque animation est une Action `<ItemId>_<Anim>` (fausse utilisation activée) rangée en piste NLA muette
du rig. Le texte `KS_SKINS_META.json` du `.blend` contient les métadonnées. Chaque rig porte aussi `ItemId`, `ClassId`,
`Rarity`, `DisplayName` en propriétés.

## Les 16 skins
| Classe | Rareté | ItemId | Nom | Concept (géométrie propre) | Pièces animées | Tris | Equip / Idle / Attack / Inspect |
|---|---|---|---|---|---|---|---|
| Katana | Commun / Rare | `skin_katana_shirasaya` | Shirasaya de Cerisier | Monture shirasaya sans garde : bois de cerisier poli, lame miroir à gorge (bohi), fleurs de sakura incrustées en nacre, viroles d'argent. | — | 2226 | 0.8 s / 2.0 s (boucle) / 0.73 s / 2.4 s |
| Katana | Épique | `skin_katana_oni` | Kiba de l'Oni | Sabre démoniaque : lame large au dos en dents de scie, pointe en biseau, veines gravées rouge sang, garde en tête d'oni à cornes mobiles et crocs, pommeau en corne. | HornR, HornL | 4028 | 0.8 s / 2.0 s (boucle) / 0.73 s / 2.4 s |
| Katana | Légendaire | `skin_katana_homura` | Homura, la Lame Brisée | Lame brisée en quatre éclats qui flottent en ligne, tenus par des flammes ; tranchant chauffé à blanc, garde soleil noir à rayons ondulés, braises en orbite. | Shard1, Shard2, Shard3, Flames, Embers | 4678 | 0.8 s / 2.0 s (boucle) / 0.73 s / 2.4 s |
| Katana | Mythique | `skin_katana_tenku` | Tenkū, la Lame Céleste | Lame ajourée en cadre d'or blanc avec un cristal d'étoile flottant en guise de fil, garde lune et soleil, halo d'étoiles tournant, deux anneaux orbitaux, gemme de pommeau en lévitation. | Core, Gem, Halo, OrbitA, OrbitB | 6930 | 0.93 s / 3.0 s (boucle) / 0.8 s / 2.4 s |
| Éventail | Commun / Rare | `skin_fan_tessen` | Tessen Laqué | Éventail de guerre classique : 11 baleines de bois laqué noir, baleines de garde en fer incrusté d'or, feuille de washi plissée avec soleil rouge, rivet doré et gland de soie. | Rib0, Rib1, Rib2, Rib3, Rib4, Rib5, Rib6, Rib7, Rib8, Rib9, Rib10, Tassel | 1466 | 0.8 s / 2.0 s (boucle) / 0.73 s / 2.4 s |
| Éventail | Épique | `skin_fan_karasu` | Aile du Tengu Corbeau | Sept plumes d'acier noirci aux bords crantés, nervures gravées d'or, montées sur une garde en fer forgé ; pommeau en bec de corbeau, griffes autour du rivet. | Rib0, Rib1, Rib2, Rib3, Rib4, Rib5, Rib6 | 3036 | 0.87 s / 2.0 s (boucle) / 0.73 s / 2.4 s |
| Éventail | Légendaire | `skin_fan_raijin` | Roue du Raijin | Éventail de guerre rigide en forme de tambour de tonnerre : anneau clouté, turbine de six pales courbes qui tourne, tomoe central en contre-rotation, éclairs flottants autour du cadre. | Wheel, Tomoe, Bolts | 5680 | 0.8 s / 2.0 s (boucle) / 0.73 s / 2.4 s |
| Éventail | Mythique | `skin_fan_fujin` | Fūjin, l'Œil du Typhon | Deux demi-éventails de lames-faux en spirale qui se referment en un vortex complet autour d'un œil de tempête flottant ; deux anneaux d'orbite, manche en double hélice, pommeau nuage. | HalfA, HalfB, Eye, RingA, RingB | 8640 | 0.93 s / 3.0 s (boucle) / 0.8 s / 2.4 s |
| Sarbacane | Commun / Rare | `skin_blowgun_bambou` | Fukiya de Bambou Noble | Bambou doré à nœuds marqués, ligatures de rotin laqué noir, embout et bouche en laiton ciselé, petit carquois à fléchettes suspendu par un cordon. | Quiver, Dart | 9100 | 0.8 s / 2.0 s (boucle) / 0.67 s / 2.4 s |
| Sarbacane | Épique | `skin_blowgun_vipere` | Crochet de la Vipère | Tube écaillé en serpent : rangs d'écailles gravées, tête de vipère à la bouche avec mâchoire articulée et crochets, capuchon de cobra dépliable, queue enroulée autour de la poignée. | Jaw, HoodR, HoodL, Tail, Dart | 6874 | 0.87 s / 2.0 s (boucle) / 0.67 s / 2.4 s |
| Sarbacane | Légendaire | `skin_blowgun_jade` | Souffle de Jade | Tube sans corps : six anneaux de jade sculptés qui lévitent autour d'un fil de poison lumineux, poignée d'or ajourée, couronne de quatre pétales mobiles à la bouche, lotus flottant à l'arrière. | Core, Ring0, Ring1, Ring2, Ring3, Ring4, Ring5, Petal0, Petal1, Petal2, Petal3, Lotus | 4624 | 0.87 s / 2.0 s (boucle) / 0.67 s / 2.4 s |
| Sarbacane | Mythique | `skin_blowgun_mukade` | Ōmukade, le Mille-Pattes Céleste | Sarbacane vivante : carapace segmentée de mille-pattes géant en laque noire et or, 18 paires de pattes qui ondulent, tête à mandibules articulées et antennes, veine de venin violet lumineuse. | Seg0, Seg1, Seg2, Seg3, Seg4, Seg5, Seg6, Seg7, Seg8, Head, MandR, MandL | 6238 | 1.0 s / 3.0 s (boucle) / 0.73 s / 2.4 s |
| Ninja (Shuriken) | Commun / Rare | `skin_shuriken_hira` | Hira-Shuriken d'Argent | Étoile à quatre pointes en argent poli aux flancs creusés, gouttières bleuies, moyeu de laiton gravé d'un cercle et percé, petit ruban de soie. | Ribbon | 1244 | 0.67 s / 2.0 s (boucle) / 0.8 s / 2.4 s |
| Ninja (Shuriken) | Épique | `skin_shuriken_fuma` | Fūma Démoniaque | Grand fūma-shuriken pliant : quatre lames-crochets courbes au fil intérieur dentelé, montées sur charnières autour d'un anneau de prise clouté, sceau d'oni gravé rouge au centre. | Blade0, Blade1, Blade2, Blade3 | 2768 | 0.87 s / 2.0 s (boucle) / 0.87 s / 2.4 s |
| Ninja (Shuriken) | Légendaire | `skin_shuriken_lotus` | Lotus Tournoyant | Deux couronnes de lames-pétales superposées qui tournent en sens inverse autour d'un cœur de lotus lumineux en lévitation ; liserés d'or, pétales de nacre rose. | LayerA, LayerB, Core | 3104 | 0.8 s / 2.0 s (boucle) / 0.8 s / 2.4 s |
| Ninja (Shuriken) | Mythique | `skin_shuriken_eclipse` | Éclipse Noire | Anneau-lame en couronne solaire (24 rayons de longueurs inégales) autour d'un astre noir cerclé de lumière ; trois éclats en croissant de lune gravitent autour, halo de cristaux en contre-rotation. | Corona, Moon0, Moon1, Moon2, Halo | 4497 | 0.93 s / 3.0 s (boucle) / 0.87 s / 2.4 s |

Raretés : `Rare` = palier « Commun / Rare » (rang 1), `Epique` (2), `Legendaire` (3), `Mythique` (4).
Les ItemId suivent la forme existante `skin_<arme>_<nom>`. La classe « Ninja » = classe `Shuriken` du jeu.

## Conventions (mêmes que `combat/katanas3d`)

- 1 unité Blender = 1 stud. Export FBX comme les katanas 3D (avant -Z, haut Y, échelle 1).
- **Origine = point de prise** ; l'arme pointe vers l'avant (+Y Blender). Un maillage s'appelle `Handle` (la poignée).
  - Katana : poignée centrée sur l'origine, lame vers l'avant, tranchant vers le bas (≈ 4,4 à 4,6 studs).
  - Éventail : rivet sous la main, l'éventail s'ouvre à plat (plan horizontal), symétrique autour de l'avant.
  - Sarbacane : origine = main arrière, embout vers l'arrière, bouche vers l'avant (≈ 3,3 studs).
  - Shuriken : origine = centre, étoile à plat, une pointe vers l'avant (≈ 1,1 à 1,6 studs).
- Rig : un os `Root` à l'origine + un os par pièce mobile. Maillages **rigides** (un os par maillage, poids 1).
  Tous les os pointent vers l'avant, roll 0 : axes des os = axes de l'arme.
- Animations à **30 i/s**, position et rotation seulement (Roblox n'anime pas l'échelle). Ce sont les mouvements
  **de l'arme** par rapport à la main : ils se jouent en plus des animations de bras déjà en place.
- Matériaux unis (pas de texture). Les matériaux finissant par `_Neon` sont lumineux : les passer en `Neon` dans Studio.
  Surfaces fines (papier, plumes, rubans) : mettre `DoubleSided` à l'import.

## Import dans Studio (fait le 2026-12-06, COS-004)

1. *Import 3D* → `<ItemId>.fbx` seul (pas les `_Equip/_Idle/_Attack/_Inspect`), laissé dans Workspace.
2. `studio/PrepareWeaponSkin.luau` via le MCP (tous les `skin_*` de Workspace, ou la liste `ONLY`). Constaté à l'import :
   échelle ×100 → `ScaleTo(0.01)` ; modèle tourné de 180° autour de Y (pas un miroir) ; couleurs perdues → remises depuis
   les matériaux du FBX (table `COLORS`, `scripts/studio/mats.py`) ; `Handle` = nouvelle pièce invisible au point de prise,
   orientée comme l'arme par défaut de la classe, l'ancien maillage s'appelle `HandleMesh` ; Motor6D / AnimationController /
   InitialPoses de l'importeur retirés ; rangé dans `ReplicatedStorage/Assets/Cosmetics/<ItemId>`.
3. Animations : **pas d'import dans l'Animation Editor**. `scripts/studio/extract.py` lit les 64 FBX d'animation,
   `anim_json.py` en fait un JSON par skin, puis Studio crée une `KeyframeSequence` par animation dans
   `ReplicatedStorage/Assets/Animations/WeaponSkins/<ItemId>/<Anim>` (repère de l'os : position (-x, y, -z) × 100,
   quaternion (-qx, qy, -qz, qw)). Rien n'est publié : `Combat/WeaponSkinAnimator` joue ces poses sur les os.
   Pour publier un jour : clic droit sur la KeyframeSequence → Save to Roblox, puis mettre un `Animation` (même nom) à sa place.
4. **Piège** : un maillage ne doit jamais porter le nom d'un os (l'importeur jette l'os). `skin_katana_homura.fbx` est
   corrigé (maillages `Blade1/2/3`) ; `scripts/class_katana.py` les nomme encore `Shard1/2/3` : à renommer avant de régénérer.
5. Pour Hugo (COS-005, pas fait) : ItemId dans `ItemConfig` ; types `FanSkin` / `BlowgunSkin` et emplacements
   `fanSkin` / `blowgunSkin` (changement de contrat).

## Régénérer

```
python -m venv bvenv && bvenv/bin/pip install bpy==5.3.0
bvenv/bin/python scripts/build.py --out OUT                 # .blend + build_meta.json
bvenv/bin/python scripts/export.py --blend OUT/ks_skins_armes.blend --out OUT/stock
python3 scripts/make_meta.py OUT/stock                     # skins_meta.json/.csv, WeaponSkinsStock.luau
bvenv/bin/python scripts/render_stills.py --blend ... --out ... ; scripts/render_anim.py --class Katana ...
```
Un skin = une fonction dans `scripts/class_<arme>.py` (géométrie + animations).
