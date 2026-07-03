"""Tests for src.analysis — Axe 3 : Narratifs.

Like the other test_analysis_*.py modules, these assert against the real
corpus (via the parquet cache), not mocks: the point is to catch a broken
dictionary or calculation immediately against known dataset facts.
"""

from src.analysis import (
    NARRATIVES,
    narrative_breakdown,
    tag_narratives,
    top_hashtags,
)
from src.data_loader import load_corpus


def test_every_narrative_has_at_least_one_match():
    """No dead dictionary: each narrative must match >= 1 post in the corpus."""
    df = load_corpus()
    tagged = tag_narratives(df)
    for name in NARRATIVES:
        assert tagged[f"narr_{name}"].sum() >= 1, f"narrative {name!r} never matches"


def test_narr_aucun_coverage_under_60_percent_of_non_rt():
    """Dictionaries must be broad enough that most non-RT posts are tagged.

    Tuned against the corpus: see outputs/findings/narratifs.md for the
    final coverage number (~50% aucun on non-RT posts at the time of
    writing).
    """
    df = load_corpus()
    tagged = tag_narratives(df)
    non_rt = tagged[tagged["Engagement Type"] != "RETWEET"]

    aucun_share = non_rt["narr_aucun"].sum() / len(non_rt)
    assert aucun_share < 0.60


def test_narrative_breakdown_counts_match_column_sums():
    """Each narrative's reported post count equals its tagged column sum.

    Shares are not asserted to sum to 100% by design (a post can match
    several narratives, so aucun + narratives can exceed 100%) — instead
    this checks the underlying counts are internally consistent.
    """
    df = load_corpus()
    tagged = tag_narratives(df)
    breakdown = narrative_breakdown(df).set_index("narrative")

    for name in list(NARRATIVES.keys()) + ["aucun"]:
        expected = int(tagged[f"narr_{name}"].sum())
        assert breakdown.loc[name, "posts"] == expected


def test_top_hashtags_non_empty_and_sorted_desc():
    df = load_corpus()
    top = top_hashtags(df, n=20)
    assert len(top) > 0
    counts = top["count"].tolist()
    assert counts == sorted(counts, reverse=True)
