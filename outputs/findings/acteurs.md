# Axe 2 — Acteurs : tops, catégorisation, comptes suspects

*Corpus : 35 396 posts X/Twitter, 19 mars – 1er mai 2026, 10 437 auteurs uniques. Chiffres calculés via `src/analysis.py` (fonctions `top_accounts`, `account_profile`, `suspect_scores`, `categorize_account`) — voir `notebooks/02b_acteurs.py`.*

## Chiffres clés

- **Concentration modérée du volume brut** : les 10 comptes les plus actifs produisent **2,7 %** du volume total du corpus, les 50 comptes les plus actifs **9,0 %**. La grande majorité du volume (>90 %) vient donc d'une longue traîne de milliers de comptes peu actifs — pas d'un petit noyau qui écrirait "tout".
- **Concentration forte de l'amplification** : à l'inverse, un tout petit nombre de comptes concentre une part disproportionnée des retweets *reçus* — le top 10 des comptes les plus retweetés (`outputs/tables/top20_rt_recus.csv`) cumule plus de 13 000 RT reçus, contre 111 posts au maximum pour le compte le plus actif en volume. Ce sont deux populations largement différentes (1 seul chevauchement entre le top 30 posts et le top 30 RT reçus).
- **34 comptes** ont un score de suspicion ≥ 3 sur 4 (sur 138 comptes éligibles, ≥ 30 posts dans le corpus) — voir `outputs/tables/suspects_top20.csv` et la section Comptes suspects.
- **Catégorisation des 45 comptes majeurs identifiés** (union top 30 posts ∪ top 30 RT reçus, hors comptes jamais auteurs dans le corpus) : 23 "amplificateur hyperactif", 9 "anonyme", 7 "militant/communauté", 3 "influenceur", 2 "média", **1 "institutionnel" (`LeCNC`, le compte officiel du CNC — voir section Catégorisation)**.

## Trois classements, trois rôles

**Les spammeurs (top posts, `outputs/tables/top20_posts.csv`).** Le classement par volume de posts est dominé par des comptes à faible nombre de followers (quelques centaines à quelques milliers) qui publient à un rythme très élevé sur la période : `LaPravda99` (111 posts, 3 575 followers), `alain_co` (108 posts, 3 357 followers), `Alain_83740` (105 posts, 1 865 followers), `RabbinAvZemmour` (101 posts, 3 968 followers), `nraednioa` (97 posts, 3 515 followers). Aucun de ces comptes n'est vérifié. Leur `rt_share` est quasi systématiquement ≥ 0,97 (voir Comptes suspects) : ils republient massivement plutôt qu'ils ne créent.

**Les mégaphones (top RT reçus, `outputs/tables/top20_rt_recus.csv`).** Le classement par retweets reçus met en avant des comptes qui publient peu mais dont chaque post est très repris : `SirAfuera` (1 852 RT reçus), `LeDindonFiscal` (1 544 RT reçus, 38 posts), `ojim_france` (1 254 RT reçus, 10 posts), `jon_delorraine` et `anatolium` (>1 000 RT reçus chacun, jamais auteurs directs dans le corpus — seuls leurs RT par d'autres apparaissent). Certains de ces comptes ont un fort lectorat propre (`SirenesFR`, 106 234 followers ; `Sardoche_Lol`, 610 751 followers) : ce sont eux qui structurent le narratif dominant plutôt que ceux qui postent le plus.

**Les sources (top reach, `outputs/tables/top20_reach.csv`).** Le classement par reach cumulé fait apparaître des comptes à forte audience propre qui publient peu de messages mais très vus : `TwitchGauchiste` (5,79 M de reach cumulé, 13 posts, 35 465 followers, vérifié), `LeCNC` (3,81 M, 55 posts, 90 824 followers, vérifié — le compte officiel du CNC), `SirenesFR` (3,43 M), `regelegorila` (2,99 M), `Sardoche_Lol` (2,33 M, 610 751 followers). Ce classement est le plus proche d'une lecture "qui informe", à distinguer des deux précédents qui mesurent la répétition et l'amplification.

## Catégorisation

**Méthode.** `categorize_account(profile)` applique six règles dans un ordre fixe (premier match retenu) : (1) **institutionnel** si le handle correspond au motif "cnc" ou "officiel" (insensible à la casse) — vérifié **en premier**, avant média/influenceur, pour que la voix propre de l'institution reste visible dans une crise centrée sur le CNC ; (2) **média** si vérifié et followers ≥ 100 000 ; (3) **influenceur** si followers ≥ 50 000 (et pas déjà média, ni institutionnel) ; (4) **amplificateur hyperactif** si le score de suspicion (voir ci-dessous) est ≥ 3 ; (5) **militant/communauté** si ≥ 20 posts dans le corpus ; (6) **anonyme** en dernier recours. La catégorisation ci-dessous porte sur l'union du top 30 posts et du top 30 RT reçus (59 comptes), moins les 14 comptes jamais auteurs d'un post dans ce corpus (impossible à profiler avec `account_profile`, qui a besoin d'au moins une ligne `Author`) — soit **45 comptes catégorisés**. Table complète : `outputs/tables/categorisation_top_comptes.csv`.

