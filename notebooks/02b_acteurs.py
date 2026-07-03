"""Axe 2 — Acteurs : tops, catégorisation, comptes suspects.

Script plain-Python (pas de notebook) qui importe src.data_loader et
src.analysis pour produire :
  - outputs/figures/act_top20_posts.png
  - outputs/figures/act_top20_rt_recus.png
  - outputs/figures/act_part_de_voix.png
  - outputs/figures/act_scatter_influence.png
  - outputs/tables/top20_posts.csv
  - outputs/tables/top20_reach.csv
  - outputs/tables/top20_rt_recus.csv
  - outputs/tables/suspects_top20.csv
  - outputs/tables/categorisation_top_comptes.csv

Lancer depuis la racine du repo : `python notebooks/02b_acteurs.py`.
"""

import sys
from pathlib import Path

import matplotlib

matplotlib.use("Agg")  # backend non-interactif (Windows, pas d'UI)

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

REPO_ROOT = Path(__file__).resolve().parent.parent
if str(REPO_ROOT) not in sys.path:
    # Allow running as `python notebooks/02b_acteurs.py` from anywhere,
    # not just as a module from the repo root.
    sys.path.insert(0, str(REPO_ROOT))

from src.analysis import (
    account_profile,
    categorize_account,
    suspect_scores,
    top_accounts,
)
from src.data_loader import load_corpus

FIGURES_DIR = REPO_ROOT / "outputs" / "figures"
TABLES_DIR = REPO_ROOT / "outputs" / "tables"

FIGURES_DIR.mkdir(parents=True, exist_ok=True)
TABLES_DIR.mkdir(parents=True, exist_ok=True)

CATEGORY_COLORS = {
    "média": "#c0392b",
    "influenceur": "#e67e22",
    "institutionnel": "#2980b9",
    "amplificateur hyperactif": "#8e44ad",
    "militant/communauté": "#7f8c8d",
    "anonyme": "#bdc3c7",
}


def build_categorized_accounts(df: pd.DataFrame) -> pd.DataFrame:
    """Union of top 30 by posts and top 30 by retweets_received, categorized.

    For each account in the union, builds an ``account_profile`` (raises
    for authors absent from ``Author`` — i.e. accounts only ever seen as
    RT targets, never posting themselves in this corpus; those are
    excluded, since a category needs at least a profile to be assigned),
    attaches its suspect ``score`` (0 if below ``min_posts`` for
    ``suspect_scores``), and calls ``categorize_account``.
    """
    top_posts = top_accounts(df, metric="posts", n=30)["author"].tolist()
    top_rt = top_accounts(df, metric="retweets_received", n=30)["author"].tolist()
    union = sorted(set(top_posts) | set(top_rt))

    known_authors = set(df["Author"].dropna().unique())
    scores = suspect_scores(df, min_posts=30).set_index("author")["score"]

    rows = []
    for author in union:
        if author not in known_authors:
            # Retweeted a lot but never authored a row themselves in this
            # corpus: no profile to build (no Engagement Type breakdown,
            # no followers row) — skip, it cannot be categorized.
            continue
        profile = account_profile(df, author)
        profile["score"] = int(scores.get(author, 0))
        category = categorize_account(profile)
        rows.append(
            {
                "author": author,
                "category": category,
                "posts_in_corpus": profile["posts_in_corpus"],
                "retweets_received": profile["retweets_received"],
                "followers": profile["followers"],
                "verified": profile["verified"],
                "rt_share": profile["rt_share"],
                "score": profile["score"],
            }
        )

    return pd.DataFrame(rows)


def make_act_top20_posts(df: pd.DataFrame, categorized: pd.DataFrame) -> None:
    """Barres horizontales, top 20 par posts, couleur = catégorie."""
    top20 = top_accounts(df, metric="posts", n=20)
    cat_map = categorized.set_index("author")["category"]
    top20 = top20.copy()
    top20["category"] = top20["author"].map(cat_map).fillna("anonyme")
    top20 = top20.sort_values("value")

    colors = [CATEGORY_COLORS.get(c, "#bdc3c7") for c in top20["category"]]

    fig, ax = plt.subplots(figsize=(10, 8))
    ax.barh(top20["author"], top20["value"], color=colors)
    ax.set_title("Top 20 comptes par nombre de posts dans le corpus", fontsize=13)
    ax.set_xlabel("Nombre de posts")
    ax.set_ylabel("Compte")

    handles = [
        plt.Rectangle((0, 0), 1, 1, color=color)
        for color in CATEGORY_COLORS.values()
    ]
    ax.legend(handles, CATEGORY_COLORS.keys(), loc="lower right", fontsize=8, title="Catégorie")

    ax.grid(axis="x", alpha=0.3)
    fig.tight_layout()
    fig.savefig(FIGURES_DIR / "act_top20_posts.png", dpi=150)
    plt.close(fig)


def make_act_top20_rt_recus(df: pd.DataFrame) -> None:
    """Barres horizontales, top 20 par RT reçus, couleur = vérifié."""
    top20 = top_accounts(df, metric="retweets_received", n=20).sort_values("value")

    colors = ["#2980b9" if v else "#bdc3c7" for v in top20["verified"]]

    fig, ax = plt.subplots(figsize=(10, 8))
    ax.barh(top20["author"], top20["value"], color=colors)
    ax.set_title("Top 20 comptes par retweets reçus (qui est le plus amplifié)", fontsize=13)
    ax.set_xlabel("Retweets reçus")
    ax.set_ylabel("Compte")

    handles = [
        plt.Rectangle((0, 0), 1, 1, color="#2980b9"),
        plt.Rectangle((0, 0), 1, 1, color="#bdc3c7"),
    ]
    ax.legend(handles, ["Vérifié", "Non vérifié"], loc="lower right", fontsize=8)

    ax.grid(axis="x", alpha=0.3)
    fig.tight_layout()
    fig.savefig(FIGURES_DIR / "act_top20_rt_recus.png", dpi=150)
    plt.close(fig)


