# Fiche agent — War Room Monitor

## Mission

Le War Room Monitor produit, à la demande, un brief de situation sur la crise en cours à partir du corpus de posts. Il répond en français à une question posée par un opérateur (ex. « où en est-on du narratif copinage ? », « qui sont les comptes les plus influents cette semaine ? ») en s'appuyant exclusivement sur des appels aux fonctions d'analyse du corpus, jamais sur des connaissances externes ou des estimations non sourcées.

**Utilisateur cible** : la cellule communication de crise du CNC.

## Entrées

- Le corpus, chargé via `load_corpus()`.
- Une question en français posée par l'opérateur.
- Une fenêtre temporelle optionnelle (ex. « depuis le 26 mars », « sur les 3 derniers jours ») pour restreindre l'analyse à une période donnée.

## Outils

| Fonction | Rôle |
|---|---|
| `volume_timeline` | Volume de posts par période (jour/heure) — mesure l'ampleur et la dynamique temporelle |
| `crisis_metrics` | Indicateurs agrégés de crise (pic, croissance, demi-vie) |
| `top_accounts` | Classement des comptes par posts, RT reçus ou reach cumulé |
| `account_profile` | Profil détaillé d'un compte (followers, rt_share, posts lifetime) |
| `narrative_breakdown` | Poids de chaque narratif sur le corpus ou une période |
| `narrative_timeline` | Évolution des narratifs dans le temps |
| `sentiment_timeline` | Évolution du sentiment (négatif/neutre/positif) dans le temps |
| `aggressiveness_timeline` | Évolution de la part de posts au vocabulaire agressif |
| `duplicate_texts` | Détection de textes identiques postés par plusieurs comptes (indice de coordination) |
| `search_messages` | Recherche de messages par mot-clé/compte/période — **à créer** (Task agent) |

## Sortie

Un brief structuré en 5 blocs : **situation** (volume, phase de la crise), **acteurs** (comptes clés impliqués), **narratifs** (registres dominants du moment), **ton** (sentiment, agressivité), **points de vigilance** (signaux à surveiller). Tous les chiffres cités dans le brief proviennent exclusivement d'appels aux outils ci-dessus — aucune valeur n'est générée ou estimée par l'agent lui-même.

## Scalabilité

Le même schéma d'agent fonctionne sans modification sur un autre fichier de crise : les fonctions d'analyse (`src/analysis.py`) sont génériques et ne dépendent d'aucun contenu spécifique à Ultia/CNC. Les seules parties propres à cette crise sont les dictionnaires `NARRATIVES` et `AGGRESSIVE_TERMS`, isolés comme constantes de module — il suffit de les réécrire pour adapter l'agent à un nouveau corpus, sans toucher au code des fonctions elles-mêmes.

## Roadmap multi-agents

Ce prototype (l'**Analyste**) répond à des questions factuelles sur l'état du corpus via les outils ci-dessus. Une deuxième étape ajouterait un agent **Stratège**, qui interpréterait les briefs de l'Analyste pour recommander quand et sur quel narratif communiquer (fenêtre d'efficacité pic vs décrue). Un troisième agent, **Rédacteur**, produirait des drafts de communiqués à partir des recommandations du Stratège, systématiquement soumis à validation humaine avant publication. Un orchestrateur coordonnerait les trois agents et garantirait qu'aucune sortie ne circule sans passer par la validation humaine finale.
