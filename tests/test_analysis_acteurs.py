"""Tests for src.analysis — Axe 2 : Acteurs.

Like tests/test_data_loader.py, these assert against the real corpus
(via the parquet cache), not mocks: the point is to catch a broken
calculation immediately against known dataset facts.
"""

import pytest

from src.analysis import account_profile, suspect_scores, top_accounts
from src.data_loader import load_corpus


def test_top_accounts_posts_top_author_matches_data():
    df = load_corpus()
    top = top_accounts(df, metric="posts", n=5)
    assert top.iloc[0]["author"] == "LaPravda99"
    assert top.iloc[0]["value"] == 111


def test_account_profile_consistent_and_valid():
    df = load_corpus()
    profile = account_profile(df, "LaPravda99")
    assert profile["author"] == "LaPravda99"
    assert profile["posts_in_corpus"] == 111
    assert sum(profile["breakdown"].values()) == profile["posts_in_corpus"]
    assert 0 <= profile["rt_share"] <= 1


def test_account_profile_unknown_author_raises():
    df = load_corpus()
    with pytest.raises(ValueError):
        account_profile(df, "THIS_AUTHOR_DOES_NOT_EXIST_XYZ")


def test_suspect_scores_min_posts_and_score_range():
    df = load_corpus()
    result = suspect_scores(df, min_posts=30)
    assert (result["posts_in_corpus"] >= 30).all()
    assert result["score"].between(0, 4).all()
