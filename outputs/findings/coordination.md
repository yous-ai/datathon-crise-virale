# Axe 4 — Coordination : textes dupliqués, bursts synchronisés

*Corpus : 35 396 posts X/Twitter, 19 mars – 1er mai 2026. Chiffres calculés via `src/analysis.py` (`duplicate_texts`, `burst_detection`) — voir `notebooks/02d_coordination_semantique.py`.*

## Méthode

`duplicate_texts` regroupe les posts **non-retweet** (les retweets sont des copies mécaniques de l'original, pas des occurrences indépendantes du même texte) partageant exactement le même `message_normalizer`, en écartant les textes vides ou trop courts (< 20 caractères, sinon des phrases génériques comme « oui » produiraient des faux groupes). `burst_detection` réutilise ce regroupement et cherche, pour chaque groupe, la fenêtre glissante de 10 minutes contenant le plus d'auteurs distincts.

Ces seuils (longueur minimale, fenêtre de 10 minutes, nombre d'auteurs) sont des **indicateurs heuristiques**, pas des preuves : un texte identique posté par plusieurs comptes peut aussi bien résulter d'un copier-coller organique d'un slogan ou d'un titre largement partagé que d'une coordination organisée.

## Chiffres clés

- **Constat empirique central : aucun texte non-retweet n'est posté à l'identique par plus d'un auteur distinct dans ce corpus.** Avec le seuil par défaut du module (`min_authors=3`), `duplicate_texts` renvoie **0 groupe** ; il en va de même pour `burst_detection` avec son seuil par défaut (`min_authors=5`) : **0 burst détecté**.
- Avec un seuil assoupli à titre illustratif (`min_authors=1`, c'est-à-dire tout texte non-retweet répété d'au moins 20 caractères, y compris par un seul auteur — republication du même contenu en QUOTE puis en REPLY, par exemple), on obtient 4 987 « groupes » d'un seul auteur chacun, utilisés uniquement pour produire les figures/tables (`coord_duplicats.png`, `coord_bursts.png`, `duplicats_top.csv`, `bursts.csv`) — ils ne constituent en rien un indice de coordination inter-comptes.
- Le plus gros « groupe » illustratif (1 auteur) est daté du 26 mars, jour du communiqué du CNC — cohérent avec la timeline de l'Axe 1 (`outputs/findings/propagation.md`), mais sans signal de synchronisation multi-comptes.

## Copier-coller

Aucun exemple de texte identique posté par plusieurs comptes distincts n'a été trouvé au seuil strict (`min_authors >= 2`). Les extraits en tête de `duplicats_top.csv` (seuil illustratif 1) sont chacun le fait d'un seul auteur (ex. republication d'un même message dans deux threads) et ne constituent pas un exemple de coordination inter-comptes.

## Synchronies

Pour la même raison, aucune fenêtre de 10 minutes ne rassemble plusieurs auteurs distincts postant un texte identique : `burst_detection` au seuil par défaut (5 auteurs) est vide. Le pic de volume du 26-27 mars (Axe 1) et la 2e vague du 8-10 avril sont donc portés, dans ce corpus, par des **retweets massifs de messages sources** (communiqué CNC, citations Twitch, chiffrages de subventions) plutôt que par des posts au texte identique publiés indépendamment par plusieurs comptes en même temps.

## Verdict nuancé

**Indices allant dans le sens d'une propagation non coordonnée (organique) :**
- Absence totale de texte non-retweet dupliqué entre auteurs distincts, à tout seuil raisonnable (>= 2 auteurs) — c'est l'indice le plus direct disponible dans ce corpus contre une coordination par messages préécrits identiques.
- La propagation du corpus est dominée par le retweet (86 %, cf. Axe 1), un mécanisme de partage natif de la plateforme, pas par du texte dupliqué manuellement.

**Limites de la méthode (ce qu'elle ne peut pas détecter) :**
- Une coordination n'a pas besoin de texte identique : des comptes coordonnés peuvent reformuler un même message dans leurs propres mots, ce qui échappe entièrement à une détection par égalité de chaîne de caractères. Cette analyse ne mesure que la duplication exacte, pas la similarité sémantique ou la coordination de timing sur des messages distincts.
- L'absence de duplication de texte ne permet donc pas d'exclure une coordination (par exemple une consigne informelle de sujet sans script de message).

**Conclusion prudente :** sur ce corpus et avec cette méthode (duplication exacte de texte, fenêtre de 10 minutes), **aucun indice de coordination par messages identiques n'est trouvé** — la propagation observée est compatible avec une amplification organique dominée par le retweet plutôt qu'avec une campagne de posts préécrits. Cela **ne permet pas d'affirmer** l'absence de toute forme de coordination (reformulation, consigne de sujet), qui échapperait à cette méthode ; l'analyse ne peut se prononcer que sur ce qu'elle mesure.
