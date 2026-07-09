# Finance Copilot Project Report

## 1. Overview
Finance Copilot is a Streamlit-based AI finance assistant that helps users with finance FAQs, expense policies, EMI calculations, and invoice lookups. The application combines a conversational UI with a lightweight RAG workflow and deterministic finance tools.

## 2. Project Structure
- app/agent/finance_agent.py: Defines the finance agent and tool functions.
- app/rag/hybrid_search.py: Implements hybrid search over knowledge base documents.
- app/schemas/data_models.py: Contains Pydantic models for structured finance data.
- ui/app.py: Streamlit frontend for chat, sidebar history, tools, and resources.
- data/kb: Knowledge base markdown files for company finance policies and glossary.
- data/structured: JSON datasets for invoices, expenses, and vendors.
- tests/test_finance_agent.py: Regression test for the agent fallback behavior.

## 3. Core Features
- Chat-based finance assistant
- Sidebar conversation history with multiple chat threads
- EMI calculation support
- Knowledge-base retrieval using hybrid search
- Invoice lookup from structured data
- Educational disclaimer and polished UI

## 4. Technical Stack
- Python 3.13
- Streamlit for the web UI
- Pydantic AI for agent orchestration
- FAISS, BM25, and sentence-transformers for retrieval
- Pydantic models for structured outputs

## 5. Key Implementation Notes
- The agent uses tools for knowledge search, EMI calculation, and invoice lookup.
- The UI uses Streamlit session state to manage multiple conversations and active thread selection.
- The agent has a graceful fallback for simple EMI requests when the remote model is unavailable.
- The interface includes a modern sidebar layout, polished styling, and responsive chat experience.

## 6. Verification
The project logic was verified by running:
- PYTHONPATH=. uv run pytest -q tests/test_finance_agent.py
- Result: 1 test passed

## 7. Conclusion
The project demonstrates an end-to-end finance copilot workflow with conversational interactions, retrieval-based knowledge access, and deterministic finance calculations in a user-friendly UI.
