"""Axe 4 — Coordination, Axe 5 — Sémantique : figures + tables d'investigation.

Script plain-Python (pas de notebook) qui importe src.data_loader et
src.analysis pour produire :
  - outputs/figures/coord_duplicats.png
  - outputs/figures/coord_bursts.png
  - outputs/figures/sem_sentiment_timeline.png
  - outputs/figures/sem_agressivite.png
  - outputs/figures/sem_sentiment_x_narratif.png
  - outputs/tables/duplicats_top.csv
  - outputs/tables/bursts.csv
  - outputs/tables/sentiment_daily.csv
  - outputs/tables/sentiment_x_narratif.csv

Note méthodologique : dans ce corpus, aucun texte non-retweet n'est posté à
l'identique par plus d'un auteur distinct (vérifié empiriquement — voir
outputs/findings/coordination.md). Les seuils par défaut du brief
(min_authors=3 pour duplicate_texts, min_authors=5 pour burst_detection)
renvoient donc 0 ligne sur ce corpus. Pour produire des figures/tables
illustratives non vides, ce script appelle ces fonctions avec
min_authors=1 (le seuil le plus permissif, qui inclut tout texte non-RT
répété d'au moins 20 caractères, même par un seul auteur qui l'aurait
répété — ex. un même post republié en QUOTE puis en REPLY) tout en
rapportant aussi le résultat aux seuils stricts du brief dans les findings.

Lancer depuis la racine du repo : `python notebooks/02d_coordination_semantique.py`.
"""

import sys
from pathlib import Path

import matplotlib

matplotlib.use("Agg")  # backend non-interactif (Windows, pas d'UI)

import matplotlib.dates as mdates
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

REPO_ROOT = Path(__file__).resolve().parent.parent
if str(REPO_ROOT) not in sys.path:
    # Allow running as `python notebooks/02d_coordination_semantique.py` from
    # anywhere, not just as a module from the repo root.
    sys.path.insert(0, str(REPO_ROOT))

from src.analysis import (
    AGGRESSIVE_TERMS,
    BURST_MIN_AUTHORS,
    BURST_WINDOW_MINUTES,
    DUPLICATE_TEXT_MIN_AUTHORS,
    NARRATIVES,
    aggressiveness_timeline,
    burst_detection,
    duplicate_texts,
    sentiment_by_narrative,
    sentiment_timeline,
    tag_narratives,
)
from src.data_loader import load_corpus

FIGURES_DIR = REPO_ROOT / "outputs" / "figures"
TABLES_DIR = REPO_ROOT / "outputs" / "tables"

FIGURES_DIR.mkdir(parents=True, exist_ok=True)
TABLES_DIR.mkdir(parents=True, exist_ok=True)

NARRATIVE_LABELS = {
    "copinage_favoritisme": "Copinage / favoritisme",
    "censure_discrimination": "Censure / discrimination",
    "defense_ultia_harcelement": "Défense d'Ultia / harcèlement",
    "argent_public": "Argent public",
    "defense_cnc_institution": "Défense du CNC (institution)",
    "suspension_fonds": "Suspension du fonds",
    "aucun": "Aucun narratif identifié",
}

# Seuil illustratif : le plus permissif, pour ne pas produire de
# figures/tables vides (voir note méthodologique en tête de fichier).
ILLUSTRATIVE_MIN_AUTHORS = 1


def make_coord_duplicats(duplicats: pd.DataFrame) -> None:
    """Barres horizontales : top 15 textes dupliqués par n_authors."""
    data = duplicats.sort_values("n_authors", ascending=False).head(15).copy()
    data = data.sort_values("n_authors")
    labels = [t[:60] + ("…" if len(t) > 60 else "") for t in data["text"]]

    fig, ax = plt.subplots(figsize=(11, 7))
    ax.barh(labels, data["n_authors"], color="#8e44ad")
    ax.set_xlabel("Nombre d'auteurs distincts ayant posté ce texte")
    ax.set_title(
        "Top 15 textes non-retweet dupliqués — par nombre d'auteurs distincts\n"
        f"(seuil illustratif min_authors={ILLUSTRATIVE_MIN_AUTHORS}, "
        f"seuil par défaut du module = {DUPLICATE_TEXT_MIN_AUTHORS})",
        fontsize=11,
    )
    ax.grid(axis="x", alpha=0.3)
    fig.tight_layout()
    fig.savefig(FIGURES_DIR / "coord_duplicats.png", dpi=150)
    plt.close(fig)


