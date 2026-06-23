# app.py
# ─────────────────────────────────────────────────────────────
# North Star Support Bot – Streamlit Chat Interface
#
# Run with:  streamlit run app.py
# ─────────────────────────────────────────────────────────────

import streamlit as st
from chatbot import NorthStarBot

# ── Page Configuration ────────────────────────────────────────
st.set_page_config(
    page_title="North Star Support Bot",
    page_icon="🌟",
    layout="centered",
    initial_sidebar_state="collapsed",
)

# ── Custom CSS ────────────────────────────────────────────────
st.markdown(
    """
    <style>
    /* ── Global ── */
    html, body, [class*="css"] {
        font-family: 'Segoe UI', sans-serif;
    }

    /* ── Hide Streamlit Toolbar & Header (removes the 3-dot cache popup) ── */
    header[data-testid="stHeader"]        { display: none !important; }
    [data-testid="stToolbar"]             { display: none !important; }
    #MainMenu                             { display: none !important; }
    footer                                { display: none !important; }

    /* ── Header Banner ── */
    .ns-header {
        background: linear-gradient(135deg, #1a3a2a 0%, #2d6a4f 100%);
        border-radius: 16px;
        padding: 20px 28px;
        margin-bottom: 20px;
        display: flex;
        align-items: center;
        gap: 14px;
    }
    .ns-header h1 {
        color: #f0f7f4;
        font-size: 1.55rem;
        font-weight: 700;
        margin: 0;
    }
    .ns-header p {
        color: #a8d5b5;
        font-size: 0.88rem;
        margin: 4px 0 0 0;
    }

    /* ── Chat bubbles ── */
    .chat-container {
        display: flex;
        flex-direction: column;
        gap: 10px;
        padding: 6px 0;
    }
    .msg-row {
        display: flex;
        align-items: flex-end;
        gap: 8px;
    }
    .msg-row.user { flex-direction: row-reverse; }

    .bubble {
        max-width: 78%;
        padding: 12px 16px;
        border-radius: 18px;
        font-size: 0.93rem;
        line-height: 1.55;
        word-break: break-word;
    }
    .bubble.bot {
        background: #f0f7f4;
        color: #1a3a2a;
        border-bottom-left-radius: 4px;
        border: 1px solid #c8e6d5;
    }
    .bubble.user {
        background: #2d6a4f;
        color: #ffffff;
        border-bottom-right-radius: 4px;
    }

    .avatar {
        width: 34px;
        height: 34px;
        border-radius: 50%;
        display: flex;
        align-items: center;
        justify-content: center;
        font-size: 1.1rem;
        flex-shrink: 0;
    }
    .avatar.bot  { background: #c8e6d5; }
    .avatar.user { background: #1a3a2a; }

    /* ── Input row ── */
    .stTextInput > div > div > input {
        border-radius: 12px !important;
        border: 2px solid #2d6a4f !important;
        padding: 10px 14px !important;
        font-size: 0.94rem !important;
    }
    .stTextInput > div > div > input:focus {
        border-color: #52b788 !important;
        box-shadow: 0 0 0 3px rgba(82,183,136,0.2) !important;
    }

    /* ── Buttons ── */
    .stButton > button {
        border-radius: 10px !important;
        background: #2d6a4f !important;
        color: white !important;
        font-weight: 600 !important;
        border: none !important;
        padding: 8px 20px !important;
        transition: background 0.2s;
    }
    .stButton > button:hover {
        background: #1a3a2a !important;
    }

    /* ── Status badge ── */
    .status-badge {
        display: inline-block;
        padding: 3px 10px;
        border-radius: 20px;
        font-size: 0.78rem;
        font-weight: 600;
        margin-left: 8px;
    }
    .status-idle  { background:#d8f3dc; color:#1b4332; }
    .status-agent { background:#ffe0b2; color:#7c4700; }
    .status-order { background:#e3f2fd; color:#0d47a1; }
    .status-rec   { background:#f3e5f5; color:#4a148c; }

    /* ── Divider ── */
    hr { border-color: #c8e6d5; margin: 6px 0; }

    /* ── Sidebar ── */
    section[data-testid="stSidebar"] {
        background: #1a3a2a;
    }
    section[data-testid="stSidebar"] * { color: #d8f3dc !important; }
    </style>
    """,
    unsafe_allow_html=True,
)


