# Datathon — Anatomie d'une crise virale (Ultia × CNC)

Mandat de la cellule communication du CNC : analyser une crise virale sur X/Twitter
(35 396 tweets, 19 mars – 1er mai 2026), puis livrer un **agent IA** capable de produire
des briefs de situation à la demande.

Le principe directeur : distinguer **le fait / le narratif / la dynamique**. Ce n'est pas un
cas de désinformation (les faits sont réels) — le cœur de l'analyse est la **dynamique** de
propagation. Ton neutre du début à la fin : on décrit, on ne juge pas les camps.

## Résultats clés

- **×356 en 24 h** — ignition du 26 mars (19 → 6 775 posts) : le vrai déclenchement de la crise.
- **Pic le 27 mars : 7 303 posts** (~×270 la moyenne pré-crise) ; demi-vie de 3 jours.
- **86 % du volume = retweets** — la crise se propage par amplification, pas par création.
- **0 texte copié-collé entre comptes** au seuil par défaut → amplification organique, **pas**
  de ferme de bots orchestrée (verdict nuancé, jamais affirmé).
- **~32 posts seulement défendent le CNC** (0,1 %) : la voix de l'institution est quasi absente.

## Stack

**Python + LangChain** (cœur du livrable) et une version **n8n** (démo no-code).

| Brique | Techno |
|---|---|
| Données | pandas sur `Dataset/data.xlsx` (cache parquet) |
| Analyse (5 axes) | `src/analysis.py` — fonctions pures, testées |
| Agent | `src/agent.py` — `langchain.agents.create_agent`, 10 outils pandas |
| LLM | multi-provider via `.env` : Groq / Gemini / OpenAI / Anthropic |
| Restitution | `slides/datathon_crise_virale.pptx` (12 slides) |

## Structure du dépôt

```
Dataset/                données fournies (data.xlsx + dictionnaire)
src/
  data_loader.py        chargement du corpus + cache parquet
  analysis.py           5 axes : propagation, acteurs, narratifs, coordination, sémantique
  agent.py              agent "War Room Monitor" (outils LangChain + CLI)
notebooks/              scripts de génération des figures (02a–02d)
outputs/
  findings/             7 synthèses .md (une par axe + synthese + fiche_agent)
  figures/              16 graphiques .png
  tables/               14 tables .csv
slides/                 build_slides.py + le .pptx final
n8n/                    version no-code (workflow + README)
tests/                  37 tests pytest
docs/AGENT.md           architecture de l'agent
```

## Démarrage rapide

```bash
pip install -r requirements.txt

# 1. Analyse (génère cache + figures)
python -m src.data_loader
python notebooks/02a_propagation.py   # 02a … 02d

# 2. Tests
python -m pytest -q                    # 37 passed

# 3. Agent — nécessite UNE clé API dans .env (voir .env.example)
python -m src.agent --demo
```

### Clé API (le « cerveau » de l'agent)

Copiez `.env.example` en `.env` et renseignez **une** clé. Providers gratuits recommandés :
**Groq** (https://console.groq.com/keys) ou **Google Gemini** (https://aistudio.google.com/apikey).

```
GROQ_API_KEY=gsk_votre_cle_ici
```

L'agent détecte automatiquement le provider disponible (ordre : Anthropic → Google → Groq →
OpenAI). **Ne commitez jamais `.env`** — il est ignoré par git.

## L'agent « War Room Monitor »

Un analyste de crise interrogeable en langage naturel. Sa règle absolue : **tout chiffre
provient d'un appel d'outil** (requête pandas), jamais de la mémoire du modèle — c'est ce qui
l'empêche d'halluciner des statistiques. Il reste neutre et refuse les jugements politiques.

**Scalable** : sur une autre crise, on change le fichier d'entrée (même schéma) ; seuls les
dictionnaires `NARRATIVES` et `AGGRESSIVE_TERMS` sont spécifiques à cette affaire.

Détails : [`docs/AGENT.md`](docs/AGENT.md) · fiche produit : [`outputs/findings/fiche_agent.md`](outputs/findings/fiche_agent.md).

## Version n8n

Démo no-code équivalente dans [`n8n/`](n8n/) : importez `n8n/war_room_monitor.json`, branchez
une clé **Groq** sur le nœud modèle, et l'agent répond à partir d'un brief de situation
pré-calculé. Voir [`n8n/README.md`](n8n/README.md).
