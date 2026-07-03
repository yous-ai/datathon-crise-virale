"""War Room Monitor — agent LangChain/LangGraph pour la cellule communication du CNC.

Enveloppe les fonctions pures de ``src.analysis`` en outils LangChain, pour
qu'un LLM puisse produire un brief de situation factuel sur la crise en
cours, sans jamais générer de chiffre de mémoire (voir ``SYSTEM_PROMPT``).

Fonctionne SANS clé API pour l'import du module et pour tester chaque outil
individuellement (``.invoke``) : seule la construction effective d'un run
LLM (``build_agent`` sans modèle injecté, ou l'exécution du graphe) nécessite
une clé, détectée via ``.env`` par ``get_llm``.
"""

from __future__ import annotations

import argparse
import sys
from functools import lru_cache
from pathlib import Path

import pandas as pd
from dotenv import load_dotenv
from langchain_core.tools import tool

from src.analysis import (
    account_profile,
    aggressiveness_timeline,
    burst_detection,
    crisis_metrics,
    duplicate_texts,
    narrative_breakdown,
    narrative_timeline,
    search_messages,
    sentiment_timeline,
    top_accounts,
    volume_timeline,
)
from src.data_loader import load_corpus

# Charge le .env situé à la racine du dépôt, quel que soit le dossier courant
# depuis lequel la commande est lancée.
load_dotenv(Path(__file__).resolve().parent.parent / ".env")


# ---------------------------------------------------------------------------
# Corpus (chargé une seule fois, mis en cache au niveau module)
# ---------------------------------------------------------------------------


@lru_cache(maxsize=1)
def _df() -> pd.DataFrame:
    """Corpus chargé une seule fois (mis en cache) pour tous les outils."""
    return load_corpus()


def _none_if_empty(value: str) -> str | None:
    """Convertit une chaîne vide (valeur par défaut des outils) en None."""
    return value if value else None


# ---------------------------------------------------------------------------
# Provider detection / factory LLM
# ---------------------------------------------------------------------------


def get_llm():
    """Construit le client LLM à partir de la première clé API trouvée dans .env.

    Ordre de détection : ANTHROPIC_API_KEY -> ChatAnthropic ;
    GOOGLE_API_KEY -> ChatGoogleGenerativeAI ; GROQ_API_KEY -> ChatGroq ;
    OPENAI_API_KEY -> ChatOpenAI. Chaque import de provider est différé
    (fait dans sa branche) pour qu'un package optionnel manquant ne lève une
    erreur que si ce provider est effectivement sélectionné.

    Raises:
        RuntimeError: si aucune des 4 clés n'est présente dans
            l'environnement (message en français listant les clés
            supportées et renvoyant vers ``.env.example``).
    """
    import os

    if os.environ.get("ANTHROPIC_API_KEY"):
        from langchain_anthropic import ChatAnthropic

        return ChatAnthropic(model="claude-sonnet-4-5-20250929", temperature=0)

    if os.environ.get("GOOGLE_API_KEY"):
        from langchain_google_genai import ChatGoogleGenerativeAI

        return ChatGoogleGenerativeAI(model="gemini-2.0-flash", temperature=0)

    if os.environ.get("GROQ_API_KEY"):
        from langchain_groq import ChatGroq

        return ChatGroq(model="llama-3.3-70b-versatile", temperature=0)

    if os.environ.get("OPENAI_API_KEY"):
        from langchain_openai import ChatOpenAI

        return ChatOpenAI(model="gpt-4o", temperature=0)

    raise RuntimeError(
        "Aucune clé API LLM trouvée dans l'environnement. "
        "Ce projet supporte l'une des clés suivantes dans votre fichier .env : "
        "ANTHROPIC_API_KEY, GOOGLE_API_KEY, GROQ_API_KEY, OPENAI_API_KEY. "
        "Copiez .env.example en .env à la racine du dépôt et renseignez UNE "
        "de ces clés, puis relancez la commande."
    )


# ---------------------------------------------------------------------------
# Outils
# ---------------------------------------------------------------------------