# ── Session State Initialisation ──────────────────────────────
def init_session() -> None:
    if "bot" not in st.session_state:
        st.session_state.bot = NorthStarBot()
    if "messages" not in st.session_state:
        bot: NorthStarBot = st.session_state.bot
        st.session_state.messages = [
            {"role": "bot", "content": bot.welcome()}
        ]


init_session()
bot: NorthStarBot = st.session_state.bot


# ── Header ────────────────────────────────────────────────────
st.markdown(
    """
    <div class="ns-header">
        <div style="font-size:2.2rem;">🌟</div>
        <div>
            <h1>North Star Support Bot</h1>
            <p>Your outdoor gear guide — ask me anything!</p>
        </div>
    </div>
    """,
    unsafe_allow_html=True,
)

# State badge
from chatbot import State  # noqa: E402 (import after app config)

state_map = {
    State.IDLE: ("🟢 Ready", "status-idle"),
    State.AWAITING_ORDER_NUMBER: ("🔵 Awaiting Order #", "status-order"),
    State.AWAITING_ACTIVITY: ("🟣 Product Recs – Step 1", "status-rec"),
    State.AWAITING_SUBOPTION: ("🟣 Product Recs – Step 2", "status-rec"),
    State.LIVE_AGENT: ("🟠 Live Agent Queue", "status-agent"),
}
label, css_class = state_map.get(bot.ctx.state, ("🟢 Ready", "status-idle"))
st.markdown(
    f'<span class="status-badge {css_class}">{label}</span>',
    unsafe_allow_html=True,
)

st.markdown("<hr>", unsafe_allow_html=True)


# ── Chat History ──────────────────────────────────────────────
chat_html_parts = ['<div class="chat-container">']

for msg in st.session_state.messages:
    role = msg["role"]
    content = msg["content"]

    if role == "bot":
        # Replace newlines with <br> for HTML, handle markdown bold
        content_html = (
            content
            .replace("&", "&amp;")
            .replace("<", "&lt;")
            .replace(">", "&gt;")
            .replace("\n", "<br>")
        )
        # Convert **bold** to <strong>bold</strong>
        import re
        content_html = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", content_html)
        # Convert [text](url) to <a href="url">text</a>
        content_html = re.sub(
            r"\[(.+?)\]\((https?://[^\)]+)\)",
            r'<a href="\2" target="_blank">\1</a>',
            content_html,
        )
        chat_html_parts.append(
            f'<div class="msg-row bot">'
            f'  <div class="avatar bot">🌟</div>'
            f'  <div class="bubble bot">{content_html}</div>'
            f'</div>'
        )
    else:
        content_html = content.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
        chat_html_parts.append(
            f'<div class="msg-row user">'
            f'  <div class="avatar user">👤</div>'
            f'  <div class="bubble user">{content_html}</div>'
            f'</div>'
        )

chat_html_parts.append("</div>")
st.markdown("\n".join(chat_html_parts), unsafe_allow_html=True)


# ── Input Row ─────────────────────────────────────────────────
st.markdown("<br>", unsafe_allow_html=True)

with st.form(key="chat_form", clear_on_submit=True):
    col1, col2 = st.columns([5, 1])
    with col1:
        user_text = st.text_input(
            label="message",
            placeholder="Type your message here…",
            label_visibility="collapsed",
        )
    with col2:
        submitted = st.form_submit_button("Send ➤")

if submitted and user_text.strip():
    # Append user message
    st.session_state.messages.append({"role": "user", "content": user_text})
    # Get bot response
    response = bot.respond(user_text)
    st.session_state.messages.append({"role": "bot", "content": response})
    st.rerun()


# ── Sidebar Controls ──────────────────────────────────────────
with st.sidebar:
    st.markdown("## ⚙️ Controls")
    st.markdown("---")
    if st.button("🔄 New Conversation"):
        bot.reset()
        st.session_state.messages = [{"role": "bot", "content": bot.welcome()}]
        st.rerun()

    st.markdown("---")
    st.markdown("### 💡 Quick Test")
    st.markdown("Try typing:\n- `Track order 111`\n- `I need a refund`\n- `Recommend camping gear`\n- `Talk to a human`\n- `Shipping options`")
    st.markdown("---")
    st.markdown(
        "<small>🌟 North Star Support Bot v1.0<br>"
        "Built with Python + Streamlit<br>"
        "Rule-based NLP — No external APIs</small>",
        unsafe_allow_html=True,
    )