import os
import re
import sys
from pathlib import Path

import streamlit as st

ROOT_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT_DIR))
os.chdir(ROOT_DIR)

from app.agent.finance_agent import run_agent_query
from ui.chat_store import (
    create_chat,
    delete_chat,
    get_process_boot_id,
    load_chats,
    load_last_active_chat,
    mark_server_boot,
    save_chats,
    save_last_active_chat,
)

st.set_page_config(
    page_title="NovaLedger Finance Copilot",
    page_icon="💰",
    layout="wide",
    initial_sidebar_state="expanded",
)

st.markdown(
    """
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600&display=swap');

    html, body, [class*="css"] {
        font-family: 'Inter', system-ui, sans-serif;
    }

    /* Hide hamburger menu and footer only — keep Running / Stop / Deploy visible */
    #MainMenu, footer {
        visibility: hidden;
        height: 0;
    }

    header[data-testid="stHeader"] {
        visibility: visible !important;
        height: auto !important;
        background: transparent;
    }

    [data-testid="stToolbar"],
    [data-testid="stStatusWidget"],
    [data-testid="stDeployButton"],
    [data-testid="stToolbarActions"] {
        visibility: visible !important;
    }

    .stApp {
        background: #f7f7f8;
    }

    .main .block-container {
        padding: 0.5rem 1rem 1rem;
        max-width: 48rem;
    }

    [data-testid="stSidebar"] {
        background: #171717;
        border-right: 1px solid #2a2a2a;
    }

    [data-testid="stSidebar"] > div:first-child {
        overflow-y: auto !important;
        height: 100vh !important;
        overscroll-behavior: contain;
    }

    [data-testid="stSidebar"] [data-testid="stVerticalBlock"] > div:first-child {
        position: sticky;
        top: 0;
        z-index: 1000;
        background: #171717 !important;
        border-bottom: 1px solid #2a2a2a;
        padding-bottom: 0.65rem;
        margin-bottom: 0.35rem;
        box-shadow: 0 8px 20px rgba(0, 0, 0, 0.35);
    }

    [data-testid="stSidebar"] [data-testid="stVerticalBlock"] > div:not(:first-child) {
        position: relative;
        z-index: 1;
    }

    .sidebar-fixed-top .sidebar-brand {
        padding-bottom: 0.75rem;
    }

    [data-testid="stSidebar"] [data-testid="stMarkdownContainer"] p,
    [data-testid="stSidebar"] [data-testid="stMarkdownContainer"] li,
    [data-testid="stSidebar"] label,
    [data-testid="stSidebar"] .stCaption {
        color: #ececec !important;
        font-size: 0.875rem;
    }

    [data-testid="stSidebar"] .stButton > button {
        background: #2a2a2a !important;
        border: 1px solid #404040 !important;
        color: #f5f5f5 !important;
        border-radius: 8px !important;
        font-size: 0.875rem !important;
        text-align: left !important;
        transition: background 0.15s ease !important;
    }

    [data-testid="stSidebar"] .stButton > button p,
    [data-testid="stSidebar"] .stButton > button span,
    [data-testid="stSidebar"] .stButton > button div {
        color: #f5f5f5 !important;
    }

    [data-testid="stSidebar"] .stButton > button:hover {
        background: #363636 !important;
        border-color: #555 !important;
    }

    [data-testid="stSidebar"] .stButton > button[kind="primary"] {
        background: #f5f5f5 !important;
        color: #171717 !important;
        border: none !important;
        font-weight: 600 !important;
        text-align: center !important;
    }

    [data-testid="stSidebar"] .stButton > button[kind="primary"] p,
    [data-testid="stSidebar"] .stButton > button[kind="primary"] span,
    [data-testid="stSidebar"] .stButton > button[kind="primary"] div {
        color: #171717 !important;
    }

    [data-testid="stSidebar"] .stButton > button[kind="primary"]:hover {
        background: #e0e0e0 !important;
    }

    /* Active chat in history — blue highlight inside expander, not white-on-white */
    [data-testid="stSidebar"] [data-testid="stExpander"] .stButton > button[kind="primary"],
    [data-testid="stSidebar"] [data-testid="stExpanderDetails"] .stButton > button[kind="primary"] {
        background: #1e3a5f !important;
        border: 1px solid #2d5a8e !important;
        color: #ffffff !important;
        font-weight: 600 !important;
        text-align: left !important;
    }

    [data-testid="stSidebar"] [data-testid="stExpander"] .stButton > button[kind="primary"] *,
    [data-testid="stSidebar"] [data-testid="stExpanderDetails"] .stButton > button[kind="primary"] * {
        color: #ffffff !important;
    }

    [data-testid="stSidebar"] [data-testid="stExpander"] .stButton > button[kind="primary"]:hover,
    [data-testid="stSidebar"] [data-testid="stExpanderDetails"] .stButton > button[kind="primary"]:hover {
        background: #2d5a8e !important;
        border-color: #3d6fa8 !important;
    }

    [data-testid="stSidebar"] .stButton > button.chat-active {
        background: #1e3a5f !important;
        border-color: #2d5a8e !important;
        color: #fff !important;
    }

    .sidebar-brand {
        display: flex;
        align-items: center;
        gap: 0.65rem;
        padding: 0.25rem 0 1rem;
    }

    .sidebar-brand-icon {
        width: 36px;
        height: 36px;
        border-radius: 10px;
        background: linear-gradient(135deg, #1e3a5f, #2d5a8e);
        display: flex;
        align-items: center;
        justify-content: center;
        font-size: 1.1rem;
        flex-shrink: 0;
    }

    .sidebar-brand-text {
        font-size: 1rem;
        font-weight: 600;
        color: #fff !important;
        letter-spacing: -0.02em;
        line-height: 1.2;
    }

    .sidebar-brand-sub {
        font-size: 0.72rem;
        color: #9ca3af !important;
        font-weight: 400;
    }

    .sidebar-section {
        font-size: 0.7rem;
        font-weight: 600;
        color: #8e8e8e !important;
        text-transform: uppercase;
        letter-spacing: 0.06em;
        margin: 0.75rem 0 0.4rem;
    }

    .sticky-top-bar {
        position: sticky;
        top: 0;
        z-index: 999;
        background: #f7f7f8;
        padding: 0.45rem 0 0.55rem;
        margin-bottom: 0.5rem;
        border-bottom: 1px solid #e8e8e8;
        box-shadow: 0 4px 14px rgba(0, 0, 0, 0.06);
    }

    .sticky-header-row {
        display: flex;
        align-items: center;
        justify-content: center;
        gap: 0.65rem;
    }

    .sticky-top-bar .main-header-logo {
        width: 38px;
        height: 38px;
        font-size: 1.15rem;
        margin: 0;
    }

    .sticky-top-bar .main-header-title {
        font-size: 1.35rem;
        margin: 0;
    }

    .sticky-top-bar .disclaimer-banner {
        margin: 0.45rem 0 0;
        padding: 0.5rem 0.75rem;
        font-size: 0.8rem;
    }

    .main-header {
        display: flex;
        align-items: center;
        justify-content: center;
        gap: 0.75rem;
        padding: 0.5rem 0 0.25rem;
        margin-bottom: 0.25rem;
    }

    .main-header-logo {
        display: flex;
        align-items: center;
        justify-content: center;
        width: 44px;
        height: 44px;
        border-radius: 12px;
        background: linear-gradient(135deg, #1e3a5f, #2d5a8e);
        font-size: 1.35rem;
        box-shadow: 0 4px 16px rgba(30, 58, 95, 0.22);
        margin: 0 auto;
    }

    .main-header-text {
        text-align: left;
    }

    .main-header-title {
        font-size: 1.65rem;
        font-weight: 700;
        color: #1a1a1a;
        letter-spacing: -0.03em;
        margin: 0;
        line-height: 1.2;
    }

    .main-header-sub {
        font-size: 0.85rem;
        color: #6b6b6b;
        margin-top: 0.25rem;
    }

    .disclaimer-banner {
        background: linear-gradient(90deg, #fff8e6, #fffbf0);
        border: 1px solid #f0d78c;
        border-left: 4px solid #c9a227;
        border-radius: 10px;
        padding: 0.7rem 1rem;
        margin: 0.5rem 0 1rem;
        color: #7a5c00;
        font-size: 0.88rem;
        text-align: center;
    }

    .chat-meta-tools {
        color: #6b7280;
        font-size: 0.78rem;
        margin-top: 0.35rem;
        padding: 0.35rem 0.5rem;
        background: #f3f4f6;
        border-radius: 6px;
        border-left: 3px solid #2d5a8e;
    }

    .chat-meta-tools strong {
        color: #374151;
    }

    [data-testid="stChatMessage"] [data-testid="stExpander"] summary {
        font-size: 0.82rem !important;
        color: #374151 !important;
    }

    [data-testid="stChatMessage"] [data-testid="stExpander"] details[open] > div {
        background: #f9fafb !important;
        border: 1px solid #e5e7eb !important;
        border-radius: 0 0 8px 8px !important;
        padding: 0.5rem 0.75rem !important;
    }

    [data-testid="stChatMessage"] .source-item {
        color: #1f2937 !important;
        font-size: 0.82rem !important;
        margin: 0.15rem 0 !important;
    }

    .welcome-wrap {
        display: flex;
        flex-direction: column;
        align-items: center;
        justify-content: center;
        min-height: 50vh;
        padding: 2rem 1rem 1rem;
        text-align: center;
    }

    .welcome-logo {
        width: 52px;
        height: 52px;
        border-radius: 14px;
        background: linear-gradient(135deg, #1e3a5f, #2d5a8e);
        display: flex;
        align-items: center;
        justify-content: center;
        font-size: 1.5rem;
        margin-bottom: 1.25rem;
        box-shadow: 0 4px 20px rgba(30, 58, 95, 0.2);
    }

    .welcome-title {
        font-size: 1.5rem;
        font-weight: 600;
        color: #1a1a1a;
        margin: 0 0 0.35rem;
        letter-spacing: -0.03em;
    }

    .welcome-sub {
        color: #6b6b6b;
        font-size: 0.95rem;
        margin-bottom: 1.75rem;
    }

    div[data-testid="stChatMessage"] {
        max-width: 100%;
        padding: 0.25rem 0;
        font-size: 15px;
    }

    div[data-testid="stChatMessage"] [data-testid="stMarkdownContainer"] {
        font-size: 15px !important;
        line-height: 1.65 !important;
        color: #0d0d0d !important;
    }

    div[data-testid="stChatMessage"] [data-testid="stMarkdownContainer"] p,
    div[data-testid="stChatMessage"] [data-testid="stMarkdownContainer"] li,
    div[data-testid="stChatMessage"] [data-testid="stMarkdownContainer"] span,
    div[data-testid="stChatMessage"] [data-testid="stMarkdownContainer"] div {
        font-size: 15px !important;
        line-height: 1.65 !important;
        color: #0d0d0d !important;
        margin: 0.35rem 0 !important;
    }

    div[data-testid="stChatMessage"] [data-testid="stMarkdownContainer"] h1,
    div[data-testid="stChatMessage"] [data-testid="stMarkdownContainer"] h2,
    div[data-testid="stChatMessage"] [data-testid="stMarkdownContainer"] h3,
    div[data-testid="stChatMessage"] [data-testid="stMarkdownContainer"] h4,
    div[data-testid="stChatMessage"] [data-testid="stMarkdownContainer"] h5,
    div[data-testid="stChatMessage"] [data-testid="stMarkdownContainer"] h6 {
        font-size: 15px !important;
        font-weight: 600 !important;
        line-height: 1.65 !important;
        margin: 0.35rem 0 !important;
        color: #0d0d0d !important;
    }

    div[data-testid="stChatMessage"] [data-testid="stMarkdownContainer"] ul,
    div[data-testid="stChatMessage"] [data-testid="stMarkdownContainer"] ol {
        font-size: 15px !important;
        line-height: 1.65 !important;
        color: #0d0d0d !important;
        margin: 0.35rem 0 0.5rem 1.1rem !important;
        padding-left: 0.5rem !important;
    }

    div[data-testid="stChatMessage"] [data-testid="stMarkdownContainer"] li {
        margin: 0.2rem 0 !important;
    }

    div[data-testid="stChatMessage"] [data-testid="stMarkdownContainer"] strong,
    div[data-testid="stChatMessage"] [data-testid="stMarkdownContainer"] b {
        font-size: 15px !important;
        font-weight: 600 !important;
        color: #0d0d0d !important;
    }

    div[data-testid="stChatMessage"] [data-testid="stMarkdownContainer"] em {
        font-size: 14px !important;
        color: #5c5c5c !important;
    }

    div[data-testid="stChatMessage"] blockquote {
        border-left: 2px solid #d0d0d0;
        margin: 0.35rem 0;
        padding: 0.15rem 0.75rem;
        background: transparent;
        font-size: 15px !important;
        color: #0d0d0d !important;
    }

    section[data-testid="stMain"] .stButton > button[kind="secondary"] {
        background: #fff !important;
        border: 1px solid #e0e0e0 !important;
        color: #3d3d3d !important;
        border-radius: 0.65rem !important;
        font-size: 0.72rem !important;
        padding: 0.28rem 0.5rem !important;
        text-align: center !important;
        line-height: 1.25 !important;
        white-space: normal !important;
        height: auto !important;
        min-height: 1.6rem !important;
        box-shadow: 0 1px 2px rgba(0,0,0,0.04) !important;
    }

    section[data-testid="stMain"] .stButton > button[kind="secondary"]:hover {
        background: #f7f7f7 !important;
        border-color: #c8c8c8 !important;
    }

    section[data-testid="stMain"] .stButton > button[kind="secondary"] p {
        color: #3d3d3d !important;
        font-size: 0.72rem !important;
        line-height: 1.25 !important;
    }

    .prompt-bar-spacer {
        height: 0.25rem;
    }

    section[data-testid="stMain"] > div {
        overflow: visible !important;
    }

    [data-testid="stVerticalBlockBorderWrapper"] {
        border: none !important;
    }

    section[data-testid="stMain"] [data-testid="stBottomBlockContainer"] {
        position: sticky;
        bottom: 0;
        background: #f7f7f8;
        padding-top: 0.5rem;
    }

    [data-testid="stChatInput"] textarea {
        border-radius: 1.5rem !important;
        border: 1px solid #d9d9d9 !important;
        background: #fff !important;
        padding: 0.75rem 1rem !important;
        box-shadow: 0 2px 12px rgba(0,0,0,0.06) !important;
    }

    [data-testid="stChatInput"] textarea:focus {
        border-color: #1e3a5f !important;
        box-shadow: 0 2px 16px rgba(30, 58, 95, 0.12) !important;
    }

    [data-testid="stSidebar"] .streamlit-expanderHeader,
    [data-testid="stSidebar"] [data-testid="stExpander"] summary {
        background: #2a2a2a !important;
        border: 1px solid #404040 !important;
        border-radius: 8px !important;
        color: #f5f5f5 !important;
        font-size: 0.85rem !important;
        font-weight: 600 !important;
    }

    [data-testid="stSidebar"] .streamlit-expanderHeader p,
    [data-testid="stSidebar"] .streamlit-expanderHeader span,
    [data-testid="stSidebar"] .streamlit-expanderHeader svg,
    [data-testid="stSidebar"] [data-testid="stExpander"] summary p,
    [data-testid="stSidebar"] [data-testid="stExpander"] summary span,
    [data-testid="stSidebar"] [data-testid="stExpander"] summary svg {
        color: #f5f5f5 !important;
        fill: #f5f5f5 !important;
    }

    [data-testid="stSidebar"] .streamlit-expanderContent,
    [data-testid="stSidebar"] [data-testid="stExpander"] details[open] > div,
    [data-testid="stSidebar"] [data-testid="stExpanderDetails"] {
        background: #212121 !important;
        border: 1px solid #404040 !important;
        border-top: none !important;
        border-radius: 0 0 8px 8px !important;
        padding: 0.75rem 0.85rem !important;
    }

    [data-testid="stSidebar"] .streamlit-expanderContent p,
    [data-testid="stSidebar"] .streamlit-expanderContent li,
    [data-testid="stSidebar"] .streamlit-expanderContent strong,
    [data-testid="stSidebar"] .streamlit-expanderContent em,
    [data-testid="stSidebar"] [data-testid="stExpander"] details[open] p,
    [data-testid="stSidebar"] [data-testid="stExpander"] details[open] li,
    [data-testid="stSidebar"] [data-testid="stExpander"] details[open] strong,
    [data-testid="stSidebar"] [data-testid="stExpander"] details[open] em {
        color: #e5e7eb !important;
        font-size: 0.82rem !important;
        line-height: 1.5 !important;
    }

    [data-testid="stSidebar"] .help-section-title {
        color: #9ca3af !important;
        font-size: 0.7rem !important;
        font-weight: 600 !important;
        text-transform: uppercase;
        letter-spacing: 0.05em;
        margin: 0.65rem 0 0.25rem !important;
    }

    [data-testid="stSidebar"] .help-section-title:first-child {
        margin-top: 0 !important;
    }

    [data-testid="stSidebar"] .help-list {
        margin: 0 0 0.25rem 0 !important;
        padding-left: 1rem !important;
        color: #e5e7eb !important;
    }

    [data-testid="stSidebar"] .help-list li {
        margin: 0.15rem 0 !important;
        color: #e5e7eb !important;
        font-size: 0.82rem !important;
    }

    [data-testid="stSidebar"] .help-footer {
        color: #9ca3af !important;
        font-size: 0.75rem !important;
        margin-top: 0.5rem !important;
        font-style: italic;
    }

    [data-testid="stSidebar"] [data-testid="stExpander"] .stCaption {
        color: #9ca3af !important;
    }

    [data-testid="stSidebar"] hr {
        border-color: #2a2a2a;
        margin: 0.75rem 0;
    }
    </style>
    """,
    unsafe_allow_html=True,
)

