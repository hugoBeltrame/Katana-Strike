# TEST_PLAN — Katana Strike

> Dernière mise à jour : 2026-12-05
> Une fonctionnalité n'est « Terminée » que si ses scénarios ont été **réellement exécutés**. Le code qui existe ne suffit pas.
> Noter chaque exécution dans la section « Journal » (date, qui, résultat). Un test impossible à exécuter est noté avec la raison.

## 1. Méthodes
| Méthode | Usage | Limites |
|---|---|---|
| Playtest Studio via le MCP (Play) | combat, états, UI, données (avec API Services activé) | 1 joueur |
| Local Server Studio (2 à 3 joueurs) | combat à plusieurs, groupes | pas de téléportation, pas de vrais serveurs multiples |
| Tests unitaires Luau (ModuleScripts de test) | algorithmes : MMR, appariement, courbe d'XP, machine à états | aucune |
| Jeu publié, plusieurs comptes | MessagingService, MemoryStore, téléportation, invitations interserveurs | nécessite plusieurs comptes et appareils |
| Émulateur d'appareils Studio | UI mobile, tablette, console | n'émule pas parfaitement le tactile |

## 2. Combat (Colin)
| ID | Scénario | Attendu |
|---|---|---|
| CMB-01 | Katana frappe une cible à portée | dégâts = config, cooldown appliqué |
| CMB-02 | Katana frappe hors portée | aucun dégât |
| CMB-03 | Katana bloque un coup de sabre | règle de blocage appliquée |
| CMB-04 | Attaquer pendant un blocage | refusé |
| CMB-05 | Esquive Katana et Shuriken | distance et cooldown conformes à chaque classe |
| CMB-06 | Dash Katana | distance > esquive, cooldown propre, arrêt contre un mur |
| CMB-07 | Shuriken envoie `UseAbility("Dash")` | **refusé** côté serveur, journalisé |
| CMB-08 | Tir individuel à distance | touche, consomme une munition |
| CMB-09 | Tir triple à courte distance | trois projectiles, consommation conforme |
| CMB-10 | Tirer à 0 munition | refusé |
| CMB-11 | Rechargement | durée conforme, impossible de tirer pendant, interrompu par la mort |
| CMB-12 | Spam d'une capacité | limité par le cooldown serveur |
| CMB-13 | États incompatibles (bloquer + attaquer + esquiver) | un seul état actif |
| CMB-14 | Mort | état `Dead`, `FighterDied` émis une fois |

## 3. Manches (Colin, avec Hugo pour l'intégration)
| ID | Scénario | Attendu |
|---|---|---|
| RND-01 | BO3 Unranked | fin à 2 manches gagnées |
| RND-02 | BO5 Ranked | fin à 3 manches gagnées |
| RND-03 | Compte à rebours | entrées gelées jusqu'à la fin |
| RND-04 | Un joueur quitte pendant une manche | éliminé pour la manche ; forfait si son équipe est vide |
| RND-05 | `MatchEnded` | émis une seule fois |

## 4. Groupes et matchmaking (Hugo)
| ID | Scénario | Attendu |
|---|---|---|
| PTY-01 | Créer, inviter, accepter, refuser, quitter, expulser | états corrects pour tous les membres |
| PTY-02 | Rejoindre un deuxième groupe | refusé |
| PTY-03 | Départ du chef | nouveau chef désigné |
| MM-01 | Recherche 1v1 Unranked, deux comptes | même serveur de match |
| MM-02 | 2v2 avec un duo + deux solos | équipes de niveau comparable, duo gardé ensemble |
| MM-03 | 3v3 | 6 joueurs placés |
| MM-04 | Ranked avec un membre non débloqué | refusé |
| MM-05 | Annulation de la recherche | ticket supprimé |
| MM-06 | Déconnexion pendant la recherche | ticket du groupe annulé |
| MM-07 | Attente longue | la fenêtre de MMR s'élargit |
| MM-08 | Échec de téléportation | retour en file ou message d'erreur |
| MM-09 | Joueur non attendu sur un serveur de match | renvoyé au lobby |

