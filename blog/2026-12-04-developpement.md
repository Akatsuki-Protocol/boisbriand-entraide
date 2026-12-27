# Jalon 3 — Développement et consolidation

Date : 4 décembre 2026

> Relecture finale du 27 décembre 2026, avec assistance IA : précisions sur la portée des observations et actualisation des liens. Les dates des travaux et des compléments historiques sont conservées.

> **Repères ajoutés le 12 décembre** · [Progression et PR](../docs/jalon3-progression.md) · [Session Prisma](../docs/transcriptions/2026-12-04-prisma.md) · [Session sur la maquette](../docs/transcriptions/2026-12-08-perimetre.md) · [Enquête Git](#enquete-git)

## Évolution depuis le jalon 2

Le développement d'Entraide Boisbriand s'est organisé
autour de chantiers visant à améliorer la robustesse,
la maintenabilité et la sécurité de l'application.

Cinq chantiers structurants ont été réalisés :

- Maintenance autonome et résilience.
- Optimisation des médias et des performances.
- Recherche, filtres et pagination.
- Visibilité, PWA et confidentialité.
- Administration et contrôle des accès RBAC.

Ces travaux sont documentés dans les Pull Requests
fusionnées et les décisions architecturales.

## Ce qui a bien fonctionné

La séparation des travaux en branches spécialisées
a facilité la validation des changements.

Des tests automatisés ont été ajoutés au fil des chantiers
pour vérifier des scénarios fonctionnels du projet.

**Précision du 12 décembre.** L’[ADR 007](../docs/adr/007-administration-rbac.md) rapporte 289 tests automatisés réussis lors de la dernière régression et 14 migrations PostgreSQL appliquées. La recette du fondateur comporte cinq contrôles distincts. Le nombre de tests réussis n'est pas un taux de couverture.

Les sauvegardes et les restaurations isolées
ont également permis de réduire les risques
associés aux interventions sur les données.

## Une difficulté de programmation

L'initialisation du premier administrateur a échoué :
Prisma signalait une erreur de désérialisation de `void`
avec `$queryRaw`. L'inspection du script a orienté le
diagnostic vers l'appel à `pg_advisory_xact_lock`,
qui acquiert un verrou transactionnel sans retourner
de valeur métier à lire.

Après le passage de cet appel à `$executeRaw`, les cinq
contrôles de la recette ont réussi selon la [transcription du 4 décembre](../docs/transcriptions/2026-12-04-prisma.md).
Ce résultat étaye le diagnostic dans le scénario testé,
sans démontrer une incompatibilité générale entre Prisma
et PostgreSQL.

Cette difficulté illustre l'importance de comprendre
les contrats entre les différentes couches logicielles.

Voir le [rapport d'incident Prisma](../docs/incidents/2026-12-04-prisma-verrou.md).

## Une difficulté avec Git

Les difficultés d'identité locale et d'authentification
distante ont nécessité de distinguer la configuration
des commits du mécanisme de publication GitHub.

Le passage à SSH a permis de poursuivre les publications.

Voir le [rapport Git](../docs/incidents/2026-12-03-authentification-git.md).

Le contrôle des fichiers indexés avec `git diff --cached --check` a signalé des espaces superflus dans les licences des polices locales. Le [rapport sur les licences](../docs/incidents/2026-12-03-controle-git.md) distingue le résultat vérifiable avec `git show --check c8b85cf` des commandes de correction qui manquent au journal. Le contrôle du commit final suppose que le clone contienne cet objet.

## Utilisation de l'intelligence artificielle

ChatGPT a contribué à proposer des architectures,
des commandes, des tests et des pistes de diagnostic.

Les propositions ont été confrontées aux résultats
obtenus sur le Raspberry Pi.

Certaines commandes ont échoué et ont nécessité
des corrections successives.

L'assistance ne constitue donc pas une garantie
de validité technique.

Les décisions sensibles, notamment les migrations,
les sauvegardes et l'initialisation du fondateur,
ont nécessité des contrôles spécifiques.

Ces deux documents sont des synthèses rétrospectives. Les extraits originaux et leur analyse figurent dans le complément du 12 décembre.

- [Maintenance autonome](../docs/transcriptions/2026-12-03-maintenance.md).
- [Administration RBAC](../docs/transcriptions/2026-12-04-rbac.md).

## Ce qui pourrait être amélioré

Une part importante du développement a été concentrée
sur les journées des 3 et 4 décembre.

Cette concentration limite la démonstration
d'une progression régulière sur plusieurs semaines.

Le tableau GitHub Projects a été consolidé
rétrospectivement le 4 décembre.

Pour les prochains travaux, une meilleure pratique
serait d'alimenter le tableau au fil des interventions
et de documenter les difficultés au moment
où elles surviennent.

Il serait également préférable de conserver
systématiquement les transcriptions et les preuves
techniques dès leur production.

## Limites observées le 4 décembre

- Performance mobile à réévaluer.
- Restauration intégrale de l'application à tester.
- Surveillance externe indépendante à compléter.
- Recette des formulaires administratifs à terminer.
- Mises à jour système à planifier.

Ces éléments restent dans le backlog.

## Conclusion

Le jalon a consolidé la maintenance, la recherche et les
contrôles d’accès. Les limites énumérées ci-dessus orientent
les validations du prochain jalon.

## Références

- [Historique Git](../docs/jalon3/inventaire-git.md).
- [Décisions architecturales](../docs/adr/).
- [GitHub Projects](https://github.com/users/Akatsuki-Protocol/projects/4).
- [Pull Requests](https://github.com/Akatsuki-Protocol/boisbriand-entraide/pulls?q=is%3Apr+is%3Amerged).


## Complément analytique — 5 décembre 2026

### Fiabilité : que démontre réellement un succès ?

Une réponse HTTP 200 confirme une réponse du service,
mais ne démontre pas son intégrité transactionnelle.
La distinction entre indicateurs et objectifs de service,
formalisée dans [Google SRE][sre], éclaire cette limite.

Les expériences PostgreSQL ont vérifié l'atomicité,
l'idempotence, l'unicité et la concurrence dans des
scénarios définis. La [matrice expérimentale][matrice]
distingue ces résultats des propriétés encore non démontrées.

**Enseignement :** tester une fonctionnalité ne suffit pas ;
il faut également vérifier les invariants qu'elle doit préserver.

### Abstraction : masquer la complexité ne la supprime pas

La fonction PostgreSQL [`pg_advisory_xact_lock`][postgres]
acquiert un verrou consultatif à portée transactionnelle
et retourne `void`. Dans le [contrat Prisma][prisma],
`$queryRaw` lit des résultats tandis que `$executeRaw`
renvoie un nombre de lignes affectées, sans désérialiser
un jeu de résultats métier.

Le changement de méthode pour le seul appel de verrouillage,
puis les cinq contrôles rapportés comme réussis, étayent le
diagnostic de désérialisation. La recette ne permet pas
d'isoler l'effet de ce changement ni de démontrer à elle seule
le comportement du verrou en concurrence.

**Enseignement :** lorsqu'une abstraction échoue,
examiner les interfaces entre les couches avant
de multiplier les corrections empiriques.

[Analyse de l'incident et preuves][incident].

### Performance : confronter l'hypothèse aux mesures

| Indicateur | Avant Bell | Après Bell |
|---|---:|---:|
| Performance mobile | 75 | 73 |
| Performance bureau | 96 | 98 |
| TBT mobile (ms) | 1405,5 | 1727,5 |

Le [Total Blocking Time][tbt] quantifie les portions
bloquantes des tâches longues du thread principal.

L'amélioration mobile attendue n'a pas été observée.
Les objectifs restent non atteints après le changement
de réseau. Les mesures limitées à un audit par condition
et les changements système concomitants ne permettent pas
d'attribuer ces écarts au réseau.

**Enseignement :** une hypothèse plausible doit rester
révisable. Les prochaines expériences isoleront les
coûts JavaScript, l'hydratation et la mise en page.

[Protocole, résultats et empreintes][bell].

### Intelligence artificielle : proposition ou démonstration ?

L'assistance IA accélère la formulation des solutions,
mais leur plausibilité ne garantit pas leur validité.

Proposition, expérience, observation et interprétation
constituent quatre étapes distinctes. Les erreurs
rencontrées imposent de vérifier les contrats techniques
et les résultats plutôt que d'accepter automatiquement
les recommandations.

**Enseignement :** conserver le jugement humain
et rendre les décisions vérifiables.

### Synthèse

La qualité logicielle repose autant sur les propriétés
démontrées que sur les fonctionnalités livrées.
Le prochain jalon devra prolonger cette démarche :
restauration intégrale, surveillance indépendante
et optimisation mobile mesurable.

[Index des preuves][index] ·
[Invariants métier][invariants] ·
[Reproduction Git][git].

[sre]: https://sre.google/sre-book/service-level-objectives/
[postgres]: https://www.postgresql.org/docs/16/explicit-locking.html
[prisma]: https://www.prisma.io/docs/orm/v6/prisma-client/using-raw-sql/raw-queries
[tbt]: https://developer.chrome.com/docs/lighthouse/performance/lighthouse-total-blocking-time
[matrice]: ../docs/jalon3/validation-experimentale.md
[incident]: ../docs/jalon3/analyse-prisma.md
[bell]: ../docs/performance/2026-12-05-audit-bell.md
[index]: ../docs/jalon3/index-preuves.md
[invariants]: ../docs/jalon3/invariants-metier.md
[git]: ../docs/jalon3/reproduction-git.md

## Complément du 12 décembre 2026 — Ce que les traces permettent de conclure

Cette relecture est rétrospective. Elle complète le billet des 4 et 5 décembre. Les comptes rendus précédents restent des synthèses. Les extraits du 4 et du 6 décembre proviennent du même fil. L’échange du 8 décembre sur la maquette provient d’une deuxième conversation. Les coupures sont indiquées dans chaque document. Les extraits des 6 et 8 décembre illustrent des apprentissages de méthode pendant la préparation du J4 ; ils ne sont pas comptés comme développement du J3.

### Quel test manquait à la recherche ?

Le tri des annonces a deux critères. Quand deux annonces ont la même date, l’identifiant les départage. Le [test existant](../tests/recherche.test.ts) vérifie les deux critères dans le sens « ancien ». Que se passe-t-il si, en mode « récent », la date est bien décroissante mais les identifiants restent croissants ?

Lors de la vérification assistée du 12 décembre, les 14 tests de recherche ont tous réussi sur une copie modifiée de cette façon. Le tri restait déterministe, mais la direction du deuxième critère avait changé à l’insu de la suite. Un test supplémentaire qui vérifie que la date et l’identifiant sont tous deux triés en ordre décroissant a détecté cette modification. Sur le [code d’origine](../src/domain/recherche.ts), il réussit.

Cette expérience montre que les 14 tests ne contraignaient pas le sens du tri par identifiant en mode récent. L’ADR 005 exige un ordre déterministe, mais ne spécifie pas ce sens. Le mutant n’est donc pas une non-conformité démontrée à l’ADR : le test proposé rend explicite un comportement du code d’origine. Le comportement modifié a été introduit uniquement pour l’expérience. Si je reprenais cette fonctionnalité, je préciserais dès l’ADR le sens attendu pour les égalités dans chaque mode. Je vérifierais ensuite ce contrat aux deux extrémités de la pagination. Le [protocole et ses limites](../docs/jalon3-progression.md) précisent ce qui a réellement été testé.

### Quel résultat prouve la correction du verrou ?

Le 4 décembre, la première initialisation du fondateur s’interrompt après les migrations. Le message de Prisma cite `$queryRaw` et la désérialisation de `void`. Pour localiser le problème, il faut distinguer les deux appels SQL du [script](../scripts/initialiser-fondateur.cjs). Le premier prend un verrou avec `pg_advisory_xact_lock`. Le suivant lit des données. Seul le premier appelle une fonction qui ne fournit aucune valeur métier à lire.

Le message propose une conversion de type. Ici, c’est la lecture du résultat du verrou qui est inutile, et non l’acquisition du verrou elle-même. Le correctif passe le verrou à `tx.$executeRaw` dans la même transaction et conserve la lecture séparée. Cette distinction explique pourquoi modifier toutes les requêtes aurait été une erreur.

Dans la [séquence Prisma du 4 décembre](../docs/transcriptions/2026-12-04-prisma.md), l’assistant attribue d’emblée l’échec à une cause exclusive. Cette assurance dépassait la preuve disponible. Le deuxième retour de syntaxe répétait le contrôle précédent. Seule la recette suivante a exercé le scénario sur PostgreSQL et vérifié la confirmation, l’initialisation, l’idempotence, le refus d’un second fondateur et les contrôles de rôles, de sessions et d’audit. Le commit [7c87ea7](https://github.com/Akatsuki-Protocol/boisbriand-entraide/commit/7c87ea7416849ba47fec1d8a0091015738375f65) introduit le script corrigé dans la [PR 23](https://github.com/Akatsuki-Protocol/boisbriand-entraide/pull/23). La version en échec n’y figure pas. Cette recette ne mesure donc pas isolément l’effet de la modification.

<a id="enquete-git"></a>

### Git — pourquoi la recherche renvoyait-elle la PR 40 au lieu de la PR 23 ?

**Enquête du 12 décembre sur une modification du J3.** En vérifiant le billet avec assistance IA, une contradiction est apparue. Le journal de création du 4 décembre donne `7c87ea7` pour le script du fondateur. Dans la copie locale, la recherche de la ligne de verrouillage ne remontait qu’à une fusion du 8 décembre concernant le thème graphique.

**Avant.** Voici les commandes exécutées sous Windows PowerShell depuis le dépôt, en lecture seule. La référence locale `origin/main` désignait `56a5ffa`.

```powershell
git log origin/main --format="%h %s" -S'pg_advisory_xact_lock' -- scripts/initialiser-fondateur.cjs
git rev-parse --verify '7c87ea7^{commit}'
git rev-parse --is-shallow-repository
git rev-list --count origin/main
```

Les résultats, dans le même ordre, étaient les suivants.

```text
ab89cc1 Merge pull request #40 from AlexyaSnow/feat/nordic-reconciled-20261208-103156
fatal: Needed a single revision
true
3
```

La recherche avec `-S` repère les changements du nombre d’occurrences d’une chaîne. Ici, Git ne voyait que trois révisions. À la limite de ce clone superficiel, il ne disposait plus du parent à comparer. Attribuer l’ajout du verrou à la PR 40 sur cette seule base aurait donc été une erreur.

**Recherche de la modification.** Le dépôt contient aussi un inventaire écrit avant cette limite. Il reste consultable dans l’arbre de fichiers du 8 décembre, même quand l’objet Git recherché manque localement.

```powershell
git grep -n -F '7c87ea7' origin/main -- docs/jalon3/inventaire-git.md docs/jalon3/preuves
git grep -n -F 'b3210ca' origin/main -- docs/jalon3/inventaire-git.md
git ls-tree origin/main -- scripts/initialiser-fondateur.cjs docs/securite/initialisation-fondateur.md
```

**Après.** Les lignes 29 et 30 de [l’inventaire versionné](../docs/jalon3/inventaire-git.md) situent l’initialisation à `7c87ea7`, puis la fusion de la branche `feat/administration-rbac` à `b3210ca`. L’[extrait de la recette 76B3](../docs/transcriptions/2026-12-04-prisma.md) nomme les deux fichiers créés et rapporte 121 insertions. L’export de la [PR 23](https://github.com/Akatsuki-Protocol/boisbriand-entraide/pull/23) contient le même commit et recense 81 lignes ajoutées au script et 40 à sa documentation. Enfin, `ls-tree` retrouve les deux fichiers dans la copie du 8 décembre. Le script y correspond à l’objet de contenu `571c2062`.

Les recoupements situent la modification dans le commit `7c87ea7` de la PR 23. Le clone reste superficiel, à la même révision. Ces recoupements ne permettent pas de comparer directement les octets du script initial à ceux du 8 décembre. Si je recommençais cette recherche, je vérifierais la profondeur de l’historique avant d’attribuer une ligne à un commit.

### Une reprise distincte lors de la préparation du J4

Le 6 décembre, Git a refusé de recréer la branche `docs/j4-10-bilan-ia`. Le [diagnostic de reprise](../docs/transcriptions/2026-12-06-branche.md) signalait que le billet existait à `08f7e77` et que la [PR 34](https://github.com/Akatsuki-Protocol/boisbriand-entraide/pull/34) était ouverte. La procédure proposée prévoyait de vérifier la révision attendue avant la fusion. Le bilan rapporte une fusion à `b786d9a` et un répertoire principal stable. Il ne permet pas de confirmer quelle branche du script conditionnel a été exécutée. Il aurait fallu commencer par chercher la PR existante avant de tenter une nouvelle création.

### Quand interrompre une proposition de l’assistant ?

Le 8 décembre, le contrôle Git signale un espace final à la ligne 168 de `app/page.tsx`. L’assistant propose de nettoyer toutes les lignes et annonce une nouvelle comparaison visuelle. Dans [l’échange sur la maquette](../docs/transcriptions/2026-12-08-perimetre.md), je refuse de rouvrir le choix graphique déjà approuvé. Le retour suivant rapporte un contrôle du diff réussi et une branche principale inchangée. Ce résultat ne dit pas quelles lignes ont été nettoyées. Pour une prochaine correction, je demanderais le diff ciblé avant de valider un nettoyage aussi large.

La sélection des extraits, la rédaction de ce complément, l’enquête Git et les essais du 12 décembre ont été réalisés avec assistance IA. Les interprétations ci-dessus sont distinctes des extraits historiques.
