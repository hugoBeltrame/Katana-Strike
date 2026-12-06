# Caisses de skins (CRATE-001 / CRATE-002)

Une caisse s'achète en pièces, se garde dans l'inventaire (avec quantité), s'ouvre depuis l'inventaire et donne
**toujours** un des 16 skins d'armes (COS-004) : katana, éventail, shuriken, sarbacane. L'ouverture est une animation
faite dans **Blender**, différente selon la rareté obtenue.

## Rangement
```
assets/caisses/
├── config/crate_config.json     SOURCE des taux, de la pity, des réserves de skins, des remboursements de doublon
├── config/display_odds.json     taux affichés avant achat (écrit par simulate.py)
├── tools/                       calibrate.py, simulate.py, gen_luau.py, crate_model.py (copie Python du tirage)
├── luau/
│   ├── CrateConfig.luau         GÉNÉRÉ depuis le JSON  -> ReplicatedStorage/Shared/Config/CrateConfig
│   ├── CrateRoll.luau           tirage pur (serveur)   -> ReplicatedStorage/Shared/Util/CrateRoll
│   ├── _TestCrateRoll.server.luau   test Studio du tirage (360 000 ouvertures, graine fixe)
│   ├── CrateReveal.luau         lecteur de l'animation (client) -> ReplicatedStorage/Assets/VFX/CrateReveal
│   ├── CrateAnimData/           GÉNÉRÉ par Blender : init + Rare/Epique/Legendaire/Mythique (enfants de CrateReveal)
│   └── studio/PrepareCrate.luau     à lancer une fois après l'Import 3D de la caisse
├── blender/                     cratelib.py, crate_build.py, crate_export.py, crate_render.py
├── export/                      Caisse_Ronin.fbx, crate_anim.json, ks_caisses.blend
├── rendus/                      simulation.md, planches d'images
└── hugo/                        PROPOSITION.md + CrateService.luau (dossiers de Hugo : à poser avec son accord)
```
Vidéos d'aperçu (une par rareté, avec un vrai skin) : dossier projet `combat/caisses/videos/`.

