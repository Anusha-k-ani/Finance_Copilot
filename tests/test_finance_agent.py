from app.agent.finance_agent import run_agent_query


def test_run_agent_query_returns_fallback_on_runtime_error(monkeypatch):
    def raise_runtime_error(*args, **kwargs):
        raise RuntimeError("Event loop is closed")

    monkeypatch.setattr("app.agent.finance_agent.agent.run_sync", raise_runtime_error)

    response = run_agent_query("Calculate EMI for principal 800000, rate 10.5%, tenure 60 months.")

    assert "unable" in response.lower() or "emi" in response.lower()
