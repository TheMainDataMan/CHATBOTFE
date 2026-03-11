import streamlit as st
from datetime import datetime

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
        background: transparent;
        border: none;
        border-radius: 20px;
        padding: 1.2rem 0 1rem 0;
        box-shadow: none;
    }}

    .logo-box {{
        background: {SCHOOL_RED};
        color: white;
        border-radius: 14px;
        padding: 0.8rem 1.1rem;
        text-align: center;
        font-weight: 700;
        display: inline-block;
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
        font-size: 2.5rem;
        font-weight: 800;
        color: {BLACK};
        line-height: 1.2;
        margin-bottom: 0.5rem;
        text-align: center;
        width: 100%;
    }}

    .welcome-sub {{
        font-size: 1.05rem;
        color: #444;
        margin-bottom: 1.4rem;
        text-align: center;
        width: 100%;
    }}

    .section-center {{
        text-align: center;
        width: 100%;
        margin-bottom: 1rem;
    }}

    .top-logo-wrap {{
        margin-top: 36px;
        display: flex;
        justify-content: flex-end;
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
def goto(page_name: str):
    st.session_state.page = page_name


def create_new_chat():
    ts = datetime.now().strftime("%Y%m%d-%H%M%S")
    chat_id = f"chat-{ts}"
    st.session_state.chat_history[chat_id] = {
        "title": f"New Chat {datetime.now().strftime('%H:%M')}",
        "messages": [],
        "created_at": datetime.now().strftime("%b %d, %Y %I:%M %p"),
    }
    st.session_state.active_chat_id = chat_id


def add_message(role: str, content: str):
    if st.session_state.logged_in:
        if not st.session_state.active_chat_id:
            create_new_chat()
        st.session_state.chat_history[st.session_state.active_chat_id]["messages"].append(
            {"role": role, "content": content}
        )
    else:
        st.session_state.guest_messages.append({"role": role, "content": content})


def get_current_messages():
    if st.session_state.logged_in:
        if st.session_state.active_chat_id and st.session_state.active_chat_id in st.session_state.chat_history:
            return st.session_state.chat_history[st.session_state.active_chat_id]["messages"]
        return []
    return st.session_state.guest_messages


def fake_bot_response(prompt: str):
    return (
        "This is a frontend demo response for the IIT Assistant. "
        f"You asked: '{prompt}'. Connect this UI to your backend or LLM API later."
    )


def clear_guest_session():
    st.session_state.guest_messages = []
    st.session_state.active_chat_id = None


def logout_user():
    st.session_state.logged_in = False
    st.session_state.username = "Guest"
    st.session_state.active_chat_id = None
    st.session_state.page = "landing"


# ------------------------------------------------------------
# Landing page (Page 1)
# ------------------------------------------------------------
def render_top_logo():
    col1, col2 = st.columns([6, 1.2])
    with col2:
        st.markdown('<div class="top-logo-wrap">', unsafe_allow_html=True)
        try:
            st.image("IITlogo.jpg", width=85)
        except Exception:
            st.markdown('<div class="logo-box">IIT LOGO</div>', unsafe_allow_html=True)
        st.markdown('</div>', unsafe_allow_html=True)


def landing_page():
    render_top_logo()
    left, center, right = st.columns([1.1, 2.3, 1.1])
    with center:
        st.markdown('<div class="hero-card">', unsafe_allow_html=True)

        st.markdown('<div class="welcome-title">WELCOME TO IIT ASSISTANT</div>', unsafe_allow_html=True)
        st.markdown('<div class="welcome-sub">How can I help?</div>', unsafe_allow_html=True)
        st.markdown('<div class="section-center"><h3 style="margin-bottom: 0.8rem; color:#222;">Choose how to continue</h3></div>', unsafe_allow_html=True)

        c1, c2, c3 = st.columns([1, 1, 1])
        with c1:
            if st.button("Open Login", use_container_width=True, type="primary"):
                goto("login")
        with c2:
            if st.button("Use Without Login", use_container_width=True):
                clear_guest_session()
                goto("chat")
        with c3:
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
                if not st.session_state.chat_history:
                    create_new_chat()
                elif not st.session_state.active_chat_id:
                    st.session_state.active_chat_id = list(st.session_state.chat_history.keys())[0]
                goto("chat")
        with col2:
            if st.button("Back", use_container_width=True):
                goto("landing")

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
        with auth_col:
            if st.session_state.logged_in:
                if st.button("🚪 Logout", use_container_width=True):
                    logout_user()
            else:
                if st.button("🔐 Login", use_container_width=True):
                    goto("login")

        st.markdown("---")
        st.markdown(f"### User: {st.session_state.username}")

        if st.session_state.logged_in:
            st.markdown("### History")
            if st.session_state.chat_history:
                ordered_ids = list(st.session_state.chat_history.keys())[::-1]
                for chat_id in ordered_ids:
                    chat = st.session_state.chat_history[chat_id]
                    label = chat["title"]
                    if st.button(label, key=f"hist_{chat_id}", use_container_width=True):
                        st.session_state.active_chat_id = chat_id
                        goto("chat")
            else:
                st.caption("No saved chat yet.")
        else:
            st.markdown("### History")
            st.markdown(
                '<div class="small-note">Guest mode does not keep history after the session closes.</div>',
                unsafe_allow_html=True,
            )

        st.markdown("---")
        if st.button("ℹ️ Model Info", use_container_width=True):
            st.session_state.show_model_info = True

        if st.session_state.get("show_model_info", False):
            with st.sidebar:
                st.markdown(
                    """
                    <div style='position: fixed; left: 310px; bottom: 30px; width: 320px; z-index: 9999;
                                background: white; color: #111; border: 1px solid #d9d9d9; border-radius: 16px;
                                box-shadow: 0 12px 30px rgba(0,0,0,0.18); padding: 1rem;'>
                        <div style='display:flex; justify-content:space-between; align-items:center; margin-bottom:0.5rem;'>
                            <strong>Model Type</strong>
                        </div>
                        <div style='font-size: 0.95rem; line-height: 1.55;'>
                            <b>Demo Model:</b> Streamlit Frontend Template<br><br>
                            This window explains the model/type being used, based on your sketch.
                        </div>
                    </div>
                    """,
                    unsafe_allow_html=True,
                )
                if st.button("Close Model Info", key="close_model_info", use_container_width=True):
                    st.session_state.show_model_info = False

# ------------------------------------------------------------
# Chat page (Page 2)
# ------------------------------------------------------------
def chat_page():
    render_sidebar()

    header_left, header_right = st.columns([5, 1.3])
    with header_left:
        st.markdown("## CHATBOT")
    with header_right:
        st.markdown('<div class="top-logo-wrap">', unsafe_allow_html=True)
        try:
            st.image("IITlogo.jpg", width=85)
        except Exception:
            st.markdown('<div class="logo-box">SCHOOL LOGO</div>', unsafe_allow_html=True)
        st.markdown('</div>', unsafe_allow_html=True)

    st.markdown('<div class="chat-shell">', unsafe_allow_html=True)

    messages = get_current_messages()

    if not messages:
        st.info("Start a conversation below.")

    for msg in messages:
        css_class = "message-user" if msg["role"] == "user" else "message-bot"
        speaker = "CLIENT" if msg["role"] == "user" else "CHATBOT"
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