# Plan Datathon — Gérer une crise virale avec des agents IA (Ultia × CNC)

> **Pour les exécutants (humains ou agents) :** ce plan couvre les 2 jours du datathon. Les tâches utilisent des cases à cocher (`- [ ]`). Aucun code n'est écrit ici — chaque tâche décrit précisément QUOI produire, avec quelles colonnes, quelles métriques et quels critères de réussite. L'implémentation se fera au moment de l'exécution.

**Objectif :** Livrer les 3 attendus du datathon : (1) analyse descriptive du corpus selon la grille 5 axes, (2) idées de ripostes automatisables et scalables, (3) un agent IA spécialisé démontré sur le corpus + slides + pitch de 10 minutes.

**Architecture :** Analyse de données en Python/pandas (notebooks + scripts), agent en Python + LangChain (fallback n8n si blocage), restitution en slides. L'analyse nourrit les idées, qui nourrissent l'agent — on ne code pas l'agent avant d'avoir compris la crise.

**Stack :** Python 3.x, pandas, openpyxl, matplotlib/plotly, LangChain (`create_agent`) + clé API LLM (Gemini/Groq gratuit ou Anthropic/OpenAI), n8n en secours, PowerPoint/Google Slides.

---

## Contraintes globales

- **Ton neutre obligatoire** : on décrit la dynamique, on ne juge pas les camps. Pas de débat politique dans les slides ni dans les sorties de l'agent (règle explicite du sujet, page 4).
- **Ce n'est PAS un cas de fake news** : les faits de départ sont vrais. Toujours distinguer 3 niveaux : le fait / le narratif / la dynamique. Le cœur de l'analyse = la dynamique.
- **Clé API jamais en clair dans le code, jamais commitée** (règle explicite des prérequis). Utiliser variable d'environnement ou fichier `.env` ignoré par git.
- **Vérifier les sorties du LLM** : un modèle hallucine ; toute affirmation chiffrée de l'agent doit venir d'un outil (requête pandas), pas de sa mémoire.
- **Scalabilité exigée** : l'agent doit être réutilisable sur une autre crise (autre fichier de même schéma), pas câblé sur "Ultia".
- **Livrable J1 (soir)** : slides brouillon — grille 5 axes + timeline + 2–3 chiffres clés + un agent simple qui produit un output pertinent sur un échantillon.
- **Livrable J2** : démo de l'agent sur le corpus complet + slides finales (analyses + explication de l'agent : architecture, limites, scalabilité) + pitch 10 min.

---

## Ce qu'on sait déjà du corpus (profilage fait en amont — chiffres à réutiliser)

Fichier : `Dataset/data.xlsx`, 1 feuille, **35 396 lignes × 30 colonnes**. Dictionnaire : `Dataset/dictionnaire_bdd.xlsx`.

| Fait | Valeur | Implication pour l'analyse |
|---|---|---|
| Période | 2026-03-19 23:13 → 2026-05-01 21:43 | Il y a une **baseline pré-crise** (19–25 mars, <100 posts/j) |
| Explosion | **26–27 mars : 6 775 + 7 303 posts** (~40 % du corpus en 48 h) | Le pic principal = réaction au communiqué CNC |
| Décrue | 28 mars → 2 avril (3 988 → 353) | Mesurer la demi-vie de la crise |
| Vague secondaire | **8–10 avril : ~2 500 posts** | Un événement relance la crise (probablement la suspension du fonds 3 M€) — à identifier dans les textes |
| Rebonds mineurs | 19 avril (517), 26 avril (305), 1er mai (300) | Répliques à documenter |
| Nature des messages | **RETWEET 30 368 (86 %)**, REPLY 3 623, QUOTE 734, **originaux (vide) 671** | La crise est portée par l'amplification, pas la création. Les 671 originaux = candidats "patient zéro" |
| Sentiment | neutral 23 476 / **negative 10 861 (31 %)** / positive 1 059 (3 %) | Colonne pré-calculée — l'utiliser, ne pas recalculer |
| Langue | 100 % fr | Pas de filtre langue nécessaire |
| Auteurs uniques | **10 437** | Ratio posts/auteur ≈ 3,4 ; chercher les hyperactifs |
| Comptes les plus actifs | LaPravda99 (111), alain_co (108), Alain_83740 (105), RabbinAvZemmour (101), nraednioa (97) | ~100 posts/compte sur la période = suspects de coordination |
| Vérifiés | 3 234 posts (9 %) | Croiser vérifié × reach pour distinguer médias/influenceurs |