## 5. Compétition (Hugo)
| ID | Scénario | Attendu |
|---|---|---|
| CMP-01 | Gains et pertes de MMR Ranked | conformes à la formule |
| CMP-02 | Promotion / rétrogradation aux seuils | rang mis à jour |
| CMP-03 | MMR par format | indépendants |
| CMP-04 | MMR caché | jamais présent dans un remote ou une UI |
| CMP-05 | 10e victoire | Ranked débloqué définitivement |
| CMP-06 | Défaite après déblocage partiel | compteur inchangé |
| CMP-07 | Match annulé / farm contre le même adversaire | non comptabilisé (D-009) |

## 6. Progression et économie (Hugo)
| ID | Scénario | Attendu |
|---|---|---|
| PRG-01 | Gain d'XP en fin de match | conforme à `LevelConfig` |
| PRG-02 | Montée de plusieurs niveaux | toutes les récompenses données une fois |
| SHP-01 | Achat avec solde suffisant | pièces débitées, objet possédé |
| SHP-02 | Solde insuffisant / déjà possédé | refusé |
| SHP-03 | Double clic rapide | un seul achat |
| INV-01 | Équiper un objet non possédé | refusé |
| INV-02 | Skin équipé en combat | visible, valeurs de combat inchangées |

## 7. Données (Hugo)
| ID | Scénario | Attendu |
|---|---|---|
| DATA-01 | Déconnexion / reconnexion | données identiques |
| DATA-02 | Arrêt brutal du serveur | sauvegarde par `BindToClose` |
| DATA-03 | Changement de serveur rapide (lobby → match) | pas de perte grâce au session lock |
| DATA-04 | Profil d'une ancienne version | migré sans perte |
| DATA-05 | Erreur DataStore simulée | nouvelles tentatives, aucune donnée écrasée |

## 8. Sécurité (Hugo + Colin)
| ID | Scénario | Attendu |
|---|---|---|
| SEC-01 | Arguments de mauvais type / NaN / chaînes trop longues sur chaque remote | ignorés sans erreur serveur |
| SEC-02 | Fréquence abusive | rate limit appliqué |
| SEC-03 | Téléportation du personnage par le client | replacé |
| SEC-04 | Faux résultat de match envoyé par un client | aucun remote ne le permet |
| SEC-05 | Achat d'un objet à prix modifié | prix serveur utilisé |

## 9. Bout en bout (Hugo + Colin)
| ID | Scénario |
|---|---|
| INT-01 | Lobby → groupe → recherche 1v1 Unranked → match BO3 → résultats → lobby |
| INT-02 | Même chose en 2v2 |
| INT-03 | Ranked 1v1 BO5 avec deux comptes débloqués |
| INT-04 | Déconnexion d'un joueur en plein match |
| INT-05 | Profil, Ranked et inventaire à jour après le retour au lobby |

## 10. UI (Hugo, HUD Colin)
| ID | Scénario | Attendu |
|---|---|---|
| UI-01 | Toutes les interfaces sur téléphone, tablette, 1080p, console | lisibles, aucun élément hors écran |
| UI-02 | Navigation manette | tous les menus accessibles |
| HUD-01 | HUD Katana / Shuriken | Katana sans munitions, Shuriken sans dash |

