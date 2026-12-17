# Note de relecture pour Colin — améliorations AM-01 à AM-08 + quêtes

> Écrite le 2026-12-13 par l'IA de Colin. Court et simple : ce qui a été fait, ce que tu dois tester, ce qui reste ouvert.
> Détails : `CHANGELOG.md`, décisions D-057 à D-062, contrats v1.21.

## Ce qui a été fait

| Lot | Par | En bref |
|---|---|---|
| AM-01 Social | IA de Hugo | Pastille Social, présence des amis + « Rejoindre », Signaler, classement entre amis, historique des échanges |
| AM-02 Confort | IA de Hugo | Sensibilité, champ de vision, couleur du réticule, effets réduits, astuces au chargement |
| AM-03 Quêtes | IA de Hugo | Quêtes du jour / semaine, connexion 7 jours, succès + titres, bonus d'XP en groupe |
| AM-04 Combat lisible | IA de Hugo | Direction des dégâts, marqueurs de touche, écran de mort, MVP de fin de match |
| AM-05 Technique | IA de Hugo | Statistiques par classe, analytique, conseil anti-lag |
| QUEST-UI | IA de Colin | Page Quêtes plus simple : onglets, cartes avec pictogramme, grande barre, bouton RÉCUPÉRER |
| AM-06 Économie | IA de Colin | Page **Offres** : offre du jour (-30 %), passe de saison (20 paliers), pack de démarrage |
| AM-07 Modes | IA de Colin | Page **Modes** : partie privée, duel en chaîne (arène au lobby), événement du week-end, tutoriel |
| AM-08 Social | IA de Colin | Profil enrichi, emotes (touche B), page **Clan** (tag au-dessus du pseudo) |

## Ce que tu dois faire

1. ~~Créer les 2 Developer Products~~ : fait (passe premium 3744997536, pack 3744997740, dans `EconomyConfig`).
2. **Supprimer `ServerScriptService/ZZ_TestCoins`** avant de publier (100 000 pièces de test).
3. **Publier** la place quand tout est testé.

## Ce que tu dois tester

**À 2 joueurs dans Studio** (Test > Serveur et clients, **2 clients**) :
- Duel en chaîne : les 2 rejoignent la file (menu Modes ou E au panneau de l'arène, au nord du dojo d'entraînement), compte à rebours, dégâts seulement entre vous deux, le gagnant reste champion.
- Partie privée : formez un groupe de 2, Modes > Partie privée > LANCER : le match se joue, rien n'est gagné à la fin.
- Événement : attribut `KS_ForceEvent = "all_ninja"` sur ServerScriptService, puis un match Unranked : tout le monde en Ninja.
- Emotes : B > Salut : l'autre joueur voit l'animation et la bulle. Le tag `[TAG]` du clan au-dessus du pseudo.
- Lobby sans PvP (SAFE-001) : frapper l'autre au lobby ne fait rien ; en match, si.
- Échange par le menu (TRADE-002/003) jusqu'au vrai transfert d'un objet.
- AM-01 à AM-05 : assistances, tableau TAB, écran de mort, MVP (vrai match à plusieurs).

**Sur le jeu publié** (2 comptes) : achats Robux (passe, pack, Divin), « Rejoindre un ami » (autre serveur), partie privée (téléportation), analytique.

## Fichiers de Colin touchés par ces lots

- Par l'IA de Hugo (à relire) : `Combat/FirstPersonController`, `Combat/CrosshairController`, `Combat/HeadHitController`, `Combat/DamageService`
  (assistances), `Combat/RoundService` (`GetMatchEntries`), `Combat/KillFeedService`, `Combat/TradeController` (palette), `Config/SettingsConfig`.
- Par ton IA : `Combat/DamageService.CanDamage` (duel), `Combat/RoundService.classFor` (événement), `Combat/TrainingService` (duel, tutoriel),
  nouveau `Combat/DuelService`, `Combat/OverheadController` (tag de clan), arène `Workspace/KS_DuelArena` (un pin déplacé de 8 studs).

## Points ouverts

- Clans V1 : pas encore d'exclusion de membre, d'invitation, de renommage ni de chat de clan.
- Emotes : animations R15 par défaut de Roblox ; à vérifier en 3e personne avec les articulations du jeu (AnimationConstraint).
- Tutoriel : l'étape « parade » demande le Samouraï et le mannequin rouge (attaquant).
- Les fichiers de Hugo modifiés par ton IA ont des copies dans `ServerStorage/_Backup_QUESTUI`, `_Backup_AM06`, `_Backup_AM07`, `_Backup_AM08`.
