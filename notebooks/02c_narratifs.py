"""Axe 3 — Narratifs : poids, trajectoires, hashtags, camps.

Script plain-Python (pas de notebook) qui importe src.data_loader et
src.analysis pour produire :
  - outputs/figures/narr_poids.png
  - outputs/figures/narr_trajectoires.png
  - outputs/figures/narr_hashtags.png
  - outputs/figures/narr_camps_heatmap.png
  - outputs/tables/narratifs_breakdown.csv
  - outputs/tables/hashtags_top20.csv
  - outputs/tables/narratif_x_comptes.csv

Lancer depuis la racine du repo : `python notebooks/02c_narratifs.py`.
"""

import sys
from pathlib import Path

import matplotlib

matplotlib.use("Agg")  # backend non-interactif (Windows, pas d'UI)

import matplotlib.dates as mdates
import matplotlib.pyplot as plt
import pandas as pd

REPO_ROOT = Path(__file__).resolve().parent.parent
if str(REPO_ROOT) not in sys.path:
    # Allow running as `python notebooks/02c_narratifs.py` from anywhere,
    # not just as a module from the repo root.
    sys.path.insert(0, str(REPO_ROOT))

from src.analysis import (
    NARRATIVES,
    narrative_breakdown,
    narrative_by_account,
    narrative_timeline,
    top_hashtags,
)
from src.data_loader import load_corpus

FIGURES_DIR = REPO_ROOT / "outputs" / "figures"
TABLES_DIR = REPO_ROOT / "outputs" / "tables"

FIGURES_DIR.mkdir(parents=True, exist_ok=True)
TABLES_DIR.mkdir(parents=True, exist_ok=True)

# Labels français pour affichage (le nom de colonne technique reste
# narr_<name> / <name> dans les DataFrames et tables).
NARRATIVE_LABELS = {
    "copinage_favoritisme": "Copinage / favoritisme",
    "censure_discrimination": "Censure / discrimination",
    "defense_ultia_harcelement": "Défense d'Ultia / harcèlement",
    "argent_public": "Argent public",
    "defense_cnc_institution": "Défense du CNC (institution)",
    "suspension_fonds": "Suspension du fonds",
    "aucun": "Aucun narratif identifié",
}

NARRATIVE_COLORS = {
    "copinage_favoritisme": "#8e44ad",
    "censure_discrimination": "#c0392b",
    "defense_ultia_harcelement": "#2980b9",
    "argent_public": "#e67e22",
    "defense_cnc_institution": "#27ae60",
    "suspension_fonds": "#16a085",
    "aucun": "#bdc3c7",
}


def make_narr_poids(breakdown: pd.DataFrame) -> None:
    """Barres horizontales : total posts par narratif (+ aucun)."""
    data = breakdown.copy()
    data["label"] = data["narrative"].map(NARRATIVE_LABELS)
    data = data.sort_values("posts")

    colors = [NARRATIVE_COLORS.get(n, "#bdc3c7") for n in data["narrative"]]

    fig, ax = plt.subplots(figsize=(10, 6))
    bars = ax.barh(data["label"], data["posts"], color=colors)
    for bar, count in zip(bars, data["posts"]):
        ax.text(bar.get_width() + max(data["posts"]) * 0.01, bar.get_y() + bar.get_height() / 2,
                 f"{count:,}".replace(",", " "), va="center", fontsize=9)

    ax.set_xlabel("Nombre de posts (corpus entier, un post peut compter dans plusieurs narratifs)")
    ax.set_title("Poids des narratifs — crise Ultia × CNC", fontsize=13)
    ax.grid(axis="x", alpha=0.3)
    fig.tight_layout()
    fig.savefig(FIGURES_DIR / "narr_poids.png", dpi=150)
    plt.close(fig)


