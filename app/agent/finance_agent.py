import json
import os
from importlib import import_module
from pathlib import Path

from dotenv import load_dotenv

try:
    Agent = import_module("pydantic_ai").Agent
except ModuleNotFoundError:  # pragma: no cover - optional runtime dependency
    Agent = None

try:
    from app.rag.hybrid_search import hybrid_search
except Exception:  # pragma: no cover - optional dependency fallback
    hybrid_search = None

from app.schemas.data_models import EmiCalculationOutput


load_dotenv()

DATA_DIR = Path("data/structured")

if Agent is not None:
    agent = Agent(
        "google:gemini-2.5-flash",
        system_prompt="""
You are NovaLedger Inc. Finance Copilot.

Important rules:
- NovaLedger Inc. is a fictional company.
- This is an educational demo only.
- Do not provide financial, tax, or investment advice.
- For company policy questions, use search_knowledge_base.
- For EMI calculations, use calculate_emi.
- For invoice status questions, use lookup_invoice.
- When using knowledge base information, mention the source document.
- Never invent invoice details.
""",
    )
else:
    class _FallbackAgent:
        def run_sync(self, *_args, **_kwargs):
            raise RuntimeError("AI runtime is unavailable")

        def tool_plain(self, func):
            return func

    agent = _FallbackAgent()


def search_knowledge_base(query: str) -> dict:
    """Search company finance documents using hybrid RAG."""
    if hybrid_search is None:
        return {
            "sources": [],
            "results": [],
        }

    results = hybrid_search(query, top_k=5)
    return {
        "sources": list({item["source"] for item in results}),
        "results": results,
    }


def calculate_emi(
    principal: float,
    annual_rate: float,
    tenure_months: int,
) -> EmiCalculationOutput:
    """Calculate EMI using the standard loan formula."""
    monthly_rate = annual_rate / (12 * 100)

    emi = (
        principal
        * monthly_rate
        * (1 + monthly_rate) ** tenure_months
    ) / (
        (1 + monthly_rate) ** tenure_months - 1
    )

    total_payment = emi * tenure_months
    total_interest = total_payment - principal

    return EmiCalculationOutput(
        monthly_emi=round(emi, 2),
        total_payment=round(total_payment, 2),
        total_interest=round(total_interest, 2),
    )


def lookup_invoice(invoice_id: str) -> dict:
    """Find invoice details from generated invoice records."""
    invoice_file = DATA_DIR / "invoices.json"

    with open(invoice_file, "r") as file:
        invoices = json.load(file)

    for invoice in invoices:
        if invoice["invoice_id"] == invoice_id:
            return invoice

    return {"error": "Invoice not found"}


if agent is not None:
    search_knowledge_base = agent.tool_plain(search_knowledge_base)
    calculate_emi = agent.tool_plain(calculate_emi)
    lookup_invoice = agent.tool_plain(lookup_invoice)


def run_agent_query(user_query: str) -> str:
    """Execute the finance agent and return a user-facing response."""
    if agent is None:
        return (
            "I’m unable to process that request right now because the AI runtime is "
            "not available, but I can still help with EMI calculations and finance policy questions."
        )

    try:
        result = agent.run_sync(user_query)
        return str(getattr(result, "output", result))
    except RuntimeError as exc:
        if "Event loop is closed" in str(exc):
            return (
                "I’m unable to process that request right now, but I can still help "
                "with EMI calculations and finance policy questions."
            )
        raise
    except Exception as exc:  # pragma: no cover - defensive fallback
        return f"I’m unable to process that request right now: {exc}"


if __name__ == "__main__":
    import asyncio

    async def main() -> None:
        if agent is None:
            print("AI runtime is not available in this environment.")
            return

        result = await agent.run(
            "Calculate EMI for principal 800000, rate 10.5%, tenure 60 months."
        )
        print(result.output)

    asyncio.run(main())