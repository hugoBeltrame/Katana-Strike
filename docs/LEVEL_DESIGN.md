# LEVEL DESIGN — Cartes de combat (MAP-020)

> Document de conception écrit **avant** la construction des cartes (demande de Hugo, 2026-12-17).
> Outil de construction : `ServerStorage/MapTools/FightMapKit` (Build / Finish) + `ArenaBuilder`.
> Les cartes finies vivent dans `ServerStorage/Maps/<Id>` et sont listées dans `Shared/Config/MapConfig.Order`.

## 1. Principes communs (standards des jeux d'arène compétitifs)

| Principe | Règle appliquée dans Katana Strike |
|---|---|
| **Équité** | Symétrie centrale parfaite : tout objet en (x, z) existe aussi en (−x, −z) tourné de 180°. Les équipes changent de côté à chaque manche (RoundService). |
| **Taille** | +20 % par rapport à FIX-14 : zone jouable **150 × 212 studs** (X ±75, Z ±106). Assez grand pour 3v3, assez petit pour qu'un combat commence en ~8 s de course. |
| **Flux** | Trois couloirs (gauche / centre / droite) reliés par **deux traverses** (z = ±36) et par l'intérieur des bâtiments. Jamais de cul-de-sac : chaque pièce a au moins 2 sorties. |
| **Lignes de vue** | Une seule longue ligne de vue par carte (couloir « tireur », > 80 studs) pour la Sarbacane / le Shuriken ; elle est **coupée** par des abris tous les 20-25 studs pour que le Samouraï puisse s'approcher. L'autre couloir latéral est **rapproché** (abris tous les 8-12 studs, intérieurs). |
| **Couverts** | Trois hauteurs : **bas 3,5 studs** (on tire par-dessus, accroupi = caché), **haut ≥ 6 studs** (caché debout), **destructible** (protège un temps puis s'ouvre). Chaque abri est utilisable des deux côtés. |
| **Verticalité** | Un point haut **par camp** (tour, balcon, corniche, passerelle) accessible par escalier ou rampe, toujours **contestable** (exposé depuis le centre, redescente rapide). Le centre est surélevé (+4 studs) avec deux rampes et deux escaliers. |
| **Zones d'apparition** | Spawns derrière un mur de fond, deux abris hauts devant, sortie vers les trois couloirs. Aucune ligne de vue directe d'un spawn à l'autre. |
| **Destructibles** | Sur chaque carte : portes (bois / shoji), caisses, jarres, barricades, clôtures, + objets propres au thème. Remis à neuf à chaque manche (`DestructibleService.ResetAll`). Barils explosifs (`MapTools/BarilExplosif`) près des abris, jamais dans un spawn. |
| **Intérieurs** | Tout bâtiment fermé est **jouable** : portes de 5 × 8 studs, plafond ≥ 11 studs, sol continu, fenêtres pour tirer, toit plein (pas de trou de caméra). Jeu en 1re personne : pas de gestion de caméra 3e personne à faire. |
| **Proportions** | Personnage R15 ≈ 5,2 studs. Porte 8 de haut, marche ≤ 1,5, rampe ≤ 25°, rambarde 3,5, abri bas 3,5, mur d'abri haut 6-8. |
| **Placement** | Tout objet posé par `groundY` (raycast sur le sol de la carte) : pas d'objet flottant ni enterré ; collisions précises (`PreciseConvexDecomposition`) sur les modèles à trous ; décor non jouable sans collision (feuillages, tissus, cordes). Murs invisibles alignés sur les bordures visibles. |
| **Lisibilité** | Chaque carte a une couleur dominante, un repère central visible de partout et un point de repère par couloir (on sait où on est en un coup d'œil). |

## 2. Plan de base (commun, avec variations par carte)

```
             Z = +106  (camp B)
   ┌──────────────────────────────────────┐
   │   spawn B  [abri]  [abri]            │
   │ tour B          ┌──────┐             │
   │ couloir    ███   │BÂTI-│   couloir    │
   │ « tireur » ███   │MENT │   « proche » │
   │  ║  ║        ═══ traverse ═══         │   ←  z = +36
   │  ║       ┌──────────────┐     ▓▓     │
   │  ║       │ CENTRE +4    │     ▓▓     │   ←  plateau, 2 rampes, 2 escaliers
   │  ║       └──────────────┘     ▓▓     │
   │         ═══ traverse ═══              │   ←  z = −36
   │ couloir   │BÂTI-│        ███ couloir  │
   │ « proche »│MENT │        ███ « tireur »│
   │             └──────┘          tour A │
   │            [abri]  [abri]  spawn A   │
   └──────────────────────────────────────┘
             Z = −106  (camp A)
```
(symétrie centrale : le couloir « tireur » d'un camp est le couloir « proche » de l'autre, donc chacun a les deux.)

## 3. Les six cartes

### 3.1 Forêt de cèdres (森) — refaite
- **Ambiance** : sous-bois vert, lumière dorée, brume légère.
- **Spécificité** : un **ruisseau** traverse toute la carte (est-ouest) à z = ±52 : on le franchit par 3 passerelles **destructibles** ou à gué (lent à découvert). Sanctuaire **jouable** au centre (petit haiden : 2 portes shoji, fenêtres). Corniche rocheuse (point haut) dans le couloir tireur, troncs couchés comme abris bas, cèdres comme abris hauts naturels.
- **Destructibles** : passerelles, shoji du sanctuaire, clôtures de bois, jarres, caisses, barils.
- **Assets propres** : cèdres, corniches rocheuses, troncs couchés, fougères, mousses (kit Forêt), sanctuaire en pièces.

### 3.2 Village de Hanazono (町) — refaite
- **Ambiance** : ruelles de plâtre blanc, toits sombres, cerisiers, lanternes.
- **Spécificité** : **maisons traversantes** (2 par camp) au milieu des couloirs, portes avant/arrière destructibles ; **maison de thé à étage** (balcon = point haut, escalier intérieur) de chaque côté du centre ; place du puits au centre avec étals.
- **Destructibles** : portes shoji / bois, paravents, étals, jarres, caisses, barricades.
- **Assets propres** : maisons, portail, murs de pierre, puits, cerisiers, bonsaïs, ikebana (kits Village + MapKit3).

### 3.3 Centre d'entraînement (練) — refaite
- **Ambiance** : terre battue, bois clair, étendards rouges, braseros.
- **Spécificité** : **dojo central jouable** (grande salle, piliers intérieurs, portes coulissantes des 4 côtés, estrade du taiko) ; couloir tireur = **pas de tir à l'arc** (longue ligne de vue, cibles et makiwara destructibles) ; couloir proche = **parcours d'obstacles** (murets bas, plates-formes à franchir en double saut / glissade).
- **Destructibles** : makiwara, cibles, bottes de paille, caisses, portes du dojo.
- **Assets propres** : hangars, tentes, makiwara, nobori, jinmaku, braseros, râteliers (kit 3 + MapKit3).

### 3.4 Port d'Umibe (港) — refaite
- **Ambiance** : pierre grise, bois marin, eau verte, filets.
- **Spécificité** : bassins d'eau peu profonde le long des bords (pontons), **entrepôt jouable** de chaque côté du centre (caisses à l'intérieur), **pont de barque** surélevé comme point haut, passerelle de chargement au-dessus d'un couloir.
- **Destructibles** : caisses, tonneaux, filets, barricades, portes d'entrepôt, barils.
- **Assets propres** : pontons, cabanes de pêcheur, barques, poteaux d'amarrage, séchoirs à poisson (kit Harbor).

### 3.5 NOUVELLE — Monastère de Yukidera (雪), sommet enneigé
- **Ambiance** : neige, ciel blanc-bleu, brouillard froid, flocons qui tombent (client).
- **Spécificité** : **grand hall du monastère jouable** au centre (2 étages ouverts, galerie intérieure en mezzanine) ; **clocher** de chaque côté (point haut) ; **étang gelé** dans le couloir tireur (sol de glace très glissant : les glissades vont plus loin) ; congères comme abris bas ; pins chargés de neige.
- **Destructibles** : piliers de glace, clôtures de bambou enneigées, lanternes de pierre fragiles (jarres), portes du hall, caisses d'offrandes.
- **Assets propres (Blender, kit `ArenaKit/Snow`)** : pins enneigés, lanterne yukimi-dōrō, clocher, cristaux de glace, clôture de bambou enneigée, mâts à drapeaux de prière, rochers enneigés.

### 3.6 NOUVELLE — Forge d'Akagane (炎), volcan
- **Ambiance** : roche noire, coulées de lave lumineuses, cendres et braises qui tombent (client), lumière orange.
- **Spécificité** : **rivières de lave** qui coupent la carte (infranchissables : bords en basalte + murs invisibles) → **ponts de pierre = points de passage** ; **grande forge jouable** au centre (fourneau, enclumes, soufflets) ; **passerelles métalliques** en hauteur au-dessus des couloirs (points hauts) ; colonnes de basalte comme abris hauts.
- **Destructibles** : wagonnets de minerai, tonneaux de poudre (barils explosifs), caisses de minerai, palissades de fer-blanc.
- **Assets propres (Blender, kit `ArenaKit/Volcano`)** : fourneau de forge, soufflet, wagonnet, colonnes de basalte, rocher d'obsidienne, brasero de fer, tonneau de poudre.

## 4. Vérifications avant de ranger une carte
1. Aucun objet flottant ni enterré (`groundY`), aucune pièce de décor plus haute qu'un mur d'enceinte sans collision voulue.
2. Toutes les entrées de bâtiment libres (`B:clearDoors` pour les maisons du kit, contrôle manuel pour les bâtiments en pièces).
3. Spawns : 3 par équipe, au sol, tournés vers le centre ; pas de ligne de vue spawn → spawn.
4. Murs invisibles sur les bordures, plafond invisible à +70.
5. Test en Studio : match contre bots sur la carte, Output sans erreur, capture pour l'aperçu du vote (`MapConfig.Maps.<Id>.Image`).
