"""
app.py — University Assistant Chatbot · Streamlit Web App
===========================================================
Author : Anas Dhafer Alzahrani
GitHub : https://github.com/Rflx9
Email  : anaas123190@gmail.com
-----------------------------------------------------------
Modern dark-themed chat interface built with Streamlit.

Features:
  - Real-time chat UI
  - Confidence score badge per response
  - Conversation history sidebar
  - Session statistics
  - Topic quick-access buttons
  - Clear chat functionality

Usage:
    streamlit run app.py
"""

import time
import streamlit as st

from core.chatbot import UniversityChatbot
from utils.helpers import (
    get_confidence_label,
    get_confidence_emoji,
    get_intent_icon,
    intent_tag_to_display,
)

# ──────────────────────────────────────────────────────────────────────────
# Page Config (must be first Streamlit call)
# ──────────────────────────────────────────────────────────────────────────
st.set_page_config(
    page_title  = "University Assistant Chatbot",
    page_icon   = "🎓",
    layout      = "wide",
    initial_sidebar_state = "expanded",
)

# ──────────────────────────────────────────────────────────────────────────
# Styling
# ──────────────────────────────────────────────────────────────────────────
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Space+Grotesk:wght@400;500;600;700&family=JetBrains+Mono:wght@400;500&display=swap');

/* ── Global ── */
html, body, [class*="css"] {
    font-family: 'Space Grotesk', sans-serif;
    background-color: #0A0A14;
    color: #E2E2EE;
}

