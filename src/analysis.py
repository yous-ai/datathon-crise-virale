"""Reusable analysis functions — Axe 1 : Propagation.

Each function is pure: it takes the corpus DataFrame (see
``src.data_loader.load_corpus``) and returns a DataFrame, Series, or dict.
No printing, no plotting. This keeps the functions usable both by the
figure-generation scripts under ``notebooks/`` and, later, as tools wrapped
by the LangChain agent (``src/agent.py``) — same calculation, two callers,
zero duplication.
"""

from __future__ import annotations

import pandas as pd


def volume_timeline(
    df: pd.DataFrame,
    granularity: str = "D",
    start: str | pd.Timestamp | None = None,
    end: str | pd.Timestamp | None = None,
) -> pd.Series:
    """Post counts indexed by period.

    Args:
        df: corpus DataFrame (must have a datetime ``Date`` column).
        granularity: pandas resample rule, e.g. "D" (day) or "h" (hour).
        start: optional inclusive lower bound on ``Date`` (parsed if a str).
        end: optional inclusive upper bound on ``Date`` (parsed if a str).

    Returns:
        A Series of post counts indexed by the resampled period.
    """
    data = df
    if start is not None:
        data = data[data["Date"] >= pd.Timestamp(start)]
    if end is not None:
        data = data[data["Date"] <= pd.Timestamp(end)]

    return data.set_index("Date").resample(granularity).size()


def original_posts(df: pd.DataFrame) -> pd.DataFrame:
    """The ORIGINAL rows (no retweet/reply/quote marker), sorted by Date."""
    return df[df["Engagement Type"] == "ORIGINAL"].sort_values("Date")


def top_retweeted_authors(df: pd.DataFrame, n: int = 20) -> pd.DataFrame:
    """Authors most retweeted, i.e. whose posts were retweeted the most.

    ``X Repost of`` holds the URL of the original tweet
    (``http://twitter.com/{author}/statuses/{id}``); the author handle is
    extracted from it. Groups all rows referencing that author (RTs
    received by them), counts them, and sums the ``Reach`` of those RT rows.

    Returns:
        DataFrame with columns ``author``, ``rt_received``, ``reach_total``,
        sorted descending by ``rt_received``, top n rows.
    """
    rt_rows = df[df["X Repost of"].notna()].copy()
    rt_rows["author"] = rt_rows["X Repost of"].str.extract(
        r"twitter\.com/([^/]+)/statuses/", expand=False
    )
    rt_rows = rt_rows[rt_rows["author"].notna()]

    grouped = rt_rows.groupby("author").agg(
        rt_received=("author", "size"),
        reach_total=("Reach", "sum"),
    )
    grouped = grouped.reset_index().sort_values("rt_received", ascending=False)

    return grouped.head(n).reset_index(drop=True)


def crisis_metrics(df: pd.DataFrame) -> dict:
    """Headline propagation metrics for the whole corpus.

    Returns:
        dict with keys:
            first_post: timestamp of corpus start.
            peak_day: date (str, "YYYY-MM-DD") of highest daily volume.
            peak_volume: post count on peak_day (int).
            growth_factor_24h: peak_volume / previous-day volume, rounded
                to 1 decimal (None if there is no previous day).
            half_life_days: number of days from peak_day until daily
                volume first drops below 50% of peak_volume (None if it
                never does within the observed period).
    """
    daily = volume_timeline(df, granularity="D")

    first_post = df["Date"].min()
    peak_day = daily.idxmax()
    peak_volume = int(daily.loc[peak_day])

    prev_day = peak_day - pd.Timedelta(days=1)
    growth_factor_24h = None
    if prev_day in daily.index and daily.loc[prev_day] > 0:
        growth_factor_24h = round(peak_volume / daily.loc[prev_day], 1)

    half_life_days = None
    after_peak = daily[daily.index > peak_day]
    below_half = after_peak[after_peak < peak_volume * 0.5]
    if len(below_half) > 0:
        half_life_days = (below_half.index[0] - peak_day).days

    return {
        "first_post": first_post,
        "peak_day": peak_day.strftime("%Y-%m-%d"),
        "peak_volume": peak_volume,
        "growth_factor_24h": growth_factor_24h,
        "half_life_days": half_life_days,
    }
