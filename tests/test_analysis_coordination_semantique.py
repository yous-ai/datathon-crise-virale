"""Tests for src.analysis — Axe 4 : Coordination, Axe 5 : Sémantique.

Like the other test_analysis_*.py modules, these assert against the real
corpus (via the parquet cache), not mocks.
"""

from src.analysis import (
    NARRATIVES,
    aggressiveness_timeline,
    burst_detection,
    duplicate_texts,
    sentiment_by_narrative,
    sentiment_timeline,
)
from src.data_loader import load_corpus


def test_duplicate_texts_respects_min_authors_and_excludes_retweet():
    df = load_corpus()

    # In this corpus, non-RETWEET texts are essentially never posted
    # verbatim by more than one distinct author (checked empirically: no
    # group reaches 2 authors) — so min_authors=1 is used here to exercise
    # the grouping/filtering logic itself (RETWEET exclusion, min-length
    # filter, aggregation), while higher thresholds (the module default,
    # min_authors=3) legitimately return zero rows for this corpus.
    min_authors = 1
    result = duplicate_texts(df, min_authors=min_authors)

    assert len(result) > 0
    assert (result["n_authors"] >= min_authors).all()

    # Every group's text must exist among non-RETWEET posts (retweets are
    # mechanically identical copies and must not be the source of a group).
    non_rt_texts = set(
        df[df["Engagement Type"] != "RETWEET"]["message_normalizer"].dropna()
    )
    for text in result["text"]:
        # Truncated to 200 chars for display; check membership by prefix.
        assert any(t.startswith(text) or text == t[:200] for t in non_rt_texts)

    # A higher threshold (module default) legitimately yields no groups in
    # this corpus — duplication across distinct authors is not observed.
    assert len(duplicate_texts(df, min_authors=3)) == 0


def test_burst_detection_respects_min_authors_threshold():
    df = load_corpus()

    # Same empirical fact as duplicate_texts: no shared non-RETWEET text is
    # ever posted by >1 distinct author in this corpus, so a threshold of 1
    # exercises the windowing logic while the module default (min_authors=5)
    # legitimately returns zero rows here (no burst indicator found).
    min_authors = 1
    result = burst_detection(df, window_minutes=10, min_authors=min_authors)

    # All reported bursts must meet the threshold (heuristic indicator, not
    # proof of orchestration).
    assert (result["n_authors_in_window"] >= min_authors).all()
    assert len(burst_detection(df, window_minutes=10, min_authors=5)) == 0


def test_sentiment_timeline_daily_counts_sum_to_corpus_size():
    df = load_corpus()
    timeline = sentiment_timeline(df, granularity="D")
    total = timeline[["negative", "neutral", "positive"]].sum().sum()
    assert total == 35_396


def test_aggressiveness_timeline_share_bounds_and_consistency():
    df = load_corpus()
    timeline = aggressiveness_timeline(df, granularity="D")

    assert (timeline["share"] >= 0).all()
    assert (timeline["share"] <= 1).all()
    assert (timeline["n_aggressive"] <= timeline["n_posts"]).all()


def test_sentiment_by_narrative_includes_every_narrative():
    df = load_corpus()
    result = sentiment_by_narrative(df)
    narratives_present = set(result["narrative"])
    for name in NARRATIVES:
        assert name in narratives_present
    assert "aucun" in narratives_present
