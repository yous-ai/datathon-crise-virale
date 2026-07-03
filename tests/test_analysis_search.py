"""Tests for src.analysis.search_messages.

Like the other analysis tests, these assert against the real corpus (via the
parquet cache), not mocks.
"""

from src.analysis import search_messages
from src.data_loader import load_corpus


def test_search_messages_cnc_sorted_by_shares_desc():
    df = load_corpus()
    result = search_messages(df, "cnc", n=10)
    assert len(result) > 0
    assert list(result.columns) == [
        "Date",
        "Author",
        "text",
        "Likes",
        "Shares",
        "Engagement Type",
    ]
    shares = result["Shares"].tolist()
    assert shares == sorted(shares, reverse=True)


def test_search_messages_accented_keyword_matches_accent_free_posts():
    df = load_corpus()
    # "censuré" (accented) must match accent-free "censure" occurrences in
    # message_normalizer.
    result = search_messages(df, "censuré", n=10)
    assert len(result) > 0


def test_search_messages_nonsense_keyword_returns_empty_with_columns():
    df = load_corpus()
    result = search_messages(df, "zzzznonsensequerystring9999", n=10)
    assert len(result) == 0
    assert list(result.columns) == [
        "Date",
        "Author",
        "text",
        "Likes",
        "Shares",
        "Engagement Type",
    ]