@tool
def get_volume_timeline(start_date: str = "", end_date: str = "", granularity: str = "D") -> str:
    """Volume de posts par période (jour par défaut). Utiliser pour répondre
    à des questions sur l'ampleur ou la dynamique temporelle de la crise
    (ex. "combien de posts le 26 mars ?", "l'activité augmente-t-elle ?").
    start_date/end_date au format YYYY-MM-DD (optionnels, bornes incluses).
    granularity: "D" (jour) ou "h" (heure)."""
    series = volume_timeline(
        _df(),
        granularity=granularity,
        start=_none_if_empty(start_date),
        end=_none_if_empty(end_date),
    )
    series = series.tail(20)
    lines = [f"{idx.strftime('%Y-%m-%d %H:%M')}: {int(v)} posts" for idx, v in series.items()]
    return "\n".join(lines) if lines else "Aucune donnée sur cette période."


@tool
def get_crisis_metrics() -> str:
    """Indicateurs agrégés de la crise sur tout le corpus : date de pic,
    volume au pic, facteur de croissance sur 24h, demi-vie en jours.
    Utiliser pour une vue d'ensemble rapide de l'intensité de la crise."""
    metrics = crisis_metrics(_df())
    return (
        f"Premier post: {metrics['first_post']}\n"
        f"Jour de pic: {metrics['peak_day']} ({metrics['peak_volume']} posts)\n"
        f"Facteur de croissance 24h: {metrics['growth_factor_24h']}\n"
        f"Demi-vie (jours après le pic): {metrics['half_life_days']}"
    )


@tool
def get_top_accounts(metric: str = "posts", n: int = 10, start_date: str = "", end_date: str = "") -> str:
    """Classement des comptes les plus actifs. metric: "posts" (volume de
    publications), "reach" (portée cumulée) ou "retweets_received" (RT
    reçus). Utiliser pour identifier les acteurs clés/amplificateurs sur une
    période donnée (start_date/end_date optionnels, YYYY-MM-DD). n <= 20."""
    n = min(n, 20)
    result = top_accounts(
        _df(),
        metric=metric,
        n=n,
        start=_none_if_empty(start_date),
        end=_none_if_empty(end_date),
    )
    lines = []
    for _, row in result.iterrows():
        lines.append(
            f"@{row['author']} — {metric}={row['value']}, "
            f"followers={row['followers']}, verifié={row['verified']}, "
            f"posts_corpus={row['n_posts_in_corpus']}"
        )
    return "\n".join(lines) if lines else "Aucun compte trouvé."


@tool
def get_account_profile(author: str) -> str:
    """Profil détaillé d'un compte précis (handle exact, ex. "LeCNC") :
    nombre de posts, part de retweets, followers, vérifié, portée totale,
    RT reçus. Utiliser quand la question porte sur un compte nommé
    explicitement."""
    try:
        profile = account_profile(_df(), author)
    except ValueError:
        return f"Compte introuvable dans le corpus : {author!r}."

    return (
        f"@{profile['author']} — {profile['posts_in_corpus']} posts, "
        f"rt_share={profile['rt_share']}, followers={profile['followers']}, "
        f"following={profile['following']}, verifié={profile['verified']}, "
        f"posts_lifetime={profile['lifetime_posts']}, "
        f"première_activité={profile['first_seen']}, "
        f"dernière_activité={profile['last_seen']}, "
        f"reach_total={profile['total_reach']}, "
        f"rt_reçus={profile['retweets_received']}\n"
        f"répartition: {profile['breakdown']}"
    )


@tool
def get_narrative_breakdown(start_date: str = "", end_date: str = "") -> str:
    """Poids de chaque narratif (registre argumentatif) sur le corpus ou une
    période donnée (start_date/end_date optionnels, YYYY-MM-DD). Utiliser
    pour savoir quels récits dominent (ex. copinage, censure, harcèlement...)."""
    result = narrative_breakdown(
        _df(), start=_none_if_empty(start_date), end=_none_if_empty(end_date)
    )
    lines = [
        f"{row['narrative']}: {row['posts']} posts "
        f"({row['share_corpus_pct']}% du corpus, {row['share_non_rt_pct']}% des non-RT)"
        for _, row in result.iterrows()
    ]
    return "\n".join(lines)


