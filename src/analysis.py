"""Reusable analysis functions — Axe 1 : Propagation, Axe 2 : Acteurs, Axe 3 : Narratifs.

Each function is pure: it takes the corpus DataFrame (see
``src.data_loader.load_corpus``) and returns a DataFrame, Series, or dict.
No printing, no plotting. This keeps the functions usable both by the
figure-generation scripts under ``notebooks/`` and, later, as tools wrapped
by the LangChain agent (``src/agent.py``) — same calculation, two callers,
zero duplication.
"""

from __future__ import annotations

import re
import unicodedata

import pandas as pd

# Regex used to pull the author handle out of the tweet-URL columns
# (``X Repost of``, ``X Reply to``): both hold full URLs of the form
# ``http://www.twitter.com/HANDLE/statuses/ID``, not bare handles.
_HANDLE_FROM_URL_RE = r"twitter\.com/([^/]+)/statuses/"

# --- suspect_scores thresholds -------------------------------------------
# Simple, explainable-by-design constants (jury-facing heuristic).
SUSPECT_HYPERACTIVE_POSTS = 50  # >= this many posts in corpus
SUSPECT_LOW_AUDIENCE_FOLLOWERS = 1000  # < this many followers
SUSPECT_PURE_AMPLIFIER_RT_SHARE = 0.95  # rt_share strictly above this
SUSPECT_HEAVY_LIFETIME_POSTS = 100_000  # lifetime X Posts strictly above this

# --- categorize_account thresholds ---------------------------------------
CATEGORY_MEDIA_MIN_FOLLOWERS = 100_000
CATEGORY_INFLUENCEUR_MIN_FOLLOWERS = 50_000
CATEGORY_INSTITUTIONNEL_PATTERN = re.compile(r"cnc|officiel", re.IGNORECASE)
CATEGORY_SUSPECT_SCORE_MIN = 3
CATEGORY_MILITANT_MIN_POSTS = 20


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


def _extract_reposted_author(df: pd.DataFrame) -> pd.DataFrame:
    """Rows where ``X Repost of`` is set, with an added ``author`` column.

    ``X Repost of`` holds the URL of the original tweet
    (``http://www.twitter.com/{author}/statuses/{id}``), not a bare handle;
    the author handle is extracted from it with ``_HANDLE_FROM_URL_RE``.
    Rows where extraction fails are dropped.
    """
    rt_rows = df[df["X Repost of"].notna()].copy()
    rt_rows["author"] = rt_rows["X Repost of"].str.extract(
        _HANDLE_FROM_URL_RE, expand=False
    )
    return rt_rows[rt_rows["author"].notna()]


def top_retweeted_authors(df: pd.DataFrame, n: int = 20) -> pd.DataFrame:
    """Authors most retweeted, i.e. whose posts were retweeted the most.

    Groups all rows referencing that author (RTs received by them), counts
    them, and sums the ``Reach`` of those RT rows.

    Returns:
        DataFrame with columns ``author``, ``rt_received``, ``reach_total``,
        sorted descending by ``rt_received``, top n rows.
    """
    rt_rows = _extract_reposted_author(df)

    grouped = rt_rows.groupby("author").agg(
        rt_received=("author", "size"),
        reach_total=("Reach", "sum"),
    )
    grouped = grouped.reset_index().sort_values("rt_received", ascending=False)

    return grouped.head(n).reset_index(drop=True)


# Minimum daily volume for a day to qualify as the crisis "explosion" day,
# so early low-traffic noise (e.g. 2 -> 94 posts) cannot outrank the real
# viral break-out by ratio alone.
EXPLOSION_MIN_VOLUME = 1000


