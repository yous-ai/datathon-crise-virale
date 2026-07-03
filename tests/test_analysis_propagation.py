"""Tests for src.analysis — Axe 1 : Propagation.

Like tests/test_data_loader.py, these assert against the real corpus
(via the parquet cache), not mocks: the point is to catch a broken
calculation immediately against known dataset facts.
"""

from src.analysis import crisis_metrics, original_posts, volume_timeline
from src.data_loader import load_corpus


def test_volume_timeline_daily_sum_matches_corpus_size():
    df = load_corpus()
    daily = volume_timeline(df, granularity="D")
    assert daily.sum() == 35396


def test_crisis_metrics_peak_day():
    df = load_corpus()
    metrics = crisis_metrics(df)
    # Verified against the data: 2026-03-27 (7303 posts) outweighs
    # 2026-03-26 (6775 posts).
    assert metrics["peak_day"] == "2026-03-27"
    assert metrics["peak_volume"] == 7303
    # Real ignition is 25 -> 26 mars (19 -> 6775 posts), not the peak-day
    # ratio, which only compares two already-exploded days.
    assert metrics["explosion_day"] == "2026-03-26"
    assert metrics["explosion_factor_24h"] > 100


def test_original_posts_row_count():
    df = load_corpus()
    assert len(original_posts(df)) == 671