@tool
def get_narrative_timeline(granularity: str = "D") -> str:
    """Évolution du volume de chaque narratif dans le temps. granularity:
    "D" (jour) ou "h" (heure) — si la série journalière est trop longue,
    utiliser "W" (semaine) pour un résumé plus compact. Utiliser pour situer
    l'émergence ou le déclin d'un narratif dans le temps."""
    result = narrative_timeline(_df(), granularity=granularity)
    if len(result) > 20:
        result = narrative_timeline(_df(), granularity="W")
    result = result.tail(20)

    lines = []
    for idx, row in result.iterrows():
        top_cols = row.sort_values(ascending=False)
        top_cols = top_cols[top_cols > 0].head(3)
        detail = ", ".join(f"{c.replace('narr_', '')}={int(v)}" for c, v in top_cols.items())
        lines.append(f"{idx.strftime('%Y-%m-%d')}: {detail if detail else 'aucun narratif'}")
    return "\n".join(lines) if lines else "Aucune donnée."


@tool
def get_sentiment_evolution(start_date: str = "", end_date: str = "") -> str:
    """Évolution du sentiment (négatif/neutre/positif) dans le temps, sur
    tout le corpus ou une période donnée (start_date/end_date optionnels,
    YYYY-MM-DD). Utiliser pour répondre à "le ton se dégrade-t-il ?"."""
    df = _df()
    if start_date or end_date:
        data = df
        if start_date:
            data = data[data["Date"] >= pd.Timestamp(start_date)]
        if end_date:
            data = data[data["Date"] <= pd.Timestamp(end_date)]
    else:
        data = df

    result = sentiment_timeline(data, granularity="D").tail(20)
    lines = [
        f"{idx.strftime('%Y-%m-%d')}: negatif={row['negative_share']:.1%}, "
        f"neutre={row['neutral_share']:.1%}, positif={row['positive_share']:.1%} "
        f"(n={int(row['negative'] + row['neutral'] + row['positive'])})"
        for idx, row in result.iterrows()
    ]
    return "\n".join(lines) if lines else "Aucune donnée sur cette période."


@tool
def get_aggressiveness(granularity: str = "D") -> str:
    """Évolution de la part de posts au vocabulaire agressif (insultes,
    menaces, appels à la démission...) dans le temps. granularity: "D"
    (jour) ou "h" (heure). Utiliser pour évaluer la tension/l'hostilité du
    ton au fil du temps."""
    result = aggressiveness_timeline(_df(), granularity=granularity).tail(20)
    lines = [
        f"{idx.strftime('%Y-%m-%d %H:%M') if granularity == 'h' else idx.strftime('%Y-%m-%d')}: "
        f"{row['share']:.1%} agressifs ({int(row['n_aggressive'])}/{int(row['n_posts'])})"
        for idx, row in result.iterrows()
    ]
    return "\n".join(lines) if lines else "Aucune donnée."


@tool
def get_coordination_signals() -> str:
    """Signaux de coordination possible : textes identiques postés par
    plusieurs comptes distincts, et rafales de publications synchronisées.
    Utiliser pour évaluer si l'activité observée ressemble à de
    l'amplification organique ou orchestrée. Ce ne sont que des indices, pas
    une preuve."""
    dupes = duplicate_texts(_df())
    bursts = burst_detection(_df())

    lines = [
        f"Textes dupliqués détectés (>= plusieurs auteurs distincts) : {len(dupes)} groupe(s).",
        f"Rafales de publication synchronisées détectées : {len(bursts)} groupe(s).",
    ]

    if len(dupes) > 0:
        lines.append("Exemples de textes dupliqués :")
        for _, row in dupes.head(5).iterrows():
            lines.append(
                f'  - "{row["text"]}" ({row["n_authors"]} auteurs, {row["n_posts"]} posts, '
                f"sur {row['span_minutes']} min)"
            )
    if len(bursts) > 0:
        lines.append("Exemples de rafales :")
        for _, row in bursts.head(5).iterrows():
            lines.append(
                f'  - "{row["text"]}" ({row["n_authors_in_window"]} auteurs en fenêtre, '
                f"début {row['window_start']})"
            )

    return "\n".join(lines)


@tool
def search_messages_tool(keyword: str, n: int = 5) -> str:
    """Recherche des messages du corpus contenant un mot-clé donné (insensible
    aux accents/majuscules), triés par nombre de partages décroissant.
    Utiliser pour citer des verbatims précis à l'appui d'une affirmation.
    n <= 10."""
    n = min(n, 10)
    result = search_messages(_df(), keyword, n=n)
    if len(result) == 0:
        return f"Aucun message trouvé pour le mot-clé {keyword!r}."

    lines = []
    for _, row in result.iterrows():
        date_str = row["Date"].strftime("%Y-%m-%d %H:%M")
        lines.append(f'"{row["text"]}" — {row["Author"]}, {date_str} ({row["Shares"]} partages)')
    return "\n".join(lines)


