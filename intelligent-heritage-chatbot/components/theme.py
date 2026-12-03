"""Heritage-inspired theme, responsive CSS, and contrast system for SHREE AI."""

import streamlit as st

HERITAGE_CSS = """
<style>
    :root {
        --bg-main: #F8F6F0;
        --bg-sidebar: #17263D;
        --text-primary: #252B36;
        --text-secondary: #626B78;
        --btn-primary-bg: #C69A2D;
        --btn-primary-text: #17263D;
        --btn-secondary-bg: #E9EDF3;
        --btn-secondary-text: #24354D;
        --msg-assistant-bg: #F0EDE5;
        --msg-user-bg: #E4EAF2;
        --input-bg: #FFFFFF;
        --input-text: #252B36;
        --border-subtle: #DDD8CB;
    }

    /* ── Global Canvas & Responsive Container ───────────────────────────── */
    html, body, .stApp {
        background-color: var(--bg-main) !important;
        color: var(--text-primary) !important;
        overflow-x: hidden;
    }

    /* Hide deploy button & unnecessary footer clutter while keeping sidebar toggle */
    [data-testid="stAppDeployButton"],
    footer {
        display: none !important;
    }

    header[data-testid="stHeader"] {
        background-color: transparent !important;
        height: 2.5rem !important;
    }

    .stApp [data-testid="stMainBlockContainer"] {
        width: 100% !important;
        max-width: 1280px !important;
        padding: 2.75rem 2rem 2rem 2rem !important;
        margin: 0 auto !important;
    }

    h1, h2, h3, h4 {
        color: var(--text-primary) !important;
    }

    h1, h2, h3, .heritage-serif {
        font-family: "Georgia", "Times New Roman", serif;
    }

    p, li, span, label {
        color: var(--text-primary);
    }

    .stCaption, small {
        color: var(--text-secondary) !important;
    }

    /* ── Left Sidebar (#17263D) ─────────────────────────────────────────── */
    section[data-testid="stSidebar"] {
        background-color: var(--bg-sidebar) !important;
        border-right: 2px solid var(--btn-primary-bg) !important;
        min-width: 260px !important;
        max-width: 300px !important;
    }

    section[data-testid="stSidebar"] [data-testid="stSidebarContent"] {
        padding: 1rem 1rem 1.5rem 1rem;
    }

    section[data-testid="stSidebar"] h1,
    section[data-testid="stSidebar"] h2,
    section[data-testid="stSidebar"] h3,
    section[data-testid="stSidebar"] h4,
    section[data-testid="stSidebar"] p,
    section[data-testid="stSidebar"] label,
    section[data-testid="stSidebar"] span {
        color: #F4F1EA !important;
    }

    section[data-testid="stSidebar"] .stCaption,
    section[data-testid="stSidebar"] small {
        color: #C9D2DF !important;
    }

    /* Sidebar Selectbox: light input with dark readable text */
    section[data-testid="stSidebar"] div[data-baseweb="select"] > div {
        background-color: #FFFFFF !important;
        border: 1px solid var(--btn-primary-bg) !important;
        border-radius: 8px !important;
    }

    section[data-testid="stSidebar"] div[data-baseweb="select"] span,
    section[data-testid="stSidebar"] div[data-baseweb="select"] input,
    section[data-testid="stSidebar"] div[data-baseweb="select"] svg {
        color: #17263D !important;
        fill: #17263D !important;
    }

    /* Sidebar Secondary Buttons (unselected nodes & actions) */
    section[data-testid="stSidebar"] .stButton > button[kind="secondary"] {
        background-color: #233756 !important;
        color: #F4F1EA !important;
        border: 1px solid #3A5175 !important;
        border-radius: 8px !important;
        text-align: left !important;
        justify-content: flex-start !important;
        padding: 0.5rem 0.75rem !important;
        font-size: 0.88rem !important;
        font-weight: 500 !important;
        transition: background-color 0.15s ease, border-color 0.15s ease;
    }

    section[data-testid="stSidebar"] .stButton > button[kind="secondary"] * {
        color: #F4F1EA !important;
    }

    section[data-testid="stSidebar"] .stButton > button[kind="secondary"]:hover {
        background-color: #2D456B !important;
        border-color: var(--btn-primary-bg) !important;
        color: #FFFFFF !important;
    }

    section[data-testid="stSidebar"] .stButton > button[kind="secondary"]:active {
        background-color: #1D2E49 !important;
    }

    /* Sidebar Primary Button (active node) */
    section[data-testid="stSidebar"] .stButton > button[kind="primary"] {
        background-color: var(--btn-primary-bg) !important;
        color: var(--btn-primary-text) !important;
        border: 1px solid #E2BD59 !important;
        border-radius: 8px !important;
        text-align: left !important;
        justify-content: flex-start !important;
        padding: 0.5rem 0.75rem !important;
        font-size: 0.88rem !important;
        font-weight: 700 !important;
        box-shadow: 0 2px 6px rgba(0, 0, 0, 0.22);
    }

    section[data-testid="stSidebar"] .stButton > button[kind="primary"] * {
        color: var(--btn-primary-text) !important;
    }

    section[data-testid="stSidebar"] .stButton > button[kind="primary"]:hover {
        background-color: #D4AA3D !important;
    }

    /* Sidebar Expander (System Status) */
    section[data-testid="stSidebar"] [data-testid="stExpander"] {
        background-color: #1E314D !important;
        border: 1px solid #354B6E !important;
        border-radius: 8px !important;
    }

    section[data-testid="stSidebar"] [data-testid="stExpander"] summary,
    section[data-testid="stSidebar"] [data-testid="stExpander"] summary * {
        color: #E7ECF4 !important;
    }

    section[data-testid="stSidebar"] hr {
        border-color: #2E4466 !important;
    }

    /* Sidebar Brand & Connection Status */
    .sidebar-brand {
        padding: 0.15rem 0 0.7rem 0;
        border-bottom: 1px solid #2E4466;
        margin-bottom: 0.7rem;
    }

    .sidebar-brand-kicker {
        font-size: 0.7rem;
        text-transform: uppercase;
        letter-spacing: 0.14em;
        color: #E2BD59 !important;
        font-weight: 700;
    }

    .sidebar-brand-title {
        font-family: "Georgia", serif;
        font-size: 1.12rem;
        font-weight: 700;
        color: #F8F6F0 !important;
        line-height: 1.3;
        margin-top: 0.2rem;
    }

    .conn-indicator {
        display: inline-flex;
        align-items: center;
        gap: 0.45rem;
        font-size: 0.82rem;
        font-weight: 600;
        color: #E7ECF4 !important;
        background-color: #1E314D;
        border: 1px solid #354B6E;
        padding: 0.25rem 0.65rem;
        border-radius: 999px;
        margin-bottom: 0.6rem;
    }

    .conn-dot-ok {
        width: 8px;
        height: 8px;
        border-radius: 50%;
        background-color: #38C172;
        display: inline-block;
    }

    .conn-dot-err {
        width: 8px;
        height: 8px;
        border-radius: 50%;
        background-color: #E35D5B;
        display: inline-block;
    }

    /* ── Main Area Buttons ──────────────────────────────────────────────── */
    [data-testid="stMain"] .stButton > button[kind="primary"] {
        background-color: var(--btn-primary-bg) !important;
        color: var(--btn-primary-text) !important;
        border: 1px solid #B08720 !important;
        border-radius: 8px !important;
        font-weight: 700 !important;
        font-size: 0.88rem !important;
    }

    [data-testid="stMain"] .stButton > button[kind="primary"] * {
        color: var(--btn-primary-text) !important;
    }

    [data-testid="stMain"] .stButton > button[kind="primary"]:hover {
        background-color: #D4AA3D !important;
    }

    [data-testid="stMain"] .stButton > button[kind="secondary"] {
        background-color: var(--btn-secondary-bg) !important;
        color: var(--btn-secondary-text) !important;
        border: 1px solid var(--border-subtle) !important;
        border-radius: 999px !important;
        font-weight: 600 !important;
        font-size: 0.84rem !important;
        padding: 0.38rem 0.85rem !important;
        transition: background-color 0.15s ease, border-color 0.15s ease;
    }

    [data-testid="stMain"] .stButton > button[kind="secondary"] * {
        color: var(--btn-secondary-text) !important;
    }

    [data-testid="stMain"] .stButton > button[kind="secondary"]:hover {
        background-color: #DCE3EE !important;
        border-color: var(--btn-primary-bg) !important;
        color: #17263D !important;
    }

    [data-testid="stMain"] .stButton > button:disabled {
        background-color: #EAE7DF !important;
        color: #626B78 !important;
        border-color: var(--border-subtle) !important;
        opacity: 0.85 !important;
    }

    [data-testid="stMain"] .stButton > button:disabled * {
        color: #626B78 !important;
    }

    /* ── Node Information Card ──────────────────────────────────────────── */
    .node-header-box {
        background-color: #FFFFFF;
        border: 1px solid var(--border-subtle);
        border-left: 4px solid var(--btn-primary-bg);
        border-radius: 10px;
        padding: 0.9rem 1.15rem;
        margin-bottom: 0.5rem;
        box-shadow: 0 2px 6px rgba(37, 43, 54, 0.04);
    }

    .node-breadcrumb {
        font-size: 0.76rem;
        font-weight: 700;
        text-transform: uppercase;
        letter-spacing: 0.08em;
        color: var(--text-secondary);
        margin-bottom: 0.2rem;
    }

    .node-title {
        font-family: "Georgia", serif;
        font-size: 1.35rem;
        font-weight: 700;
        color: var(--text-primary);
        margin: 0 0 0.35rem 0;
        line-height: 1.25;
    }

    .node-desc {
        font-size: 0.93rem;
        line-height: 1.55;
        color: var(--text-primary);
        margin: 0;
        overflow-wrap: anywhere;
    }

    .node-pill {
        display: inline-block;
        background-color: #F3E9D2;
        color: #17263D;
        border: 1px solid #D8BA6B;
        border-radius: 999px;
        padding: 0.1rem 0.55rem;
        font-size: 0.74rem;
        font-weight: 700;
        margin-left: 0.35rem;
        vertical-align: middle;
    }

    .node-image-frame {
        background-color: #FFFFFF;
        border: 1px solid var(--border-subtle);
        border-radius: 10px;
        padding: 0.45rem;
        text-align: center;
    }

    .node-image-frame img {
        width: 100%;
        max-height: 175px;
        object-fit: cover;
        border-radius: 6px;
        display: block;
    }

    .node-image-caption {
        font-size: 0.75rem;
        color: var(--text-secondary);
        margin-top: 0.35rem;
        line-height: 1.3;
    }

    .node-image-placeholder {
        background-color: var(--msg-assistant-bg);
        border: 1px dashed var(--border-subtle);
        border-radius: 10px;
        padding: 1rem 0.75rem;
        text-align: center;
        min-height: 130px;
        display: flex;
        flex-direction: column;
        align-items: center;
        justify-content: center;
        gap: 0.3rem;
    }

    .node-image-placeholder-icon {
        font-size: 1.6rem;
        line-height: 1;
    }

    .node-image-placeholder-title {
        font-size: 0.82rem;
        font-weight: 600;
        color: var(--text-primary);
    }

    .node-image-placeholder-sub {
        font-size: 0.74rem;
        color: var(--text-secondary);
    }

    /* Main Expanders */
    [data-testid="stMain"] [data-testid="stExpander"] {
        background-color: #FFFFFF !important;
        border: 1px solid var(--border-subtle) !important;
        border-radius: 10px !important;
        margin-bottom: 0.65rem;
    }

    [data-testid="stMain"] [data-testid="stExpander"] summary,
    [data-testid="stMain"] [data-testid="stExpander"] summary * {
        color: var(--text-primary) !important;
        font-weight: 600 !important;
    }

    /* ── Native st.chat_message Styling ─────────────────────────────────── */
    [data-testid="stChatMessage"] {
        border-radius: 12px !important;
        padding: 0.85rem 1rem !important;
        margin-bottom: 0.65rem !important;
        border: 1px solid var(--border-subtle) !important;
        overflow-wrap: anywhere !important;
    }

    /* Assistant vs User message backgrounds */
    [data-testid="stChatMessage"]:has([data-testid="stChatMessageAvatarAssistant"]) {
        background-color: var(--msg-assistant-bg) !important;
        border-left: 3px solid var(--btn-primary-bg) !important;
    }

    [data-testid="stChatMessage"]:has([data-testid="stChatMessageAvatarUser"]) {
        background-color: var(--msg-user-bg) !important;
    }

    [data-testid="stChatMessage"] p,
    [data-testid="stChatMessage"] li,
    [data-testid="stChatMessage"] div {
        color: var(--text-primary) !important;
        line-height: 1.6 !important;
        overflow-wrap: anywhere !important;
    }

    /* ── Native st.chat_input Styling ───────────────────────────────────── */
    [data-testid="stBottom"] {
        background-color: var(--bg-main) !important;
        border-top: 1px solid var(--border-subtle) !important;
        padding-top: 0.5rem !important;
    }

    [data-testid="stChatInput"] {
        background-color: var(--input-bg) !important;
        border: 1.5px solid var(--border-subtle) !important;
        border-radius: 12px !important;
        box-shadow: 0 2px 8px rgba(37, 43, 54, 0.06) !important;
    }

    [data-testid="stChatInput"]:focus-within {
        border-color: var(--btn-primary-bg) !important;
    }

    [data-testid="stChatInput"] textarea {
        background-color: var(--input-bg) !important;
        color: var(--input-text) !important;
        caret-color: var(--input-text) !important;
    }

    [data-testid="stChatInput"] textarea::placeholder {
        color: var(--text-secondary) !important;
        opacity: 1 !important;
    }

    [data-testid="stChatInputSubmitButton"] {
        background-color: var(--btn-primary-bg) !important;
        color: var(--btn-primary-text) !important;
        border-radius: 8px !important;
    }

    [data-testid="stChatInputSubmitButton"] svg {
        fill: var(--btn-primary-text) !important;
        color: var(--btn-primary-text) !important;
    }

    /* ── Responsive Breakpoints ─────────────────────────────────────────── */
    @media (max-width: 900px) {
        .stApp [data-testid="stMainBlockContainer"] {
            padding: 0.85rem 1rem 1.5rem 1rem !important;
        }
        .node-title {
            font-size: 1.15rem;
        }
    }

    @media (max-width: 640px) {
        .stApp [data-testid="stMainBlockContainer"] {
            padding: 0.65rem 0.75rem 1.25rem 0.75rem !important;
        }
        .node-header-box {
            padding: 0.75rem 0.85rem;
        }
        .node-image-frame img {
            max-height: 140px;
        }
    }
</style>
"""


def inject_heritage_theme() -> None:
    """Inject the heritage-inspired CSS into the Streamlit page."""
    st.markdown(HERITAGE_CSS, unsafe_allow_html=True)
