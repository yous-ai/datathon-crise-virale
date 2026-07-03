# Axe 1 — Propagation : timeline, patient zéro, vitesse, vagues

*Corpus : 35 396 posts X/Twitter, 19 mars – 1er mai 2026 (100 % français). Chiffres calculés via `src/analysis.py` (fonctions `volume_timeline`, `crisis_metrics`, `original_posts`, `top_retweeted_authors`) — voir `notebooks/02a_propagation.py`.*

## Chiffres clés

- **Pic du 27 mars : 7 303 posts en une journée**, contre une moyenne de ~27 posts/jour sur la baseline pré-crise (19–25 mars) — soit environ **×270 le volume habituel**.
- **Doublé explosion 26–27 mars : 6 775 + 7 303 = 14 078 posts**, ~40 % du corpus total en 48 h.
- **Ignition en 24 h (25 → 26 mars) : ×356** (`explosion_factor_24h`, de 19 à 6 775 posts) — le vrai déclenchement de la crise : le passage de la baseline au raz-de-marée en une seule journée.
- **Croissance J-1 → pic (26 → 27 mars) : ×1,1** (`growth_factor_24h`) — le pic n'est pas le jour du communiqué mais le lendemain, quand l'amplification (retweets, reprises médias) dépasse la réaction à chaud. Ce ×1,1 compare deux journées déjà en pleine explosion ; à ne pas confondre avec l'ignition ×356 ci-dessus.
- **Demi-vie de la crise : 3 jours** — le volume journalier repasse sous 50 % du pic (< 3 652 posts) dès le 30 mars, malgré un rebond partiel le 29 mars (4 932 posts).
- **86 % du volume total est du retweet** (30 368/35 396 lignes) : la crise se propage par amplification, pas par création de contenu — cohérent avec seulement 671 posts ORIGINAL (2 %) sur toute la période.

## Timeline commentée

**Baseline (19–25 mars).** Volume quasi nul, ~0–90 posts/jour (moyenne ~27/j). Le corpus ne contient à ce stade que du bruit institutionnel habituel : comptes officiels (`LeCNC`, `Boxoffice_FR`) qui publient sur des sujets sans rapport (Printemps du Cinéma, Series Mania, missions administratives), et des comptes locaux hors-sujet (`samos_84`, actualité municipale). Aucun signal avant-coureur identifiable dans ces textes.

**Étincelle (26 mars, ~14h08).** Le communiqué du CNC annonçant la fin des fonctions d'Ultia est publié à 14h08 (`LeCNC`, statut le plus retweeté de la journée avec 1 735 partages / 19 503 likes). Le zoom horaire montre le volume grimper de quasi-zéro à ~130 posts/h dès 12h-13h (relais du sujet Twitch en amont), puis franchir 700 posts/h juste après le communiqué. Dans les mêmes heures apparaissent les comptes qui vont porter le narratif principal du jour : `GuilhemCarayon` ("elle distribue l'argent du CNC à ses copains de gauche"), `ojim_france` (liste de subventions à des médias "d'extrême gauche"), `SirenesFR` (fils d'infos "FLASH" très repris), `LeDindonFiscal` (chiffrage des aides CNC Talent).

**Pic (27 mars, 7 303 posts).** Le volume dépasse celui du 26 mars (×1,1) : la première journée est la réaction directe, la seconde porte l'amplification (retweets massifs des messages du 26, reprises et threads argumentés comme celui de `BrivaelFr`).

**Décrue (28 mars – 2 avril).** Chute rapide : 3 988 (28 mars) → 4 932 (rebond le 29, probablement lié à de nouveaux relais ou approfondissements) → 2 012 → 1 356 → 1 158 → 353 (2 avril). La demi-vie (retour sous 3 652 posts/j) est atteinte le 30 mars, 3 jours après le pic.

**Vague secondaire (8–10 avril, ~2 504 posts).** Après une phase basse (~150–350 posts/j début avril), le volume remonte à 992 (8 avril), 803 (9 avril), 709 (10 avril). Les textes de ces jours confirment sans ambiguïté le déclencheur attendu : l'annonce, le 8 avril, de la **suspension de la commission du « Fonds d'aide à la création sur les plateformes sociales »** par le président du CNC Gaëtan Bruel (voir Verbatims). Le sujet reste corrélé à l'affaire Ultia mais s'étend aussi, dans une minorité de posts, à un débat plus large sur le financement public de la création (loi IA du Sénat, cas Jean Massiet/Backseat).

**Rebonds mineurs (19 avril : 517 ; 26 avril : 305 ; 1er mai : 300).** Répliques de faible amplitude, non investiguées en détail dans cet axe (hors périmètre — cf. axes Narratifs/Acteurs).

## Patient zéro

Les 10 premiers posts ORIGINAL du corpus (19–20 mars) n'ont **aucun rapport avec la crise** : ce sont des publications de routine d'un compte municipal (`samos_84`, cérémonies locales) et du compte officiel `LeCNC` (Printemps du Cinéma, Series Mania, mission court métrage). Il n'y a pas de "signal faible" détectable dans les ORIGINAL avant le 26 mars — la baseline est un simple fond de bruit sans lien avec Ultia. Table complète : `outputs/tables/patient_zero_top10.csv`.

