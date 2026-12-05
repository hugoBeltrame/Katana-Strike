# HANDOFF — Katana Strike

> Résumé permanent pour reprendre le projet sans l'historique des conversations. À mettre à jour après chaque changement important.
> Dernière mise à jour : 2026-12-05 par Hugo (IA)

## Où en est le projet
- **Phase en cours** : P1 Organisation, documentation rédigée, **en attente de validation par Hugo** (ORG-001 « En vérification »).
- **Aucun script n'existe** et aucun ne doit être créé avant la validation.
- Place Studio : `82701005902580` (univers `10781226846`), vierge : Baseplate, SpawnLocation, éclairage par défaut.
- Dépôt : `hugoBeltrame/Katana-Strike`, branche `main`, contient `CLAUDE.md` + `docs/`.

## Décisions prises
- 2 développeurs : Hugo (systèmes, données, menus) et Colin (gameplay, combat, visuel, map). Voir D-001.
- Pas de Rojo : scripts dans Studio via MCP + Team Create, propriété des dossiers (D-002).
- Serveur autoritaire, seul DataService touche aux DataStores, valeurs dans les Config (D-003).
- Services `Init` / `Start` chargés par un bootstrap par côté (D-004).

## Décisions en attente (à trancher en ORG-003)
- D-005 matchmaking MemoryStore + serveur élu
- D-006 **une seule place** lobby + match (contredit la suggestion de CLAUDE.md §10)
- D-007 propriétaire de l'expérience (compte perso ou groupe)
- D-008 dossiers non listés dans CLAUDE.md (ClientMain, ReplicatedFirst, ServerStorage/Maps, Assets/Cosmetics, Lighting)
- D-009 règles anti-abus du déblocage Ranked
- D-010 algorithme MMR
- D-011 contrat MatchService ↔ RoundService : **validé par Colin**, avec les précisions de **D-012** à valider par Hugo

## Prochaines tâches
| Qui | Tâche |
|---|---|
| Hugo | Valider l'organisation (ORG-001), Team Create + accès Colin + API Services (ORG-002) |
| Hugo + Colin | Relire les contrats et trancher les décisions (ORG-003) |
| Hugo | CORE-001 arborescence, CORE-002 bootstrap, CORE-003/004 utilitaires et Net, DATA-001 |
| Colin | COMBAT-001 configs (dès CORE-001), MAP-002 arène d'entraînement, puis StateService / CooldownService |

## Points de vigilance
- Les tests interserveurs (MemoryStore, MessagingService, téléportation) exigent le jeu publié et plusieurs comptes.
- Activer « Enable Studio Access to API Services » avant DATA-001.
- Team Create : valider ses brouillons de scripts à la fin de chaque session.
