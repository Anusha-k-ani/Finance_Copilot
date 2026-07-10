import json
import os
import re
from concurrent.futures import ThreadPoolExecutor
from importlib import import_module
from pathlib import Path

from dotenv import load_dotenv

try:
    Agent = import_module("pydantic_ai").Agent
    ModelHTTPError = import_module("pydantic_ai.exceptions").ModelHTTPError
except ModuleNotFoundError:  # pragma: no cover - optional runtime dependency
    Agent = None
    ModelHTTPError = None

try:
    from app.rag.hybrid_search import hybrid_search
except Exception:  # pragma: no cover - optional dependency fallback
    hybrid_search = None

from app.schemas.data_models import ChatResponse, EmiCalculationOutput


load_dotenv()

DATA_DIR = Path("data/structured")

TOOL_LABELS = {
    "search_knowledge_base": "Policy search (RAG)",
    "calculate_emi": "EMI calculator",
    "lookup_invoice": "Invoice lookup",
}

try:
    from pydantic_ai.messages import ToolReturnPart
except ImportError:  # pragma: no cover - optional runtime dependency
    ToolReturnPart = None

class _UnavailableAgent:
    def run_sync(self, *_args, **_kwargs):
        raise RuntimeError("AI runtime is unavailable")

    def tool_plain(self, func):
        return func


SYSTEM_PROMPT = """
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
- Format every answer clearly: start with a direct 1–2 sentence summary, then use bullet points or short paragraphs for details.
- Do not cram the full answer into a single line.
- For greetings (e.g. "hi", "hello"), reply briefly and professionally: welcome the user, state your role, and invite a finance-related question. Do not search the knowledge base for greetings.
"""

_GREETING_PATTERN = re.compile(
    r"^(?:hi|hello|hey|hiya|howdy|greetings|good\s+(?:morning|afternoon|evening))"
    r"(?:\s+there|\s+team|\s+everyone|\s+novaledger)?[\s!.?]*$",
    re.IGNORECASE,
)

_WELCOME_MESSAGE = (
    "Hello, and welcome to **NovaLedger Finance Copilot**.\n\n"
    "I can help with company finance topics such as expense policies, "
    "EMI calculations, and invoice status checks.\n\n"
    "How may I assist you today?"
)

_agent_executor = ThreadPoolExecutor(max_workers=1, thread_name_prefix="finance-agent")


def _has_google_api_key() -> bool:
    api_key = os.getenv("GOOGLE_API_KEY") or os.getenv("GEMINI_API_KEY")
    return bool(api_key and api_key.strip() not in {"", "your_api_key_here"})


def _create_agent():
    if Agent is None or not _has_google_api_key():
        return _UnavailableAgent()

    try:
        return Agent("google:gemini-2.5-flash", system_prompt=SYSTEM_PROMPT)
    except Exception:  # pragma: no cover - provider init failures
        return _UnavailableAgent()


agent = _create_agent()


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


def _extract_agent_metadata(result) -> tuple[list[str], list[str]]:
    """Read tool calls from a pydantic-ai run result."""
    tools_used: list[str] = []
    sources: list[str] = []

    if ToolReturnPart is None:
        return sources, tools_used

    for message in result.new_messages():
        for part in message.parts:
            if not isinstance(part, ToolReturnPart):
                continue

            label = TOOL_LABELS.get(part.tool_name, part.tool_name.replace("_", " ").title())
            if label not in tools_used:
                tools_used.append(label)

            if part.tool_name != "search_knowledge_base":
                continue

            content = part.content
            if isinstance(content, dict):
                for source in content.get("sources", []):
                    if source not in sources:
                        sources.append(source)

    return sources, tools_used


def _is_greeting(user_query: str) -> bool:
    normalized = re.sub(r"[^\w\s']", " ", user_query.lower()).strip()
    normalized = re.sub(r"\s+", " ", normalized)
    if not normalized:
        return False
    if _GREETING_PATTERN.match(normalized):
        return True
    words = normalized.split()
    return len(words) <= 3 and words[0] in {"hi", "hello", "hey", "howdy"}


def _try_greeting_response(user_query: str) -> ChatResponse | None:
    if not _is_greeting(user_query):
        return None
    return ChatResponse(answer=_WELCOME_MESSAGE)