/* ── Header ── */
.page-header {
    background: linear-gradient(135deg, #1A1A2E 0%, #16213E 100%);
    border: 1px solid #2A2A45;
    border-radius: 16px;
    padding: 1.4rem 2rem;
    margin-bottom: 1.2rem;
    display: flex;
    align-items: center;
    gap: 1rem;
}
.header-title {
    font-size: 1.7rem;
    font-weight: 700;
    background: linear-gradient(135deg, #00D4FF, #7B68EE);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    background-clip: text;
    margin: 0;
}
.header-sub {
    color: #7777AA;
    font-size: 0.85rem;
    margin: 0;
}

/* ── Chat messages ── */
.chat-wrapper {
    display: flex;
    flex-direction: column;
    gap: 12px;
    padding: 0.5rem 0;
}

/* User bubble */
.msg-user {
    display: flex;
    justify-content: flex-end;
    gap: 10px;
    align-items: flex-end;
}
.bubble-user {
    background: linear-gradient(135deg, #2A3A6E, #1E2D5C);
    border: 1px solid #3A4A7E;
    border-radius: 18px 18px 4px 18px;
    padding: 10px 16px;
    max-width: 70%;
    color: #E8E8FF;
    font-size: 0.95rem;
    line-height: 1.5;
}

/* Bot bubble */
.msg-bot {
    display: flex;
    justify-content: flex-start;
    gap: 10px;
    align-items: flex-end;
}
.bubble-bot {
    background: #1A1A2E;
    border: 1px solid #2A2A45;
    border-radius: 18px 18px 18px 4px;
    padding: 12px 16px;
    max-width: 75%;
    color: #D8D8EE;
    font-size: 0.93rem;
    line-height: 1.6;
}

/* Avatar circles */
.avatar {
    width: 34px;
    height: 34px;
    border-radius: 50%;
    display: flex;
    align-items: center;
    justify-content: center;
    font-size: 1rem;
    flex-shrink: 0;
}
.avatar-user { background: linear-gradient(135deg, #2A3A6E, #1E2D5C); border: 1px solid #3A4A7E; }
.avatar-bot  { background: linear-gradient(135deg, #1A1A2E, #0D0D20); border: 1px solid #2A2A45; }

/* Confidence badge */
.conf-badge {
    display: inline-flex;
    align-items: center;
    gap: 5px;
    font-size: 0.72rem;
    font-family: 'JetBrains Mono', monospace;
    padding: 2px 8px;
    border-radius: 20px;
    margin-top: 5px;
    border: 1px solid rgba(255,255,255,0.08);
    background: rgba(0,0,0,0.3);
}

/* Timestamp */
.msg-time {
    font-size: 0.68rem;
    color: #555577;
    margin-top: 3px;
    padding: 0 4px;
    font-family: 'JetBrains Mono', monospace;
}

/* Typing indicator */
.typing-dot {
    display: inline-block;
    width: 8px;
    height: 8px;
    border-radius: 50%;
    background: #7B68EE;
    animation: bounce 1.2s infinite;
}
.typing-dot:nth-child(2) { animation-delay: 0.2s; }
.typing-dot:nth-child(3) { animation-delay: 0.4s; }
@keyframes bounce {
    0%, 60%, 100% { transform: translateY(0); }
    30%            { transform: translateY(-6px); }
}

/* Quick topic buttons */
.topic-btn-row { display: flex; flex-wrap: wrap; gap: 6px; margin-bottom: 0.8rem; }
.topic-chip {
    background: #1A1A2E;
    border: 1px solid #2A2A45;
    border-radius: 20px;
    padding: 5px 12px;
    font-size: 0.78rem;
    color: #AAAACC;
    cursor: pointer;
    transition: all 0.2s;
}
.topic-chip:hover { border-color: #00D4FF; color: #00D4FF; }

/* Stat cards */
.stat-card {
    background: #1A1A2E;
    border: 1px solid #2A2A45;
    border-radius: 10px;
    padding: 0.8rem 1rem;
    text-align: center;
    margin-bottom: 6px;
}
.stat-value { font-size: 1.6rem; font-weight: 700; color: #00D4FF; }
.stat-label { font-size: 0.72rem; color: #666688; text-transform: uppercase; letter-spacing: 1px; }

/* Input box override */
.stTextInput input {
    background: #1A1A2E !important;
    border: 1px solid #2A2A45 !important;
    border-radius: 12px !important;
    color: #E2E2EE !important;
    font-family: 'Space Grotesk', sans-serif !important;
    padding: 12px 16px !important;
}
.stTextInput input:focus { border-color: #00D4FF !important; box-shadow: 0 0 0 2px rgba(0,212,255,0.15) !important; }

/* Buttons */
.stButton > button {
    background: linear-gradient(135deg, #00D4FF22, #7B68EE22);
    border: 1px solid #2A2A55;
    border-radius: 10px;
    color: #AAAACC;
    font-family: 'Space Grotesk', sans-serif;
    transition: all 0.2s;
    width: 100%;
}
.stButton > button:hover { border-color: #7B68EE; color: #E2E2EE; }

/* Sidebar */
section[data-testid="stSidebar"] { background: #0F0F1A; border-right: 1px solid #1A1A2E; }

/* Divider */
hr { border-color: #1A1A2E; }

/* Scrollable chat area */
.chat-scroll {
    max-height: 520px;
    overflow-y: auto;
    padding-right: 4px;
    scroll-behavior: smooth;
}
.chat-scroll::-webkit-scrollbar { width: 4px; }
.chat-scroll::-webkit-scrollbar-thumb { background: #2A2A45; border-radius: 2px; }
</style>
""", unsafe_allow_html=True)


# ──────────────────────────────────────────────────────────────────────────
# Session State Initialization
# ──────────────────────────────────────────────────────────────────────────
@st.cache_resource
def load_chatbot() -> UniversityChatbot:
    """Load chatbot once per app session (cached)."""
    return UniversityChatbot(
        config_path  = "data/config.json",
        intents_path = "data/intents.json"
    )


def init_session():
    """Initialize Streamlit session state variables."""
    if "chatbot" not in st.session_state:
        st.session_state.chatbot = load_chatbot()

    if "messages" not in st.session_state:
        # Start with welcome message
        st.session_state.messages = [{
            "role":       "assistant",
            "content":    st.session_state.chatbot.get_welcome_message(),
            "intent":     "greeting",
            "confidence": 1.0,
            "timestamp":  "now",
        }]

    if "input_key" not in st.session_state:
        st.session_state.input_key = 0

    if "pending_input" not in st.session_state:
        st.session_state.pending_input = ""


# ──────────────────────────────────────────────────────────────────────────
# Helper Renderers
# ──────────────────────────────────────────────────────────────────────────
def render_message(msg: dict):
    """Render a single chat message bubble."""
    role       = msg["role"]
    content    = msg["content"]
    timestamp  = msg.get("timestamp", "")
    intent     = msg.get("intent", "")
    confidence = msg.get("confidence", 0.0)

    if role == "user":
        st.markdown(f"""
        <div class="msg-user">
            <div>
                <div class="bubble-user">{content}</div>
                <div class="msg-time" style="text-align:right">{timestamp}</div>
            </div>
            <div class="avatar avatar-user">👤</div>
        </div>
        """, unsafe_allow_html=True)

    else:
        # Format markdown in response for Streamlit
        conf_label, conf_color = get_confidence_label(confidence)
        conf_emoji             = get_confidence_emoji(confidence)
        intent_icon            = get_intent_icon(intent)
        intent_display         = intent_tag_to_display(intent)

        # Render bot bubble — use st.markdown for full markdown support
        col_av, col_bub = st.columns([0.06, 0.94])
        with col_av:
            st.markdown(
                '<div class="avatar avatar-bot" style="margin-top:6px">🎓</div>',
                unsafe_allow_html=True
            )
        with col_bub:
            st.markdown(content)
            if intent and intent != "greeting":
                st.markdown(
                    f'<span class="conf-badge" style="color:{conf_color}; border-color:{conf_color}40">'
                    f'{conf_emoji} {conf_label} · {confidence*100:.0f}%'
                    f'  ·  {intent_icon} {intent_display}'
                    f'</span>'
                    f'<span class="msg-time"> {timestamp}</span>',
                    unsafe_allow_html=True
                )


def render_quick_topics():
    """Render one-click topic shortcut buttons."""
    topics = [
        ("📋 Registration",       "How do I register for courses?"),
        ("🎓 Graduation",         "What are the graduation requirements?"),
        ("📅 Calendar",           "What are the semester dates?"),
        ("💰 Financial Aid",      "How do I apply for financial aid?"),
        ("📚 Library",            "What are the library hours?"),
        ("💻 IT Support",         "How do I get IT support?"),
        ("🏠 Housing",            "Tell me about student housing options"),
        ("💼 Internships",        "How do I find an internship?"),
    ]

    cols = st.columns(4)
    for i, (label, question) in enumerate(topics):
        with cols[i % 4]:
            if st.button(label, key=f"topic_{i}"):
                st.session_state.pending_input = question


# ──────────────────────────────────────────────────────────────────────────
# Sidebar
# ──────────────────────────────────────────────────────────────────────────
def render_sidebar():
    """Render the sidebar with stats and conversation history."""
    with st.sidebar:
        st.markdown("""
        <div style="text-align:center; padding: 1rem 0 0.5rem;">
            <div style="font-size:2.5rem">🎓</div>
            <div style="font-weight:700; font-size:1.1rem; color:#00D4FF;">University Assistant</div>
            <div style="color:#666688; font-size:0.8rem;">AI Chatbot v1.0.0</div>
        </div>
        """, unsafe_allow_html=True)

        st.divider()

        # ── Session Stats ────────────────────────────────────────────────
        st.markdown("**📊 Session Statistics**")

        stats = st.session_state.chatbot.get_session_stats()
        c1, c2 = st.columns(2)
        with c1:
            st.markdown(f"""
            <div class="stat-card">
                <div class="stat-value">{stats['total_messages']}</div>
                <div class="stat-label">Messages</div>
            </div>""", unsafe_allow_html=True)
        with c2:
            st.markdown(f"""
            <div class="stat-card">
                <div class="stat-value">{stats['success_rate_pct']:.0f}%</div>
                <div class="stat-label">Success Rate</div>
            </div>""", unsafe_allow_html=True)

        st.divider()

        # ── Conversation History ─────────────────────────────────────────
        st.markdown("**💬 Conversation History**")

        history = [m for m in st.session_state.messages if m["role"] == "user"]
        if history:
            for msg in reversed(history[-10:]):
                content_short = msg["content"][:45] + ("…" if len(msg["content"]) > 45 else "")
                st.markdown(
                    f'<div style="font-size:0.78rem; color:#888899; '
                    f'padding:5px 8px; border-left:2px solid #2A2A45; margin-bottom:4px;">'
                    f'👤 {content_short}</div>',
                    unsafe_allow_html=True
                )
        else:
            st.markdown(
                '<div style="color:#444466; font-size:0.8rem;">No messages yet.</div>',
                unsafe_allow_html=True
            )

        st.divider()

        # ── Clear Button ─────────────────────────────────────────────────
        if st.button("🗑️ Clear Conversation"):
            st.session_state.chatbot.clear_history()
            st.session_state.messages = [{
                "role":       "assistant",
                "content":    st.session_state.chatbot.get_welcome_message(),
                "intent":     "greeting",
                "confidence": 1.0,
                "timestamp":  "now",
            }]
            st.rerun()

        st.divider()

        # ── About ────────────────────────────────────────────────────────
        st.markdown("""
        <div style="font-size:0.75rem; color:#555577; line-height:1.7;">
        <strong style="color:#7777AA;">About</strong><br>
        University Assistant Chatbot<br>
        Built with Python & Streamlit<br>
        NLP-powered intent classification<br><br>
        <strong style="color:#7777AA;">Developer</strong><br>
        Anas Dhafer Alzahrani<br>
        <a href="https://github.com/Rflx9" style="color:#00D4FF;">GitHub</a> ·
        <a href="https://linkedin.com/in/anas-zhr26" style="color:#00D4FF;">LinkedIn</a>
        </div>
        """, unsafe_allow_html=True)


# ──────────────────────────────────────────────────────────────────────────
# Main App
# ──────────────────────────────────────────────────────────────────────────
def main():
    init_session()
    render_sidebar()

    # ── Page Header ──────────────────────────────────────────────────────
    st.markdown("""
    <div class="page-header">
        <span style="font-size:2rem">🎓</span>
        <div>
            <p class="header-title">University Assistant Chatbot</p>
            <p class="header-sub">AI-powered · NLP Intent Classification · Real-time Responses</p>
        </div>
        <span style="margin-left:auto; background:#00C85122; color:#00C851;
                     border:1px solid #00C85155; border-radius:20px;
                     padding:4px 12px; font-size:0.78rem;">● Online</span>
    </div>
    """, unsafe_allow_html=True)

    # ── Quick Topics ─────────────────────────────────────────────────────
    with st.expander("⚡ Quick Topics — Click to ask", expanded=False):
        render_quick_topics()

    # ── Process pending quick-topic input ────────────────────────────────
    if st.session_state.pending_input:
        user_text = st.session_state.pending_input
        st.session_state.pending_input = ""
        _process_input(user_text)
        st.rerun()

    # ── Chat Display ─────────────────────────────────────────────────────
    st.markdown('<div class="chat-scroll">', unsafe_allow_html=True)
    for msg in st.session_state.messages:
        render_message(msg)
    st.markdown('</div>', unsafe_allow_html=True)

    # ── Input Area ───────────────────────────────────────────────────────
    st.markdown("<br>", unsafe_allow_html=True)
    col_inp, col_btn = st.columns([0.88, 0.12])

    with col_inp:
        user_input = st.text_input(
            "Message",
            placeholder  = "Ask me anything about university life...",
            label_visibility = "collapsed",
            key          = f"chat_input_{st.session_state.input_key}"
        )

    with col_btn:
        send_clicked = st.button("Send ➤", use_container_width=True)

    # ── Handle submission ─────────────────────────────────────────────────
    if (send_clicked or user_input) and user_input and user_input.strip():
        _process_input(user_input.strip())
        st.session_state.input_key += 1     # Reset the input box
        st.rerun()

    # ── Footer ────────────────────────────────────────────────────────────
    st.markdown("""
    <div style="text-align:center; color:#333355; font-size:0.75rem; margin-top:2rem; padding-top:1rem; border-top:1px solid #1A1A2E;">
        University Assistant Chatbot · Built by
        <a href="https://github.com/Rflx9" style="color:#555577;">Anas Dhafer Alzahrani</a>
        · Python · Streamlit · NLP
    </div>
    """, unsafe_allow_html=True)


def _process_input(user_text: str):
    """Process user input, get bot response, update message history."""
    # Add user message
    st.session_state.messages.append({
        "role":       "user",
        "content":    user_text,
        "intent":     "",
        "confidence": 0.0,
        "timestamp":  __import__("datetime").datetime.now().strftime("%H:%M"),
    })

    # Get bot response
    result = st.session_state.chatbot.respond(user_text)

    # Add bot message
    st.session_state.messages.append({
        "role":       "assistant",
        "content":    result["response"],
        "intent":     result["intent"],
        "confidence": result["confidence"],
        "timestamp":  result["timestamp"],
    })


if __name__ == "__main__":
    main()
