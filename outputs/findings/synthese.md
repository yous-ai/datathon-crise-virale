# Synthèse — Crise Ultia × CNC

*Corpus : 35 396 posts X/Twitter, 19 mars – 1er mai 2026, 10 437 auteurs uniques (100 % français). Synthèse des cinq axes d'analyse (`outputs/findings/propagation.md`, `acteurs.md`, `narratifs.md`, `coordination.md`, `semantique.md`).*

## La grille des 5 axes

**Propagation.** La crise démarre le 26 mars (citations d'un live Twitch d'Ultia, puis communiqué du CNC à 14h08) et atteint son pic le lendemain, avec une décrue rapide puis une deuxième vague le 8-10 avril déclenchée par la suspension du fonds. **Pic du 27 mars : 7 303 posts en une journée, soit environ ×270 le volume habituel** (source : propagation.md).

**Acteurs.** Trois populations de comptes ne se recoupent presque jamais : une longue traîne qui porte le volume brut, des « amplificateurs hyperactifs » à faible audience et fort taux de retweet, et un petit nombre de comptes à forte audience propre qui structurent le narratif dominant. **34 comptes ont un score de suspicion ≥ 3 sur 4** (sur 138 comptes éligibles) (source : acteurs.md).

**Narratifs.** Six narratifs coexistent et se superposent plutôt que de se succéder, avec des poids qui basculent selon les phases (favoritisme puis argent public puis, en 2e vague, suspension du fonds et harcèlement). **Le narratif de défense explicite du CNC comme institution ne matche que 32 posts sur tout le corpus (0,1 % du volume)** (source : narratifs.md).

**Coordination.** La recherche de textes identiques postés par plusieurs comptes distincts et de bursts synchronisés ne trouve aucun signal. **Aucun texte non-retweet n'est posté à l'identique par plus d'un auteur distinct dans ce corpus : `duplicate_texts` renvoie 0 groupe au seuil par défaut, et `burst_detection` renvoie 0 burst détecté** (source : coordination.md). Cela ne permet pas d'exclure toute forme de coordination (reformulation, consigne de sujet) mais aucun indice de copier-coller organisé n'est présent.

**Sémantique.** Le sentiment négatif domine les journées de crise et le narratif de défense d'Ultia contre le harcèlement concentre la plus forte proportion de négativité. **`defense_ultia_harcelement` : 52,0 % de sentiment négatif (472 négatifs / 907 posts taggés)**, la part la plus élevée de tous les narratifs (source : semantique.md).

## 3 chiffres clés

**×270** — Le volume du 27 mars (7 303 posts) est environ 270 fois supérieur à la moyenne pré-crise (~27 posts/jour). Ce chiffre à lui seul dit l'ampleur de la bascule : une crise qui part de zéro bruit médiatique et sature les réseaux en 24 heures.

**86 %** — 86 % du volume total du corpus est du retweet (30 368/35 396 lignes), contre seulement 2 % de contenu original (671 posts). La crise se raconte par amplification massive d'un petit nombre de messages sources, pas par la production de discours nouveau.

**0,1 %** — Seuls 32 posts sur 35 396 défendent explicitement le CNC comme institution ayant bien agi (`defense_cnc_institution`). Face à un débat structuré à plus de 99,9 % autour de la critique (copinage, discrimination, argent public) ou de la défense d'Ultia, la voix propre de l'institution est quasiment absente du corpus.

## Lecture pour le CNC

- Les données montrent que le pic d'amplification (27 mars, ×1,1 par rapport au 26 mars) survient le lendemain du communiqué officiel, et non le jour même : le communiqué confirme et amplifie la polémique plutôt qu'il ne la déclenche seul.
- Les données montrent une demi-vie de crise de 3 jours (retour sous 50 % du pic dès le 30 mars) après le pic initial, ce qui indique une décrue rapide en l'absence de nouvel événement déclencheur.
- Les données montrent qu'une décision institutionnelle ultérieure et distincte — la suspension du fonds le 8 avril — relance mécaniquement le volume et la négativité (2e vague, ~2 504 posts sur 3 jours), avec une signature narrative propre dominée par `suspension_fonds` et un regain du narratif de harcèlement.
- Les données montrent que le narratif `copinage_favoritisme` prend l'ascendant sur `censure_discrimination` entre l'étincelle et le pic, avant qu'un débat plus générique sur le financement (`argent_public`) ne domine la décrue : les registres de contestation évoluent dans le temps plutôt que de rester fixes.
- Les données montrent que la diffusion s'appuie sur un nombre restreint de comptes à forte portée (mégaphones, sources) distincts des comptes les plus actifs en volume : ce sont ces comptes à forte audience qui structurent le narratif dominant, pas les plus prolifiques.
- Les données montrent qu'aucun indice de coordination par messages identiques n'est détecté dans ce corpus : la propagation observée est compatible avec une amplification organique dominée par le retweet.

## Limites de l'analyse

- Les narratifs reposent sur des dictionnaires de mots-clés construits empiriquement par lecture d'un échantillon du corpus : matching de surface, sensible aux paraphrases (faux négatifs) et aux mentions hors-sujet (faux positifs).
- Le sentiment (négatif/neutre/positif) est une colonne pré-calculée du corpus, utilisée telle quelle, sans vérification indépendante de sa méthode de calcul.
- Les catégories de comptes et les scores de suspicion reposent sur des seuils heuristiques arbitraires (nombre de posts, part de retweets, followers) : un profil « compatible avec » un comportement d'amplification ne prouve ni bot ni coordination organisée.
- La détection de coordination ne mesure que la duplication exacte de texte et la synchronisation dans une fenêtre de 10 minutes ; elle ne peut pas détecter une reformulation coordonnée ni une simple consigne informelle de sujet.
- Le corpus provient exclusivement de X/Twitter : aucune donnée d'autres plateformes (Twitch, autres réseaux, presse) n'est incluse, sauf mention indirecte dans les textes eux-mêmes.
