# Jalon 3 · Lire la progression dans Git

Complément du 12 décembre 2026. Le point de départ retenu est la révision de J2 c65aa33, le 3 décembre. La chronologie archivée de main se termine à [1f8d5b3](https://github.com/Akatsuki-Protocol/boisbriand-entraide/commit/1f8d5b374ea743c776a9b1285e958ad79f29b151) le 9 décembre. Les dates suivent le fuseau des auteurs. Les fusions sont comptées séparément des commits de branche.

## Du problème initial à la validation

| PR | Branche | Commits de branche | Fichiers listés | Lignes ajoutées / retirées | Fusion | Ouverture → fusion |
|---|---|---:|---:|---:|---|---:|
| [#16](https://github.com/Akatsuki-Protocol/boisbriand-entraide/pull/16) | feat/maintenance-autonome | 9 | 20 | +740 / −9 | [dc41101](https://github.com/Akatsuki-Protocol/boisbriand-entraide/commit/dc4110147eba3220305a5b6e67c4f7fedadf82b9) | 148 s |
| [#17](https://github.com/Akatsuki-Protocol/boisbriand-entraide/pull/17) | feat/performance-medias | 3 | 7 | +189 / −11 | [d7af14c](https://github.com/Akatsuki-Protocol/boisbriand-entraide/commit/d7af14ca811134a4e5f74dc8756104e361679c30) | 60 s |
| [#18](https://github.com/Akatsuki-Protocol/boisbriand-entraide/pull/18) | feat/recherche-annonces | 5 | 10 | +822 / −6 | [9ca37a7](https://github.com/Akatsuki-Protocol/boisbriand-entraide/commit/9ca37a7223246e8c5bc04209b1a17153b36de481) | 67 s |
| [#19](https://github.com/Akatsuki-Protocol/boisbriand-entraide/pull/19) | fix/finalisation-maintenance | 4 | 17 | +559 / −6 | [b16cb4c](https://github.com/Akatsuki-Protocol/boisbriand-entraide/commit/b16cb4cc6424c5cb0e03bcb072ab45934011512d) | 19 s |
| [#20](https://github.com/Akatsuki-Protocol/boisbriand-entraide/pull/20) | docs/bilan-maintenance | 1 | 2 | +126 / −0 | [2b80615](https://github.com/Akatsuki-Protocol/boisbriand-entraide/commit/2b80615d032685661e705b4fe1b8a18c35256f2a) | 12 s |
| [#21](https://github.com/Akatsuki-Protocol/boisbriand-entraide/pull/21) | fix/hydratation-accueil | 5 | 9 | +182 / −91 | [0bb133c](https://github.com/Akatsuki-Protocol/boisbriand-entraide/commit/0bb133cc1d5392973b37d38c9770e167a78a2b81) | 74 s |
| [#22](https://github.com/Akatsuki-Protocol/boisbriand-entraide/pull/22) | feat/seo-pwa | 1 | 14 | +269 / −0 | [63e7dde](https://github.com/Akatsuki-Protocol/boisbriand-entraide/commit/63e7ddebbffe0c9e44b14d762889cdfdd62c6c3b) | 103 s |
| [#23](https://github.com/Akatsuki-Protocol/boisbriand-entraide/pull/23) | feat/administration-rbac | 15 | 52 | +3431 / −187 | [b3210ca](https://github.com/Akatsuki-Protocol/boisbriand-entraide/commit/b3210ca8800b3ddfa994a1ddce6286bb4d261f02) | 66 s |
| [#24](https://github.com/Akatsuki-Protocol/boisbriand-entraide/pull/24) | docs/jalon3 | 5 | 11 | +548 / −0 | [48572bf](https://github.com/Akatsuki-Protocol/boisbriand-entraide/commit/48572bf625f8215e60b5fca680dbc27f8cdb0829) | 5 s |

Les neuf descriptions de PR sont présentes dans les exports. Les décomptes de fichiers et de lignes additionnent les entrées listées par PR. Une ligne modifiée plusieurs fois peut donc réapparaître. La taille du diff ne mesure pas la difficulté.

### Ce que les horodatages permettent de dire

Les durées ci-dessus proviennent des champs de création et de fusion des PR archivées. La PR 23 illustre la limite de cette mesure. Le 4 décembre, le premier commit de la branche porte l’heure de 8 h 05 min 46 s et le dernier celle de 12 h 07 min 50 s, heure du Québec. La PR a été ouverte à 12 h 10 min 50 s et fusionnée 66 secondes après. Les deux horodatages de commits ne mesurent pas le temps de travail effectif. Les 66 secondes ne prouvent pas une revue indépendante.

Cette PR regroupe 52 fichiers, dont 1 230 lignes ajoutées dans le dossier des tests. Si je recommençais, je séparerais le contrôle des permissions, la modération et l’initialisation du fondateur en trois PR. Chaque changement aurait alors un ensemble de tests plus facile à examiner avant fusion.

### Trois décisions lisibles dans les commits

- **Recherche, PR 18.** Filtrer uniquement les vingt annonces déjà chargées aurait masqué les résultats des autres pages. Le moteur côté serveur (106ed5f) précède le contrôle PostgreSQL (c72ad96), puis l’intégration des filtres dans l’interface (9c0028b). L’[ADR 005](adr/005-recherche-annonces.md) explique pourquoi un second critère de tri stabilise la pagination quand deux dates coïncident.
- **Visibilité, PR 22.** Les pages publiques doivent être découvrables sans encourager l’indexation des espaces personnels. Le commit a6400d2 réunit le plan du site et les directives d’indexation. L’[ADR 006](adr/006-seo-pwa-confidentialite.md) limite le plan à quatre pages. Une directive d’indexation ne remplace pas une autorisation serveur.
- **Administration, PR 23.** La politique de permissions et ses tests (e321ce2) précèdent les rôles persistants (36c7c37), les contrôles serveur (d87faae), les essais PostgreSQL (ea8acd0), puis l’initialisation du fondateur (7c87ea7). L’[ADR 007](adr/007-administration-rbac.md) conserve la proposition historique. Sa mise à jour indique que la décision a été acceptée, implémentée et déployée. La chronologie aide à situer les contrôles ajoutés avant la création du premier compte privilégié.

## Du filtre de recherche à la modération

La PR 18 crée le moteur et ses tests. La PR 23 touche de nouveau ces deux fichiers et ajoute [dix scénarios de visibilité](../tests/moderation-recherche.test.ts). La [requête](../src/domain/recherche.ts) doit sélectionner une annonce ouverte et non masquée. Le filtre sur le statut seul laisserait de côté la décision de modération. Ces tests inspectent la requête construite. Ils ne suffisent pas à valider toute la chaîne jusqu’à l’affichage.

### Expérience du 12 décembre sur une copie isolée

Source [56a5ffa](https://github.com/Akatsuki-Protocol/boisbriand-entraide/commit/56a5ffa3ad674e3c6477091ba94fd3922502ae3a), Windows, Node 24.13.0 et Vitest 5.1.2 disponible localement. Le verrou de dépendances du commit indique Vitest 2.1.9, indisponible hors ligne. Les résultats ne reproduisent donc pas exactement la CI. Aucun accès PostgreSQL ou à la production.

Les trois suites de référence totalisent 175 succès, dont 151 pour les [rôles](../tests/rbac.test.ts), 14 pour la [recherche](../tests/recherche.test.ts) et 10 pour la modération des résultats. Chaque variante ci-dessous modifie séparément la copie du moteur. Seule la suite de recherche est relancée sur ces variantes. Un échec indique ici que le test a détecté le changement volontaire.

| Variante testée | Échecs parmi 14 tests | Échecs parmi 15 avec le test proposé |
|---|---:|---:|
| Retrait du deuxième critère de tri | 1 | 2 |
| Retrait du plafond de page | 1 | 1 |
| Identifiant toujours croissant | 0 | 1 |

Le test proposé appelle `construireRequete(normaliserRecherche({ tri: "recent" }))` et attend `[{ createdAt: "desc" }, { id: "desc" }]` dans `orderBy`. Le code d’origine suit cette convention ; l’ADR 005 exige un ordre déterministe sans préciser le sens du départage. L’absence d’échec sur la troisième variante révèle donc un comportement non contraint par les tests, et non une violation démontrée de l’ADR. Après restauration du moteur, les trois suites réussissent à nouveau, 175/175 sans cet ajout et 176/176 avec lui. Le test supplémentaire reste une proposition séparée. Ces trois essais ciblés ne permettent pas d’estimer la couverture de l’application entière.

## Pourquoi deux inventaires donnent-ils des totaux différents ?

L’[inventaire du 4 décembre](jalon3/inventaire-git.md) inclut trois commits du 19 octobre et une correction de J2. Entre cette correction exclue et la fusion b3210ca incluse, 43 commits de branche et huit fusions donnent 51 entrées, toutes les 3 et 4 décembre. La PR 20 documente la maintenance. Les PR 24 et 25 ajoutent ensuite onze entrées documentaires, fusions comprises.

La chronologie de décembre élargit la période et le périmètre. Elle compte 34 entrées le 3, 25 le 4, 31 le 5, 16 le 6, 7 le 8 et 2 le 9. Voici le classement par objet principal d’après les sujets et les PR. Il ne s’agit pas d’une mesure du temps travaillé.

| Périmètre | Repère | Entrées |
|---|---|---:|
| Correction J2 | c65aa33 | 1 |
| Développement et documentation associée au J3 | PR 16 à 23 | 51 |
| Billet, décisions et preuves J3 | PR 24 et 25 | 11 |
| Compléments documentaires J3 | PR 47 et 48 | 2 |
| Livraison continue et maintenance | PR 26 à 30 | 27 |
| Architecture et documentation associées au J4 | PR 31 à 38 | 16 |
| Interface et supervision | PR 39 et 40 | 4 |
| Gouvernance et sécurité | licence, contributions et politique HTTP | 3 |
| **Total** | **Du 3 au 9 décembre** | **115** |

Le périmètre retenu pour le J3 regroupe donc 64 entrées (51 de développement et documentation associée, 13 de documentation supplémentaire, fusions comprises). Ce décompte décrit les traces Git selon leur objet, pas 64 développements indépendants. La continuité des travaux après le 4 décembre ne supprime pas la concentration du développement initial. Un meilleur suivi aurait consisté à consigner les incidents au moment du premier échec et à découper les validations au fil des semaines.

[Retour au billet](../blog/2026-12-04-developpement.md)