if "chats" not in st.session_state:
    st.session_state.chats = load_chats()

if "session_ready" not in st.session_state:
    server_restarted = mark_server_boot(get_process_boot_id())
    st.session_state.session_ready = True

    if server_restarted:
        st.session_state.active_chat_id = None
        st.session_state.display_messages = []
    else:
        last_active = load_last_active_chat()
        if last_active and last_active in st.session_state.chats:
            st.session_state.active_chat_id = last_active
            st.session_state.display_messages = list(
                st.session_state.chats[last_active].get("messages", [])
            )
        else:
            st.session_state.active_chat_id = None
            st.session_state.display_messages = []

if "active_chat_id" not in st.session_state:
    st.session_state.active_chat_id = None

if "display_messages" not in st.session_state:
    st.session_state.display_messages = []


def select_chat(chat_id: str) -> None:
    st.session_state.active_chat_id = chat_id
    st.session_state.display_messages = list(
        st.session_state.chats.get(chat_id, {}).get("messages", [])
    )
    save_last_active_chat(chat_id)


def get_history_chats() -> list[tuple[str, dict]]:
    """Only show real past chats (with messages), newest first."""
    items = list(reversed(list(st.session_state.chats.items())))
    return [(chat_id, chat) for chat_id, chat in items if chat.get("messages")]


