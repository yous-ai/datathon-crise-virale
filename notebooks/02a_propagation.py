"""Axe 1 — Propagation : figures + tables d'investigation.

Script plain-Python (pas de notebook) qui importe src.data_loader et
src.analysis pour produire :
  - outputs/figures/prop_timeline_daily.png
  - outputs/figures/prop_timeline_hourly_zoom.png
  - outputs/figures/prop_cumulative.png
  - outputs/tables/patient_zero_top10.csv
  - outputs/tables/top_retweeted_authors.csv

Lancer depuis la racine du repo : `python notebooks/02a_propagation.py`.
"""

import sys
from pathlib import Path

import matplotlib

matplotlib.use("Agg")  # backend non-interactif (Windows, pas d'UI)

import matplotlib.pyplot as plt
import matplotlib.dates as mdates
import pandas as pd

REPO_ROOT = Path(__file__).resolve().parent.parent
if str(REPO_ROOT) not in sys.path:
    # Allow running as `python notebooks/02a_propagation.py` from anywhere,
    # not just as a module from the repo root.
    sys.path.insert(0, str(REPO_ROOT))

from src.analysis import crisis_metrics, original_posts, top_retweeted_authors, volume_timeline
from src.data_loader import load_corpus

FIGURES_DIR = REPO_ROOT / "outputs" / "figures"
TABLES_DIR = REPO_ROOT / "outputs" / "tables"

FIGURES_DIR.mkdir(parents=True, exist_ok=True)
TABLES_DIR.mkdir(parents=True, exist_ok=True)


def make_prop_timeline_daily(df: pd.DataFrame) -> None:
    """Volume journalier complet, annoté : baseline, pic 26-27 mars, vague 8-10 avril."""
    daily = volume_timeline(df, granularity="D")

    fig, ax = plt.subplots(figsize=(12, 6))
    ax.plot(daily.index, daily.values, color="#c0392b", linewidth=1.5)
    ax.fill_between(daily.index, daily.values, color="#c0392b", alpha=0.15)

    # Baseline pré-crise (19-25 mars).
    ax.axvspan(
        pd.Timestamp("2026-03-19"),
        pd.Timestamp("2026-03-25"),
        color="grey",
        alpha=0.15,
    )
    ax.annotate(
        "Baseline\n(<100 posts/j)",
        xy=(pd.Timestamp("2026-03-22"), daily.max() * 0.08),
        ha="center",
        fontsize=9,
        color="dimgray",
    )

    # Pic du communiqué CNC (26-27 mars).
    ax.axvline(pd.Timestamp("2026-03-26"), color="black", linestyle="--", linewidth=1)
    ax.annotate(
        "Communiqué CNC (26 mars)\npic du 27 mars : 7 303 posts",
        xy=(pd.Timestamp("2026-03-27"), daily.max()),
        xytext=(pd.Timestamp("2026-03-29"), daily.max() * 0.95),
        fontsize=9,
        arrowprops=dict(arrowstyle="->", color="black"),
    )

    # Vague secondaire (8-10 avril).
    ax.axvspan(
        pd.Timestamp("2026-04-08"),
        pd.Timestamp("2026-04-10"),
        color="#2980b9",
        alpha=0.15,
    )
    wave_peak = daily.loc["2026-04-08":"2026-04-10"].max()
    ax.annotate(
        "Vague secondaire\n(suspension du fonds, 8-10 avril)",
        xy=(pd.Timestamp("2026-04-09"), wave_peak),
        xytext=(pd.Timestamp("2026-04-13"), daily.max() * 0.55),
        fontsize=9,
        arrowprops=dict(arrowstyle="->", color="#2980b9"),
        color="#2980b9",
    )

    ax.set_title("Volume de posts par jour — crise Ultia × CNC (19 mars - 1er mai 2026)", fontsize=13)
    ax.set_xlabel("Date")
    ax.set_ylabel("Nombre de posts")
    ax.xaxis.set_major_formatter(mdates.DateFormatter("%d %b"))
    fig.autofmt_xdate()
    ax.grid(axis="y", alpha=0.3)
    fig.tight_layout()
    fig.savefig(FIGURES_DIR / "prop_timeline_daily.png", dpi=150)
    plt.close(fig)


