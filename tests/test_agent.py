"""Tests for src.agent — tool wiring, provider detection, agent construction.

No API key is required to run this file: every tool is invoked directly
(``.invoke``), and ``build_agent`` is exercised with an injected fake chat
model instead of a real provider.
"""

import pytest
from langchain_core.language_models.chat_models import BaseChatModel
from langchain_core.messages import AIMessage
from langchain_core.outputs import ChatGeneration, ChatResult

from src.agent import (
    build_agent,
    get_account_profile,
    get_aggressiveness,
    get_coordination_signals,
    get_crisis_metrics,
    get_llm,
    get_narrative_breakdown,
    get_sentiment_evolution,
    get_top_accounts,
    search_messages_tool,
)

MAX_LEN = 4000


class _TinyFakeChatModel(BaseChatModel):
    """Minimal chat model stub that supports bind_tools, for offline tests.

    langchain_core's built-in fake chat models do not implement
    ``bind_tools`` (raises NotImplementedError), which ``create_agent``
    calls during construction. This tiny stub implements it as a no-op so
    ``build_agent`` can be exercised with an injected model, without a real
    provider or API key.
    """

    def _generate(self, messages, stop=None, run_manager=None, **kwargs):
        return ChatResult(
            generations=[ChatGeneration(message=AIMessage(content="reponse factice"))]
        )

    @property
    def _llm_type(self) -> str:
        return "tiny-fake"

    def bind_tools(self, tools, **kwargs):
        return self


def test_get_crisis_metrics_tool():
    result = get_crisis_metrics.invoke({})
    assert isinstance(result, str) and len(result) > 0
    assert len(result) < MAX_LEN


def test_get_top_accounts_tool():
    result = get_top_accounts.invoke({"metric": "posts", "n": 10})
    assert isinstance(result, str) and len(result) > 0
    assert len(result) < MAX_LEN


def test_get_narrative_breakdown_tool():
    result = get_narrative_breakdown.invoke({})
    assert isinstance(result, str) and len(result) > 0
    assert len(result) < MAX_LEN


def test_get_sentiment_evolution_tool():
    result = get_sentiment_evolution.invoke({})
    assert isinstance(result, str) and len(result) > 0
    assert len(result) < MAX_LEN


def test_get_coordination_signals_tool():
    result = get_coordination_signals.invoke({})
    assert isinstance(result, str) and len(result) > 0
    assert len(result) < MAX_LEN


def test_get_aggressiveness_tool():
    result = get_aggressiveness.invoke({})
    assert isinstance(result, str) and len(result) > 0
    assert len(result) < MAX_LEN


def test_search_messages_tool():
    result = search_messages_tool.invoke({"keyword": "cnc", "n": 5})
    assert isinstance(result, str) and len(result) > 0
    assert len(result) < MAX_LEN


def test_get_account_profile_tool_known_author():
    # Pick a real author from the corpus dynamically to stay robust to data
    # changes.
    from src.agent import _df
    from src.analysis import top_accounts

    top = top_accounts(_df(), metric="posts", n=1)
    author = top.iloc[0]["author"]

    result = get_account_profile.invoke({"author": author})
    assert isinstance(result, str) and len(result) > 0
    assert len(result) < MAX_LEN
    assert "introuvable" not in result


def test_get_account_profile_tool_unknown_author():
    result = get_account_profile.invoke({"author": "ce_compte_nexiste_vraiment_pas_xyz"})
    assert isinstance(result, str) and len(result) > 0
    assert "introuvable" in result


def test_get_llm_raises_without_any_key(monkeypatch):
    for key in ("ANTHROPIC_API_KEY", "GOOGLE_API_KEY", "GROQ_API_KEY", "OPENAI_API_KEY"):
        monkeypatch.delenv(key, raising=False)

    with pytest.raises(RuntimeError) as exc_info:
        get_llm()

    assert ".env" in str(exc_info.value)


def test_build_agent_constructs_with_injected_fake_model():
    fake_llm = _TinyFakeChatModel()
    agent = build_agent(llm=fake_llm)
    assert agent is not None


def test_build_agent_raises_without_key_and_without_injected_model(monkeypatch):
    for key in ("ANTHROPIC_API_KEY", "GOOGLE_API_KEY", "GROQ_API_KEY", "OPENAI_API_KEY"):
        monkeypatch.delenv(key, raising=False)

    with pytest.raises(RuntimeError):
        build_agent()
