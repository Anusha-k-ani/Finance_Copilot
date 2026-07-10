from app.agent.finance_agent import (
    _try_greeting_response,
    _try_local_emi_fallback,
    _try_local_invoice_fallback,
    _try_local_knowledge_fallback,
    run_agent_query,
)


def test_greeting_returns_professional_welcome():
    response = run_agent_query("hi")

    assert response is not None
    assert "NovaLedger Finance Copilot" in response.answer
    assert "How may I assist you today?" in response.answer
    assert response.tools_used == []
    assert response.sources == []


def test_greeting_does_not_use_knowledge_fallback(monkeypatch):
    def fail_if_called(*_args, **_kwargs):
        raise AssertionError("Knowledge search should not run for greetings")

    monkeypatch.setattr("app.agent.finance_agent.hybrid_search", fail_if_called)

    response = _try_local_knowledge_fallback("hello")

    assert response is None


def test_try_greeting_response_handles_hello_team():
    response = _try_greeting_response("Hello team!")

    assert response is not None
    assert "welcome" in response.answer.lower()


def test_run_agent_query_returns_fallback_on_runtime_error(monkeypatch):
    def raise_runtime_error(*args, **kwargs):
        raise RuntimeError("Event loop is closed")

    monkeypatch.setattr("app.agent.finance_agent.agent.run_sync", raise_runtime_error)

    response = run_agent_query(
        "Calculate EMI for principal 800000, rate 10.5%, tenure 60 months."
    )

    assert "monthly emi" in response.answer.lower()
    assert "17" in response.answer
    assert "EMI calculator" in response.tools_used


def test_run_agent_query_returns_fallback_on_model_http_error(monkeypatch):
    from pydantic_ai.exceptions import ModelHTTPError

    def raise_quota_error(*args, **kwargs):
        raise ModelHTTPError(
            429,
            "gemini-2.5-flash",
            {"error": {"code": 429, "message": "quota exceeded"}},
        )

    monkeypatch.setattr("app.agent.finance_agent.agent.run_sync", raise_quota_error)
    monkeypatch.setattr(
        "app.agent.finance_agent.hybrid_search",
        lambda *_args, **_kwargs: [
            {
                "source": "expense-policy.md",
                "text": "Meal reimbursement during travel is capped at 75 USD per day.",
                "score": 1.0,
            }
        ],
    )

    response = run_agent_query("What is the meal reimbursement limit for travel?")

    assert "expense-policy" in response.answer.lower() or "reimbursement" in response.answer.lower()
    assert response.sources == ["expense-policy.md"]
    assert "Policy search (RAG)" in response.tools_used


def test_local_emi_fallback_parses_query():
    response = _try_local_emi_fallback(
        "Calculate EMI for principal 800000, rate 10.5%, tenure 60 months."
    )

    assert response is not None
    assert "Monthly EMI" in response.answer
    assert response.tools_used == ["EMI calculator"]


def test_local_invoice_fallback_finds_invoice():
    response = _try_local_invoice_fallback("What is the status of invoice INV-0001?")

    assert response is not None
    assert "INV-0001" in response.answer
    assert "BrightPrint" in response.answer
    assert response.tools_used == ["Invoice lookup"]


def test_local_knowledge_fallback_returns_sources(monkeypatch):
    monkeypatch.setattr(
        "app.agent.finance_agent.hybrid_search",
        lambda *_args, **_kwargs: [
            {
                "source": "expense-policy.md",
                "text": "Personal gym memberships are not reimbursable business expenses.",
                "score": 1.0,
            }
        ],
    )

    response = _try_local_knowledge_fallback("Can I expense a personal gym membership?")

    assert response is not None
    assert response.sources == ["expense-policy.md"]
    assert "Policy search (RAG)" in response.tools_used