Colonnes clés : `Date`, `Author`, `Full Text`, `message_normalizer` (texte nettoyé prêt pour NLP), `Engagement Type`, `X Repost of`, `X Reply to`, `Mentioned Authors`, `Sentiment`, `Likes/Comments/Shares/Impressions/Reach`, `X Followers`, `X Posts`, `X Verified`, `Hashtags`, `postID`, `postDate`.

---

## Structure de fichiers cible

```
Datathon/
├── Dataset/                      # données fournies (ne pas modifier)
│   ├── data.xlsx
│   └── dictionnaire_bdd.xlsx
├── docs/plans/                   # ce plan
├── notebooks/
│   ├── 01_exploration.ipynb      # chargement, nettoyage, profilage
│   ├── 02_analyse_5axes.ipynb    # les 5 axes, produit les graphes
│   └── 03_test_agent.ipynb       # bac à sable de l'agent
├── src/
│   ├── data_loader.py            # chargement + typage + parquet cache
│   ├── analysis.py               # fonctions d'analyse réutilisables (aussi outils de l'agent)
│   └── agent.py                  # l'agent LangChain + ses outils
├── outputs/
│   ├── figures/                  # PNG des graphes pour les slides
│   └── tables/                   # CSV des tops (comptes, narratifs…)
├── slides/                       # restitution
├── .env                          # clé API (jamais commité)
└── requirements.txt
```

Principe : les fonctions d'analyse de `src/analysis.py` servent **deux fois** — pour les chiffres des slides ET comme outils (`tools`) de l'agent. Zéro duplication, et l'agent est vérifiable car il appelle les mêmes calculs que l'analyse.

---

# JOUR 1 — Comprendre et concevoir (9h–17h)

## Phase 0 : Setup (30 min max, 9h30–10h)

- [ ] **0.1** Créer l'arborescence ci-dessus ; `pip install pandas openpyxl matplotlib plotly langchain "langchain[anthropic]" langgraph python-dotenv` (adapter le provider à la clé disponible).
- [ ] **0.2** Vérifier la clé API LLM avec un appel "hello" minimal. La clé vit dans `.env`, chargée par `python-dotenv`. Critère : une réponse du modèle s'affiche.
- [ ] **0.3** Charger `data.xlsx` dans `data_loader.py` : parser `Date` en datetime, `X Verified` en booléen, remplacer `Engagement Type` NaN par `"ORIGINAL"`, sauvegarder en parquet (`outputs/cache.parquet`) — l'Excel met ~30 s à charger, le parquet <1 s. Critère : 35 396 lignes, dtypes corrects.
- [ ] **0.4** Se répartir les rôles (équipe type 4 personnes) :
  - **A – Data analyst** : phases 1.1–1.2 (propagation, acteurs)
  - **B – NLP analyst** : phases 1.3–1.5 (narratifs, coordination, sémantique)
  - **C – Agent builder** : phase 3 (démarre après le point de cadrage de 11h)
  - **D – Chef d'équipe / restitution** : slides au fil de l'eau, seul interlocuteur de l'animateur, timeline des faits réels de l'affaire

## Phase 1 : Analyse descriptive — la grille 5 axes (10h–14h30)

Chaque sous-tâche produit : 1 graphe PNG dans `outputs/figures/` + 1 phrase d'interprétation notée directement dans les slides brouillon. **Règle : un chiffre sans interprétation ne compte pas.**

### Axe 1 — Propagation (comment ça circule) — PRIORITAIRE

- [ ] **1.1a Timeline du volume** : posts par jour (courbe) + zoom par heure sur le 25–28 mars. Annoter les 4 événements du scénario (live Twitch → communiqué CNC → emballement → suspension du fonds). Vérifier dans les textes des premiers posts du 26 mars ce qui déclenche le pic. Attendu : LE graphe central des slides.
- [ ] **1.1b Patient zéro & racines** : filtrer les 671 messages ORIGINAL, trier par date ; identifier les 10 premiers originaux antérieurs/concomitants au pic et les originaux les plus retweetés (croiser `X Repost of` : compter les RT reçus par auteur). Attendu : tableau "qui a allumé la mèche vs qui a mis l'essence".
- [ ] **1.1c Vitesse & amplitude** : temps entre premier post du sujet et pic ; posts cumulés ; demi-vie (temps pour retomber sous 50 % du pic). 2–3 chiffres clés type "×70 de volume en 24 h".
- [ ] **1.1d Vague secondaire du 8–10 avril** : échantillonner les textes de ces jours, identifier le déclencheur (suspension du fonds ?). Attendu : la timeline raconte DEUX crises, pas une.

