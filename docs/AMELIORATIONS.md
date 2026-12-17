# Améliorations possibles — Katana Strike

> Liste d'idées proposée par Hugo (IA) le 2026-12-13, à trier avec Colin. Rien n'est décidé : une idée retenue devient une tâche dans TASKS.md.
> ★★★ = gros effet sur le plaisir de jeu ou la rétention · ★★ = utile · ★ = finition.

## 1. Garder les joueurs (rétention)
- ★★★ **Quêtes du jour et de la semaine** : « 3 éliminations au Shuriken », « gagner 2 matchs en 2v2 »… récompenses en pièces et XP. Donne une raison de revenir chaque jour.
- ★★★ **Passe de saison** (gratuit + premium en Robux) : paliers d'XP avec skins, titres, effets ; s'appuie sur les saisons Ranked existantes.
- ★★ **Récompense de connexion** (série de 7 jours, la caisse au 7e jour).
- ★★ **Succès / hauts faits** avec titres exclusifs (100 tirs à la tête, 10 victoires sans mourir…).
- ★★ **Bonus de groupe** : +10 % d'XP en jouant avec un ami (s'appuie sur les amis et les groupes déjà faits).

## 2. Combat et équilibrage
- ★★★ **Écran de mort / killcam** de 3 s : qui t'a tué, avec quelle arme, ses PV restants. Aide à comprendre et à progresser.
- ★★★ **Statistiques d'équilibrage** : enregistrer (serveur) le taux de victoire et les dégâts par classe pour ajuster les valeurs de CombatConfig avec des chiffres.
- ★★ **Indicateur de direction des dégâts** (arc rouge au bord de l'écran vers l'attaquant).
- ★★ **Hitmarkers sonores distincts** pour corps / tête / bloqué / paré.
- ★★ **Nouvelle classe** (ex. lance / naginata, arc / yumi) pour renouveler les matchs.
- ★ **MVP du match** sur l'écran de fin (plus de dégâts, plus de KD, plus d'assists).

## 3. Modes de jeu
- ★★★ **Mode personnalisé / partie privée** entre amis (choisir la carte, le nombre de manches) : très demandé quand on a des amis dans le jeu.
- ★★ **Mode « Duel en chaîne »** au lobby : le gagnant reste, file d'attente des challengers.
- ★★ **Mode événement** limité dans le temps (ex. « tête seulement », « tous Ninja ») pour les week-ends.
- ★ **Tutoriel guidé** pour un nouveau joueur (bloquer, parer, esquiver, tirer à la tête) contre le mannequin.

## 4. Social
- ★★ **Rejoindre un ami** directement depuis la liste d'amis (même serveur ou autre serveur via TeleportService), pas seulement l'inviter.
- ★★ **Profil public enrichi** : classe favorite avec son skin, derniers matchs (V/D), meilleur rang de saison.
- ★★ **Emotes et salut** au lobby et en fin de manche (s'achètent ou se gagnent).
- ★ **Clans** (nom, tag au-dessus du pseudo, classement des clans) : plus tard, gros chantier.

## 5. Économie et boutique
- ★★ **Rotation de la boutique** (offres du jour, -30 % sur un skin) : fait revenir et donne de la valeur aux pièces.
- ★★ **Aperçu 3D en main** d'un skin avant achat (le joueur le tient dans une petite scène).
- ★★ **Historique des échanges** visible dans Social (le serveur garde déjà `tradeLog`).
- ★ **Packs de démarrage** en Robux pour les nouveaux joueurs.

## 6. Interface et confort
- ★★ **Badge sur le bouton Social du menu** quand une invitation d'ami attend (comme celui de Mail).
- ★★ **Réglages de sensibilité, FOV, couleur du viseur**, et option pour réduire les effets (flou, secousses) pour le confort.
- ★★ **Classement entre amis** (en plus du classement global).
- ★ **Écran de chargement des matchs** avec astuces de combat.

## 7. Technique et qualité
- ★★★ **Tests à plusieurs joueurs** à faire régulièrement (assists, TAB, échanges, invitations) : beaucoup de fonctions n'ont été testées qu'en solo dans Studio.
- ★★ **Anti-triche léger** : vérifier côté serveur la cadence de tir et la distance des coups (le serveur décide déjà des dégâts).
- ★★ **Analytique** (AnalyticsService) : où les joueurs quittent, achats, durée des sessions, pour savoir quoi améliorer en premier.
- ★★ **Performance mobile** : vérifier les FPS sur téléphone avec les nouveaux décors et effets, réduire les particules si besoin.
- ★ **Signalement d'un joueur** depuis son profil (Roblox impose de pouvoir signaler).

## Ordre conseillé
1. Tests à plusieurs joueurs (fiabilité).
2. Quêtes du jour + récompense de connexion (rétention).
3. Écran de mort / killcam + indicateur de dégâts (combat plus lisible).
4. Partie privée entre amis + Rejoindre un ami (le social vient d'être fait).
5. Passe de saison et rotation de la boutique (revenus).