def chat_label(chat: dict) -> str:
    title = chat.get("title", "New Chat")
    if len(title) <= 36:
        return title
    return title[:33] + "…"


def begin_new_chat() -> None:
    """Clear the main view without adding an empty chat to history."""
    st.session_state.active_chat_id = None
    st.session_state.display_messages = []
    save_last_active_chat(None)


def start_new_chat() -> None:
    new_chat_id = create_chat()
    st.session_state.chats = load_chats()
    st.session_state.active_chat_id = new_chat_id
    st.session_state.display_messages = []
    save_last_active_chat(new_chat_id)


QUICK_PROMPTS = [
    ("CAPEX vs OPEX?", "Explain the difference between CAPEX and OPEX according to our policy."),
    ("EMI calculator", "Calculate EMI for principal 800000, rate 10.5%, tenure 60 months."),
    ("Invoice status", "Is invoice INV-0001 paid or overdue?"),
    ("Gym membership?", "Can I expense a personal gym membership?"),
]


def sanitize_chat_text(text: str) -> str:
    """Keep chat readable: normal size, structured paragraphs and lists."""
    cleaned = re.sub(r"^#{1,6}\s*", "", text, flags=re.MULTILINE)
    cleaned = re.sub(r"^>\s*", "", cleaned, flags=re.MULTILINE)
    return cleaned.strip()