def crisis_metrics(df: pd.DataFrame) -> dict:
    """Headline propagation metrics for the whole corpus.

    Returns:
        dict with keys:
            first_post: timestamp of corpus start.
            peak_day: date (str, "YYYY-MM-DD") of highest daily volume.
            peak_volume: post count on peak_day (int).
            growth_factor_24h: peak_volume / previous-day volume, rounded
                to 1 decimal (None if there is no previous day). NB: this
                compares the peak day to the day before it; when the crisis
                already exploded a day earlier, this value is small and
                near 1 — see explosion_day/explosion_factor_24h for the
                real ignition.
            explosion_day: date (str) with the largest day-over-day jump
                among substantial days (>= EXPLOSION_MIN_VOLUME posts) —
                i.e. the day the crisis actually broke.
            explosion_factor_24h: that day's volume / previous-day volume,
                rounded to 1 decimal.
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

    # Real ignition: among days that reach a substantial volume, the one
    # with the largest jump versus the previous day. This captures the
    # crisis breaking out (baseline -> first viral day), which the
    # peak-vs-previous-day ratio above misses when the peak lands a day
    # after the explosion.
    explosion_day = None
    explosion_factor_24h = None
    for day, vol in daily.items():
        if vol < EXPLOSION_MIN_VOLUME:
            continue
        prev = day - pd.Timedelta(days=1)
        if prev in daily.index and daily.loc[prev] > 0:
            factor = vol / daily.loc[prev]
            if explosion_factor_24h is None or factor > explosion_factor_24h:
                explosion_factor_24h = factor
                explosion_day = day
    if explosion_factor_24h is not None:
        explosion_factor_24h = round(explosion_factor_24h, 1)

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
        "explosion_day": (
            explosion_day.strftime("%Y-%m-%d") if explosion_day is not None else None
        ),
        "explosion_factor_24h": explosion_factor_24h,
        "half_life_days": half_life_days,
    }


# ---------------------------------------------------------------------------
# Axe 2 : Acteurs
# ---------------------------------------------------------------------------


def _filter_by_date(
    df: pd.DataFrame,
    start: str | pd.Timestamp | None,
    end: str | pd.Timestamp | None,
) -> pd.DataFrame:
    """Rows with ``Date`` within [start, end] (either bound optional)."""
    data = df
    if start is not None:
        data = data[data["Date"] >= pd.Timestamp(start)]
    if end is not None:
        data = data[data["Date"] <= pd.Timestamp(end)]
    return data


def _account_enrichment(df: pd.DataFrame) -> pd.DataFrame:
    """Per-author enrichment columns shared by ``top_accounts`` variants.

    Returns a DataFrame indexed by author with columns ``followers``
    (max ``X Followers`` observed), ``verified`` (any row True), and
    ``n_posts_in_corpus`` (row count for that author, regardless of the
    metric/date window used to rank them).
    """
    grouped = df.groupby("Author").agg(
        followers=("X Followers", "max"),
        verified=("X Verified", "any"),
        n_posts_in_corpus=("Author", "size"),
    )
    return grouped


def top_accounts(
    df: pd.DataFrame,
    metric: str = "posts",
    n: int = 20,
    start: str | pd.Timestamp | None = None,
    end: str | pd.Timestamp | None = None,
) -> pd.DataFrame:
    """Top accounts ranked by one of three metrics.

    Args:
        df: corpus DataFrame.
        metric: one of:
            "posts" — row count per ``Author`` (post volume).
            "reach" — sum of ``Reach`` per ``Author``.
            "retweets_received" — count of rows whose ``X Repost of``
                resolves to that author (reuses the same URL-extraction
                logic as ``top_retweeted_authors``).
        n: number of rows to return.
        start, end: optional inclusive bounds on ``Date`` applied before
            ranking (the enrichment columns — followers/verified/
            n_posts_in_corpus — are also computed on this filtered window).

    Returns:
        DataFrame with columns ``author``, ``value``, ``followers``,
        ``verified``, ``n_posts_in_corpus``, sorted descending by
        ``value``, top n rows.

    Raises:
        ValueError: if ``metric`` is not one of the three supported values.
    """
    if metric not in ("posts", "reach", "retweets_received"):
        raise ValueError(
            f"Unknown metric {metric!r}; expected one of "
            "'posts', 'reach', 'retweets_received'."
        )

    data = _filter_by_date(df, start, end)
    enrichment = _account_enrichment(data)

    if metric == "posts":
        value = data.groupby("Author").size()
    elif metric == "reach":
        value = data.groupby("Author")["Reach"].sum()
    else:  # retweets_received
        rt_rows = _extract_reposted_author(data)
        value = rt_rows.groupby("author").size()

    # For metric="retweets_received" some retweeted handles never author a
    # row themselves in this corpus (only RTs of them are present), so they
    # are absent from `enrichment`. Reindexing introduces NaN for those —
    # fill with honest "unknown" values rather than leaving float NaN.
    result = enrichment.reindex(value.index)
    result["followers"] = result["followers"].astype("Int64")
    result["verified"] = (result["verified"] == True).astype(bool)  # noqa: E712 (NaN -> False)
    result["n_posts_in_corpus"] = result["n_posts_in_corpus"].fillna(0).astype(int)
    result["value"] = value
    result = result.reset_index().rename(columns={"Author": "author"})
    result = result.sort_values("value", ascending=False).head(n).reset_index(drop=True)

    return result[["author", "value", "followers", "verified", "n_posts_in_corpus"]]


def account_profile(df: pd.DataFrame, author: str) -> dict:
    """Full activity profile for a single author.

    Args:
        df: corpus DataFrame.
        author: exact ``Author`` handle (case-sensitive — handles extracted
            from ``X Repost of`` URLs match ``Author`` values exactly, no
            case normalization needed).

    Returns:
        dict with keys:
            author: the handle, as passed in.
            posts_in_corpus: row count for this author.
            breakdown: dict of Engagement Type -> count.
            rt_share: fraction of their posts that are RETWEET, rounded 2.
            followers: max ``X Followers`` observed for this author.
            following: max ``X Following`` observed for this author.
            verified: True if any row for this author has ``X Verified``.
            lifetime_posts: max ``X Posts`` observed for this author.
            first_seen: ISO string of earliest ``Date`` for this author.
            last_seen: ISO string of latest ``Date`` for this author.
            total_reach: sum of ``Reach`` for this author's rows.
            retweets_received: number of times other rows' ``X Repost of``
                resolves to this author.

    Raises:
        ValueError: if ``author`` has no rows in ``df``.
    """
    rows = df[df["Author"] == author]
    if len(rows) == 0:
        raise ValueError(
            f"Author {author!r} not found in corpus (0 rows in 'Author' column)."
        )

    breakdown = rows["Engagement Type"].value_counts().to_dict()
    posts_in_corpus = len(rows)
    rt_share = round(breakdown.get("RETWEET", 0) / posts_in_corpus, 2)

    rt_rows = _extract_reposted_author(df)
    retweets_received = int((rt_rows["author"] == author).sum())

    return {
        "author": author,
        "posts_in_corpus": posts_in_corpus,
        "breakdown": breakdown,
        "rt_share": rt_share,
        "followers": rows["X Followers"].max(),
        "following": rows["X Following"].max(),
        "verified": bool(rows["X Verified"].any()),
        "lifetime_posts": rows["X Posts"].max(),
        "first_seen": rows["Date"].min().isoformat(),
        "last_seen": rows["Date"].max().isoformat(),
        "total_reach": rows["Reach"].sum(),
        "retweets_received": retweets_received,
    }


def suspect_scores(df: pd.DataFrame, min_posts: int = 30) -> pd.DataFrame:
    """Transparent, rule-based "suspect" flags for high-activity authors.

    Each author with at least ``min_posts`` rows in the corpus is scored on
    four simple, explainable boolean flags (thresholds are named
    module-level constants, deliberately simple so the heuristic can be
    explained to a non-technical jury):
        hyperactive: posts_in_corpus >= SUSPECT_HYPERACTIVE_POSTS (50).
        low_audience: followers < SUSPECT_LOW_AUDIENCE_FOLLOWERS (1000).
        pure_amplifier: rt_share > SUSPECT_PURE_AMPLIFIER_RT_SHARE (0.95).
        heavy_lifetime: lifetime_posts > SUSPECT_HEAVY_LIFETIME_POSTS
            (100,000).

    ``score`` is the count of true flags (0-4). This is an indicative
    heuristic, not proof of automation or coordination.

    Returns:
        DataFrame with columns ``author``, ``posts_in_corpus``,
        ``followers``, ``rt_share``, ``lifetime_posts``, ``hyperactive``,
        ``low_audience``, ``pure_amplifier``, ``heavy_lifetime``, ``score``,
        sorted descending by ``score`` (ties broken by ``posts_in_corpus``
        descending).
    """
    counts = df.groupby("Author").size()
    eligible_authors = counts[counts >= min_posts].index

    records = [account_profile(df, author) for author in eligible_authors]

    rows = []
    for profile in records:
        hyperactive = profile["posts_in_corpus"] >= SUSPECT_HYPERACTIVE_POSTS
        low_audience = (profile["followers"] or 0) < SUSPECT_LOW_AUDIENCE_FOLLOWERS
        pure_amplifier = profile["rt_share"] > SUSPECT_PURE_AMPLIFIER_RT_SHARE
        heavy_lifetime = (profile["lifetime_posts"] or 0) > SUSPECT_HEAVY_LIFETIME_POSTS
        score = sum([hyperactive, low_audience, pure_amplifier, heavy_lifetime])

        rows.append(
            {
                "author": profile["author"],
                "posts_in_corpus": profile["posts_in_corpus"],
                "followers": profile["followers"],
                "rt_share": profile["rt_share"],
                "lifetime_posts": profile["lifetime_posts"],
                "hyperactive": hyperactive,
                "low_audience": low_audience,
                "pure_amplifier": pure_amplifier,
                "heavy_lifetime": heavy_lifetime,
                "score": score,
            }
        )

    result = pd.DataFrame(rows)
    result = result.sort_values(
        ["score", "posts_in_corpus"], ascending=[False, False]
    ).reset_index(drop=True)

    return result


def categorize_account(profile: dict) -> str:
    """Heuristic category label for an account, given its ``account_profile``.

    Checks are applied in this order (first match wins) — order matters
    because categories are not mutually exclusive on the raw signals:
        1. "institutionnel": author handle matches an institutional/CNC
           pattern (case-insensitive "cnc" or "officiel" substring — the
           only patterns observed in this corpus's author handles, e.g.
           "LeCNC"). Checked FIRST, before média/influenceur: for a crisis
           centered on the CNC, the institution's own voice must remain
           visible as "institutionnel" even though it is also verified
           with a large audience (it would otherwise be captured by
           "média"/"influenceur" and the institutionnel category would be
           empty).
        2. "média": verified and followers >= 100,000
           (CATEGORY_MEDIA_MIN_FOLLOWERS).
        3. "influenceur": followers >= 50,000
           (CATEGORY_INFLUENCEUR_MIN_FOLLOWERS), not already "média".
        4. "amplificateur hyperactif": suspect score >= 3
           (CATEGORY_SUSPECT_SCORE_MIN). If ``profile`` already has a
           ``score`` key (e.g. attached by the caller from a
           ``suspect_scores`` row), that value is used as-is. Otherwise
           the four suspect flags are derived here from the profile's own
           fields (``posts_in_corpus``, ``followers``, ``rt_share``,
           ``lifetime_posts``) using the same module-level thresholds as
           ``suspect_scores``, so this function is self-contained and does
           not require the caller to pre-compute anything.
        5. "militant/communauté": fallback for accounts with
           posts_in_corpus >= 20 (CATEGORY_MILITANT_MIN_POSTS).
        6. "anonyme": final fallback for everything else.

    This is a transparent heuristic, not a verified identity classification:
    the "institutionnel" pattern is a naive substring match on the handle
    (it can mislabel unrelated accounts whose name happens to contain
    "officiel") — this limitation remains even with the fixed check order.

    Args:
        profile: a dict as returned by ``account_profile``, optionally
            extended with a ``score`` key (int, 0-4) from ``suspect_scores``
            — if present, it takes precedence over the derived score.

    Returns:
        One of "média", "influenceur", "institutionnel",
        "amplificateur hyperactif", "militant/communauté", "anonyme".
    """
    followers = profile.get("followers") or 0
    verified = bool(profile.get("verified"))
    author = profile.get("author", "")
    posts_in_corpus = profile.get("posts_in_corpus", 0)

    if "score" in profile:
        score = profile["score"]
    else:
        hyperactive = posts_in_corpus >= SUSPECT_HYPERACTIVE_POSTS
        low_audience = followers < SUSPECT_LOW_AUDIENCE_FOLLOWERS
        rt_share = profile.get("rt_share") or 0
        pure_amplifier = rt_share > SUSPECT_PURE_AMPLIFIER_RT_SHARE
        lifetime_posts = profile.get("lifetime_posts") or 0
        heavy_lifetime = lifetime_posts > SUSPECT_HEAVY_LIFETIME_POSTS
        score = sum([hyperactive, low_audience, pure_amplifier, heavy_lifetime])

    if CATEGORY_INSTITUTIONNEL_PATTERN.search(author):
        return "institutionnel"
    if verified and followers >= CATEGORY_MEDIA_MIN_FOLLOWERS:
        return "média"
    if followers >= CATEGORY_INFLUENCEUR_MIN_FOLLOWERS:
        return "influenceur"
    if score >= CATEGORY_SUSPECT_SCORE_MIN:
        return "amplificateur hyperactif"
    if posts_in_corpus >= CATEGORY_MILITANT_MIN_POSTS:
        return "militant/communauté"
    return "anonyme"


# ---------------------------------------------------------------------------
# Axe 3 : Narratifs
# ---------------------------------------------------------------------------

# Keyword/phrase dictionaries, refined empirically against the corpus (see
# outputs/findings/narratifs.md, section "Méthode & dictionnaires", for the
# reading that produced these lists and what was adjusted).
#
# All entries are matched against ``message_normalizer`` (lowercase, accents
# stripped, punctuation spaced — see src/data_loader.py), so every entry here
# is written lowercase and accent-free. Plain strings are matched as
# substrings; entries starting with ``\b`` are matched as regex (used only
# where a plain substring would false-positive on an unrelated word — e.g.
# "gele"/"geler" ("frozen"/"to freeze", i.e. the suspended fund) as a bare
# substring matches inside the very frequent handle "regelegorila" whenever
# that account is @-mentioned, since message_normalizer keeps handles
# contiguous; "\bsuspend"/"\bsuspension" get the same treatment defensively,
# though no collision was found for them in this corpus).
NARRATIVES: dict[str, list[str]] = {
    # "It's cronyism / favoritism, not merit" — the accusation that Ultia
    # (and the CNC jury more broadly) favors friends/allies, framed as a
    # scandal/corruption/scam.
    "copinage_favoritisme": [
        "copinage",
        "favoritisme",
        "entre soi",
        "cooptation",
        "clientelisme",
        "nepotisme",
        "copains",
        "potes",
        "piston",
        "scandale",
        "corruption",
        "detournement",
        "arnaque",
        "combine",
    ],
    # "It's censorship / political discrimination" — framing the exclusion
    # of "extreme droite" projects as illegitimate discrimination, a breach
    # of neutrality/impartiality, or bias.
    "censure_discrimination": [
        "extreme droite",
        "discrimination",
        "neutralite",
        "impartial",
        "liberte d expression",
        "censure",
        "partial",
        "parti pris",
        "biais",
    ],
    # Defense of Ultia as a target of harassment/threats, and the
    # meta-debate about whether invoking harassment is itself legitimate.
    "defense_ultia_harcelement": [
        "harcelement",
        "harcele",
        "har * element",  # censored spelling seen in the corpus ("har*element")
        "menace",
        "victime",
        "cyberharcelement",
        "cyber harcelement",
    ],
    # Public-money framing: taxpayer funding, subsidies, amounts, taxes —
    # "our money is being spent/misspent".
    "argent_public": [
        "argent public",
        "contribuable",
        "subvention",
        "millions d euros",
        "impot",
        "taxe",
        "argent des francais",
        "financ",  # stem for financer/finance/financement/financé...
    ],
    # Explicit defense of the CNC's decision/institution as having acted
    # correctly — a genuinely thin narrative in this corpus (most institution
    # talk is critical), kept as its own axis per the brief rather than
    # folded into another bucket, since it answers a distinct question
    # ("did anyone say the CNC did the right thing?").
    "defense_cnc_institution": [
        "cnc a bien fait",
        "cnc a raison",
        "cnc a agi",
        "reaction normale",
        "defendre le cnc",
        "proteger le cnc",
        "cnc doit etre impartial",
        "soutenir le cnc",
        "cnc a eu raison",
    ],
    # The April wave: suspension/freezing of the "Fonds d'aide à la création
    # sur les plateformes sociales" (ex-CNC Talent), 8-10 April.
    "suspension_fonds": [
        r"\bsuspend",
        r"\bsuspension",
        r"\bgele\b",
        r"\bgeler\b",
        "fonds d aide",
    ],
}


def tag_narratives(df: pd.DataFrame) -> pd.DataFrame:
    """Copy of ``df`` with one boolean column per narrative, plus ``narr_aucun``.

    Matches each narrative's keyword list (see ``NARRATIVES``) against
    ``message_normalizer`` as a case-sensitive substring search (the column
    is already lowercased) — except entries starting with ``\\b``, which are
    matched as a word-boundary regex to avoid false positives on unrelated
    words/handles (see ``NARRATIVES`` docstring above). A post can match
    several narratives (``narr_<name>`` columns are independent booleans,
    not mutually exclusive); ``narr_aucun`` is True only for posts matching
    none of them.

    Returns:
        A copy of ``df`` with added columns ``narr_<name>`` for each key in
        ``NARRATIVES``, plus ``narr_aucun``.
    """
    result = df.copy()
    text = df["message_normalizer"].fillna("")

    any_match = pd.Series(False, index=df.index)
    for name, keywords in NARRATIVES.items():
        matched = pd.Series(False, index=df.index)
        for kw in keywords:
            is_regex = kw.startswith(r"\b")
            matched = matched | text.str.contains(kw, regex=is_regex, na=False)
        result[f"narr_{name}"] = matched
        any_match = any_match | matched

    result["narr_aucun"] = ~any_match
    return result


def narrative_breakdown(
    df: pd.DataFrame,
    start: str | pd.Timestamp | None = None,
    end: str | pd.Timestamp | None = None,
) -> pd.DataFrame:
    """Per-narrative post counts and shares, optionally windowed by date.

    Args:
        df: corpus DataFrame (untagged — ``tag_narratives`` is called
            internally on the (optionally date-filtered) window).
        start, end: optional inclusive bounds on ``Date`` applied before
            tagging/counting.

    Returns:
        DataFrame with one row per narrative (``narr_<name>`` columns from
        ``tag_narratives``, in their declared order, plus ``narr_aucun``
        last) and columns:
            narrative: the narrative name (without the ``narr_`` prefix).
            posts: number of posts matching this narrative in the window.
            share_corpus_pct: ``posts`` / total posts in the window * 100,
                rounded to 1 decimal.
            share_non_rt_pct: ``posts`` / non-RETWEET posts in the window *
                100, rounded to 1 decimal (a post matching a narrative can
                itself be a retweet, so this is the narrative's count
                restricted to the window's non-RT denominator, not a
                non-RT-only count of the narrative — see notes below).
    """
    data = _filter_by_date(df, start, end)
    tagged = tag_narratives(data)

    total_posts = len(tagged)
    non_rt_posts = int((tagged["Engagement Type"] != "RETWEET").sum())

    narrative_names = list(NARRATIVES.keys()) + ["aucun"]
    rows = []
    for name in narrative_names:
        count = int(tagged[f"narr_{name}"].sum())
        rows.append(
            {
                "narrative": name,
                "posts": count,
                "share_corpus_pct": round(count / total_posts * 100, 1) if total_posts else 0.0,
                "share_non_rt_pct": round(count / non_rt_posts * 100, 1) if non_rt_posts else 0.0,
            }
        )

    return pd.DataFrame(rows)


def narrative_timeline(df: pd.DataFrame, granularity: str = "D") -> pd.DataFrame:
    """Per-period post counts for each narrative, one column per narrative.

    Args:
        df: corpus DataFrame (must have a datetime ``Date`` column).
        granularity: pandas resample rule, e.g. "D" (day) or "h" (hour).

    Returns:
        DataFrame indexed by the resampled period, with one integer column
        per narrative (``narr_<name>`` names, including ``narr_aucun``),
        counting posts matching that narrative in each period. A post
        matching several narratives is counted in each of their columns.
    """
    tagged = tag_narratives(df)
    narrative_cols = [f"narr_{name}" for name in NARRATIVES] + ["narr_aucun"]

    resampled = (
        tagged.set_index("Date")[narrative_cols]
        .resample(granularity)
        .sum()
        .astype(int)
    )
    return resampled


def top_hashtags(df: pd.DataFrame, n: int = 20) -> pd.DataFrame:
    """Most frequent hashtags across the corpus.

    The ``Hashtags`` column holds a comma-separated list of already-lowercase
    hashtags (leading ``#`` kept, e.g. ``"#cnc, #ultia"``); this parses each
    row, strips whitespace around each tag, and counts occurrences across
    the whole corpus (a hashtag used twice in the same post — not observed
    in this corpus's format, since ``Hashtags`` lists each tag once per row
    — would count twice, one per row it appears in, which is the intended
    "how many posts use this hashtag" semantics).

    Args:
        df: corpus DataFrame.
        n: number of rows to return.

    Returns:
        DataFrame with columns ``hashtag``, ``count``, sorted descending by
        ``count``, top n rows.
    """
    all_tags = (
        df["Hashtags"]
        .dropna()
        .astype(str)
        .str.split(",")
        .explode()
        .str.strip()
    )
    all_tags = all_tags[all_tags != ""]

    counts = all_tags.value_counts().head(n)
    return counts.rename_axis("hashtag").reset_index(name="count")


def narrative_by_account(df: pd.DataFrame, n_accounts: int = 15) -> pd.DataFrame:
    """Crosstab of top accounts (by post volume) x narratives, post counts.

    Reuses ``top_accounts(df, metric="posts", n=n_accounts)`` to pick which
    accounts to include (same ranking as the Acteurs axis), then tags every
    post in ``df`` with ``tag_narratives`` and counts, per account, how many
    of their posts match each narrative (a post matching several narratives
    is counted once per matching narrative — rows do not sum to the
    account's total post count in general).

    Args:
        df: corpus DataFrame.
        n_accounts: number of top accounts (by posts) to include.

    Returns:
        DataFrame indexed by ``author`` (the ``n_accounts`` top accounts by
        post volume, in that ranking's order), with one integer column per
        narrative (``narr_<name>``, including ``narr_aucun``).
    """
    top = top_accounts(df, metric="posts", n=n_accounts)
    authors = top["author"].tolist()

    tagged = tag_narratives(df[df["Author"].isin(authors)])
    narrative_cols = [f"narr_{name}" for name in NARRATIVES] + ["narr_aucun"]

    crosstab = tagged.groupby("Author")[narrative_cols].sum().astype(int)
    crosstab = crosstab.reindex(authors)
    crosstab.index.name = "author"
    return crosstab


def _normalize_keyword(keyword: str) -> str:
    """Lowercase + strip accents, matching ``message_normalizer``'s convention.

    Used to normalize a free-text search keyword before substring-matching it
    against ``message_normalizer`` (already lowercase/accent-free): e.g.
    "Censuré" -> "censure", so it matches accent-free occurrences of
    "censure" in the corpus.
    """
    lowered = keyword.lower()
    stripped = unicodedata.normalize("NFKD", lowered)
    return "".join(c for c in stripped if not unicodedata.combining(c))


def search_messages(df: pd.DataFrame, keyword: str, n: int = 10) -> pd.DataFrame:
    """Posts whose normalized text contains ``keyword``, top n by Shares.

    Args:
        df: corpus DataFrame.
        keyword: free-text search term; normalized (lowercase, accents
            stripped) before matching, so e.g. "censuré" matches accent-free
            occurrences of "censure" in ``message_normalizer``.
        n: number of rows to return.

    Returns:
        DataFrame with columns ``Date``, ``Author``, ``text`` (``Full Text``
        truncated to 200 characters), ``Likes``, ``Shares``,
        ``Engagement Type``, sorted descending by ``Shares``, top n rows.
        Empty DataFrame with these columns (no error) if nothing matches.
    """
    columns = ["Date", "Author", "text", "Likes", "Shares", "Engagement Type"]
    needle = _normalize_keyword(keyword)

    text = df["message_normalizer"].fillna("")
    matched = df[text.str.contains(re.escape(needle), regex=True, na=False)]

    if len(matched) == 0:
        return pd.DataFrame(columns=columns)

    result = matched.sort_values("Shares", ascending=False).head(n).copy()
    result["text"] = result["Full Text"].astype(str).str.slice(0, 200)
    result = result.reset_index(drop=True)

    return result[["Date", "Author", "text", "Likes", "Shares", "Engagement Type"]]


# ---------------------------------------------------------------------------
# Axe 4 : Coordination
# ---------------------------------------------------------------------------

# --- duplicate_texts / burst_detection thresholds -------------------------
# Minimum text length considered for duplicate-text grouping: below this,
# short generic phrases (e.g. "oui", "exactement") would produce spurious
# "duplicate" groups posted independently by unrelated authors.
DUPLICATE_TEXT_MIN_LENGTH = 20
# Default minimum number of DISTINCT authors required for a repeated text to
# be reported as a coordination indicator (not proof) — three independent
# accounts posting byte-identical text is already an unusual coincidence.
DUPLICATE_TEXT_MIN_AUTHORS = 3
# Sliding-window size and author threshold for burst_detection: a window
# short enough (10 minutes) that near-simultaneous posting is implausible by
# chance for ordinary organic reaction, combined with a higher author bar
# (5) than duplicate_texts' default, since the time constraint alone is a
# heuristic indicator, not proof of coordination.
BURST_WINDOW_MINUTES = 10
BURST_MIN_AUTHORS = 5


def duplicate_texts(df: pd.DataFrame, min_authors: int = DUPLICATE_TEXT_MIN_AUTHORS) -> pd.DataFrame:
    """Groups of non-RETWEET posts sharing the exact same normalized text.

    Retweets are excluded because they are mechanically identical copies of
    an original post (not independent occurrences of the same wording), so
    including them would trivially inflate every group. Null/empty texts and
    texts shorter than ``DUPLICATE_TEXT_MIN_LENGTH`` characters are also
    excluded (short generic phrases produce spurious matches).

    Args:
        df: corpus DataFrame.
        min_authors: only groups posted by at least this many DISTINCT
            authors are kept (default ``DUPLICATE_TEXT_MIN_AUTHORS``).

    Returns:
        DataFrame with columns:
            text: the shared ``message_normalizer`` value, truncated to 200
                characters for display.
            n_posts: number of posts sharing this text.
            n_authors: number of distinct authors who posted this text.
            first_date: earliest ``Date`` among these posts.
            last_date: latest ``Date`` among these posts.
            span_minutes: minutes between first_date and last_date, rounded
                to 1 decimal.
        Sorted descending by n_authors, then n_posts.

    This is a heuristic indicator of possible coordination (identical
    wording posted by several accounts), not proof of orchestration —
    identical phrasing can also arise from organic copy-pasting of a
    widely-shared slogan or headline.
    """
    non_rt = df[df["Engagement Type"] != "RETWEET"].copy()
    text = non_rt["message_normalizer"].fillna("")
    non_rt = non_rt[text.str.len() >= DUPLICATE_TEXT_MIN_LENGTH]

    if len(non_rt) == 0:
        return pd.DataFrame(
            columns=["text", "n_posts", "n_authors", "first_date", "last_date", "span_minutes"]
        )

    grouped = non_rt.groupby("message_normalizer")
    rows = []
    for text_value, group in grouped:
        n_authors = group["Author"].nunique()
        if n_authors < min_authors:
            continue
        first_date = group["Date"].min()
        last_date = group["Date"].max()
        span_minutes = round((last_date - first_date).total_seconds() / 60, 1)
        rows.append(
            {
                "text": text_value[:200],
                "n_posts": len(group),
                "n_authors": n_authors,
                "first_date": first_date,
                "last_date": last_date,
                "span_minutes": span_minutes,
            }
        )

    result = pd.DataFrame(rows)
    if len(result) == 0:
        return pd.DataFrame(
            columns=["text", "n_posts", "n_authors", "first_date", "last_date", "span_minutes"]
        )

    return result.sort_values(
        ["n_authors", "n_posts"], ascending=[False, False]
    ).reset_index(drop=True)


def burst_detection(
    df: pd.DataFrame,
    window_minutes: int = BURST_WINDOW_MINUTES,
    min_authors: int = BURST_MIN_AUTHORS,
) -> pd.DataFrame:
    """Duplicated-text groups with a high-author-count sliding time window.

    Reuses the ``duplicate_texts`` grouping (non-RETWEET, same
    ``message_normalizer``, ``DUPLICATE_TEXT_MIN_LENGTH`` minimum length),
    then for each group posted by at least ``min_authors`` distinct authors
    overall, slides a ``window_minutes``-wide window across that group's post
    timestamps and finds the window containing the maximum number of
    DISTINCT authors. Groups whose maximum is below ``min_authors`` are
    dropped.

    Args:
        df: corpus DataFrame.
        window_minutes: width of the sliding time window, in minutes.
        min_authors: minimum distinct-author count within some window for
            the group to be reported.

    Returns:
        DataFrame with columns:
            text: shared text, truncated to 200 characters.
            window_start: timestamp of the window achieving the maximum
                distinct-author count.
            n_authors_in_window: that maximum distinct-author count.
            n_posts_in_window: number of posts within that window.
        Sorted descending by n_authors_in_window.

    ``window_minutes``/``min_authors`` are heuristic indicators of possible
    coordinated/synchronized posting, not proof of automation or
    orchestration: organic near-simultaneous sharing of a viral quote can
    also produce a burst.
    """
    non_rt = df[df["Engagement Type"] != "RETWEET"].copy()
    text = non_rt["message_normalizer"].fillna("")
    non_rt = non_rt[text.str.len() >= DUPLICATE_TEXT_MIN_LENGTH]

    columns = ["text", "window_start", "n_authors_in_window", "n_posts_in_window"]
    if len(non_rt) == 0:
        return pd.DataFrame(columns=columns)

    window = pd.Timedelta(minutes=window_minutes)
    rows = []
    for text_value, group in non_rt.groupby("message_normalizer"):
        if group["Author"].nunique() < min_authors:
            continue

        group = group.sort_values("Date")
        dates = group["Date"].tolist()
        authors = group["Author"].tolist()

        best_n_authors = 0
        best_n_posts = 0
        best_start = None

        # For every post's timestamp as a candidate window start, count
        # distinct authors among posts within [start, start + window).
        for i, start in enumerate(dates):
            end = start + window
            in_window_authors = set()
            n_posts_in_window = 0
            for j in range(i, len(dates)):
                if dates[j] >= end:
                    break
                in_window_authors.add(authors[j])
                n_posts_in_window += 1
            n_authors_in_window = len(in_window_authors)
            if n_authors_in_window > best_n_authors:
                best_n_authors = n_authors_in_window
                best_n_posts = n_posts_in_window
                best_start = start

        if best_n_authors >= min_authors:
            rows.append(
                {
                    "text": text_value[:200],
                    "window_start": best_start,
                    "n_authors_in_window": best_n_authors,
                    "n_posts_in_window": best_n_posts,
                }
            )

    result = pd.DataFrame(rows, columns=columns)
    if len(result) == 0:
        return pd.DataFrame(columns=columns)

    return result.sort_values("n_authors_in_window", ascending=False).reset_index(drop=True)


# ---------------------------------------------------------------------------
# Axe 5 : Sémantique (sentiment, agressivité)
# ---------------------------------------------------------------------------


def sentiment_timeline(df: pd.DataFrame, granularity: str = "D") -> pd.DataFrame:
    """Per-period sentiment counts and shares.

    Args:
        df: corpus DataFrame (must have ``Date`` and ``Sentiment`` columns).
        granularity: pandas resample rule, e.g. "D" (day) or "h" (hour).

    Returns:
        DataFrame indexed by the resampled period, with integer count
        columns ``negative``, ``neutral``, ``positive`` (0 where absent from
        a period) and matching share columns ``negative_share``,
        ``neutral_share``, ``positive_share`` (each period's counts divided
        by that period's total posts, rounded to 3 decimals; 0.0 for empty
        periods).
    """
    sentiments = ["negative", "neutral", "positive"]
    data = df.set_index("Date")

    counts = (
        data.groupby([pd.Grouper(freq=granularity), "Sentiment"])
        .size()
        .unstack(fill_value=0)
    )
    for s in sentiments:
        if s not in counts.columns:
            counts[s] = 0
    counts = counts[sentiments].astype(int)

    totals = counts.sum(axis=1)
    shares = counts.div(totals.replace(0, pd.NA), axis=0).fillna(0.0).round(3)
    shares.columns = [f"{s}_share" for s in sentiments]

    result = pd.concat([counts, shares], axis=1)
    return result


# Manually curated lexicon of hostile/aggressive vocabulary, built by reading
# samples of negative-sentiment, non-RETWEET posts in this corpus (insults,
# calls for resignation/dismissal, threats, and the "honte"/scandale
# register). All entries are lowercase and accent-free to match
# ``message_normalizer``'s normalization. This is a manual, subjective
# lexicon tuned to this corpus, not a general-purpose toxicity detector —
# see outputs/findings/semantique.md for the method and its limits.
AGGRESSIVE_TERMS: list[str] = [
    # Appels à la démission / au licenciement
    "demission",
    r"\bvire\b",
    "virer",
    r"\bdegage\b",
    "degager",
    # Menaces
    "menace",
    r"\btuer\b",
    r"\bcrever\b",
    # Insultes directes
    "salope",
    "pute",
    "connasse",
    "abruti",
    "debile",
    "merde",
    "conne",
    r"\bcon\b",
    "idiote",
    "idiot",
    "pourriture",
    "ordure",
    "vermine",
    "parasite",
    "cancer",
    "nazi",
    "facho",
    # Lexique de la honte / du scandale
    "honte",
    "pathetique",
    "ridicule",
    "minable",
    "hypocrite",
    "mytho",
    "menteuse",
]


def aggressiveness_timeline(df: pd.DataFrame, granularity: str = "D") -> pd.DataFrame:
    """Per-period share of posts containing at least one aggressive term.

    A post is flagged "aggressive" if its ``message_normalizer`` contains at
    least one entry from ``AGGRESSIVE_TERMS`` (plain substring match, except
    entries starting with ``\\b`` which are matched as a word-boundary
    regex — same convention as ``NARRATIVES``).

    Args:
        df: corpus DataFrame.
        granularity: pandas resample rule, e.g. "D" (day) or "h" (hour).

    Returns:
        DataFrame indexed by the resampled period, with columns:
            n_posts: total posts in the period.
            n_aggressive: posts matching >= 1 aggressive term.
            share: n_aggressive / n_posts, rounded to 3 decimals (0.0 for
                empty periods).
    """
    text = df["message_normalizer"].fillna("")

    is_aggressive = pd.Series(False, index=df.index)
    for term in AGGRESSIVE_TERMS:
        is_regex = term.startswith(r"\b")
        is_aggressive = is_aggressive | text.str.contains(term, regex=is_regex, na=False)

    data = df.set_index("Date").copy()
    data["_is_aggressive"] = is_aggressive.values

    grouped = data.resample(granularity)
    n_posts = grouped.size()
    n_aggressive = grouped["_is_aggressive"].sum().astype(int)

    result = pd.DataFrame({"n_posts": n_posts.astype(int), "n_aggressive": n_aggressive})
    result["share"] = (
        (result["n_aggressive"] / result["n_posts"].replace(0, pd.NA))
        .fillna(0.0)
        .round(3)
    )
    return result


def sentiment_by_narrative(df: pd.DataFrame) -> pd.DataFrame:
    """Crosstab of narrative x Sentiment counts, plus negative share.

    Args:
        df: corpus DataFrame (untagged — ``tag_narratives`` is called
            internally).

    Returns:
        DataFrame with one row per narrative (``NARRATIVES`` keys, plus
        "aucun", in that order) and columns:
            narrative: the narrative name (without the ``narr_`` prefix).
            negative: count of posts matching this narrative with
                Sentiment == "negative".
            neutral: same, Sentiment == "neutral".
            positive: same, Sentiment == "positive".
            negative_share: negative / (negative + neutral + positive),
                rounded to 3 decimals (0.0 if the narrative has no posts).
    """
    tagged = tag_narratives(df)
    narrative_names = list(NARRATIVES.keys()) + ["aucun"]

    rows = []
    for name in narrative_names:
        subset = tagged[tagged[f"narr_{name}"]]
        counts = subset["Sentiment"].value_counts()
        negative = int(counts.get("negative", 0))
        neutral = int(counts.get("neutral", 0))
        positive = int(counts.get("positive", 0))
        total = negative + neutral + positive
        negative_share = round(negative / total, 3) if total else 0.0
        rows.append(
            {
                "narrative": name,
                "negative": negative,
                "neutral": neutral,
                "positive": positive,
                "negative_share": negative_share,
            }
        )

    return pd.DataFrame(rows)