def make_act_part_de_voix(df: pd.DataFrame, categorized: pd.DataFrame) -> None:
    """Part du volume total du corpus par catégorie (comptes catégorisés top) vs longue traîne.

    Barres horizontales plutôt qu'un camembert : la longue traîne domine
    largement (>90% du volume), ce qui écrase les petites catégories dans
    un camembert (labels illisibles) — les barres restent lisibles même
    pour des parts <1%.
    """
    total_posts = len(df)

    by_category = categorized.groupby("category")["posts_in_corpus"].sum()
    by_category = by_category.reindex(CATEGORY_COLORS.keys()).fillna(0)

    longue_traine = total_posts - by_category.sum()
    shares = pd.concat([by_category, pd.Series({"longue traîne": longue_traine})])
    shares_pct = (shares / total_posts * 100).sort_values()

    colors = [CATEGORY_COLORS.get(label, "#ecf0f1") for label in shares_pct.index]

    fig, ax = plt.subplots(figsize=(10, 6))
    bars = ax.barh(shares_pct.index, shares_pct.values, color=colors)
    for bar, pct in zip(bars, shares_pct.values):
        ax.text(bar.get_width() + 0.5, bar.get_y() + bar.get_height() / 2, f"{pct:.1f}%", va="center", fontsize=9)

    ax.set_xlabel("Part du volume total du corpus (%)")
    ax.set_title(
        "Part de voix : volume du corpus par catégorie de comptes\n"
        "(comptes catégorisés = top 30 posts ∪ top 30 RT reçus)",
        fontsize=12,
    )
    ax.set_xlim(0, max(shares_pct.values) * 1.15)
    ax.grid(axis="x", alpha=0.3)
    fig.tight_layout()
    fig.savefig(FIGURES_DIR / "act_part_de_voix.png", dpi=150)
    plt.close(fig)


def make_act_scatter_influence(df: pd.DataFrame) -> None:
    """Scatter x=posts dans le corpus, y=followers (log), couleur=vérifié."""
    per_author = df.groupby("Author").agg(
        posts_in_corpus=("Author", "size"),
        followers=("X Followers", "max"),
        verified=("X Verified", "any"),
    ).reset_index()
    per_author = per_author[per_author["followers"] > 0]

    fig, ax = plt.subplots(figsize=(10, 8))
    for verified, color, label in [(True, "#2980b9", "Vérifié"), (False, "#bdc3c7", "Non vérifié")]:
        subset = per_author[per_author["verified"] == verified]
        ax.scatter(
            subset["posts_in_corpus"],
            subset["followers"],
            c=color,
            label=label,
            alpha=0.6,
            s=25,
            edgecolors="none",
        )

    ax.set_yscale("log")
    ax.set_xlabel("Posts dans le corpus")
    ax.set_ylabel("Followers (échelle log)")
    ax.set_title("Mégaphones vs stakhanovistes : posts dans le corpus vs followers", fontsize=13)
    ax.legend(loc="upper right", fontsize=9)
    ax.grid(alpha=0.3, which="both")
    fig.tight_layout()
    fig.savefig(FIGURES_DIR / "act_scatter_influence.png", dpi=150)
    plt.close(fig)


def make_top20_posts_table(df: pd.DataFrame) -> None:
    top_accounts(df, metric="posts", n=20).to_csv(
        TABLES_DIR / "top20_posts.csv", index=False, encoding="utf-8-sig"
    )


def make_top20_reach_table(df: pd.DataFrame) -> None:
    top_accounts(df, metric="reach", n=20).to_csv(
        TABLES_DIR / "top20_reach.csv", index=False, encoding="utf-8-sig"
    )


def make_top20_rt_recus_table(df: pd.DataFrame) -> None:
    top_accounts(df, metric="retweets_received", n=20).to_csv(
        TABLES_DIR / "top20_rt_recus.csv", index=False, encoding="utf-8-sig"
    )


def make_suspects_top20_table(df: pd.DataFrame) -> None:
    suspect_scores(df, min_posts=30).head(20).to_csv(
        TABLES_DIR / "suspects_top20.csv", index=False, encoding="utf-8-sig"
    )


def make_categorisation_table(categorized: pd.DataFrame) -> None:
    categorized.sort_values(["category", "posts_in_corpus"], ascending=[True, False]).to_csv(
        TABLES_DIR / "categorisation_top_comptes.csv", index=False, encoding="utf-8-sig"
    )


def main() -> None:
    df = load_corpus()
    categorized = build_categorized_accounts(df)

    make_act_top20_posts(df, categorized)
    make_act_top20_rt_recus(df)
    make_act_part_de_voix(df, categorized)
    make_act_scatter_influence(df)

    make_top20_posts_table(df)
    make_top20_reach_table(df)
    make_top20_rt_recus_table(df)
    make_suspects_top20_table(df)
    make_categorisation_table(categorized)

    print("Comptes catégorisés:", len(categorized))
    print(categorized["category"].value_counts())
    print("Figures written to", FIGURES_DIR)
    print("Tables written to", TABLES_DIR)


if __name__ == "__main__":
    main()
