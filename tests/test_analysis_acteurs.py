"""Tests for src.analysis — Axe 2 : Acteurs.

Like tests/test_data_loader.py, these assert against the real corpus
(via the parquet cache), not mocks: the point is to catch a broken
calculation immediately against known dataset facts.
"""

import pytest

from src.analysis import account_profile, categorize_account, suspect_scores, top_accounts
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


def test_categorize_account_lecnc_is_institutionnel():
    """LeCNC is verified with >90k followers, but its handle matches the
    institutional pattern — that check must win regardless of check order,
    so the CNC's own voice stays visible in the "institutionnel" category
    during a crisis centered on the CNC."""
    df = load_corpus()
    profile = account_profile(df, "LeCNC")
    assert categorize_account(profile) == "institutionnel"


def test_categorize_account_without_score_key_derives_it():
    """account_profile does not return a 'score' key; categorize_account
    must derive the four suspect flags itself from the profile's own
    fields when 'score' is absent, so the contract is self-contained.
    3_V75 is a known 4-flag suspect (score 4/4) in suspect_scores output."""
    df = load_corpus()
    profile = account_profile(df, "3_V75")
    assert "score" not in profile
    assert categorize_account(profile) == "amplificateur hyperactif"
