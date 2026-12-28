# Ce qui a retardé la livraison et comment mieux diagnostiquer les pannes

12 décembre 2026 · Relecture rétrospective assistée par IA

Le [bilan des incidents](2026-12-06-bilan-incidents.md) rassemble les rapports et les mesures disponibles. Ce billet raconte comment des problèmes qui semblaient isolés se sont enchaînés. Lorsqu’un récit manque dans les premiers billets, le lien renvoie à cette relecture datée.

<a id="cas-0"></a>

### Fondations et architecture

Dès [les fondations](2026-09-28-fondations.md), il fallait choisir entre ce qu’on prévoyait et ce qu’on pouvait démontrer. Le [désaccord du 28 septembre](../docs/transcriptions/2026-09-28-ci.md) sur la configuration de la CI donne un exemple concret du risque de lire une ancienne version. En octobre, une [ambiguïté sur les lieux](../docs/transcriptions/2026-10-17-lieux.md) a conduit à préciser la différence entre la liste dans le code et une table SQL.

Le [billet d’architecture](2026-10-13-architecture-donnees.md) décrit aussi deux obstacles à la disponibilité. PostgreSQL inaccessible produisait P1001. La cause de l’arrêt initial reste inconnue. La collision sur le port 3000 obligeait à déterminer quel processus répondait. Pour raccourcir le diagnostic, je vérifierais d’abord la base, puis le processus qui écoute et enfin la réponse publique. Une seule requête HTTP ne sépare pas ces trois causes.

<a id="cas-1"></a>

### Maintenance et compilation

Le moniteur passait localement et échouait dans la CI. Isoler les chemins système et prévoir l’absence d’un capteur a rendu le test portable. Les polices posaient un problème différent. Les tests passaient, puis la compilation dépendait de ressources externes. Les conserver localement a supprimé cette dépendance. Le contrôle du diff a ensuite relevé des espaces finaux dans les licences. Je vérifierais maintenant le diff et la compilation dans la même séquence avant de considérer l’intégration prête.

<a id="cas-2"></a>

### Historique et initialisation

L’identité nécessaire pour enregistrer une modification et l’authentification nécessaire pour la transmettre étaient deux problèmes distincts. La correction du premier ne débloquait pas le second. Le [billet de développement](https://github.com/Akatsuki-Protocol/boisbriand-entraide/blob/341f25407f147bfdb604974be9105ecc85d5c879/blog/2026-12-04-developpement.md) explique aussi le cas du verrou PostgreSQL. Après le succès des migrations, Prisma échouait encore sur le type void. Il a fallu séparer la prise de verrou de la lecture de données et exécuter la recette sur PostgreSQL.

<a id="cas-3"></a>

### Quand le contrôle de santé se trompe

Deux clients HTTP pouvaient donner des résultats différents. Une sonde qui conclut à tort à un échec peut provoquer un retour arrière inutile. Je comparerais la réponse de la sonde et celle d’un second client dans les mêmes conditions avant de modifier la stratégie de récupération.

<a id="cas-4"></a>

### Construire hors ligne

Le confinement a révélé les dépendances implicites de Node.js. Une fois l’environnement précisé, la génération Prisma dépendait encore de moteurs absents. Un test reposait également sur le contexte de l’hôte. Il fallait tester la propriété attendue indépendamment du chemin local.

La récupération des ressources a donc été séparée de leur utilisation. Les téléchargements pendant la construction rendaient l’essai hors ligne peu concluant. La préparation préalable du cache a déplacé le problème vers la vérification de sa provenance. Comparer une empreinte avec la référence de l’éditeur contrôle une correspondance, sans constituer une signature indépendante. Pour gagner du temps, je vérifierais chaque prérequis avant la compilation complète.

<a id="cas-5"></a>

### Rendu et performance

La divergence à l’hydratation de l’accueil demandait de stabiliser le premier rendu. Les mesures Lighthouse posaient une autre question. Le score mobile est passé de 75 à 73 et celui du bureau de 96 à 98. La comparaison décrite dans le [billet du J3](https://github.com/Akatsuki-Protocol/boisbriand-entraide/blob/341f25407f147bfdb604974be9105ecc85d5c879/blog/2026-12-04-developpement.md) ne permet pas d’isoler un effet réseau. Pour chaque changement, je répéterais les audits sur les deux profils en conservant les autres paramètres.

<a id="cas-6"></a>

### Coût des essais et décision d’arrêt

De tous les incidents du projet, c’est la tentative de réplication continue du journal de transactions PostgreSQL (WAL) qui m’a pris le plus de temps. Je peux la placer en tête de mon bilan, mais je n’ai pas chronométré les heures consacrées à ce travail. Le WAL a mobilisé une expérimentation de restauration en laboratoire sans aboutir à l’intégration visée en production. Le confinement a exigé plusieurs cycles de correction. L’[ADR 010](../docs/adr/010-abandon-wal.md) explique le choix de limiter la complexité opérationnelle.

Les 577 secondes de livraison et les 734 secondes d’observation de la [session de décembre](../docs/transcriptions/2026-12-05-livraison.md) mesurent des processus distincts. Ces valeurs ne mesurent pas les heures de travail humain. Je ne peux donc pas en déduire un classement horaire des autres difficultés. Si je reprenais cet essai, je fixerais avant le premier test une limite de temps et un critère d’arrêt. Je demanderais une restauration complète, mesurée et reproductible dans un environnement représentatif avant de poursuivre l’intégration. Pour les autres incidents, je fixerais une durée maximale par expérimentation et je noterais séparément le temps de diagnostic, le temps machine et l’indisponibilité.

[Retour au bilan final](2026-12-06-bilan-final.md)