| Catégorie | Nombre de comptes | Part du volume total du corpus |
|---|---|---|
| amplificateur hyperactif | 23 | 4,8 % |
| militant/communauté | 7 | 1,3 % |
| anonyme | 9 | 0,2 % |
| influenceur | 3 | 0,2 % |
| institutionnel | 1 | 0,2 % |
| média | 2 | 0,1 % |
| *(longue traîne, hors top 45)* | *~10 400 comptes* | *93,2 %* |

**Limites de la méthode (heuristique, pas une identification vérifiée).** Le motif "institutionnel" est un simple filtre textuel sur le handle : il capture `LeCNC` (le compte officiel du CNC, vérifié, 90 824 followers, 55 posts dans le corpus — désormais classé **institutionnel**, comme attendu, puisque la règle institutionnelle est évaluée en premier) mais aurait tout aussi bien pu capturer un compte de fan nommé `xxx_officiel` sans lien réel avec une institution : le filtre reste un simple test de sous-chaîne sur le nom de compte, pas une vérification d'identité. La catégorie "amplificateur hyperactif" dépend entièrement des quatre seuils arbitraires de `suspect_scores` (voir ci-dessous) : changer ces seuils change la catégorisation. Enfin, l'ordre des règles reste déterminant pour les autres catégories — un compte vérifié à gros score de suspicion sera classé "média" ou "influenceur" avant que le signal de suspicion soit pris en compte, ce qui est un choix délibéré (l'audience réelle prime sur le comportement) mais reste discutable.

## Comptes suspects

**Méthode et seuils (délibérément simples, pour rester explicables).** `suspect_scores(df, min_posts=30)` calcule, pour chaque compte ayant au moins 30 posts dans le corpus (138 comptes), quatre indicateurs booléens :
- `hyperactive` : ≥ 50 posts dans le corpus ;
- `low_audience` : < 1 000 followers ;
- `pure_amplifier` : part de retweets (`rt_share`) > 0,95 ;
- `heavy_lifetime` : nombre de posts *lifetime* du compte (`X Posts`) > 100 000.

Le `score` est le nombre de conditions vraies (0 à 4). **34 comptes** ont un score ≥ 3.

**Profil type des comptes en tête du classement** (`outputs/tables/suspects_top20.csv`) : `3_V75`, `ppcs27`, `smav31`, `Pertubatio`, `Maminou63Annie`, `lamirhad`, `IzziVans` — tous à score 4/4, avec un `rt_share` de 1,00 (100 % de leurs posts sont des retweets, aucun contenu original), moins de 900 followers, et un nombre de posts lifetime allant de 123 000 à 275 000 sur l'ensemble de leur historique X (bien au-delà de leur activité observée dans ce corpus). Le reste du top 20 est occupé par des comptes à score 3/4, dont plusieurs des plus gros volumes de posts identifiés dans le classement "spammeurs" ci-dessus (`alain_co`, `Alain_83740`, `RabbinAvZemmour`, `nraednioa`).

**Formulation prudente, à respecter dans toute réutilisation de ces résultats.** Ces indicateurs décrivent un **profil compatible avec de l'amplification coordonnée ou automatisée** (faible audience propre, activité de republication quasi exclusive, volume de publication lifetime très élevé) — ils ne prouvent en aucun cas l'existence de bots ni d'une coordination organisée. Un compte humain très engagé sur ce sujet précis, sans followers ni contenu original, produirait exactement le même score. Le score est un **indice de priorisation pour investigation manuelle**, pas une conclusion.

## Interprétation

Le corpus distingue nettement trois rôles qui ne se recoupent quasiment jamais chez les mêmes comptes : une longue traîne de milliers de comptes ordinaires qui portent l'essentiel du volume brut, une poignée de comptes à très fort `rt_share` et faible audience qui republient de façon quasi automatique (les "amplificateurs hyperactifs"), et un nombre restreint de comptes à forte audience propre (vérifiés ou non) qui produisent le contenu le plus vu et le plus repris. La propagation de cette crise repose donc moins sur un volume massif de créateurs de contenu que sur l'articulation entre quelques comptes à forte portée et un ensemble de comptes au profil répétitif qui en démultiplient la diffusion — un schéma cohérent avec l'axe Propagation (86 % de retweets sur l'ensemble du corpus).