def make_coord_bursts(bursts: pd.DataFrame) -> None:
    """Scatter : fenêtres de burst (x=début fenêtre, y=n_authors), annoté."""
    fig, ax = plt.subplots(figsize=(13, 6))

    if len(bursts) > 0:
        ax.scatter(
            bursts["window_start"],
            bursts["n_authors_in_window"],
            color="#c0392b",
            alpha=0.6,
            s=40,
        )

    ax.axvline(pd.Timestamp("2026-03-26"), color="black", linestyle="--", linewidth=1, alpha=0.6)
    ax.annotate("Pic (26-27 mars)", xy=(pd.Timestamp("2026-03-26"), ax.get_ylim()[1] * 0.9 if ax.get_ylim()[1] else 1), fontsize=9)

    ax.axvspan(pd.Timestamp("2026-04-08"), pd.Timestamp("2026-04-10"), color="#16a085", alpha=0.12)
    ax.annotate("2e vague (8-10 avril)", xy=(pd.Timestamp("2026-04-09"), ax.get_ylim()[1] * 0.6 if ax.get_ylim()[1] else 1), fontsize=9, color="#16a085")

    ax.set_title(
        f"Fenêtres de burst détectées (fenêtre={BURST_WINDOW_MINUTES} min, "
        f"seuil illustratif min_authors={ILLUSTRATIVE_MIN_AUTHORS}, "
        f"seuil par défaut du module = {BURST_MIN_AUTHORS})",
        fontsize=11,
    )
    ax.set_xlabel("Début de la fenêtre")
    ax.set_ylabel("Auteurs distincts dans la fenêtre")
    ax.xaxis.set_major_formatter(mdates.DateFormatter("%d %b"))
    fig.autofmt_xdate()
    ax.grid(alpha=0.3)
    fig.tight_layout()
    fig.savefig(FIGURES_DIR / "coord_bursts.png", dpi=150)
    plt.close(fig)


def make_sem_sentiment_timeline(timeline: pd.DataFrame) -> None:
    """Aire empilée : parts de sentiment par jour."""
    fig, ax = plt.subplots(figsize=(13, 6))
    ax.stackplot(
        timeline.index,
        timeline["negative_share"],
        timeline["neutral_share"],
        timeline["positive_share"],
        labels=["Négatif", "Neutre", "Positif"],
        colors=["#c0392b", "#bdc3c7", "#27ae60"],
        alpha=0.85,
    )
    ax.axvline(pd.Timestamp("2026-03-26"), color="black", linestyle="--", linewidth=1, alpha=0.7)
    ax.annotate("Pic\n(26-27 mars)", xy=(pd.Timestamp("2026-03-26"), 1.0), fontsize=9, ha="left", va="top")
    ax.axvspan(pd.Timestamp("2026-04-08"), pd.Timestamp("2026-04-10"), color="black", alpha=0.08)
    ax.annotate("2e vague\n(8-10 avril)", xy=(pd.Timestamp("2026-04-09"), 1.0), fontsize=9, ha="center", va="top")

    ax.set_title("Évolution des parts de sentiment par jour", fontsize=13)
    ax.set_xlabel("Date")
    ax.set_ylabel("Part des posts")
    ax.set_ylim(0, 1)
    ax.xaxis.set_major_formatter(mdates.DateFormatter("%d %b"))
    fig.autofmt_xdate()
    ax.legend(loc="lower right", fontsize=9)
    fig.tight_layout()
    fig.savefig(FIGURES_DIR / "sem_sentiment_timeline.png", dpi=150)
    plt.close(fig)


def make_sem_agressivite(timeline: pd.DataFrame) -> None:
    """Ligne : part de posts agressifs par jour, pic + 2e vague annotés."""
    fig, ax = plt.subplots(figsize=(13, 6))
    ax.plot(timeline.index, timeline["share"], color="#c0392b", linewidth=1.8)

    ax.axvline(pd.Timestamp("2026-03-26"), color="black", linestyle="--", linewidth=1, alpha=0.7)
    ax.annotate(
        "Pic (26-27 mars)",
        xy=(pd.Timestamp("2026-03-26"), timeline["share"].max() * 0.95),
        fontsize=9,
    )
    ax.axvspan(pd.Timestamp("2026-04-08"), pd.Timestamp("2026-04-10"), color="#16a085", alpha=0.12)
    ax.annotate(
        "Suspension du fonds\n(8-10 avril)",
        xy=(pd.Timestamp("2026-04-09"), timeline["share"].max() * 0.6),
        fontsize=9,
        color="#16a085",
        ha="center",
    )

    ax.set_title("Part de posts agressifs par jour (lexique manuel)", fontsize=13)
    ax.set_xlabel("Date")
    ax.set_ylabel("Part des posts")
    ax.xaxis.set_major_formatter(mdates.DateFormatter("%d %b"))
    fig.autofmt_xdate()
    ax.grid(axis="y", alpha=0.3)
    fig.tight_layout()
    fig.savefig(FIGURES_DIR / "sem_agressivite.png", dpi=150)
    plt.close(fig)


