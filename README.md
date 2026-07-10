# NovaLedger Finance Copilot

An AI-powered finance assistant for **NovaLedger Inc.** (fictional company). It answers finance FAQs, explains expense policies, calculates loan EMI, and looks up invoice status using a hybrid RAG pipeline and deterministic tools.

Here is on-live deployed link: https://financecopilot-j9xmjczbwusebn38kcu3zm.streamlit.app/

> **Educational demo only** — not financial, tax, or investment advice.

## Features

- Chat-based finance assistant (Gemini via Pydantic AI)
- Multi-thread conversation history (persisted in `chat_history.json`)
- Hybrid search over company knowledge base (FAISS + BM25)
- EMI calculator and invoice lookup tools
- Local fallbacks when the AI model is unavailable
- **Sources panel** and **Tools used** badges on assistant replies

## Quick Start

### 1. Install dependencies

```bash
cd finance_copilot
uv sync
```

### 2. Configure API key

```bash
cp .env.example .env
# Edit .env and add your GEMINI_API_KEY
```

### 3. Build the knowledge-base index

```bash
uv run python scripts/ingest.py
```

### 4. Run the app

```bash
uv run streamlit run ui/app.py
```

Open [http://localhost:8501](http://localhost:8501) in your browser.

### Streamlit toolbar (top-right)

When running locally, Streamlit shows its own controls in the **top-right corner** (not part of our app code):

| Control | What it does |
|---|---|
| **Running** + spinner | App is live and processing |
| **Stop** | Stops the current script run (e.g. mid-answer) |
| **Deploy** | Opens Streamlit Community Cloud to host the app online |

These appear automatically when you run `streamlit run ui/app.py`. Keep them visible for demos and assignment review.

## Deploy on Render

This repo includes a `render.yaml` blueprint. Streamlit must listen on Render's `$PORT` at `0.0.0.0` (not `localhost:8501`).

### Option A: Blueprint (recommended)

1. Push this repo to GitHub.
2. In [Render](https://render.com), choose **New → Blueprint** and connect the repo.
3. Set `GEMINI_API_KEY` when prompted.
4. Deploy.

### Option B: Manual web service

Create a **Web Service** and use:

| Setting | Value |
|---|---|
| **Build Command** | `pip install -r requirements-render.txt` |
| **Start Command** | `bash scripts/start_render.sh` |
| **Do NOT use** | `uv run streamlit ...` (re-downloads CUDA packages at startup → deploy fails) |
| **Python Version** | `3.13.0` |
| **Health Check Path** | `/_stcore/health` |

Add `GEMINI_API_KEY` under **Environment**.

Configured for **Render Free tier (512 MB)** only.

| Setting | Value |
|---|---|
| **Instance type** | Free |
| **Build Command** | `pip install -r requirements-render.txt` |
| **Start Command** | `bash scripts/start_render.sh` |
| **Python Version** | `3.13.0` |
| **Environment** | `RAG_MODE=bm25`, `GEMINI_API_KEY=...` |

**Do NOT use** `uv run streamlit ...` as Start Command.

On Free tier, policy search uses BM25 keyword matching (no PyTorch embeddings). Chat, EMI, and invoice lookup work the same as local. Local dev still uses full hybrid RAG via `uv sync`.

## Project Structure

```
finance_copilot/
├── app/
│   ├── agent/finance_agent.py   # AI agent and tool functions
│   ├── rag/hybrid_search.py     # FAISS + BM25 retrieval
│   └── schemas/data_models.py   # Pydantic models
├── data/
│   ├── kb/                      # Markdown knowledge base
│   └── structured/              # Invoices, expenses, vendors (JSON)
├── scripts/
│   ├── ingest.py                # Build FAISS index from KB docs
│   └── generate_synthetic_data.py
├── ui/
│   ├── app.py                   # Streamlit frontend
│   └── chat_store.py            # Conversation persistence
└── tests/
```

## Self-check prompts

Use these prompts to verify the copilot end-to-end:

1. "Explain the difference between CAPEX and OPEX according to our policy."
2. "Calculate EMI for principal 800000, rate 10.5%, tenure 60 months."
3. "Is invoice INV-0001 paid or overdue?"
4. "Can I expense a personal gym membership?"

These are also available as quick-start buttons in the chat UI.

## Example queries

- "What is the meal reimbursement limit for travel?"
- "What is the status of invoice INV-0001?"

## Tests

```bash
PYTHONPATH=. uv run pytest -q tests/
```

## Tech Stack

- Python 3.13, Streamlit, Pydantic AI
- FAISS, BM25, sentence-transformers for hybrid RAG
- Google Gemini 2.5 Flash
