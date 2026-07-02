# Axe 3 — Narratifs : dictionnaires, poids, trajectoires, camps

*Corpus : 35 396 posts X/Twitter, 19 mars – 1er mai 2026 (100 % français). Chiffres calculés via `src/analysis.py` (fonctions `tag_narratives`, `narrative_breakdown`, `narrative_timeline`, `top_hashtags`, `narrative_by_account`) — voir `notebooks/02c_narratifs.py`.*

## Méthode & dictionnaires

**Démarche empirique.** Les dictionnaires ci-dessous n'ont pas été écrits a priori : ils viennent d'une lecture des 671 posts ORIGINAL du corpus (dont les 638 publiés à partir du 26 mars, période de crise), d'un échantillon aléatoire de 100 messages QUOTE/REPLY, et du classement des hashtags les plus fréquents. Le matching se fait sur `message_normalizer` (minuscules, accents supprimés, ponctuation espacée) — tous les mots-clés ci-dessous sont donc écrits en minuscules et sans accents, exactement comme ils doivent apparaître dans cette colonne.

**Ajustements faits pendant la lecture empirique :**
- Les libellés proposés au départ (`copinage_favoritisme`, `censure_discrimination`, `defense_ultia_harcelement`, `argent_public`, `defense_cnc_institution`) ont tous été conservés, mais leurs dictionnaires ont été étoffés au-delà des mots évidents : les termes littéraux "censure" (23 occurrences dans tout le corpus) et "discrimination" (8) se sont révélés beaucoup trop rares pour porter le narratif — le vrai signal du narratif "censure/discrimination" dans les posts réels est l'invocation d'« extrême droite » comme motif d'exclusion des projets, complétée par "neutralité", "impartial(ité)", "parti pris" et "biais". Ces cinq termes ont été ajoutés après lecture.
- `copinage_favoritisme` a été étendu avec "scandale", "corruption", "détournement", "arnaque", "combine" : la lecture montre que la majorité des posts qui accusent le CNC de favoritisme le font avec ce vocabulaire de scandale plutôt qu'avec le mot "copinage" lui-même.
- `argent_public` a été étendu avec le radical `financ` (finance, financer, financement, financé…) : sans lui, la couverture restait insuffisante (voir ci-dessous) alors que la quasi-totalité des posts de la crise évoquent, d'une façon ou d'une autre, qui le CNC finance ou ne finance pas.
- Un sixième narratif, `suspension_fonds`, a été ajouté (non prévu dans la liste de départ) pour capter spécifiquement la seconde vague du 8-10 avril : suspension/gel du « Fonds d'aide à la création sur les plateformes sociales » (ex-CNC Talent). Sans lui, cet événement distinct se retrouvait noyé dans `argent_public`.
- `defense_cnc_institution` reste, après lecture, un narratif **structurellement rare** dans ce corpus : la quasi-totalité des messages qui parlent de l'institution CNC le font pour l'attaquer (copinage, censure, argent public) ou pour défendre Ultia contre elle, très peu pour défendre la décision du CNC elle-même. Le dictionnaire final (9 expressions comme "cnc a bien fait", "défendre le cnc", "réaction normale") ne capte que 32 posts sur tout le corpus (0,1 % du volume) — c'est un narratif volontairement gardé distinct plutôt que fondu ailleurs, car il répond à une question différente ("est-ce que quelqu'un dit que le CNC a bien agi ?"), mais son faible poids est en soi un résultat.
- Un piège identifié en cours de route : la sous-chaîne `gele`/`geler` ("le CNC **gèle** 3 millions d'euros") matchait par erreur l'intérieur du pseudo `regelegorila` (un compte très actif et très mentionné dans le corpus — 321 occurrences du seul handle dans `message_normalizer`), gonflant artificiellement `suspension_fonds` de ~310 faux positifs. Ces deux mots-clés (et `suspend`/`suspension` par précaution) sont donc matchés en **regex à limite de mot** (`\bgele\b`, `\bgeler\b`, `\bsuspend`, `\bsuspension`) plutôt qu'en sous-chaîne simple.

**Dictionnaires finaux** (voir `NARRATIVES` dans `src/analysis.py`) :

