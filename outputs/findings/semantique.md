# Axe 5 — Sémantique : sentiment, agressivité, sentiment par narratif

*Corpus : 35 396 posts X/Twitter, 19 mars – 1er mai 2026. `Sentiment` est une colonne pré-calculée du corpus (négatif/neutre/positif), utilisée telle quelle. Chiffres calculés via `src/analysis.py` (`sentiment_timeline`, `aggressiveness_timeline`, `sentiment_by_narrative`) — voir `notebooks/02d_coordination_semantique.py`.*

## Chiffres clés

- Sur l'ensemble du corpus, le sentiment **négatif** domine largement les journées de crise : **28,1 % le 26 mars, 34,3 % le 27 mars** (jour du pic de volume), contre 29,4 %/42,1 % les 24-25 mars (baseline, sur de très petits volumes : 17 et 19 posts, donc peu fiables statistiquement).
- Le narratif **`defense_ultia_harcelement`** concentre la plus forte part de sentiment négatif : **52,0 %** (472 négatifs / 907 posts taggés), suivi de **`copinage_favoritisme`** à **45,9 %** (3 776 négatifs / 8 225 posts).
- Le narratif **`suspension_fonds`** a la part négative la plus faible (**2,4 %**) — cohérent avec un narratif majoritairement informatif/factuel (annonce institutionnelle relayée) plutôt que polémique.
- Lexique d'agressivité manuel : **32 termes**. Part de posts agressifs au pic : **8,9 % le 27 mars** (647/7 303), avec un pic local à **18,8 % le 29 mars** (926/4 932) et **19,0 % le 8 avril** (188/992, jour de l'annonce de suspension du fonds).

## Évolution du sentiment

La part de sentiment négatif reste élevée tout au long de la phase aiguë de la crise (26-29 mars : entre 28 % et 41 %), sans hausse nette et continue juste avant l'annonce du 8 avril (la part négative du 6-7 avril, ~8-9 %, est même basse par rapport au reste de la période). L'essentiel de la négativité est donc concentré sur les deux pics de volume identifiés en Axe 1 (26-27 mars et 8-10 avril), plutôt que sur une montée progressive qui aurait précédé la décision de suspension du fonds — les données ne montrent pas de « montée en tension » mesurable dans les jours précédant le 8 avril, la négativité y bondit le jour même de l'annonce (37,8 % le 8 avril, contre 8-9 % les 6-7 avril).

## Agressivité

**Méthode.** `AGGRESSIVE_TERMS` est un **lexique manuel, construit empiriquement** par lecture d'un échantillon de posts non-retweet à sentiment négatif de ce corpus (voir méthode ci-dessous), rassemblant quatre registres : appels à la démission/au licenciement (« démission », « vire », « dégage »...), menaces (« menace », « tuer », « crever »), insultes directes (« merde », « débile », « pute », « nazi », « facho »...), et le lexique de la honte/du scandale (« honte », « pathétique », « ridicule », « hypocrite »...). Ce n'est **pas** un détecteur de toxicité généraliste : c'est une liste subjective, calée sur le vocabulaire observé dans ce corpus précis, dont la couverture et les faux positifs/négatifs n'ont pas été mesurés formellement.

**Évolution.** La part de posts agressifs suit globalement les pics de volume (8,9-13,1 % du 26 au 30 mars) avec un pic secondaire à 18,8 % le 29 mars et 19,0 % le 8 avril — jour de l'annonce de la suspension du fonds par le président du CNC, qui invoque explicitement dans son communiqué (cf. Axe 1, verbatim `SirenesFR` du 8 avril) « un niveau d'agressivité inédit, y compris sous la forme de menaces » ayant motivé sa décision.

**Lien avec l'accusation de cyberharcèlement.** Le narratif `defense_ultia_harcelement` (qui inclut les termes « harcèlement », « menace », « victime ») est, dans cette analyse, celui qui concentre la plus forte part de sentiment négatif (52,0 %) parmi tous les narratifs. Combiné à la part de posts agressifs mesurée autour du pic et de la 2e vague, ceci est **compatible avec** le constat, invoqué par le communiqué du 8 avril, d'un climat dégradé autour de l'affaire. Cela **ne permet pas d'établir**, à partir de ce seul lexique et de cette seule mesure de part de posts, l'existence ou l'ampleur réelle d'un harcèlement ciblé — la mesure porte sur la présence de vocabulaire hostile dans le corpus général, pas sur l'identification de messages adressés spécifiquement à une personne.

## Sentiment par narratif

| Narratif | Négatif | Neutre | Positif | Part négative |
|---|---|---|---|---|
| defense_ultia_harcelement | 472 | 260 | 175 | **52,0 %** |
| copinage_favoritisme | 3 776 | 4 408 | 41 | **45,9 %** |
| aucun narratif identifié | 2 705 | 5 236 | 638 | 31,5 % |
| argent_public | 6 111 | 14 791 | 276 | 28,9 % |
| censure_discrimination | 949 | 3 336 | 38 | 22,0 % |
| defense_cnc_institution | 7 | 24 | 1 | 21,9 % (n très faible, 32 posts) |
| suspension_fonds | 60 | 2 428 | 25 | 2,4 % |

Le narratif qui concentre le plus de négativité est **`defense_ultia_harcelement`** — logique, puisqu'il regroupe les posts évoquant des menaces/du harcèlement, un registre par nature associé à un sentiment négatif — suivi de **`copinage_favoritisme`**, le narratif le plus volumineux en nombre de posts (8 225), ce qui en fait le principal porteur de négativité en valeur absolue sur l'ensemble de la crise.

## Interprétation

La négativité du corpus est concentrée sur les deux pics de volume identifiés en Axe 1 (26-27 mars, 8-10 avril) plutôt que sur une montée progressive avant l'annonce de suspension du 8 avril, et le narratif `defense_ultia_harcelement` — qui porte l'accusation de harcèlement/menaces invoquée par le communiqué du CNC — affiche la part de sentiment négatif la plus élevée de tous les narratifs. Le lexique d'agressivité manuel, dont la part suit les mêmes pics, fournit un indice compatible avec un climat dégradé au moment de la 2e vague, sans pouvoir en établir la nature ou la cible précises.