def render_chat_message(message: dict) -> None:
    role = message.get("role", "assistant")
    content = message.get("content", "")

    with st.chat_message(role):
        if role == "assistant":
            st.markdown(sanitize_chat_text(content))

            tools_used = message.get("tools_used") or []
            sources = message.get("sources") or []

            if tools_used:
                st.markdown(
                    f'<div class="chat-meta-tools"><strong>Tools used:</strong> '
                    f'{" · ".join(tools_used)}</div>',
                    unsafe_allow_html=True,
                )

            if sources:
                with st.expander("📄 Sources", expanded=False):
                    for source in sources:
                        st.markdown(f'<p class="source-item">📎 `{source}`</p>', unsafe_allow_html=True)
        else:
            st.markdown(content)


# ── Sidebar ──────────────────────────────────────────────────────────────────
with st.sidebar:
    with st.container(border=False):
        st.markdown(
            """
            <div class="sidebar-fixed-top">
                <div class="sidebar-brand">
                    <div class="sidebar-brand-icon">💰</div>
                    <div>
                        <div class="sidebar-brand-text">NovaLedger</div>
                        <div class="sidebar-brand-sub">Finance Copilot</div>
                    </div>
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )

        if st.button("＋  New chat", use_container_width=True, type="primary", key="new_chat"):
            begin_new_chat()
            st.rerun()

    history_chats = get_history_chats()
    active_id = st.session_state.active_chat_id
    if active_id and active_id in st.session_state.chats:
        active_chat = st.session_state.chats[active_id]
        if active_chat.get("messages"):
            chats_label = chat_label(active_chat)
        else:
            chats_label = "Chats"
    else:
        chats_label = "Chats"

    with st.expander(f"💬  {chats_label}", expanded=False):
        if not history_chats:
            st.caption("No previous chats yet. Start a conversation in the main area.")
        else:
            for chat_id, chat in history_chats:
                is_active = chat_id == active_id
                row = st.columns([6, 1])
                with row[0]:
                    if st.button(
                        chat_label(chat),
                        key=f"hist_{chat_id}",
                        use_container_width=True,
                        type="primary" if is_active else "secondary",
                    ):
                        select_chat(chat_id)
                        st.rerun()
                with row[1]:
                    if st.button("×", key=f"del_{chat_id}"):
                        delete_chat(chat_id)
                        st.session_state.chats = load_chats()
                        if chat_id == st.session_state.active_chat_id:
                            begin_new_chat()
                        st.rerun()

    if st.session_state.display_messages:
        if st.button("Clear chat", use_container_width=True, key="clear_chat"):
            aid = st.session_state.active_chat_id
            if aid and aid in st.session_state.chats:
                st.session_state.chats[aid]["messages"] = []
                st.session_state.chats[aid]["title"] = "New Chat"
                save_chats(st.session_state.chats)
            st.session_state.display_messages = []
            save_last_active_chat(None)
            st.rerun()

    st.markdown("---")

    with st.expander("Help & resources", expanded=False):
        st.markdown(
            """
            <p class="help-section-title">Tools</p>
            <ul class="help-list">
                <li>Policy search (hybrid RAG)</li>
                <li>EMI calculator</li>
                <li>Invoice lookup</li>
            </ul>

            <p class="help-section-title">Documents</p>
            <ul class="help-list">
                <li>Budget guidelines</li>
                <li>Expense policy</li>
                <li>Employee finance FAQ</li>
                <li>Finance glossary</li>
            </ul>

            <p class="help-section-title">Try asking</p>
            <ul class="help-list">
                <li>CAPEX vs OPEX per our policy</li>
                <li>EMI for ₹8L at 10.5% / 60 months</li>
                <li>Is invoice INV-0001 paid or overdue?</li>
                <li>Can I expense a gym membership?</li>
            </ul>

            <p class="help-footer">Educational demo — not financial advice.</p>
            """,
            unsafe_allow_html=True,
        )

# ── Main chat area ───────────────────────────────────────────────────────────
active_chat_id = st.session_state.active_chat_id
active_chat = st.session_state.chats.get(active_chat_id) if active_chat_id else None
chat_title = active_chat.get("title", "New Chat") if active_chat else "New Chat"
show_subtitle = chat_title not in ("New Chat", "Finance Copilot")
has_messages = bool(st.session_state.display_messages)

subtitle_html = (
    f'<div class="main-header-sub">{chat_title}</div>'
    if show_subtitle and not has_messages
    else ""
)

st.markdown(
    f"""
<div class="sticky-top-bar">
  <div class="sticky-header-row">
    <span class="main-header-logo">💰</span>
    <span class="main-header-title">NovaLedger · Finance Copilot</span>
  </div>
  {subtitle_html}
  <div class="disclaimer-banner">
    ⚠️ <strong>Educational Demo Only</strong> —
    Not financial, tax, or investment advice
  </div>
</div>
""",
    unsafe_allow_html=True,
)

if has_messages:
    with st.container(height=460, border=False):
        for message in st.session_state.display_messages:
            render_chat_message(message)
else:
    st.markdown(
        """
        <div class="welcome-wrap">
            <div class="welcome-logo">💰</div>
            <p class="welcome-title">How can I help you today?</p>
            <p class="welcome-sub">Ask about expenses, policies, EMI, or invoices</p>
        </div>
        """,
        unsafe_allow_html=True,
    )

if not has_messages:
    row_a, row_b = st.columns(2)
    row_c, row_d = st.columns(2)
    prompt_cols = [row_a, row_b, row_c, row_d]
    for idx, (label, query) in enumerate(QUICK_PROMPTS):
        with prompt_cols[idx]:
            if st.button(label, key=f"q_{idx}", use_container_width=True, type="secondary"):
                st.session_state.pending_query = query
                st.rerun()

st.markdown('<div class="prompt-bar-spacer"></div>', unsafe_allow_html=True)
user_query = st.chat_input("Message NovaLedger Copilot…")

pending = st.session_state.pop("pending_query", None)
if pending and not user_query:
    user_query = pending

if user_query:
    if active_chat_id is None or active_chat_id not in st.session_state.chats:
        start_new_chat()
        active_chat_id = st.session_state.active_chat_id

    active_chat = st.session_state.chats[active_chat_id]
    messages = list(st.session_state.display_messages)

    messages.append({"role": "user", "content": user_query})
    st.session_state.display_messages = messages

    if active_chat.get("title") == "New Chat":
        active_chat["title"] = user_query[:40] + ("…" if len(user_query) > 40 else "")

    with st.spinner("Thinking…"):
        response = run_agent_query(user_query)

    messages.append(
        {
            "role": "assistant",
            "content": response.answer,
            "sources": response.sources,
            "tools_used": response.tools_used,
        }
    )
    st.session_state.display_messages = messages

    active_chat["messages"] = messages
    st.session_state.chats[active_chat_id] = active_chat
    save_chats(st.session_state.chats)
    save_last_active_chat(active_chat_id)
    st.rerun()