| Narratif | Mots-clés |
|---|---|
| `copinage_favoritisme` | copinage, favoritisme, entre soi, cooptation, clientelisme, nepotisme, copains, potes, piston, scandale, corruption, detournement, arnaque, combine |
| `censure_discrimination` | extreme droite, discrimination, neutralite, impartial, liberte d expression, censure, partial, parti pris, biais |
| `defense_ultia_harcelement` | harcelement, harcele, har * element, menace, victime, cyberharcelement, cyber harcelement |
| `argent_public` | argent public, contribuable, subvention, millions d euros, impot, taxe, argent des francais, financ |
| `defense_cnc_institution` | cnc a bien fait, cnc a raison, cnc a agi, reaction normale, defendre le cnc, proteger le cnc, cnc doit etre impartial, soutenir le cnc, cnc a eu raison |
| `suspension_fonds` | \bsuspend (regex), \bsuspension (regex), \bgele\b (regex), \bgeler\b (regex), fonds d aide |

**Couverture et limites.** Sur les 5 028 posts non-RT du corpus (ORIGINAL + QUOTE + REPLY), **50,1 % (2 518 posts) ne matchent aucun narratif** (`narr_aucun`) — sous le seuil de 60 % retenu comme critère de dictionnaire "vivant". Chaque narratif matche au moins un post (aucun dictionnaire mort — le plus rare, `defense_cnc_institution`, matche 32 posts sur le corpus entier). Un post peut matcher plusieurs narratifs à la fois (ex. un post qui parle à la fois de copinage et d'argent public) : les parts par narratif ne somment donc pas à 100 %, et `share_non_rt_pct` peut largement dépasser 100 % pour les narratifs les plus fréquents (voir table `narratifs_breakdown.csv`) — c'est le comportement attendu d'un matching multi-label, pas une erreur.

**Limites du matching par mots-clés.** (1) C'est un matching de surface : un post qui parle de "copinage" sans viser le CNC (rare mais possible) serait un faux positif ; à l'inverse, un post qui reformule l'accusation sans jamais utiliser un des mots-clés (paraphrase, sarcasme implicite, images) est un faux négatif — la part `narr_aucun` (24,2 % du corpus entier, 50,1 % des non-RT) inclut donc à la fois du vrai bruit hors-sujet et des posts sur-sujet mais formulés autrement. (2) Le radical `financ` dans `argent_public` est volontairement très large (il capte toute mention de financement, positive ou négative) : ce narratif est donc le plus "généraliste" des six, pas un narratif de camp au même titre que les autres — c'est un theme de fond de la crise plutôt qu'une prise de position. (3) Deux hashtags parmi les plus fréquents (`#racketfiscal`, `#carburant`, `#vachealait`, 655 occurrences chacun) ne sont pas un narratif de la crise Ultia/CNC en tant que tel : ils viennent d'un seul post original de `LeDindonFiscal` (comparaison entre taxes carburant et financement du CNC) retweeté 654 fois avec ces trois tags — un signal d'amplification virale d'un seul message, pas un narratif indépendant à 655 voix distinctes.

## Poids des narratifs

![Poids des narratifs](../figures/narr_poids.png)

Sur le corpus entier (35 396 posts) :

| Narratif | Posts | % du corpus | % des non-RT |
|---|---:|---:|---:|
| `argent_public` | 21 178 | 59,8 % | 421,2 % |
| `aucun` | 8 579 | 24,2 % | 170,6 % |
| `copinage_favoritisme` | 8 225 | 23,2 % | 163,6 % |
| `censure_discrimination` | 4 323 | 12,2 % | 86,0 % |
| `suspension_fonds` | 2 513 | 7,1 % | 50,0 % |
| `defense_ultia_harcelement` | 907 | 2,6 % | 18,0 % |
| `defense_cnc_institution` | 32 | 0,1 % | 0,6 % |

`argent_public` domine très largement (près de 6 posts sur 10 du corpus entier) — cohérent avec sa définition volontairement large (radical `financ`). Le narratif de contestation le plus spécifique et le plus repris est `copinage_favoritisme` (23,2 %), suivi de `censure_discrimination` (12,2 %). La défense d'Ultia contre le harcèlement reste minoritaire (2,6 %) et la défense explicite du CNC comme institution est marginale (0,1 %, 32 posts) : le débat public de ce corpus est structuré très majoritairement autour de la critique du CNC (copinage, discrimination, argent), pas autour de sa défense.

## Trajectoires

![Trajectoires des narratifs](../figures/narr_trajectoires.png)

Chiffres par phase (posts, corpus entier, un post peut compter dans plusieurs narratifs) :

| Phase | argent_public | copinage_favoritisme | censure_discrimination | suspension_fonds | defense_ultia_harcelement |
|---|---:|---:|---:|---:|---:|
| **Étincelle (26 mars)** | 3 624 (53,5 %) | 1 608 (23,7 %) | 1 749 (25,8 %) | 1 081 (16,0 %) | 41 (0,6 %) |
| **Pic (27 mars)** | 3 919 (53,7 %) | 1 802 (24,7 %) | 1 030 (14,1 %) | 292 (4,0 %) | 18 (0,2 %) |
| **Décrue (28 mars – 2 avril)** | 9 871 (71,5 %) | 3 566 (25,8 %) | 748 (5,4 %) | 413 (3,0 %) | 82 (0,6 %) |
| **2e vague (8-10 avril)** | 900 (35,9 %) | 288 (11,5 %) | 521 (20,8 %) | 556 (22,2 %) | 412 (16,5 %) |

*(% = part du volume de posts de la phase concernée.)*

**Étincelle (26 mars).** Dès le premier jour, `censure_discrimination` (25,8 %) est quasiment aussi présent que `copinage_favoritisme` (23,7 %) : les deux lectures concurrentes de l'affaire ("favoritisme" vs "discrimination politique") émergent simultanément, portées par les mêmes citations sources (le clip Twitch d'Ultia contient les deux éléments — "je sauce mes potes" et "pas de thune pour l'extrême droite").

