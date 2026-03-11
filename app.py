import streamlit as st
from datetime import datetime
from pathlib import Path
import json
import re

# ------------------------------------------------------------
# Storage setup
# ------------------------------------------------------------
DATA_DIR = Path("data_folder")
DATA_DIR.mkdir(exist_ok=True)

# ------------------------------------------------------------
# Page config
# ------------------------------------------------------------
st.set_page_config(
    page_title="IIT Assistant",
    page_icon="🎓",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ------------------------------------------------------------
# Theme / styling
# ------------------------------------------------------------
SCHOOL_RED = "#A41E22"
SIDEBAR_GREY = "#5C5C5C"
LIGHT_BG = "#F8F8F8"
WHITE = "#FFFFFF"
BLACK = "#111111"
BORDER = "#D9D9D9"

st.markdown(
    f"""
    <style>
    .stApp {{
        background-color: {LIGHT_BG};
    }}

    section[data-testid="stSidebar"] {{
        background-color: {SIDEBAR_GREY};
        border-right: 1px solid #444;
    }}

    section[data-testid="stSidebar"] * {{
        color: white !important;
    }}

    .block-container {{
        padding-top: 1rem;
        padding-bottom: 1rem;
    }}

    .hero-card {{
        background: white;
        border: 1px solid {BORDER};
        border-radius: 20px;
        padding: 2rem;
        box-shadow: 0 6px 18px rgba(0,0,0,0.06);
    }}

    .logo-box {{
        background: {SCHOOL_RED};
        color: white;
        border-radius: 14px;
        padding: 0.4rem 0.7rem;
        text-align: center;
        font-weight: 700;
        display: inline-block;
        font-size: 0.9rem;
    }}

    .chat-shell {{
        background: white;
        border: 1px solid {BORDER};
        border-radius: 22px;
        padding: 1rem 1rem 0.5rem 1rem;
        min-height: 75vh;
        box-shadow: 0 6px 18px rgba(0,0,0,0.05);
    }}

    .message-user {{
        background: #F3F4F6;
        color: {BLACK};
        padding: 0.9rem 1rem;
        border-radius: 16px 16px 4px 16px;
        margin: 0.4rem 0 0.7rem auto;
        max-width: 75%;
        width: fit-content;
        border: 1px solid #E5E7EB;
    }}

    .message-bot {{
        background: white;
        color: {BLACK};
        padding: 0.9rem 1rem;
        border-radius: 16px 16px 16px 4px;
        margin: 0.4rem auto 0.7rem 0;
        max-width: 75%;
        width: fit-content;
        border-left: 5px solid {SCHOOL_RED};
        border-top: 1px solid #ECECEC;
        border-right: 1px solid #ECECEC;
        border-bottom: 1px solid #ECECEC;
    }}

    .small-note {{
        font-size: 0.9rem;
        color: #EAEAEA;
    }}

    .welcome-title {{
        font-size: 2.2rem;
        font-weight: 800;
        color: {BLACK};
        line-height: 1.2;
        margin-bottom: 0.5rem;
    }}

    .welcome-sub {{
        font-size: 1.05rem;
        color: #444;
        margin-bottom: 1.2rem;
    }}

    .floating-model-box {{
        position: fixed;
        right: 30px;
        bottom: 30px;
        width: 320px;
        z-index: 9999;
        background: white;
        color: #111;
        border: 1px solid #d9d9d9;
        border-radius: 16px;
        box-shadow: 0 12px 30px rgba(0,0,0,0.18);
        padding: 1rem;
    }}

    .top-logo-wrap {{
        display: flex;
        justify-content: flex-end;
        align-items: center;
        margin-bottom: 0.5rem;
    }}
    </style>
    """,
    unsafe_allow_html=True,
)

# ------------------------------------------------------------
# Session state
# ------------------------------------------------------------
if "page" not in st.session_state:
    st.session_state.page = "landing"

if "logged_in" not in st.session_state:
    st.session_state.logged_in = False

if "username" not in st.session_state:
    st.session_state.username = "Guest"

if "active_chat_id" not in st.session_state:
    st.session_state.active_chat_id = None

if "guest_messages" not in st.session_state:
    st.session_state.guest_messages = []

if "chat_history" not in st.session_state:
    st.session_state.chat_history = {}

if "show_model_info" not in st.session_state:
    st.session_state.show_model_info = False

# ------------------------------------------------------------
# Helper functions
# ------------------------------------------------------------
def safe_username(name: str) -> str:
    name = (name or "CLIENT").strip()
    name = re.sub(r"[^A-Za-z0-9_-]+", "_", name)
    return name or "CLIENT"


def user_history_file() -> Path:
    username = st.session_state.get("username", "CLIENT")
    return DATA_DIR / f"{safe_username(username)}.json"


def load_user_history():
    if not st.session_state.get("logged_in", False):
        return

    file_path = user_history_file()
    if file_path.exists():
        try:
            with open(file_path, "r", encoding="utf-8") as f:
                data = json.load(f)

            st.session_state.chat_history = data.get("chat_history", {})
            st.session_state.active_chat_id = data.get("active_chat_id")

            if (
                st.session_state.active_chat_id not in st.session_state.chat_history
                and st.session_state.chat_history
            ):
                st.session_state.active_chat_id = list(st.session_state.chat_history.keys())[0]

        except Exception:
            st.session_state.chat_history = {}
            st.session_state.active_chat_id = None
    else:
        st.session_state.chat_history = {}
        st.session_state.active_chat_id = None


def save_user_history():
    if not st.session_state.get("logged_in", False):
        return

    payload = {
        "username": st.session_state.get("username", "CLIENT"),
        "chat_history": st.session_state.get("chat_history", {}),
        "active_chat_id": st.session_state.get("active_chat_id"),
    }

    with open(user_history_file(), "w", encoding="utf-8") as f:
        json.dump(payload, f, indent=2, ensure_ascii=False)


def goto(page_name: str):
    st.session_state.page = page_name


def render_top_logo():
    col1, col2 = st.columns([8, 0.5])
    with col2:
        try:
            st.image("IITlogo.jpg", width=90)
        except Exception:
            st.markdown('<div class="logo-box">IIT LOGO</div>', unsafe_allow_html=True)


def create_new_chat():
    ts = datetime.now().strftime("%Y%m%d-%H%M%S")
    chat_id = f"chat-{ts}"

    chat_owner = (
        st.session_state.get("username", "CLIENT")
        if st.session_state.get("logged_in", False)
        else "CLIENT"
    )

    st.session_state.chat_history[chat_id] = {
        "title": f"{chat_owner} {datetime.now().strftime('%H:%M')}",
        "messages": [],
        "created_at": datetime.now().strftime("%b %d, %Y %I:%M %p"),
    }

    st.session_state.active_chat_id = chat_id
    save_user_history()


def add_message(role: str, content: str):
    if st.session_state.logged_in:
        if not st.session_state.active_chat_id:
            create_new_chat()

        st.session_state.chat_history[st.session_state.active_chat_id]["messages"].append(
            {"role": role, "content": content}
        )
        save_user_history()
    else:
        st.session_state.guest_messages.append({"role": role, "content": content})


def get_current_messages():
    if st.session_state.logged_in:
        if (
            st.session_state.active_chat_id
            and st.session_state.active_chat_id in st.session_state.chat_history
        ):
            return st.session_state.chat_history[st.session_state.active_chat_id]["messages"]
        return []
    return st.session_state.guest_messages


def fake_bot_response(prompt: str):
    assistant_name = "Hawk" if st.session_state.get("logged_in", False) else "CHATBOT"
    user_name = (
        st.session_state.get("username", "CLIENT")
        if st.session_state.get("logged_in", False)
        else "CLIENT"
    )
    return (
        f"{assistant_name} is responding to {user_name}. "
        f"You asked: '{prompt}'. Connect this UI to your backend or LLM API later."
    )


def clear_guest_session():
    st.session_state.guest_messages = []
    st.session_state.active_chat_id = None


def logout_user():
    save_user_history()
    st.session_state.logged_in = False
    st.session_state.username = "Guest"
    st.session_state.active_chat_id = None
    st.session_state.chat_history = {}
    st.session_state.page = "landing"


def render_model_popup():
    if st.session_state.get("show_model_info", False):
        st.markdown(
            """
            <div class="floating-model-box">
                <div style="display:flex; justify-content:space-between; align-items:center; margin-bottom:0.5rem;">
                    <strong>Model Type</strong>
                </div>
                <div style="font-size: 0.95rem; line-height: 1.55;">
                    <b>Demo Model:</b> Streamlit Frontend Template<br><br>
                    This window explains the model/type being used, based on your sketch.
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )

        col1, col2, col3 = st.columns([6, 2, 1])
        with col3:
            if st.button("Close", key="close_model_info_btn"):
                st.session_state.show_model_info = False
                st.rerun()

# ------------------------------------------------------------
# Landing page
# ------------------------------------------------------------
def landing_page():
    render_top_logo()

    left, center, right = st.columns([1, 2.4, 1])
    with center:
        st.markdown('<div class="hero-card">', unsafe_allow_html=True)

        st.markdown(
            '<div class="welcome-title">WELCOME TO IIT ASSISTANT</div>',
            unsafe_allow_html=True,
        )
        st.markdown(
            '<div class="welcome-sub">How can I help?</div>',
            unsafe_allow_html=True,
        )

        st.markdown("### Choose how to continue")

        b1, b2, b3 = st.columns(3)
        with b1:
            if st.button("Open Login", use_container_width=True, type="primary"):
                goto("login")
        with b2:
            if st.button("Use Without Login", use_container_width=True):
                clear_guest_session()
                goto("chat")
        with b3:
            if st.button("Create Account", use_container_width=True):
                goto("login")

        st.markdown("</div>", unsafe_allow_html=True)

# ------------------------------------------------------------
# Login page
# ------------------------------------------------------------
def login_page():
    render_top_logo()

    left, center, right = st.columns([1, 1.8, 1])
    with center:
        st.markdown('<div class="hero-card">', unsafe_allow_html=True)
        st.markdown("## Login to IIT Assistant")
        st.write("Use email and password to access saved chat history.")

        email = st.text_input("Email login")
        password = st.text_input("Password", type="password")

        col1, col2 = st.columns(2)
        with col1:
            if st.button("Sign In", use_container_width=True, type="primary"):
                username = email.split("@")[0].title() if email else "Client"
                st.session_state.logged_in = True
                st.session_state.username = username

                load_user_history()

                if not st.session_state.chat_history:
                    create_new_chat()
                elif not st.session_state.active_chat_id and st.session_state.chat_history:
                    st.session_state.active_chat_id = list(st.session_state.chat_history.keys())[0]

                save_user_history()
                goto("chat")
                st.rerun()

        with col2:
            if st.button("Back", use_container_width=True):
                goto("landing")
                st.rerun()

        st.markdown("[Sign up](#) &nbsp;&nbsp;|&nbsp;&nbsp; [Forgot password](#)", unsafe_allow_html=True)
        st.markdown("</div>", unsafe_allow_html=True)

# ------------------------------------------------------------
# Sidebar
# ------------------------------------------------------------
def render_sidebar():
    with st.sidebar:
        st.markdown("## IIT Assistant")

        new_col, auth_col = st.columns([1, 1])

        with new_col:
            if st.button("➕ New Chat", use_container_width=True):
                if st.session_state.logged_in:
                    create_new_chat()
                else:
                    clear_guest_session()
                goto("chat")
                st.rerun()

        with auth_col:
            if st.session_state.logged_in:
                if st.button("🚪 Logout", use_container_width=True):
                    logout_user()
                    st.rerun()
            else:
                if st.button("🔐 Login", use_container_width=True):
                    goto("login")
                    st.rerun()

        st.markdown("---")
        st.markdown(f"### User: {st.session_state.username}")

        st.markdown("### History")
        if st.session_state.logged_in:
            if st.session_state.chat_history:
                ordered_ids = list(st.session_state.chat_history.keys())[::-1]
                for chat_id in ordered_ids:
                    chat = st.session_state.chat_history[chat_id]
                    label = chat["title"]
                    if st.button(label, key=f"hist_{chat_id}", use_container_width=True):
                        st.session_state.active_chat_id = chat_id
                        save_user_history()
                        goto("chat")
                        st.rerun()
            else:
                st.caption("No saved chat yet.")
        else:
            st.markdown(
                '<div class="small-note">Guest mode does not keep history after the session closes.</div>',
                unsafe_allow_html=True,
            )

        st.markdown("---")
        if st.button("ℹ️ Model Info", use_container_width=True):
            st.session_state.show_model_info = True
            st.rerun()

# ------------------------------------------------------------
# Chat page
# ------------------------------------------------------------
def chat_page():
    render_sidebar()
    render_top_logo()
    render_model_popup()

    assistant_title = "Hawk" if st.session_state.logged_in else "CHATBOT"
    st.markdown(f"## {assistant_title}")

    st.markdown('<div class="chat-shell">', unsafe_allow_html=True)

    messages = get_current_messages()

    if not messages:
        st.info("Start a conversation below.")

    for msg in messages:
        css_class = "message-user" if msg["role"] == "user" else "message-bot"

        if msg["role"] == "user":
            speaker = st.session_state.get("username", "CLIENT") if st.session_state.logged_in else "CLIENT"
        else:
            speaker = "Hawk" if st.session_state.logged_in else "CHATBOT"

        st.markdown(
            f'<div class="{css_class}"><strong>{speaker}:</strong><br>{msg["content"]}</div>',
            unsafe_allow_html=True,
        )

    prompt = st.chat_input("Type your message here...")
    if prompt:
        add_message("user", prompt)
        add_message("assistant", fake_bot_response(prompt))
        st.rerun()

    st.markdown("</div>", unsafe_allow_html=True)

    if not st.session_state.logged_in:
        st.caption("Quick use mode: when this session closes, chat history disappears.")

# ------------------------------------------------------------
# Router
# ------------------------------------------------------------
if st.session_state.page == "landing":
    landing_page()
elif st.session_state.page == "login":
    login_page()
else:
    chat_page()