import streamlit as st
import sys
import os
from pathlib import Path

# Set up path for imports
ROOT_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT_DIR))
os.chdir(ROOT_DIR)

# Import after path is set
from app.agent.finance_agent import run_agent_query

# Custom page config
st.set_page_config(
    page_title="NovaLedger Finance Copilot",
    page_icon="💰",
    layout="wide",
    initial_sidebar_state="expanded",
)

# Initialize session state early so Streamlit doesn't raise on first load
if "chat_history" not in st.session_state:
    existing_messages = st.session_state.pop("messages", [])
    st.session_state.chat_history = existing_messages if isinstance(existing_messages, list) else []

# Custom CSS for better styling
st.markdown("""
    <style>
    .main {
        padding: 2rem;
    }
    .stTabs [data-baseweb="tab-list"] button [data-testid="stMarkdownContainer"] p {
        font-size: 1.1rem;
    }
    .metric-card {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        padding: 20px;
        border-radius: 10px;
        color: white;
        text-align: center;
    }
    .info-box {
        background-color: #f0f2f6;
        padding: 15px;
        border-radius: 8px;
        border-left: 4px solid #667eea;
    }
    </style>
    """, unsafe_allow_html=True)

# Sidebar
with st.sidebar:
    st.markdown("## 📊 NovaLedger Finance")
    st.markdown("---")
    
    st.markdown("### ℹ️ About")
    st.info(
        "**NovaLedger Inc. Finance Copilot**\n\n"
        "An AI-powered assistant for:\n"
        "- 💡 Finance FAQs\n"
        "- 📋 Expense Policies\n"
        "- 📈 EMI Calculations\n"
        "- 📑 Invoice Lookups\n\n"
        "*Educational demo only*"
    )
    
    st.markdown("### 🎯 Quick Features")
    feature_col1, feature_col2 = st.columns(2)
    with feature_col1:
        st.metric("Budget", "Docs", "✓")
    with feature_col2:
        st.metric("Invoices", "DB", "✓")

    st.markdown("---")
    st.markdown("### 📝 Recent Chats")
    chat_history = st.session_state.get("chat_history", [])
    if chat_history:
        for message in chat_history[-6:]:
            role = "You" if message.get("role") == "user" else "Copilot"
            content = message.get("content", "")
            preview = content[:40] + ("..." if len(content) > 40 else "")
            st.caption(f"{role}: {preview}")
    else:
        st.caption("No chat history yet.")

    st.markdown("---")
    st.markdown("### 🔧 Settings")
    model_name = st.selectbox(
        "Model",
        ["Gemini 2.5 Flash", "GPT-4"],
        index=0
    )
    
    st.markdown("---")
    st.caption("v0.1.0 | Educational Demo")

# Main content
st.markdown(
    "<h1 style='text-align: center; color: #667eea;'>💰 NovaLedger Finance Copilot</h1>",
    unsafe_allow_html=True
)

# Warning banner
col1, col2, col3 = st.columns([1, 2, 1])
with col2:
    st.warning(
        "⚠️ **Educational Demo Only** - Not financial, tax, or investment advice"
    )

# Tabs for different sections
tab1, tab2, tab3 = st.tabs(["💬 Chat", "🛠️ Tools", "📚 Resources"])

with tab1:
    st.markdown("### Chat with Finance Copilot")
    
    # Chat container
    chat_container = st.container(border=True)
    
    # Display recent messages in the main chat pane
    chat_history = st.session_state.get("chat_history", [])
    for message in chat_history:
        with st.chat_message(message.get("role", "assistant"), avatar="🤖" if message.get("role") == "assistant" else "👤"):
            st.markdown(message.get("content", ""))
    
    # Input area
    st.markdown("---")
    user_query = st.chat_input(
        "Ask about budgets, expenses, EMI calculations, invoices...",
        key="chat_input"
    )
    
    if user_query:
        # Show user message
        st.session_state.chat_history = st.session_state.get("chat_history", [])
        st.session_state.chat_history.append(
            {
                "role": "user",
                "content": user_query
            }
        )
        
        with st.chat_message("user", avatar="👤"):
            st.markdown(user_query)
        
        # Run agent
        with st.chat_message("assistant", avatar="🤖"):
            with st.spinner("🔄 Thinking..."):
                response = run_agent_query(user_query)
                st.markdown(response)
        
        st.session_state.chat_history = st.session_state.get("chat_history", [])
        st.session_state.chat_history.append(
            {
                "role": "assistant",
                "content": response
            }
        )
        st.rerun()

with tab2:
    st.markdown("### 🛠️ Available Tools")
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown("#### 📚 Knowledge Base Search")
        st.markdown(
            "Search company finance documents:\n"
            "- Budget guidelines\n"
            "- Expense policies\n"
            "- Finance FAQ\n"
            "- Glossary"
        )
    
    with col2:
        st.markdown("#### 💳 EMI Calculator")
        st.markdown(
            "Calculate loan EMI:\n"
            "- Monthly payment\n"
            "- Total interest\n"
            "- Payment schedule"
        )
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown("#### 📋 Invoice Lookup")
        st.markdown(
            "Find invoice details:\n"
            "- Invoice status\n"
            "- Amount & dates\n"
            "- Vendor info"
        )
    
    with col2:
        st.markdown("#### 🔍 Hybrid Search")
        st.markdown(
            "Smart document retrieval:\n"
            "- Semantic search\n"
            "- Keyword matching\n"
            "- Relevance ranking"
        )

with tab3:
    st.markdown("### 📚 Resources")
    
    st.markdown("#### 📄 Knowledge Base Documents")
    resources = {
        "💰 Budget Guidelines": "Budget guidelines for departmental spending",
        "💼 Expense Policy": "Company expense reimbursement policies",
        "❓ Finance FAQ": "Frequently asked finance questions",
        "📖 Finance Glossary": "Financial terms and definitions"
    }
    
    for resource, description in resources.items():
        st.markdown(f"**{resource}**  \n{description}\n")
    
    st.markdown("---")
    st.markdown("#### 🔄 Clear Chat History")
    if st.button("🗑️ Clear All Messages", key="clear_chat"):
        st.session_state.chat_history = []
        st.success("Chat history cleared!")
        st.rerun()