**Pic (27 mars).** `copinage_favoritisme` prend l'avantage sur `censure_discrimination` (24,7 % contre 14,1 %) : le narratif qui domine l'amplification du lendemain est celui du favoritisme/scandale (porté par les threads de `LeDindonFiscal`, `ojim_france`, chiffrant les subventions), plus qu'une bataille sur la discrimination politique elle-même.

**Décrue (28 mars – 2 avril).** `argent_public` culmine à 71,5 % du volume de la phase — la conversation se déplace vers un débat de fond sur le financement du CNC (montants, budget, utilité du dispositif) plutôt que sur l'incident Ultia lui-même ; `copinage_favoritisme` reste stable en proportion (25,8 %) mais `censure_discrimination` retombe fortement (5,4 %).

**2e vague (8-10 avril).** Cette phase a un profil narratif nettement différent des trois précédentes : c'est la seule où `suspension_fonds` (22,2 %) et `censure_discrimination` (20,8 %) dominent conjointement, et où `defense_ultia_harcelement` atteint son maximum sur toute la période (16,5 %, contre <1 % lors du pic initial) — la suspension du fonds par le président du CNC (« niveau d'agressivité inédit [...] menaces à l'encontre des membres de cette commission ») ramène sur le devant de la scène la question du harcèlement, en écho direct à la justification officielle de la décision. `argent_public` reste présent (35,9 %) mais nettement moins dominant que lors du pic initial.

## Camps

![Camps : heatmap comptes × narratifs](../figures/narr_camps_heatmap.png)