**Qui a allumé la mèche.** Le compte `TwitchGauchiste` publie le 26 mars à 08h25 un montage de citations d'Ultia extraites de son live Twitch ("Si demain Rivenzi il poste un projet pour le CNC... je vais 'saucer' le projet !"), avec le contexte et la liste des bénéficiaires précédents du fonds CNC Talent. C'est l'un des tout premiers posts du 26 mars à circuler (967 partages pour la version relayée par `CerfiaFR`). Le communiqué officiel du CNC (`LeCNC`, 14h08) suit et devient lui-même le post le plus retweeté de la journée (1 735 partages) — il confirme et amplifie plutôt qu'il ne déclenche.

**Qui a mis l'essence.** Une poignée de comptes publient dans les heures qui suivent des posts ORIGINAL à très fort volume de partages, qui structurent le narratif dominant : `GuilhemCarayon` (1 502 RT, cadrage politique direct), `ojim_france` (1 494 RT puis 1 254 RT reçus au total, chiffrage des subventions), `LeDindonFiscal` (1 450 RT, puis auteur le plus retweeté du corpus avec 1 544 RT reçus au total), `SirenesFR` (plusieurs "FLASH" très repris, 856 RT reçus au total). Le top 20 des auteurs les plus retweetés (`outputs/tables/top_retweeted_authors.csv`) est dominé par des comptes de commentaire politique et des comptes d'information alternative, pas par des comptes institutionnels — cohérent avec une propagation portée par l'amplification militante plutôt que par les médias traditionnels.

## Verbatims

- **`LeCNC`, 26 mars 14h08 (communiqué déclencheur, 1 735 RT / 19 503 likes)** : *« Le CNC a pris connaissance des déclarations publiques de la streameuse Ultia [...] Ces propos contreviennent manifestement à l'obligation de neutralité, d'indépendance et d'impartialité [...] En conséquence, le CNC a mis fin aux fonctions d'Ultia au sein de cette commission avec effet immédiat. »*
- **`TwitchGauchiste`, 26 mars 08h25 (citations sources du live, un des tout premiers posts du pic)** : *« Si c'est un projet proposé délibérément par quelqu'un d'extrême droite, désolé, ben non, en fait ! [...] Si demain Rivenzi [...] il poste un projet pour le CNC, [...] je vais être en mode : "Prends ta thune du CNC et fais ton projet !" » — Ultia*
- **`GuilhemCarayon`, 26 mars 12h30 (1 502 RT)** : *« Ultia [...] explique en totale impunité qu'elle distribue l'argent du CNC à ses copains de gauche et tranche selon son goût politique les projets qu'elle est amenée à juger. »*
- **`Sardoche_Lol`, 26 mars 08h54 (1 330 RT)** : *« À partir du centre-droit [...] Se font refuser tous les financements verrouillés par la gauche / À gauche [...] Se financent entre potes via le CNC / Définissez le fascisme. »*
- **`SirenesFR`, 8 avril 13h54 (annonce de la suspension, citant le président du CNC)** : *« Le 26 mars 2026, j'ai décidé de mettre fin aux fonctions d'une vidéaste [...] une polémique [...] n'a cessé de croître en intensité sur les réseaux sociaux et dans certains médias, jusqu'à atteindre un niveau d'agressivité inédit, y compris sous la forme de menaces [...] j'ai décidé par conséquent de suspendre ses travaux jusqu'à nouvel ordre. » — Gaëtan Bruel, président du CNC*
- **`BFMTV`, 8 avril 15h10 (relais média, 128 RT)** : *« Après "l'affaire Ultia", le CNC va suspendre sine die son fond d'aide à la création de vidéos sur Youtube et les réseaux sociaux »*
- **`TwitchGauchiste`, cite Jean Massiet, 8 avril 17h46 (105 RT)** : *« C'est un exemple de succès pour une campagne de har\*èlement... Une vraie campagne coordonnée d'extrême droite qui a donc porté ses fruits [...] Nous, on était déjà partis dans l'idée qu'on perdait le soutien du CNC pour Backseat, ce qui nous met dans la m\*rde [...] puisqu'on perd 10% du budget. »*

## Interprétation

La crise se déroule en deux temps distincts et non en un seul épisode : une étincelle le 26 mars (citations d'un live Twitch relayées, puis communiqué officiel du CNC) qui produit un pic d'amplification le lendemain avec une décrue rapide (demi-vie de 3 jours), suivie douze jours plus tard d'une deuxième vague déclenchée par une décision institutionnelle distincte — la suspension du fonds — qui relance mécaniquement le sujet sans atteindre l'intensité du pic initial. La dynamique de propagation est dominée par l'amplification (86 % de retweets, 2 % seulement de contenu original) plutôt que par la création de discours nouveau, et repose sur un nombre restreint de comptes à fort pouvoir de diffusion qui republient et recontextualisent un petit nombre de sources primaires (le live, le communiqué, quelques chiffrages de subventions).
