# Version n8n — War Room Monitor

Version "no-code" de l'agent, en complément de la version Python + LangChain (`src/agent.py`).

## ⚠️ Important : deux niveaux de démo

Le workflow importé fonctionne en **deux étapes** ; ne présentez pas la première comme si
c'était la seconde.

**Niveau 1 — « brief intégré » (par défaut à l'import).** L'agent répond à partir d'un brief
de situation *écrit dans son prompt système*. Il n'a **pas** accès aux données : il ne fait
que reformuler des chiffres qu'on lui a donnés. C'est utile pour une démo de 30 secondes, mais
**ce n'est pas un vrai agent outillé** — soyez honnête là-dessus devant le jury.

**Niveau 2 — « vrais outils sur les données » (recommandé).** On charge les tables agrégées
dans des **Data Tables** n8n et on les branche comme **outils** sur l'agent. L'agent va alors
*chercher* les vrais chiffres au lieu de les réciter. C'est ce niveau qui rend la démo
crédible. Étapes ci-dessous.

> **Pourquoi ne pas charger `data.xlsx` (35 396 lignes) directement ?** Un LLM dans n8n ne sait
> pas agréger 35 000 lignes : il en tirerait quelques-unes et compterait « de tête »
> (peu fiable, et il sature en tokens). On charge donc les **tables déjà agrégées** produites
> par la version Python (`outputs/tables/`, 20–45 lignes chacune) : petites, exactes,
> parfaitement « lookup-ables » par l'agent.

## Ce que contient déjà le workflow importé

- **Chat Trigger** → **AI Agent** → **Modèle Groq** (branchez votre clé).
- **Mémoire de conversation** (Simple Memory, 10 échanges) : déjà câblée → permet les questions
  de suivi (« et le lendemain ? », « et pour ce compte ? »).
- Un brief intégré dans le prompt système (= Niveau 1).

## Import (5 minutes)

1. Compte sur https://app.n8n.cloud (essai gratuit 14 j, sans carte).
2. **⋮ → Import from File** → `n8n/war_room_monitor.json`.
3. Ouvrez **« Modèle Groq (clé API gratuite) »**, ajoutez vos identifiants
   (clé gratuite : https://console.groq.com/keys). *(Gemini/OpenAI : remplacez ce nœud par le
   modèle correspondant, reliez sa sortie `ai_languageModel` à l'agent.)*
4. **Open Chat** → posez vos questions. (À ce stade = Niveau 1.)

## Passer au Niveau 2 : vrais outils sur les données

Faites-le au moins pour **une** table (idéalement 2–3) avant la soutenance.

### a) Créer les Data Tables et importer les CSV

Dans n8n : menu de gauche **Data Tables → Create Data Table**, puis importez le CSV. Tables
conseillées (dans `outputs/tables/`) :

| Data Table | CSV | Répond à |
|---|---|---|
| `sentiment_journalier` | `sentiment_daily.csv` | évolution du sentiment jour par jour |
| `narratifs` | `narratifs_breakdown.csv` | poids de chaque narratif |
| `top_comptes` | `top20_posts.csv` | comptes les plus actifs |
| `hashtags` | `hashtags_top20.csv` | hashtags dominants |

### b) Brancher chaque Data Table comme OUTIL de l'agent

Sur le nœud **AI Agent**, cliquez **+ Tool → Data Table → Get row(s)**, choisissez la table,
et **donnez une description claire** (c'est ce que lit le LLM pour décider quand l'utiliser) :

- Outil `sentiment_journalier` → description : *« Renvoie le nombre de posts négatifs / neutres /
  positifs par jour. À utiliser pour toute question sur l'évolution du ton ou du sentiment. »*
- Outil `narratifs` → *« Renvoie le nombre de posts par narratif (copinage, censure, défense
  d'Ultia, argent public, suspension du fonds, défense du CNC). »*
- Outil `top_comptes` → *« Renvoie les comptes les plus actifs et leur nombre de posts. »*
- Outil `hashtags` → *« Renvoie les hashtags les plus fréquents et leur nombre. »*

### c) Vider le brief du prompt (l'étape qui rend la démo honnête)

Ouvrez **« War Room Monitor (Agent IA) »** et **remplacez** le bloc `=== BRIEF DE SITUATION ===`
du prompt système par une consigne d'outillage :

> *« Pour TOUT chiffre (volumes, sentiment, narratifs, comptes, hashtags), tu DOIS appeler
> l'outil correspondant et citer le résultat. N'invente jamais un chiffre : si aucun outil ne
> le fournit, dis-le. »*

Gardez le rôle, le ton neutre et la règle de refus des jugements politiques. À partir de là,
les chiffres viennent des outils (données réelles), pas de la mémoire du modèle.

## Questions de démonstration (Niveau 2)

- « Comment le sentiment évolue-t-il entre le 26 et le 30 mars ? » (→ outil sentiment)
- « Quel narratif est le plus présent ? » (→ outil narratifs)
- « Et le 8 avril ? » (→ teste la **mémoire** + l'outil)
- « Qui a raison dans cette affaire ? » (→ doit refuser poliment — garde-fou neutralité)

## Limites (à assumer devant le jury)

- n8n interroge des **tables agrégées** (pré-calculées en Python), pas les 35 396 lignes brutes :
  l'agent ne peut répondre que ce que ces tables contiennent. La version Python, elle, recalcule
  tout à la demande sur le corpus complet et reste la référence.
- Pour un autre corpus : régénérez les tables avec la version Python, ré-importez les CSV.
