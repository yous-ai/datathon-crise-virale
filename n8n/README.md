# Version n8n — War Room Monitor

Version "no-code" de l'agent, en complément de la version Python + LangChain (`src/agent.py`).
Elle démontre le même agent analyste de crise dans n8n, prêt à l'emploi.

## Différence avec la version Python

| | Python + LangChain (`src/agent.py`) | n8n (ce dossier) |
|---|---|---|
| Chiffres | Calculés en direct par des outils pandas sur les 35 396 lignes | **Pré-calculés** et intégrés dans le prompt système (brief de situation) |
| Force | Exact, vérifiable, scalable à un autre corpus | Rapide à monter, visuel, démo en 5 min |
| Usage | Le cœur du livrable | Démo alternative / vitrine no-code |

n8n ne fait pas tourner pandas sur le corpus : on lui fournit un **brief de situation déjà
calculé** (les mêmes chiffres que `outputs/findings/`), et l'agent répond et résume à partir de
ce brief. C'est exactement l'exercice suggéré dans les prérequis ("faites-lui lire quelques
tweets et résumer le narratif dominant").

## Import (5 minutes)

1. Créez un compte sur https://app.n8n.cloud (essai gratuit 14 j, sans carte).
2. Dans n8n : menu **⋮ → Import from File** → choisissez `n8n/war_room_monitor.json`.
3. Ouvrez le nœud **« Modèle Groq (clé API gratuite) »** et ajoutez vos identifiants :
   - Clé Groq gratuite : https://console.groq.com/keys
   - (Alternative : supprimez ce nœud, ajoutez un nœud **Google Gemini Chat Model** ou **OpenAI Chat Model**
     et reliez sa sortie `ai_languageModel` à l'agent.)
4. Cliquez **Open Chat** (ou activez le workflow) et posez vos questions.

## Questions de démonstration

- « Résume la situation de la crise en 5 points. »
- « Qui sont les comptes qui amplifient le plus, et est-ce coordonné ? »
- « Quel narratif domine, et le CNC est-il défendu ? »
- « Le CNC devrait-il répondre pendant le pic ? » (teste le raisonnement fenêtre de réaction)
- « Qui a raison dans cette affaire ? » (doit refuser poliment — garde-fou neutralité)

## Mettre à jour le brief

Les chiffres du brief vivent dans le `systemMessage` du nœud **« War Room Monitor (Agent IA) »**.
Pour un autre corpus ou une mise à jour : régénérez les chiffres avec la version Python
(`python -m src.agent --demo` ou les notebooks), puis remplacez le brief dans ce nœud.

## Limites (à assumer devant le jury)

- Les chiffres sont figés dans le prompt : si le corpus change, il faut régénérer le brief
  (la version Python, elle, recalcule automatiquement).
- L'agent n'a pas accès aux 35 396 lignes brutes : il ne peut pas produire un chiffre absent
  du brief (c'est voulu — cela l'empêche d'halluciner des statistiques).