def _looks_like_finance_question(user_query: str) -> bool:
    lowered = user_query.lower()
    finance_hints = (
        "invoice", "emi", "expense", "policy", "budget", "reimburs",
        "capex", "opex", "paid", "overdue", "loan", "rate", "principal",
        "travel", "meal", "finance", "inv-", "tenure", "gym", "membership",
        "guideline", "faq", "glossary", "vendor", "payment", "tax",
    )
    return any(hint in lowered for hint in finance_hints)


def _try_local_emi_fallback(user_query: str) -> ChatResponse | None:
    """Handle simple EMI requests when the remote model is unavailable."""
    lowered = user_query.lower()
    if "emi" not in lowered:
        return None

    principal_match = re.search(
        r"principal\s*(?:of\s*)?(?:rs\.?|inr|usd|\$)?\s*([\d,]+(?:\.\d+)?)",
        lowered,
    )
    rate_match = re.search(r"rate\s*(?:of\s*)?([\d.]+)\s*%?", lowered)
    tenure_match = re.search(
        r"(?:tenure|term)\s*(?:of\s*)?(\d+)\s*(?:months|month|mo)?",
        lowered,
    )

    if not (principal_match and rate_match and tenure_match):
        return None

    principal = float(principal_match.group(1).replace(",", ""))
    annual_rate = float(rate_match.group(1))
    tenure_months = int(tenure_match.group(1))

    result = calculate_emi(principal, annual_rate, tenure_months)

    return ChatResponse(
        answer=(
            "**EMI calculation**\n\n"
            f"- **Monthly EMI:** {result.monthly_emi:,.2f}\n"
            f"- **Total payment:** {result.total_payment:,.2f}\n"
            f"- **Total interest:** {result.total_interest:,.2f}"
        ),
        tools_used=[TOOL_LABELS["calculate_emi"]],
    )


def _try_local_invoice_fallback(user_query: str) -> ChatResponse | None:
    """Handle direct invoice lookups when the remote model is unavailable."""
    invoice_match = re.search(r"\bINV-\d{4}\b", user_query.upper())
    if not invoice_match:
        return None

    invoice = lookup_invoice(invoice_match.group(0))
    if "error" in invoice:
        return ChatResponse(answer=invoice["error"], tools_used=[TOOL_LABELS["lookup_invoice"]])

    status = invoice["status"]
    if re.search(r"paid|overdue", user_query, re.IGNORECASE):
        answer = "paid" if status == "Paid" else "overdue" if status == "Overdue" else status.lower()
        return ChatResponse(
            answer=(
                f"Invoice **{invoice['invoice_id']}** from **{invoice['vendor']}** is **{answer}**.\n\n"
                "**Details**\n"
                f"- **Amount:** {invoice['amount']:,.2f} {invoice['currency']}\n"
                f"- **Issue date:** {invoice['issue_date']}\n"
                f"- **Due date:** {invoice['due_date']}\n"
                f"- **Status:** {invoice['status']}"
            ),
            tools_used=[TOOL_LABELS["lookup_invoice"]],
        )

    return ChatResponse(
        answer=(
            f"**Invoice {invoice['invoice_id']}** — {invoice['vendor']}\n\n"
            "**Details**\n"
            f"- **Amount:** {invoice['amount']:,.2f} {invoice['currency']}\n"
            f"- **Status:** {invoice['status']}\n"
            f"- **Issue date:** {invoice['issue_date']}\n"
            f"- **Due date:** {invoice['due_date']}"
        ),
        tools_used=[TOOL_LABELS["lookup_invoice"]],
    )


def _strip_markdown_noise(text: str) -> str:
    """Remove heading markers while keeping readable paragraph structure."""
    lines = []
    for line in text.splitlines():
        cleaned = re.sub(r"^#+\s*", "", line.strip())
        cleaned = re.sub(r"^\*\*", "", cleaned)
        cleaned = re.sub(r"\*\*$", "", cleaned)
        if cleaned:
            lines.append(cleaned)
    return "\n".join(lines)


def _clean_snippet(text: str, max_len: int = 320) -> str:
    cleaned = _strip_markdown_noise(text)
    if len(cleaned) <= max_len:
        return cleaned

    excerpt = cleaned[:max_len]
    sentence_end = max(excerpt.rfind(". "), excerpt.rfind("! "), excerpt.rfind("? "))
    if sentence_end > max_len * 0.45:
        return excerpt[: sentence_end + 1]

    word_end = excerpt.rfind(" ")
    if word_end > 0:
        return excerpt[:word_end] + "…"
    return excerpt + "…"