## 1. Taux et pity (formule)
Raretés : Commun / Rare (`Rare`), Épique, Légendaire, Mythique (4 skins chacune, un par arme).
À chaque ouverture, un seul nombre `u` dans [0, 1[. Pour chaque palier T avec pity (Mythique, puis Légendaire, puis Épique) :

- `n` = nombre d'ouvertures depuis le dernier T **ou mieux**, celle-ci comprise ;
- `p_T(n) = 1` si `n >= hardPity`, sinon `min(1, base + max(0, n - softStart) × softStep)` ;
- `P(T ou mieux) = max(p_T(n), P(palier au-dessus ou mieux))` ; on prend le palier le plus rare tel que `u < P(T ou mieux)`,
  sinon Commun / Rare ; puis un skin au hasard (chances égales) dans la réserve du palier.

| Palier | Moyenne visée | base (calibrée) | Pity douce | Garanti au | Taux affiché |
|---|---|---|---|---|---|
| Mythique | **300 ouvertures** | 0,105 % | +1,5 pt par ouverture après la 350e | 420e | 0,33 % (1 sur 300) |
| Légendaire ou mieux | 50 | 0,575 % | +6 pts après la 58e | 72e | 1,67 % |
| Épique ou mieux | 8 | 3,37 % | +30 pts après la 8e | 10e | 10,49 % |
| Commun / Rare | — | reste | — | — | 87,51 % |

Le Mythique arrive en moyenne à la 300e ouverture (taux réel à long terme = 1 sur 300 = le taux affiché), environ un
joueur sur trois l'a avant la pity douce, et personne n'attend plus de 420 ouvertures. Les compteurs sont dans le profil
du joueur (`crateState`), un par groupe de caisses (`pityGroup`).

**Changer les taux** : modifier `config/crate_config.json` (ex. `targetMean`, `hardPity`), puis
```
python3 tools/calibrate.py     # recalcule les « base » pour tenir les moyennes visées (≈ 2 min)
python3 tools/simulate.py --out rendus/simulation.md   # vérifie (4,5 M d'ouvertures), écrit display_odds.json ; code 1 si échec
python3 tools/gen_luau.py      # régénère luau/CrateConfig.luau
```
Puis recopier `CrateConfig` dans Studio et lancer `_TestCrateRoll` (même vérification avec le Random de Roblox).

## 2. Achat, inventaire, ouverture (Hugo)
Voir `hugo/PROPOSITION.md` : achat et ouverture faits chacun dans **un seul** `DataService.Update` (rien d'appliqué
à moitié), verrou par joueur + 1 s entre deux ouvertures (anti double clic), tirage côté serveur seulement, taux affichés
avant l'achat, `PolicyService.ArePaidRandomItemsRestricted` respecté, doublon = pièces rendues.

## 3. Animations Blender
`blender/crate_build.py` construit tout par script (bpy 5.3) : la caisse (coffre laqué rouge, ferrures et mon d'or,
pieds en bois, serrure, sceau ofuda), les effets (lumière intérieure, noyau, onde de choc, rayons), la scène, la caméra,
les lampes, et **4 animations** (une Action par objet et par rareté, `<Objet>__<Rareté>`) :

| Rareté | Durée | Ouverture à | Pose (boucle 2,5 s) dès |
|---|---|---|---|
| Commun / Rare | 7,7 s | 1,55 s | 5,2 s |
| Épique | 8,9 s | 2,15 s | 6,4 s |
| Légendaire | 10,1 s | 2,75 s | 7,6 s |
| Mythique | 12,0 s | 4,05 s | 9,5 s |

Mise en scène : intro (la caméra s'approche) → **un palier par rareté atteinte** (bleu, violet, or, rouge) : la caisse
saute, tremble de plus en plus, le couvercle claque et laisse fuir la lumière, une onde part du pied, la caméra se
rapproche → **Mythique : faux arrêt** après l'or (tout s'éteint 0,7 s) puis explosion rouge → ouverture : serrure qui
saute, sceau déchiré, couvercle ouvert (Rare, Épique) ou soufflé (Légendaire, Mythique), flash, onde, gerbe
d'étincelles → révélation : l'arme monte en tournant (1 à 3 tours, ralenti en fin), rayons derrière (plus nombreux et
plus forts selon la rareté), caméra qui part sur le côté → **présentation** (2,2 à 3,4 s) : l'arme fait un tour lent complet en se soulevant, la
caméra glisse vers la face et recule, un reflet de lumière glisse le long de la lame puis une étoile brille à la pointe
→ pose en boucle. **Particules couleur de rareté** : gerbe d'étincelles à l'ouverture (blanc chaud puis couleur),
braises qui montent de la caisse, lucioles en orbite autour de l'arme sur trois anneaux (plus nombreuses selon la rareté).

### Régénérer
```
python -m venv bvenv && bvenv/bin/pip install bpy==5.3.0
bvenv/bin/python blender/crate_build.py --out OUT                     # OUT/ks_caisses.blend
bvenv/bin/python blender/crate_export.py --blend OUT/ks_caisses.blend --out export   # FBX + JSON + luau/CrateAnimData
bvenv/bin/python blender/crate_render.py --blend OUT/ks_caisses.blend --rarity Mythique --out R --size 640x360 --samples 8
ffmpeg -framerate 30 -i R/Mythique_skin_katana_tenku/f%04d.png -c:v libx264 -pix_fmt yuv420p -crf 18 mythique.mp4
```
Modifier : géométrie et effets en haut de `crate_build.py`, chronologie dans `make_timeline`, mouvements dans
`frame_state` (une fonction du temps, en secondes), étincelles vidéo dans `spark_plan`. `crate_render.py --skin <ItemId>`
montre n'importe quel skin du stock COS-004.

### Dans Roblox
- `CrateAnimData` : chaque image (30 i/s) donne la pose de chaque pièce (pièces de la caisse relatives à `CrateRoot`),
  l'échelle des effets, leur couleur / transparence, la caméra (CFrame + champ de vision), les deux lampes, et la liste
  des événements (`charge`, `fakeout`, `climax` avec le nombre d'étincelles, `reveal`, `showcase`, `glint`, `flare`, `hold`).
  Repère : X Roblox = X Blender, Y = Z, Z = -Y.
- `CrateReveal.Play({ itemId, rarity, displayName, duplicateText? })` : scène locale à 4 000 studs de haut, caméra
  Scriptable, la caisse et le skin suivent les données image par image (interpolées), PointLight, ParticleEmitter
  (étincelles, braises, lucioles autour de l'arme, étoile de reflet, tous couleur de rareté), reflet qui glisse sur la lame, Bloom et ColorCorrection sur la caméra, flash et textes. Clic / Espace : passer à la pose, puis fermer.
  Sons facultatifs : `ReplicatedStorage/Assets/Sounds/CrateSounds/<Charge1..4 | Fakeout | Open_<Rareté> | Reveal_<Rareté> | Showcase | Glint>`.
- Le skin révélé est cloné depuis `Assets/Cosmetics/<ItemId>`, mis à 2,6 studs (plus grande dimension) et orienté par
  sa boîte englobante (axe long vers le haut, face plate vers la caméra) : marche pour les 4 armes sans réglage.

### Import dans Studio (Colin)
1. Poser `CrateReveal` (ModuleScript) dans `ReplicatedStorage/Assets/VFX/`, avec ses enfants `CrateAnimData`
   (ModuleScript `init`) et `Rare`, `Epique`, `Legendaire`, `Mythique` (ModuleScripts enfants de `CrateAnimData`).
2. *Import 3D* → `export/Caisse_Ronin.fbx` (laisser dans Workspace).
3. Barre de commande : `studio/PrepareCrate.luau` → échelle, alignement sur les données (miroir X détecté), couleurs,
   matériaux (Neon pour les effets), rangé dans `ReplicatedStorage/Assets/Cosmetics/Crates/crate_ronin`.
4. Test : `require(game.ReplicatedStorage.Assets.VFX.CrateReveal).Play({ itemId = "skin_katana_tenku", rarity = "Mythique", displayName = "Tenkū" })`
   dans un LocalScript en Play (une rareté après l'autre).

## 4. Tests
- `tools/simulate.py` : 300 joueurs × 15 000 ouvertures. Résultat dans `rendus/simulation.md` : Mythique en moyenne
  au bout de 298 ouvertures (premier Mythique : 300,4), jamais plus de 420 ; Légendaire ou mieux 49,95 ; Épique ou mieux
  8,01 ; chaque ouverture donne un skin ; les 4 skins d'un palier sortent autant ; tous les contrôles OK.
- `luau/_TestCrateRoll.server.luau` : même contrôle en Studio avec le vrai `Random` (à faire par Colin).
- **Pas encore testé dans Studio** : l'import de la caisse, `PrepareCrate`, `CrateReveal`, et la partie de Hugo.