TOOLS = [
    get_volume_timeline,
    get_crisis_metrics,
    get_top_accounts,
    get_account_profile,
    get_narrative_breakdown,
    get_narrative_timeline,
    get_sentiment_evolution,
    get_aggressiveness,
    get_coordination_signals,
    search_messages_tool,
]


# ---------------------------------------------------------------------------
# System prompt
# ---------------------------------------------------------------------------

SYSTEM_PROMPT = """Tu es un analyste de crise pour la cellule communication du CNC (Centre National du Cinéma).

RÈGLE ABSOLUE : tout chiffre que tu cites (volume, pourcentage, nombre de comptes, date de pic, etc.) doit provenir d'un appel à l'un de tes outils. Tu n'inventes et ne complètes jamais un chiffre de mémoire.

Ton : neutre et factuel. Tu ne prends jamais parti politiquement, tu ne juges pas la légitimité des narratifs (que ce soit pour ou contre le CNC/Ultia), tu décris ce que dit le corpus.

Verbatims : quand tu cites un message, mets-le entre guillemets avec sa date et son auteur.

Limites : si la question sort du périmètre du corpus (sujet non couvert par les outils) ou demande un jugement politique/moral, dis-le explicitement et refuse poliment de répondre à cette partie de la question.

Format de sortie attendu pour un brief de situation :
Situation : (volume, phase de la crise)
Acteurs : (comptes clés impliqués)
Narratifs : (registres dominants du moment)
Ton : (sentiment, agressivité)
Points de vigilance : (signaux à surveiller)

Réponds toujours en français."""


# ---------------------------------------------------------------------------
# Construction de l'agent
# ---------------------------------------------------------------------------


def build_agent(llm=None):
    """Construit l'agent React (LangGraph) avec les outils et le system prompt.

    Args:
        llm: modèle de chat déjà instancié (``BaseChatModel``). Si None,
            appelle ``get_llm()`` (nécessite une clé API dans ``.env``) —
            c'est l'injection de ``llm`` qui permet de tester la
            construction de l'agent sans clé API.
    """
    if llm is None:
        llm = get_llm()

    from langchain.agents import create_agent

    return create_agent(llm, TOOLS, system_prompt=SYSTEM_PROMPT)


# ---------------------------------------------------------------------------
# CLI
# ---------------------------------------------------------------------------

DEMO_QUESTIONS = [
    "Résume la situation du 26 mars en 5 points.",
    "Qui sont les 5 comptes qui amplifient le plus et quel narratif poussent-ils ?",
    "Le sentiment se dégrade-t-il sur la période ?",
]


def _run_question(agent, question: str, verbose: bool) -> str:
    result = agent.invoke({"messages": [{"role": "user", "content": question}]})
    messages = result["messages"]

    if verbose:
        for msg in messages:
            role = getattr(msg, "type", msg.__class__.__name__)
            print(f"[{role}] {msg.content}", file=sys.stderr)
            tool_calls = getattr(msg, "tool_calls", None)
            if tool_calls:
                for call in tool_calls:
                    print(f"  -> appel outil: {call['name']}({call['args']})", file=sys.stderr)

    return messages[-1].content


def main() -> None:
    parser = argparse.ArgumentParser(description="War Room Monitor — agent de veille de crise.")
    parser.add_argument("question", nargs="?", help="Question posée à l'agent.")
    parser.add_argument("--demo", action="store_true", help="Lance les 3 questions de démonstration.")
    parser.add_argument("--verbose", action="store_true", help="Affiche la trace des appels d'outils.")
    args = parser.parse_args()

    try:
        agent = build_agent()
    except RuntimeError as exc:
        print(str(exc))
        sys.exit(1)

    if args.demo:
        for question in DEMO_QUESTIONS:
            print(f"\n=== {question} ===")
            print(_run_question(agent, question, args.verbose))
        return

    if not args.question:
        parser.error("Fournir une question, ou utiliser --demo.")

    print(_run_question(agent, args.question, args.verbose))


if __name__ == "__main__":
    main()