def _extract_relevant_sentences(text: str, query: str, max_sentences: int = 2) -> list[str]:
    query_terms = [term for term in re.findall(r"[a-z]{4,}", query.lower())]
    raw = _strip_markdown_noise(text)
    sentences = re.split(r"(?<=[.!?])\s+", raw.replace("\n", " "))

    scored: list[tuple[int, str]] = []
    for sentence in sentences:
        lowered = sentence.lower()
        score = sum(1 for term in query_terms if term in lowered)
        if score > 0 and len(sentence.strip()) > 20:
            scored.append((score, sentence.strip()))

    scored.sort(key=lambda item: item[0], reverse=True)
    if scored:
        return [sentence for _, sentence in scored[:max_sentences]]

    fallback = _clean_snippet(text, 280)
    return [fallback] if fallback else []


def _try_local_knowledge_fallback(user_query: str) -> ChatResponse | None:
    """Return top knowledge-base snippets when the remote model is unavailable."""
    if _is_greeting(user_query) or not _looks_like_finance_question(user_query):
        return None

    if hybrid_search is None:
        return None

    results = hybrid_search(user_query, top_k=5)
    if not results:
        return None

    lines = [
        "Here is what the NovaLedger finance documents say:\n",
    ]
    seen_sources = set()
    for item in results:
        source = item["source"]
        if source in seen_sources:
            continue
        seen_sources.add(source)
        if len(seen_sources) > 2:
            break

        sentences = _extract_relevant_sentences(item["text"], user_query)
        lines.append(f"**{source}**")
        for sentence in sentences:
            lines.append(f"- {sentence}")
        lines.append("")

    lines.append(
        "_Educational summary from the knowledge base. "
        "Refer to the full policy document for complete details._"
    )
    return ChatResponse(
        answer="\n".join(lines).strip(),
        sources=sorted(seen_sources),
        tools_used=[TOOL_LABELS["search_knowledge_base"]],
    )


def _local_fallback_response(user_query: str) -> ChatResponse:
    for handler in (
        _try_greeting_response,
        _try_local_emi_fallback,
        _try_local_invoice_fallback,
        _try_local_knowledge_fallback,
    ):
        response = handler(user_query)
        if response:
            return response

    return ChatResponse(
        answer=(
            "I’m unable to reach the AI model right now. Try asking about EMI calculations "
            "(include principal, rate, and tenure), invoice lookups (e.g. INV-0001), or "
            "company finance policies."
        ),
    )


def _is_async_loop_error(exc: BaseException) -> bool:
    if not isinstance(exc, RuntimeError):
        return False
    message = str(exc)
    return (
        "Event loop is closed" in message
        or "bound to a different event loop" in message
        or "AI runtime is unavailable" in message
    )


def _call_agent_sync(user_query: str):
    return agent.run_sync(user_query)


def run_agent_query(user_query: str) -> ChatResponse:
    """Execute the finance agent and return a structured response."""
    greeting = _try_greeting_response(user_query)
    if greeting is not None:
        return greeting

    if isinstance(agent, _UnavailableAgent):
        return _local_fallback_response(user_query)

    try:
        result = _agent_executor.submit(_call_agent_sync, user_query).result()
        sources, tools_used = _extract_agent_metadata(result)
        return ChatResponse(
            answer=str(getattr(result, "output", result)),
            sources=sources,
            tools_used=tools_used,
        )
    except Exception as exc:
        if ModelHTTPError is not None and isinstance(exc, ModelHTTPError):
            return _local_fallback_response(user_query)
        if _is_async_loop_error(exc):
            return _local_fallback_response(user_query)
        if isinstance(exc, RuntimeError):
            raise
        return _local_fallback_response(user_query)


if __name__ == "__main__":
    import asyncio

    async def main() -> None:
        if isinstance(agent, _UnavailableAgent):
            print("AI runtime is not available in this environment.")
            return

        result = await agent.run(
            "Calculate EMI for principal 800000, rate 10.5%, tenure 60 months."
        )
        print(result.output)

    asyncio.run(main())