# War Room Monitor — Guide de l'agent

## Installation

1. Installer les dépendances :
   ```
   pip install -r requirements.txt
   ```
2. Créer votre fichier `.env` à la racine du dépôt à partir du modèle :
   ```
   copy .env.example .env
   ```
   puis renseigner **une seule** des clés API supportées
   (`ANTHROPIC_API_KEY`, `GOOGLE_API_KEY`, `GROQ_API_KEY`, `OPENAI_API_KEY`).
   Ne jamais commiter `.env` (déjà exclu par `.gitignore`).

Sans clé API, le module s'importe et tous les outils se testent normalement
(`pytest`) ; seule l'exécution effective de l'agent (appel au LLM) nécessite
une clé.

## Utilisation (CLI)

Poser une question :
```
python -m src.agent "Résume la situation du 26 mars en 5 points."
```

Avec la trace des appels d'outils (utile pour vérifier qu'aucun chiffre
n'est halluciné) :
```
python -m src.agent --verbose "Le sentiment se dégrade-t-il sur la période ?"
```

Lancer les 3 questions de démonstration :
```
python -m src.agent --demo
```

Sans clé API configurée, la commande affiche un message d'erreur clair en
français (pas de traceback) et se termine proprement.

## Architecture — les 4 briques d'un agent

| Brique | Implémentation |
|---|---|
| **Modèle** | Le LLM, choisi dynamiquement par `get_llm()` selon la clé présente dans `.env` (Anthropic, Google, Groq ou OpenAI). |
| **Outils** | 10 fonctions `@tool` dans `src/agent.py`, qui enveloppent les fonctions pures de `src/analysis.py` (volume, comptes, narratifs, sentiment, agressivité, coordination, recherche de messages). |
| **Instructions** | La constante `SYSTEM_PROMPT` : rôle, règle anti-hallucination, ton neutre, format de brief attendu. |
| **Mémoire** | Le corpus lui-même, chargé une fois via `load_corpus()` et mis en cache au niveau module (`_df()`) ; l'historique de conversation est géré par le graphe LangGraph (`create_react_agent`). |

## Anti-hallucination

Le `SYSTEM_PROMPT` impose que tout chiffre cité provienne d'un appel
d'outil. Les outils eux-mêmes ne retournent que des résultats calculés
directement sur le corpus (jamais de valeur inventée par l'agent), et les
verbatims cités sont systématiquement accompagnés de leur date et de leur
auteur pour rester vérifiables.

## Scalabilité à une autre crise

Le même agent fonctionne sans modification sur un autre corpus de crise
respectant le même schéma de colonnes (voir `src/data_loader.py`) : il
suffit de pointer `load_corpus()` vers le nouveau fichier. Les seuls
éléments spécifiques à la crise Ultia/CNC sont les dictionnaires
`NARRATIVES` et `AGGRESSIVE_TERMS` dans `src/analysis.py` — les réécrire
pour une nouvelle crise adapte l'agent sans toucher au reste du code
(fonctions d'analyse, outils, prompt système).