def make_prop_timeline_hourly_zoom(df: pd.DataFrame) -> None:
    """Volume horaire, zoom 25-28 mars (montée + pic du communiqué CNC)."""
    hourly = volume_timeline(df, granularity="h", start="2026-03-25", end="2026-03-28 23:59:59")

    fig, ax = plt.subplots(figsize=(12, 6))
    ax.plot(hourly.index, hourly.values, color="#c0392b", linewidth=1.3, marker="o", markersize=2)
    ax.fill_between(hourly.index, hourly.values, color="#c0392b", alpha=0.15)

    ax.axvline(pd.Timestamp("2026-03-26 14:08"), color="black", linestyle="--", linewidth=1)
    ax.annotate(
        "Communiqué CNC\n(26 mars, ~14h08)",
        xy=(pd.Timestamp("2026-03-26 14:08"), hourly.max() * 0.9),
        xytext=(pd.Timestamp("2026-03-27 06:00"), hourly.max() * 0.95),
        fontsize=9,
        arrowprops=dict(arrowstyle="->", color="black"),
    )

    ax.set_title("Volume de posts par heure — zoom 25-28 mars 2026", fontsize=13)
    ax.set_xlabel("Date / heure")
    ax.set_ylabel("Nombre de posts")
    ax.xaxis.set_major_formatter(mdates.DateFormatter("%d %b %Hh"))
    fig.autofmt_xdate()
    ax.grid(axis="y", alpha=0.3)
    fig.tight_layout()
    fig.savefig(FIGURES_DIR / "prop_timeline_hourly_zoom.png", dpi=150)
    plt.close(fig)


def make_prop_cumulative(df: pd.DataFrame) -> None:
    """Posts cumulés sur toute la période."""
    daily = volume_timeline(df, granularity="D")
    cumulative = daily.cumsum()

    fig, ax = plt.subplots(figsize=(12, 6))
    ax.plot(cumulative.index, cumulative.values, color="#2c3e50", linewidth=2)
    ax.fill_between(cumulative.index, cumulative.values, color="#2c3e50", alpha=0.1)

    ax.axvline(pd.Timestamp("2026-03-26"), color="#c0392b", linestyle="--", linewidth=1, alpha=0.7)
    ax.annotate(
        "Communiqué CNC (26 mars)",
        xy=(pd.Timestamp("2026-03-26"), cumulative.max() * 0.05),
        fontsize=9,
        color="#c0392b",
    )

    ax.set_title("Posts cumulés dans le temps — crise Ultia × CNC", fontsize=13)
    ax.set_xlabel("Date")
    ax.set_ylabel("Posts cumulés")
    ax.xaxis.set_major_formatter(mdates.DateFormatter("%d %b"))
    fig.autofmt_xdate()
    ax.grid(axis="y", alpha=0.3)
    fig.tight_layout()
    fig.savefig(FIGURES_DIR / "prop_cumulative.png", dpi=150)
    plt.close(fig)


def make_patient_zero_table(df: pd.DataFrame) -> None:
    """Les 10 premiers posts ORIGINAL du corpus, triés par date."""
    orig = original_posts(df).head(10).copy()
    orig["Full Text (150 premiers caractères)"] = orig["Full Text"].str.slice(0, 150)
    out = orig[["Date", "Author", "Full Text (150 premiers caractères)", "Likes", "Shares"]]
    out.to_csv(TABLES_DIR / "patient_zero_top10.csv", index=False, encoding="utf-8-sig")


def make_top_retweeted_authors_table(df: pd.DataFrame) -> None:
    """Top 20 auteurs les plus retweetés (RT reçus + reach total)."""
    top = top_retweeted_authors(df, n=20)
    top.to_csv(TABLES_DIR / "top_retweeted_authors.csv", index=False, encoding="utf-8-sig")


def main() -> None:
    df = load_corpus()

    make_prop_timeline_daily(df)
    make_prop_timeline_hourly_zoom(df)
    make_prop_cumulative(df)
    make_patient_zero_table(df)
    make_top_retweeted_authors_table(df)

    metrics = crisis_metrics(df)
    print("crisis_metrics:", metrics)
    print("Figures written to", FIGURES_DIR)
    print("Tables written to", TABLES_DIR)


if __name__ == "__main__":
    main()