def make_sem_sentiment_x_narratif(crosstab: pd.DataFrame) -> None:
    """Heatmap narratif x sentiment (part négative)."""
    data = crosstab.copy()
    data = data[data["narrative"] != "aucun"]
    labels = [NARRATIVE_LABELS.get(n, n) for n in data["narrative"]]
    values = data["negative_share"].values.reshape(-1, 1)

    fig, ax = plt.subplots(figsize=(5, 7))
    im = ax.imshow(values, cmap="Reds", aspect="auto", vmin=0, vmax=1)
    ax.set_yticks(range(len(labels)))
    ax.set_yticklabels(labels, fontsize=9)
    ax.set_xticks([0])
    ax.set_xticklabels(["Part négative"], fontsize=9)

    for i, v in enumerate(values[:, 0]):
        ax.text(0, i, f"{v:.0%}", ha="center", va="center", fontsize=9,
                 color="white" if v > 0.5 else "black")

    ax.set_title("Part de sentiment négatif par narratif", fontsize=12)
    fig.colorbar(im, ax=ax, label="Part négative")
    fig.tight_layout()
    fig.savefig(FIGURES_DIR / "sem_sentiment_x_narratif.png", dpi=150)
    plt.close(fig)


def main() -> None:
    df = load_corpus()

    duplicats = duplicate_texts(df, min_authors=ILLUSTRATIVE_MIN_AUTHORS)
    bursts = burst_detection(
        df, window_minutes=BURST_WINDOW_MINUTES, min_authors=ILLUSTRATIVE_MIN_AUTHORS
    )
    sentiment_daily = sentiment_timeline(df, granularity="D")
    aggressiveness_daily = aggressiveness_timeline(df, granularity="D")
    sentiment_x_narratif = sentiment_by_narrative(df)

    make_coord_duplicats(duplicats)
    make_coord_bursts(bursts)
    make_sem_sentiment_timeline(sentiment_daily)
    make_sem_agressivite(aggressiveness_daily)
    make_sem_sentiment_x_narratif(sentiment_x_narratif)

    duplicats.head(50).to_csv(TABLES_DIR / "duplicats_top.csv", index=False, encoding="utf-8-sig")
    bursts.head(50).to_csv(TABLES_DIR / "bursts.csv", index=False, encoding="utf-8-sig")
    sentiment_daily.to_csv(TABLES_DIR / "sentiment_daily.csv", encoding="utf-8-sig")
    sentiment_x_narratif.to_csv(
        TABLES_DIR / "sentiment_x_narratif.csv", index=False, encoding="utf-8-sig"
    )

    # Console summary used to write the findings (chiffres clés).
    print("=== Coordination ===")
    print(f"Groupes dupliqués (min_authors={ILLUSTRATIVE_MIN_AUTHORS}): {len(duplicats)}")
    strict_dup = duplicate_texts(df, min_authors=DUPLICATE_TEXT_MIN_AUTHORS)
    print(f"Groupes dupliqués (seuil strict min_authors={DUPLICATE_TEXT_MIN_AUTHORS}): {len(strict_dup)}")
    print(f"Bursts (min_authors={ILLUSTRATIVE_MIN_AUTHORS}): {len(bursts)}")
    strict_bursts = burst_detection(df, window_minutes=BURST_WINDOW_MINUTES, min_authors=BURST_MIN_AUTHORS)
    print(f"Bursts (seuil strict min_authors={BURST_MIN_AUTHORS}): {len(strict_bursts)}")
    if len(bursts) > 0:
        print("Plus gros burst:")
        print(bursts.iloc[0])

    print("\n=== Sémantique ===")
    print(sentiment_daily.tail())
    print(f"\nNombre de termes agressifs dans le lexique: {len(AGGRESSIVE_TERMS)}")
    print(aggressiveness_daily.tail())
    print("\nSentiment par narratif:")
    print(sentiment_x_narratif)

    print("\nFigures written to", FIGURES_DIR)
    print("Tables written to", TABLES_DIR)


if __name__ == "__main__":
    main()