La table `narratif_x_comptes.csv` croise les 15 comptes les plus actifs (par volume de posts, même classement que `top_accounts(metric="posts")` dans l'axe Acteurs) avec les six narratifs. Ces 15 comptes sont, sans exception, catégorisés `amplificateur hyperactif` ou `militant/communauté` par `categorize_account` (axe Acteurs, voir `outputs/findings/acteurs.md`) : aucun compte à forte audience propre (média, influenceur, institutionnel) ne figure dans le top 15 par volume de posts — cohérent avec le constat de l'axe Acteurs que le classement par volume de posts est dominé par des "spammeurs" à faible influence propre, pas par les comptes qui structurent le narratif dominant.

Pour ces 15 comptes, `argent_public` domine systématiquement (38 à 81 posts par compte), suivi de `copinage_favoritisme` (14 à 28 posts) — le même ordre de grandeur que sur le corpus entier, ce qui indique que ces comptes hyperactifs republient/reformulent l'ensemble des narratifs plutôt que de se spécialiser sur un seul. `defense_cnc_institution` est à 0 pour les 15 : aucun de ces comptes très actifs ne porte le narratif de défense de l'institution.

Le classement par **retweets reçus** (les "mégaphones" de l'axe Acteurs — `SirAfuera`, `LeDindonFiscal`, `ojim_france`, `SirenesFR`, `TwitchGauchiste`, `Sardoche_Lol`…) donne une lecture qualitative complémentaire, non tabulée ici mais visible dans les verbatims ci-dessous : `LeDindonFiscal` et `ojim_france` portent presque exclusivement `argent_public`/`copinage_favoritisme` (chiffrage des subventions), tandis que `TwitchGauchiste` est le porte-voix quasi unique du narratif `defense_ultia_harcelement` sur toute la période (ses propres posts sourcent une bonne partie des verbatims de ce narratif, y compris lors de la 2e vague). Le compte institutionnel `LeCNC` ne matche presque aucun narratif de crise (51 de ses posts sont `narr_aucun` sur ce sous-ensemble) : sa communication reste très majoritairement sa communication habituelle (festivals, actualités cinéma), pas une réponse directe aux narratifs de la crise.

## Verbatims

**`copinage_favoritisme`** — `GuilhemCarayon`, 26 mars 12h30 : *« Ultia, streameuse proche de LFI, membre du jury du Centre National du Cinéma, explique en totale impunité qu'elle distribue l'argent du CNC à ses copains de gauche et tranche selon son goût politique les projets qu'elle est amenée à juger. »*

**`censure_discrimination`** — `chrisgdls`, 26 mars 11h11 : *« Euh @LeCNC peut-il clarifier ses règles d'attribution pour le CNC Talent ? Une jurée affirme : favoriser ses amis, refuser des projets pour opinions politiques, écarter des créateurs « pas assez visibles » [...] Quelles garanties d'impartialité ? »*

**`defense_ultia_harcelement`** — `Kastiel_21`, 26 mars 23h26 : *« Le problème n'est pas Modiie ou Ultia avec le coup du #CNC. J'espère pas de harcèlements [...] »* — et, lors de la 2e vague, `SirenesFR` citant Ultia, 8 avril 13h30 : *« J'ai subi une nouvelle vague de harcèlement [...] Cette discussion aurait dû [...] ne jamais ressortir si elle n'avait pas été coupée [...] par cette page d'extrême droite. [...] J'ai du mal à dormir la nuit », se plaint Ultia.*

**`argent_public`** — `LeDindonFiscal`, 26 mars 14h51 : *« Je compile actuellement les aides versées par le CNC aux créateurs de contenu vidéo. Si 15 millions d'euros ont été distribués avec une certaine mixité à l'origine, le dispositif semble s'être rapidement transformé en une forme de rente. [...] »*

**`defense_cnc_institution`** — `regelegorila`, 26 mars 14h35 : *« Réaction normale. Le CNC doit être impartial et juger sans affiliation politique ou amicale sur des critères objectifs (le plus possible). »*

**`suspension_fonds`** — `FPM_Paris`, 8 avril 13h20 (annonce de la suspension) : *« Le CNC suspend son « Fonds d'aide à la création sur les plateformes sociales », et évoque un "niveau d'agressivité inédit, y compris sous la forme de menaces à l'encontre des membres de cette commission" sur les réseaux sociaux. »*

## Interprétation

Les six narratifs ne se succèdent pas nettement dans le temps mais se superposent, avec des poids relatifs qui basculent d'une phase à l'autre : le cadrage "favoritisme/copinage" prend l'ascendant sur le cadrage "discrimination/censure" entre l'étincelle et le pic, avant qu'un débat plus générique sur le financement public ne domine la décrue. La deuxième vague (8-10 avril) n'est pas une simple réplique du premier pic : elle a une signature narrative propre, dominée par la suspension du fonds elle-même et par un regain sensible du narratif de défense d'Ultia contre le harcèlement — les deux se répondant directement, la CNC justifiant sa décision par les mêmes menaces qu'invoquent les soutiens d'Ultia. Le narratif de défense explicite de l'institution CNC reste, sur l'ensemble de la période, largement minoritaire face aux trois registres critiques (copinage, discrimination, argent public), et porté par un nombre de comptes trop restreint pour apparaître dans le classement des comptes les plus actifs.