## Journal des exécutions
| Date | Test | Qui | Résultat | Notes |
|---|---|---|---|---|
| 2026-12-05 | SHURI-001 à 003 (Server and Clients, 2 joueurs) | Colin (IA) | OK 17/17 | Tir simple à 40 studs : 12 dégâts, 1 munition ; cible à 8 studs → tir triple (2 munitions, 7 par shuriken) ; cible à 100 studs (> portée 90) intacte ; mur entre les joueurs bloque le projectile. 0 munition → tir refusé ; rechargement → état `Reloading`, tir refusé pendant, 6 munitions après 1,8 s puis `Idle` ; rechargement coupé par la mort → pas de munitions ; aucun remote client ne modifie les munitions. Script de test retiré |
| 2026-12-05 | KATANA-001 à 004 + SHURI-004 (Server and Clients, 2 joueurs) | Colin (IA) | OK 22/22 | Sabre : touche à 5 studs (100 → 80 PV), cooldown respecté, raté à 15 studs, pas de dégât sur un allié. Blocage : coup reçu avant `StartupTime` = dégâts pleins, après = 20 % (96 PV), vitesse de marche × 0,5 pendant le blocage puis rétablie, attaque impossible en bloquant. Esquive : 10 studs dans la direction demandée, état `Dodging`, invulnérable, cooldown ; esquive Shuriken OK. Dash Katana : 22 studs vers l'avant, arrêt avant un mur, `Dash` du Shuriken refusé ; aucune correction anti-téléportation pendant ces déplacements. Script de test retiré |
| 2026-12-05 | TEST-001 partie Colin : SEC-01 / SEC-02 sur `Remotes/Combat` (client réel, arène d'entraînement) | Colin (IA) | OK 9/9 | Hors combat : aucune action acceptée ; `UseAbility` avec nombre, nil, chaîne de 5000 caractères, table, payload non-table, direction texte ou NaN : refusés par Net sans erreur serveur ; Katana : `Throw` et `Reload` refusés ; Shuriken : `Dash` et `Slash` refusés ; 40 `Dash` en rafale = 1 seul accepté (cooldown + rate limit « fréquence trop élevée ») ; action normale acceptée juste après l'abus ; visée NaN : aucun projectile invalide ; 30 `Throw` en rafale = 1 lancer, munitions jamais négatives. Aucune erreur serveur. Script de test retiré |
| 2026-12-05 | COS-001 cosmétiques (playtest solo, arène d'entraînement) | Colin (IA) | OK 9/9 | Arme par défaut au spawn ; lame pourpre + pétales de sakura appliqués ; skin d'une autre classe refusé (arme par défaut) ; pièces sans masse, sans collision, ignorées par les raycasts ; arme qui suit la main ; dégâts du sabre inchangés avec skin (25) ; arme Shuriken en changeant de classe ; tout retiré en quittant le combat. ServerMain 24/24. Capture `docs/screenshots/cosmetique-katana.jpg`. Profil du joueur non modifié (test sans équiper) |
| 2026-12-05 | MAP-003 lobby visuel (playtest solo) | Colin (IA) | OK (Studio) | Décor chargé (54 pièces), chemin et torii jusqu'à l'arène d'entraînement, éclairage de fin d'après-midi ; StreamingEnabled activé ; aucune erreur, ServerMain 23/23, ClientMain 16/16. Capture `docs/screenshots/lobby.jpg`. Reste : tester sur un vrai téléphone (jeu publié) |
| 2026-12-05 | MAP-002 arène d'entraînement (playtest solo) | Colin (IA) | OK 11/11 | Hors entraînement : impossible de frapper un mannequin ; socle Katana = combattant Katana + combat activé ; coup de sabre = -25 PV au mannequin ; socle Shuriken = changement de classe ; shuriken touche le mannequin ; mannequin cassé puis réparé après 3 s ; mannequin attaquant touche (100 → 90) ; blocage réduit le coup (100 → 98) ; sortie de zone = joueur normal (plus de classe, plus combattant). ServerMain 23/23. Capture `docs/screenshots/map-entrainement.jpg`. Script de test retiré |
| 2026-12-05 | MAP-001 arène Dojo (édition + playtest solo) | Colin (IA) | OK | 12 points d'apparition (6 par équipe) : sol dessous, aucun obstacle, personnage posé sur chacun ; murs dans les 32 directions testées ; plafond invisible (saut forcé bloqué sous 32 studs) ; capture `docs/screenshots/map-dojo.jpg`. Scripts de test retirés. Reste : vrai match 3v3 (TEST-002) |
| 2026-12-05 | HUD-001 HUD de combat (playtest solo) | Colin (IA) | OK 10/10 | RoundEvent envoyé par le serveur affiché (score, compte à rebours) ; HUD Katana = Attaque, Blocage, Projection, Esquive, sans munitions ; HUD Shuriken = Attaque, Esquive, Recharge + munitions 6, sans dash ; munitions mises à jour ; barre de rechargement ; cooldown affiché ; compte à rebours, chrono 1:15, « Manche gagnée ! ». Capture `docs/screenshots/hud-combat-shuriken.jpg`. ClientMain 16/16. Scripts de test retirés. Reste : vrai match à 2 et vrai mobile (TEST-001) |
| 2026-12-05 | VFX-001 contrôleurs client (playtest solo) | Colin (IA) | OK 6/6 | Touches par classe (Katana sans recharge, Shuriken sans dash) ; effet de tir Shuriken créé côté client ; animation absente sans erreur ; tir et blocage envoyés par le client reçus et acceptés par le serveur ; ServerMain 22/22, ClientMain 15/15. Scripts de test retirés |
| 2026-12-05 | ANTI-001 MovementService (playtest solo, SEC-03) | Colin (IA) | OK 11/11 | Dash de 22 studs vers un mur à 10 studs : arrêt avant le mur ; déplacement libre de 10 studs exact ; aucun faux positif pendant les déplacements autorisés ; direction NaN ou nulle refusée ; téléportation de 60 studs détectée et joueur replacé ; plus de suivi après despawn ; ServerMain 21/21. Script de test retiré |
| 2026-12-05 | ROUND-001 RoundService (Server and Clients, 2 joueurs) | Colin (IA) | OK 26/26 | Specs invalides refusées (champs, roundsToWin 0, équipe C, doublon) ; `MatchInProgress` ; compte à rebours (entrées gelées, classe verrouillée), carte `Arena01` clonée puis retirée ; BO3 B/A/B tués → A gagne 2-1, 3 manches, stats (2 morts pour B) ; changement de classe accepté en `RoundEnd` et appliqué à la manche 2 ; BO5 → 3-0 ; forfait (équipe B absente) → `Forfeit` A ; `AbortMatch` ×2 → un seul `MatchEnded` `Aborted`. Non testé ici : fin au temps (90 s) et reconnexion. Script de test retiré |
| 2026-12-05 | COMBAT-006 ClassService + AbilityService (playtest solo) | Colin (IA) | OK 15/15 | Classe factice `ZTest` ajoutée avec seulement 2 modules (`Shared/Classes/ZTest`, `Combat/Abilities/ZTest`) → découverte auto ; `SetClass` classe inconnue refusée, Shuriken OK, refus pendant verrou de manche ; capacité `Poke` utilisée, cooldown respecté, capacité inconnue refusée, réutilisation après cooldown ; Katana `Slash` non encore codé → refus propre. Classe et scripts de test retirés ensuite. Relance après correctif DataService de Hugo : plus de kick, 14/14 services |
| 2026-12-05 | COMBAT-005 CombatService + Remotes/Combat (playtest solo, SEC-01 partiel) | Colin (IA) | OK 11/11 | 5 remotes créés ; classe inconnue refusée ; spawn → Idle 100 PV ; `SetBlocking(true)` du client → `Blocking`, puis `false` → `Idle` ; `UseAbility(123)`, `SetBlocking("oui")` rejetés par Net, capacité inconnue rejetée ; PV du Humanoid synchronisés ; `FighterDied` une seule fois ; despawn ; 8 `CombatEvent` reçus côté client ; ServerMain 11/11 services. Scripts de test temporaires supprimés |
| 2026-12-05 | COMBAT-004 DamageService (CMB-03, CMB-14) | Colin (IA) | OK 20/20 | dégâts = valeur donnée ; blocage ×0,2 (20 → 4) ; tir ami, auto-dégâts, NaN et négatif refusés ; invulnérabilité ; mort → `Dead`, `Died` émis une seule fois ; stats dégâts/kills/morts |
| 2026-12-05 | COMBAT-003 CooldownService (CMB-12) | Colin (IA) | OK 13/13 | durées lues dans la config ; 50 appels en rafale → 0 accepté ; cooldowns indépendants par capacité et par joueur ; `ResetPlayer` / `ResetAll` |
| 2026-12-05 | COMBAT-002 StateService (CMB-13 + règles de classe) | Colin (IA) | OK 20/20 | Attaquer/bloquer/esquiver exclusifs ; Shuriken jamais `Dashing` ni `Blocking` ; Katana jamais `Reloading` ; `Dead` → seulement par `Reset` ; retour auto à Idle (durée, Stunned depuis la config) ; playtest Run : ServerMain 5/5 services démarrés sans erreur |
| 2026-12-05 | COMBAT-001 (barre de commande Studio) | Colin (IA) | Réussi | `require` des 4 modules sans erreur ; `GetAll` = Katana,Shuriken ; `HasAbility("Shuriken","Dash")` = false ; `HasAbility("Katana","Dash")` = true ; `IsValid("Ninja")` = false ; configs gelées (écriture refusée). Avertissements `--!strict` (Script Analysis) non relus. |
| 2026-12-05 | CORE-003/004 unitaires (Signal, Trove, RateLimiter, 13 validateurs Net, GameConfig gelée) | Hugo (IA) | OK 20/20 | `execute_luau` en mode Edit |
| 2026-12-05 | DATA-04 migration d'un profil incomplet + refus d'une version future | Hugo (IA) | OK | `DataService._migrate` |
| 2026-12-05 | CORE-002 playtest : chargement des services, module en erreur isolé, ClientMain | Hugo (IA) | OK | modules de test supprimés ensuite |
| 2026-12-05 | DATA-001 en mode mémoire : copie isolée, Update atomique, `version`/`meta` protégés, IncrementStat, DataChanged | Hugo (IA) | OK | vrai DataStore **non testé** : accès API désactivé en Studio |
| 2026-12-05 | DATA-01 vrai DataStore : écriture + ForceSave, arrêt du playtest, nouveau playtest, valeur relue | Hugo (IA) | OK | accès API activé ; le verrou est bien libéré à l'arrêt (rechargement immédiat) |
| 2026-12-05 | DATA-02 arrêt du serveur (fin de playtest = BindToClose) | Hugo (IA) | OK | sauvegarde finale + libération du verrou |
| 2026-12-05 | SOC-001 : disponibilité, SetBusy, attribut KS_Status | Hugo (IA) | OK 4/4 | playtest |
| 2026-12-05 | PTY-01 à PTY-03 (+ format auto, groupe complet, recherche bloquante, refus, départ du serveur) | Hugo (IA) | OK 25/25 | joueurs **simulés** (userIds factices via `PartyService._hooks`) ; test à 2-3 vrais joueurs (Local Server) à refaire avec l'UI (UI-003) |
| 2026-12-05 | SEC-01 / SEC-02 sur `PartyAction` (action inconnue, chaîne trop longue, rafale de 12 appels) | Hugo (IA) | OK | refusés par Net, rate limit 5/s appliqué |
| 2026-12-05 | MMR-001 : 7 cas de calcul (égalité, incertitude, exploit, nul, 2v2, convergence) + ApplyResult sur un vrai profil, idempotence, Ranked ignoré, CMP-04 (aucun Remote) | Hugo (IA) | OK 12/12 | profil remis dans son état initial après le test |
| 2026-12-05 | MM-02, MM-07 et algorithme d'appariement (10 cas : fenêtre, élargissement, protection des nouveaux, duo gardé ensemble, équilibrage 2v2, 3v3, incomplet) | Hugo (IA) | OK 10/10 | `MatchmakingService.FindMatches` |
| 2026-12-05 | MM-05 + bout en bout Studio : ticket du vrai joueur dans MemoryStore, ticket simulé d'un autre serveur, match formé par le serveur élu, fiche BO3, tickets retirés, annulation | Hugo (IA) | OK 9/9 | téléportation sautée en Studio |
| — | MM-01, MM-03, MM-06, MM-08 avec téléportation réelle | — | Non exécuté | jeu publié + plusieurs comptes nécessaires (TEST-002) |
| 2026-12-05 | UI-002 à UI-004 en playtest PC (1496×753) : chargement, menu, page Jouer, verrou Ranked 0/10, recherche (chrono) puis annulation | Hugo (IA) | OK | captures `docs/screenshots/menu-jouer.jpg` et `menu-recherche.jpg` |
| — | UI-01 (téléphone, tablette, console) et UI-02 (manette) | — | Non exécuté | à faire avec l'émulateur d'appareils de Studio |
| 2026-12-05 | CMP-01 à CMP-03, CMP-05 à CMP-07 : rangs et divisions, Elo, déblocage à 10 victoires et règles anti-abus | Hugo (IA) | OK 23/23 | profil remis dans son état initial |
| 2026-12-05 | MM-04 : recherche Ranked refusée sans déblocage | Hugo (IA) | OK | playtest |
| 2026-12-05 | Verrou laissé par une ancienne session Studio (signalé par Colin) | Hugo (IA) | OK | profil chargé en 1,1 s au lieu d'un kick |
| 2026-12-05 | PRG-01, PRG-02, SHP-01 à SHP-03, INV-01 : XP et niveaux, récompenses de niveau, équipement, achats, double clic, gains de match | Hugo (IA) | OK 20/21 | 1 échec = erreur dans l'attendu du test (courbe 10→11 = 3162, pas 1000) ; commentaire de LevelConfig corrigé ; profil restauré |
| 2026-12-05 | MM-09, RND / MATCH : fiche retrouvée, joueur attendu / inconnu, équipe absente = annulation, application des résultats Unranked et Ranked, idempotence, match annulé | Hugo (IA) | OK 12/12 | Studio, fiche de test (`KS_TestMatchId`) ; profil restauré |
| — | INT-01 à INT-05 (match complet à 2 vrais joueurs, téléportations aller et retour) | — | Non exécuté | jeu publié + 2 comptes |
| 2026-12-05 | UI-005 à UI-010 en playtest PC : changement de classe (Shuriken → Katana, enregistré), pages Profil, Classement, Boutique (achat refusé faute de pièces, message affiché), écran de fin de match (résumé Ranked simulé) | Hugo (IA) | OK | captures `docs/screenshots/` ; inventaire et vue Ranked débloquée à revoir avec un profil réel |
| 2026-12-05 | MATCH-003 : opérations de patch, patch local unique, file d'un autre serveur appliquée et vidée, rejeu ignoré, joueur parti (équipe gagnante) = défaite Ranked hors ligne | Hugo (IA) | OK 9/9 | Studio, vrai DataStore ; profil restauré, files de test supprimées |
| 2026-12-05 | RANK-004 (classement écrit et relu, nom, rang, format invalide refusé côté serveur et via le Remote) et RANK-003 (fin de saison : récompenses du meilleur rang, réinitialisation douce, historique, pas de double récompense) | Hugo (IA) | OK 8/8 + Remote | entrée de test retirée du classement, profil restauré |
| 2026-12-05 | SOC-003 : 9 cas (invitation d'ami interserveurs, refus non-ami, réception, messages invalides, accepter = téléportation, arrivée = ajout au groupe, expiration) | Hugo (IA) | OK 9/9 | téléportation réelle à tester sur le jeu publié |
| 2026-12-05 | SEC-01 / SEC-02 sur tous les Remotes de Hugo (Core, Social, Competitive, Progression) | Hugo (IA) | OK | rien ne passe, profil inchangé ; Remotes/Combat = Colin |
| 2026-12-05 | UI-01 : menus sur Samsung Galaxy A06 (après version compacte) et iPad 10e génération | Hugo (IA) | OK | Xbox / manette (UI-02) pas encore vérifiés |
| 2026-12-05 | COS-003 : katana Or en boutique, achat, équipement | Hugo (IA) | OK 3/3 | profil restauré |
| — | DATA-03 (deux serveurs, même profil), DATA-05 (erreur DataStore simulée) | — | Non exécuté | nécessite le jeu publié / un outil de simulation : prévu en TEST-003 |
