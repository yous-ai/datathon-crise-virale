"""Tests for src.data_loader against the real corpus (Dataset/data.xlsx).

These are not unit tests with mocks: they assert on the actual dataset
values documented in the project plan, so a broken loader or a corrupted
cache is caught immediately.
"""

import pandas as pd

from src.data_loader import load_corpus


def test_shape():
    df = load_corpus()
    assert df.shape == (35396, 30)


def test_date_dtype_and_range():
    df = load_corpus()
    assert pd.api.types.is_datetime64_any_dtype(df["Date"])
    assert df["Date"].min().date() == pd.Timestamp("2026-03-19").date()
    assert df["Date"].max().date() == pd.Timestamp("2026-05-01").date()


def test_engagement_type_value_counts():
    df = load_corpus()
    counts = df["Engagement Type"].value_counts()
    assert counts["RETWEET"] == 30368
    assert counts["REPLY"] == 3623
    assert counts["QUOTE"] == 734
    assert counts["ORIGINAL"] == 671
    assert set(counts.index) == {"RETWEET", "REPLY", "QUOTE", "ORIGINAL"}


def test_cache_hit_returns_same_shape():
    df_first = load_corpus()
    df_second = load_corpus()
    assert df_first.shape == df_second.shape
