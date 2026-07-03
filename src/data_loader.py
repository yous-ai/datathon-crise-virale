"""Data loading and caching for the corpus of X/Twitter posts.

Loads Dataset/data.xlsx (35 396 rows x 30 columns), applies typing/cleaning,
and caches the result as a parquet file so downstream notebooks/scripts
(analysis axes + LangChain agent) don't have to re-parse the Excel file
(~1-2 min) on every run.
"""

from pathlib import Path

import pandas as pd

# Repo root is two levels up from this file (repo_root/src/data_loader.py).
REPO_ROOT = Path(__file__).resolve().parent.parent
DATA_XLSX = REPO_ROOT / "Dataset" / "data.xlsx"
CACHE_PARQUET = REPO_ROOT / "outputs" / "cache.parquet"

NUMERIC_COLUMNS = [
    "Likes",
    "Comments",
    "Shares",
    "Impressions",
    "Reach",
    "X Followers",
    "X Following",
    "X Posts",
]


def load_corpus(force_reload: bool = False) -> pd.DataFrame:
    """Load the corpus, using a parquet cache unless force_reload is set.

    On cache miss (or force_reload=True), reads the source Excel file,
    applies dtype cleaning, writes the parquet cache, and returns the
    cleaned DataFrame.
    """
    if CACHE_PARQUET.exists() and not force_reload:
        return pd.read_parquet(CACHE_PARQUET)

    df = pd.read_excel(DATA_XLSX)

    # Date: string like "2026-03-19 23:13:01.0" -> datetime.
    df["Date"] = pd.to_datetime(df["Date"], format="%Y-%m-%d %H:%M:%S.%f")

    # postDate: date-only string "YYYY-MM-DD" -> datetime.
    df["postDate"] = pd.to_datetime(df["postDate"], format="%Y-%m-%d")

    # Engagement Type: NaN means an original post (no retweet/reply/quote marker).
    df["Engagement Type"] = df["Engagement Type"].fillna("ORIGINAL")

    # X Verified -> boolean dtype. On remplit les valeurs manquantes par False
    # avant la conversion : sur un autre corpus où cette colonne aurait des
    # cellules vides, un NaN brut serait converti en True (NaN est "truthy").
    df["X Verified"] = df["X Verified"].fillna(False).astype(bool)

    # Numeric columns, NaN-tolerant (nullable Int64).
    for col in NUMERIC_COLUMNS:
        df[col] = pd.to_numeric(df[col], errors="coerce").astype("Int64")

    CACHE_PARQUET.parent.mkdir(parents=True, exist_ok=True)
    df.to_parquet(CACHE_PARQUET)

    return df


if __name__ == "__main__":
    corpus = load_corpus()
    print(f"Rows: {len(corpus)}")
    print(f"Columns: {len(corpus.columns)}")
    print(f"Date min: {corpus['Date'].min()}")
    print(f"Date max: {corpus['Date'].max()}")
    print("Engagement Type value counts:")
    print(corpus["Engagement Type"].value_counts())