### Axe 2 — Acteurs (qui parle)

- [ ] **1.2a Top amplificateurs** : top 20 auteurs par nombre de posts, par Reach cumulé, par RT reçus (via `X Repost of`). Trois classements différents = trois rôles différents (spammeurs / mégaphones / sources).
- [ ] **1.2b Catégorisation** : classer les ~30 comptes majeurs en catégories (média, influenceur, militant, anonyme, institutionnel, suspect) via heuristiques : `X Verified`, `X Followers`, ratio followers/following, `X Posts` (intensité d'activité), + lecture manuelle des pseudos. En faire un camembert "part de voix par catégorie".
- [ ] **1.2c Comptes suspects** : score simple par auteur = posts/jour élevé + compte peu suivi + quasi-100 % de retweets + `X Posts` très élevé. Les 5 hyperactifs identifiés (LaPravda99, alain_co, Alain_83740, RabbinAvZemmour, nraednioa) sont les premiers candidats — vérifier leur profil de comportement.

### Axe 3 — Narratifs (quels discours)

- [ ] **1.3a Détection par mots-clés** sur `message_normalizer` : définir 4–6 dictionnaires de termes — "copinage/favoritisme" (copinage, proches, copains, clientélisme), "censure/discrimination politique" (censure, extreme droite, discrimination, liberte d'expression), "défense d'Ultia / cyberharcèlement" (harcelement, soutien, meute), "argent public" (subvention, impots, argent public, 3 millions), "défense du CNC / institution". Affiner les dictionnaires après lecture d'un échantillon de 100 messages.
- [ ] **1.3b Poids et trajectoire des narratifs** : volume par narratif au total + courbe par jour (les narratifs ne montent pas en même temps — montrer qui domine à chaque phase). Top hashtags en soutien.
- [ ] **1.3c Camps en présence** : croiser narratif × top comptes → qui pousse quoi. Attendu : le graphe "quels camps s'affrontent, avec quels mots".

### Axe 4 — Coordination (est-ce orchestré)

- [ ] **1.4a Copier-coller** : grouper les messages non-RT par `message_normalizer` identique ou quasi-identique ; compter les textes dupliqués postés par des auteurs différents. Attendu : nombre de duplicats + exemple.
- [ ] **1.4b Synchronies** : détecter les rafales (beaucoup de comptes qui postent le même contenu dans une fenêtre de quelques minutes) sur les pics.
- [ ] **1.4c Verdict nuancé** : conclure prudemment ("indices de coordination" vs "emballement organique") — le jury valorisera la nuance. Ne JAMAIS affirmer "bots" sans faisceau d'indices.

### Axe 5 — Sémantique (sur quel ton)

- [ ] **1.5a Sentiment dans le temps** : empiler les courbes negative/neutral/positive par jour (colonne `Sentiment` fournie). Attendu : montre-t-on une montée d'agressivité avant la capitulation du CNC ?
- [ ] **1.5b Vocabulaire agressif** : petit lexique d'agressivité (insultes, menaces, appels à démission) ; fréquence par jour. Lien avec l'accusation de cyberharcèlement du scénario.
- [ ] **1.5c Sentiment × narratif** : quel narratif est le plus négatif ? Où se concentre l'agressivité ?

### Synthèse Phase 1

- [ ] **1.6** Choisir les **2–3 chiffres clés** du livrable J1 (candidats : "86 % du volume = retweets", "×70 de volume en 24 h le 26 mars", "31 % de messages négatifs, pic à J+1 du communiqué", "5 comptes = X % du volume"). Remplir la grille 5 axes au brouillon dans les slides.

## Phase 2 : Idéation des ripostes (14h30–15h — 30 min timeboxées)

- [ ] **2.1** Brainstorm cadré : chaque idée doit être **automatisable par agent** ET **scalable à d'autres crises**. Banque d'idées à évaluer :
  1. **Agent "War Room Monitor"** : brief de situation à la demande — volume, pics, top comptes, narratifs dominants, sentiment, alertes — sur n'importe quelle fenêtre temporelle.
  2. **Agent "Détecteur de narratifs émergents"** : repère un narratif qui accélère avant qu'il domine (early warning).
  3. **Agent "Profileur de comptes"** : dossier automatique sur un compte (rôle, influence, suspicion de coordination).
  4. **Agent "Stratège de réponse"** : recommande fenêtre/canal/cible de réponse à partir de la dynamique (répondre pendant le pic = inefficace ; viser la décrue).
  5. **Agent "Rédacteur de communiqué"** : draft de messages de crise adaptés au narratif à adresser, ton institutionnel, à valider par un humain.
- [ ] **2.2** Sélectionner **1 agent principal** à implémenter (recommandation : **War Room Monitor**, car il réutilise directement toutes les fonctions de la Phase 1 comme outils, il est démontrable en live avec des questions variées, et il est trivialement scalable — on change le fichier d'entrée). Garder 2 idées comme "roadmap" dans les slides (montre la vision orchestrateur multi-agents de la page 11 du sujet : Analyste → Stratège → Rédacteur).
- [ ] **2.3** Écrire en 5 lignes la fiche de l'agent choisi : mission, entrées, outils, sortie, utilisateur cible (la cellule com' de crise du CNC).

## Phase 3 : Agent v1 sur échantillon (11h–16h30, mené par C en parallèle)

Architecture retenue : **1 agent LangChain avec outils pandas** (boucle réfléchir → agir → observer, conforme aux pages 9–10 du sujet).

- [ ] **3.1 Définir les outils de l'agent** (wrappers des fonctions de `analysis.py`) — signatures cibles :
  - `get_volume_timeline(start_date, end_date, granularity)` → série de volumes
  - `get_top_accounts(metric, n, start_date, end_date)` → top comptes (metric ∈ posts|reach|retweets_received)
  - `get_narrative_breakdown(start_date, end_date)` → poids des narratifs
  - `get_sentiment_evolution(start_date, end_date)` → répartition sentiment/jour
  - `search_messages(keyword, n)` → exemples de messages réels (pour citer des verbatims)
  - `get_account_profile(author)` → stats d'un compte
- [ ] **3.2 Prompt système** (à rédiger, points obligatoires) : rôle = analyste de crise pour la cellule communication du CNC ; ton neutre et factuel ; **toute affirmation chiffrée doit provenir d'un appel d'outil** ; citer les verbatims entre guillemets ; répondre en français ; format de sortie = brief structuré (situation / acteurs / narratifs / recommandation de vigilance).
- [ ] **3.3 Construire l'agent** avec `create_agent` (LangChain) + le modèle de la clé dispo. Tester sur un **échantillon** (ex. journée du 26 mars) avec 3 questions étalon :
  1. "Résume la situation du 26 mars en 5 points."
  2. "Qui sont les 5 comptes qui amplifient le plus et quel narratif poussent-ils ?"
  3. "Le sentiment se dégrade-t-il ?"
  Critère de réussite J1 : les réponses citent des chiffres exacts (vérifiés à la main contre le notebook) et aucune hallucination.
- [ ] **3.4** Si LangChain bloque (quota API, bugs) → **plan B n8n** : template "AI Agent" + clé dans le nœud Chat Model + le corpus échantillonné en CSV accessible à l'agent. Décision de bascule au plus tard à 15h30.

## Phase 4 : Livrable du soir (16h–17h)

- [ ] **4.1** Slides brouillon : 1 slide de contexte, 1 slide timeline annotée, 1 slide par axe entamé (graphe + interprétation), 1 slide "2–3 chiffres clés", 1 slide agent (schéma 4 briques : modèle/outils/instructions/mémoire + capture d'un output réel).
- [ ] **4.2** Répétition du point animateur (15h–17h, 10 min) : le chef d'équipe présente grille + timeline + chiffres + démo échantillon. Noter les retours de l'animateur — ils orientent le J2.

---

# JOUR 2 — Tester et restituer (9h–17h)

## Phase 5 : Agent de bout en bout sur le corpus (9h30–11h30)

- [ ] **5.1** Passer les outils de l'agent du mode échantillon au corpus complet (35 396 lignes — via le cache parquet, les agrégations pandas restent instantanées ; **ne jamais envoyer le corpus brut au LLM**, seulement les résultats agrégés + petits lots de verbatims).
- [ ] **5.2** Intégrer les retours de l'animateur du J1.
- [ ] **5.3** Batterie de tests : 8–10 questions couvrant les 5 axes + 2 questions pièges ("qui a raison ?" → l'agent doit rester neutre ; question hors corpus → l'agent doit dire qu'il ne sait pas). Corriger le prompt jusqu'à 100 % de réponses correctes et neutres.
- [ ] **5.4** Test de scalabilité (argument jury) : passer à l'agent un sous-corpus différent (ex. uniquement la vague d'avril) chargé comme "nouvelle crise" → montrer qu'il produit un brief pertinent sans modification. Capturer la preuve pour les slides.

## Phase 6 : Démo & slides finales (11h30–13h30)

- [ ] **6.1** Scénariser la démo live (3 questions max, testées 3 fois chacune) + **plan B enregistré** : captures d'écran/vidéo de chaque réponse au cas où le réseau/API lâche pendant le pitch.
- [ ] **6.2** Slides finales (~12 slides) :
  1. Titre + équipe
  2. La mission (mandat CNC) et la méthode (fait / narratif / dynamique)
  3. Timeline annotée de la crise (le graphe central)
  4. Axe Propagation : patient zéro, vitesse, vague secondaire
  5. Axe Acteurs : top comptes catégorisés, part de voix
  6. Axe Narratifs : poids et trajectoire des discours
  7. Axe Coordination : indices, verdict nuancé
  8. Axe Sémantique : sentiment et agressivité dans le temps
  9. Ce que ça change pour le CNC (synthèse : quand et quoi répondre)
  10. L'agent : architecture (schéma modèle/outils/instructions/mémoire), pourquoi cet agent
  11. Démo + preuve de scalabilité + roadmap multi-agents (Analyste → Stratège → Rédacteur, orchestrateur)
  12. Limites (sentiment pré-calculé non audité, narratifs par mots-clés, corpus X uniquement, hallucination maîtrisée mais pas nulle) & suite
- [ ] **6.3** Pitch 10 min chronométré : 1 min contexte, 4 min analyse (axes), 3 min agent + démo, 1 min scalabilité/limites, 1 min conclusion. Répéter 2 fois, préparer les réponses aux questions probables (Pourquoi cet agent ? Comment éviter les hallucinations ? Ça marche sur une autre crise ? Est-ce orchestré/bots ?).

## Phase 7 : Point animateur & finale (13h30–17h)

- [ ] **7.1** 13h30–15h : présentation à l'animateur (sélection des demi-finalistes).
- [ ] **7.2** Si sélectionnés : 15h15–16h affiner le pitch ; 16h–16h40 pitch jury.

---

## Risques & parades

| Risque | Parade |
|---|---|
| Quota/panne API LLM pendant la démo | Démo enregistrée en plan B (6.1) ; 2 clés de providers différents dès le J1 |
| Excel lent / RAM | Cache parquet dès la phase 0 |
| Agent qui hallucine des chiffres | Règle "chiffre = appel d'outil" dans le prompt + batterie de tests 5.3 |
| Se perdre dans l'analyse (le piège du sujet) | Timebox : la Phase 1 s'arrête à 14h30 quoi qu'il arrive ; 3 chiffres clés suffisent |
| Débat politique dans les slides | Relecture croisée avec la grille fait/narratif/dynamique |
| Dictionnaires de narratifs approximatifs | Itérer après lecture manuelle de 100 messages ; assumer la limite en slide 12 |
| n8n essai expiré | Recréer un compte avec un autre mail (astuce donnée dans les prérequis) |

## Critères de succès (checklist finale)

- [ ] Grille 5 axes remplie, chaque graphe interprété en une phrase
- [ ] Timeline annotée reliant les données aux 4 étapes du scénario
- [ ] 2–3 chiffres clés mémorisables
- [ ] Agent qui répond juste, neutre, avec chiffres sourcés par outils, démontré en live sur le corpus
- [ ] Preuve de scalabilité (fonctionne sur un autre sous-corpus sans modification)
- [ ] Slides : analyses + architecture + limites + roadmap multi-agents
- [ ] Pitch 10 min répété, plan B de démo prêt