def make_narr_trajectoires(df: pd.DataFrame) -> None:
    """Lignes journalières par narratif, période complète, vagues annotées."""
    timeline = narrative_timeline(df, granularity="D")

    fig, ax = plt.subplots(figsize=(13, 7))
    for name in NARRATIVES:
        col = f"narr_{name}"
        ax.plot(
            timeline.index,
            timeline[col],
            label=NARRATIVE_LABELS[name],
            color=NARRATIVE_COLORS[name],
            linewidth=1.6,
        )

    # Étincelle / pic (26-27 mars).
    ax.axvline(pd.Timestamp("2026-03-26"), color="black", linestyle="--", linewidth=1, alpha=0.7)
    ax.annotate(
        "Communiqué CNC\n(26 mars)",
        xy=(pd.Timestamp("2026-03-26"), timeline.drop(columns="narr_aucun").values.max() * 0.95),
        fontsize=9,
        ha="left",
    )

    # Vague secondaire (8-10 avril, suspension du fonds).
    ax.axvspan(pd.Timestamp("2026-04-08"), pd.Timestamp("2026-04-10"), color="#16a085", alpha=0.12)
    ax.annotate(
        "Suspension du fonds\n(8-10 avril)",
        xy=(pd.Timestamp("2026-04-09"), timeline.drop(columns="narr_aucun").values.max() * 0.55),
        fontsize=9,
        color="#16a085",
        ha="center",
    )

    ax.set_title("Trajectoires des narratifs — posts par jour", fontsize=13)
    ax.set_xlabel("Date")
    ax.set_ylabel("Nombre de posts")
    ax.xaxis.set_major_formatter(mdates.DateFormatter("%d %b"))
    fig.autofmt_xdate()
    ax.legend(loc="upper right", fontsize=8)
    ax.grid(axis="y", alpha=0.3)
    fig.tight_layout()
    fig.savefig(FIGURES_DIR / "narr_trajectoires.png", dpi=150)
    plt.close(fig)


def make_narr_hashtags(hashtags: pd.DataFrame) -> None:
    """Barres horizontales, top 20 hashtags."""
    data = hashtags.sort_values("count")

    fig, ax = plt.subplots(figsize=(10, 8))
    ax.barh(data["hashtag"], data["count"], color="#2980b9")
    ax.set_xlabel("Nombre de posts")
    ax.set_title("Top 20 hashtags — crise Ultia × CNC", fontsize=13)
    ax.grid(axis="x", alpha=0.3)
    fig.tight_layout()
    fig.savefig(FIGURES_DIR / "narr_hashtags.png", dpi=150)
    plt.close(fig)


def make_narr_camps_heatmap(crosstab: pd.DataFrame) -> None:
    """Heatmap top 15 comptes x narratifs (qui pousse quoi)."""
    narrative_names = list(NARRATIVES.keys())  # aucun exclu : pas un narratif
    data = crosstab[[f"narr_{n}" for n in narrative_names]]
    data.columns = [NARRATIVE_LABELS[n] for n in narrative_names]

    fig, ax = plt.subplots(figsize=(9, 9))
    im = ax.imshow(data.values, cmap="YlOrRd", aspect="auto")

    ax.set_xticks(range(len(data.columns)))
    ax.set_xticklabels(data.columns, rotation=45, ha="right", fontsize=9)
    ax.set_yticks(range(len(data.index)))
    ax.set_yticklabels(data.index, fontsize=9)

    for i in range(data.shape[0]):
        for j in range(data.shape[1]):
            value = data.values[i, j]
            if value > 0:
                ax.text(j, i, str(value), ha="center", va="center", fontsize=8,
                         color="white" if value > data.values.max() * 0.5 else "black")

    ax.set_title("Camps : top 15 comptes (par posts) × narratifs", fontsize=13)
    fig.colorbar(im, ax=ax, label="Nombre de posts")
    fig.tight_layout()
    fig.savefig(FIGURES_DIR / "narr_camps_heatmap.png", dpi=150)
    plt.close(fig)


def make_narratifs_breakdown_table(breakdown: pd.DataFrame) -> None:
    breakdown.to_csv(TABLES_DIR / "narratifs_breakdown.csv", index=False, encoding="utf-8-sig")


def make_hashtags_top20_table(hashtags: pd.DataFrame) -> None:
    hashtags.to_csv(TABLES_DIR / "hashtags_top20.csv", index=False, encoding="utf-8-sig")


def make_narratif_x_comptes_table(crosstab: pd.DataFrame) -> None:
    crosstab.to_csv(TABLES_DIR / "narratif_x_comptes.csv", encoding="utf-8-sig")


def main() -> None:
    df = load_corpus()

    breakdown = narrative_breakdown(df)
    hashtags = top_hashtags(df, n=20)
    crosstab = narrative_by_account(df, n_accounts=15)

    make_narr_poids(breakdown)
    make_narr_trajectoires(df)
    make_narr_hashtags(hashtags)
    make_narr_camps_heatmap(crosstab)

    make_narratifs_breakdown_table(breakdown)
    make_hashtags_top20_table(hashtags)
    make_narratif_x_comptes_table(crosstab)

    print("Narrative breakdown:")
    print(breakdown)
    print("Figures written to", FIGURES_DIR)
    print("Tables written to", TABLES_DIR)


if __name__ == "__main__":
    main()
