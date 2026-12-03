"""Math Mage — a conversational interface to the notebook's math agent."""

import hmac
import html
import os

import streamlit as st
from dotenv import load_dotenv

from agent import ConfigurationError, build_agent, run_turn


load_dotenv()
st.set_page_config(
    page_title="Math Mage · Your Intelligent Math Assistant",
    page_icon="✦",
    layout="wide",
    initial_sidebar_state="expanded",
)

AUTHOR_NAME = "H. M. Ahsan Habib Kushal"

SUGGESTIONS = [
    ("xʸ", "Power", "What is 5 raised to the power of 3?"),
    ("÷", "Division", "Calculate 144 divided by 12."),
    ("√", "Square root", "What is the square root of 256?"),
    ("∑", "Multi-step", "Add 25 and 15, then multiply by 2."),
    ("−", "Subtraction", "Start with 1000, then subtract 275 and 125."),
    ("×", "Multiplication", "Multiply 18, 4, and 2.5 together."),
]

TOOL_CATALOG = [
    ("+", "add_numbers", "Sum any sequence of numbers"),
    ("−", "subtract_numbers", "Sequential left-to-right subtraction"),
    ("×", "multiply_numbers", "Product of multiple numbers"),
    ("÷", "divide_numbers", "Sequential division with zero guard"),
    ("xʸ", "power_tool", "Exponentiation (e.g. 5^3 or 2 8)"),
    ("√", "square_root", "Real square root of nonnegative values"),
]

BRAND_SVG = """
<svg viewBox="0 0 40 40" fill="none" xmlns="http://www.w3.org/2000/svg" aria-hidden="true">
  <defs>
    <linearGradient id="mmForestGrad" x1="4" y1="4" x2="36" y2="36" gradientUnits="userSpaceOnUse">
      <stop offset="0%" stop-color="#143d30"/>
      <stop offset="100%" stop-color="#2b6e56"/>
    </linearGradient>
  </defs>
  <rect x="1" y="1" width="38" height="38" rx="11" fill="url(#mmForestGrad)" stroke="rgba(255,255,255,0.16)" stroke-width="1"/>
  <path d="M27 12.5H14.5L21.5 20L14.5 27.5H27" stroke="#f4f8f5" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round"/>
  <circle cx="29" cy="11" r="2" fill="#8fd3b3"/>
</svg>
""".strip()


def apply_styles(dark: bool) -> None:
    """Inject the Forest Green editorial theme for light or dark appearance."""
    tokens = (
        {
            "__BG__": "#0a100d",
            "__SURFACE__": "#111a15",
            "__SOFT__": "#17241d",
            "__TEXT__": "#edf4ef",
            "__MUTED__": "#91a79a",
            "__LINE__": "#23352b",
            "__BUBBLE__": "#15231b",
            "__ACCENT__": "#3c9870",
            "__ACCENT_DEEP__": "#2f7d5b",
            "__ACCENT_SOFT__": "#6bc29a",
            "__ACCENT_BG__": "rgba(60, 152, 112, 0.12)",
            "__ACCENT_RING__": "rgba(60, 152, 112, 0.30)",
            "__GRID__": "rgba(107, 194, 154, 0.045)",
            "__SHADOW__": "rgba(0, 0, 0, 0.42)",
            "__STATUS_OK_BG__": "rgba(60, 152, 112, 0.16)",
            "__STATUS_OK_FG__": "#7bd3aa",
            "__STATUS_WARN_BG__": "rgba(217, 155, 56, 0.16)",
            "__STATUS_WARN_FG__": "#f0bc65",
        }
        if dark
        else {
            "__BG__": "#f5f7f5",
            "__SURFACE__": "#ffffff",
            "__SOFT__": "#eef3ef",
            "__TEXT__": "#132019",
            "__MUTED__": "#5a6c62",
            "__LINE__": "#dce5df",
            "__BUBBLE__": "#edf4ef",
            "__ACCENT__": "#1b4d3e",
            "__ACCENT_DEEP__": "#13392e",
            "__ACCENT_SOFT__": "#2f755b",
            "__ACCENT_BG__": "rgba(27, 77, 62, 0.075)",
            "__ACCENT_RING__": "rgba(27, 77, 62, 0.24)",
            "__GRID__": "rgba(27, 77, 62, 0.045)",
            "__SHADOW__": "rgba(16, 40, 31, 0.075)",
            "__STATUS_OK_BG__": "rgba(27, 77, 62, 0.10)",
            "__STATUS_OK_FG__": "#1b4d3e",
            "__STATUS_WARN_BG__": "rgba(180, 115, 20, 0.12)",
            "__STATUS_WARN_FG__": "#925909",
        }
    )

    css = """
    <style>
    @import url('https://fonts.googleapis.com/css2?family=DM+Sans:ital,opsz,wght@0,9..40,400..700;1,9..40,400..600&family=Instrument+Serif:ital@0;1&family=JetBrains+Mono:wght@400;500;600&family=Manrope:wght@600;700;800&display=swap');

    :root {
        --mm-bg: __BG__;
        --mm-surface: __SURFACE__;
        --mm-soft: __SOFT__;
        --mm-text: __TEXT__;
        --mm-muted: __MUTED__;
        --mm-line: __LINE__;
        --mm-bubble: __BUBBLE__;
        --mm-accent: __ACCENT__;
        --mm-accent-deep: __ACCENT_DEEP__;
        --mm-accent-soft: __ACCENT_SOFT__;
        --mm-accent-bg: __ACCENT_BG__;
        --mm-accent-ring: __ACCENT_RING__;
        --mm-grid: __GRID__;
        --mm-shadow: __SHADOW__;
        --mm-ok-bg: __STATUS_OK_BG__;
        --mm-ok-fg: __STATUS_OK_FG__;
        --mm-warn-bg: __STATUS_WARN_BG__;
        --mm-warn-fg: __STATUS_WARN_FG__;
    }

    .stApp, [data-testid="stAppViewContainer"] {
        background: var(--mm-bg);
        color: var(--mm-text);
        font-family: 'DM Sans', sans-serif;
    }

    [data-testid="stHeader"] {
        background: transparent;
    }
    [data-testid="stBottom"],
    [data-testid="stBottomBlockContainer"] {
        background: var(--mm-bg) !important;
    }

    .block-container {
        max-width: 1060px;
        padding-top: 2rem;
        padding-bottom: 6.5rem;
    }

    h1, h2, h3 {
        font-family: 'Manrope', sans-serif;
        letter-spacing: -0.035em;
        color: var(--mm-text);
    }

    /* Sidebar */
    [data-testid="stSidebar"] {
        background: var(--mm-surface);
        border-right: 1px solid var(--mm-line);
    }
    [data-testid="stSidebar"] [data-testid="stSidebarContent"] {
        padding-top: 1.2rem;
    }
    [data-testid="stSidebar"] [data-testid="stWidgetLabel"] p,
    [data-testid="stSidebar"] [data-testid="stExpander"] summary,
    [data-testid="stSidebar"] [data-testid="stExpander"] summary span {
        color: var(--mm-text) !important;
    }

    .brand {
        display: flex;
        align-items: center;
        gap: 13px;
        padding: 4px 0 22px;
        border-bottom: 1px solid var(--mm-line);
        margin-bottom: 18px;
    }
    .brand-mark {
        width: 42px;
        height: 42px;
        flex-shrink: 0;
        filter: drop-shadow(0 6px 14px var(--mm-shadow));
    }
    .brand-mark svg {
        width: 100%;
        height: 100%;
        display: block;
    }
    .brand-title {
        font: 800 18px/1.1 'Manrope', sans-serif;
        letter-spacing: -0.04em;
        color: var(--mm-text) !important;
    }
    .brand-sub {
        color: var(--mm-muted) !important;
        font-size: 11px;
        font-weight: 600;
        letter-spacing: 0.11em;
        text-transform: uppercase;
        margin-top: 4px;
    }

    .sidebar-section-label {
        color: var(--mm-accent) !important;
        font-size: 10.5px;
        font-weight: 800;
        text-transform: uppercase;
        letter-spacing: 0.16em;
        margin: 18px 0 10px;
    }

    .stat-grid {
        display: grid;
        grid-template-columns: 1fr 1fr;
        gap: 10px;
        margin: 6px 0 14px;
    }
    .stat-card {
        background: var(--mm-soft);
        border: 1px solid var(--mm-line);
        border-radius: 13px;
        padding: 11px 13px;
    }
    .stat-value {
        font: 800 20px/1.1 'Manrope', sans-serif;
        color: var(--mm-text) !important;
        letter-spacing: -0.03em;
    }
    .stat-label {
        font-size: 11px;
        color: var(--mm-muted) !important;
        margin-top: 4px;
        font-weight: 500;
    }

    .tool-ref-list {
        display: flex;
        flex-direction: column;
        gap: 8px;
        padding: 4px 0;
    }
    .tool-ref-item {
        display: flex;
        align-items: flex-start;
        gap: 10px;
        padding: 7px 9px;
        border-radius: 10px;
        background: var(--mm-soft);
        border: 1px solid var(--mm-line);
    }
    .tool-ref-icon {
        width: 24px;
        height: 24px;
        border-radius: 7px;
        background: var(--mm-accent-bg);
        color: var(--mm-accent) !important;
        border: 1px solid var(--mm-accent-ring);
        display: grid;
        place-items: center;
        font: 700 11px/1 'JetBrains Mono', monospace;
        flex-shrink: 0;
        margin-top: 1px;
    }
    .tool-ref-name {
        font: 600 11.5px/1.2 'JetBrains Mono', monospace;
        color: var(--mm-text) !important;
    }
    .tool-ref-desc {
        font-size: 11.5px;
        line-height: 1.35;
        color: var(--mm-muted) !important;
        margin-top: 2px;
    }

    .author-card {
        margin-top: 20px;
        padding: 14px 15px;
        border-radius: 14px;
        background: var(--mm-soft);
        border: 1px solid var(--mm-line);
        border-left: 3px solid var(--mm-accent);
    }
    .author-kicker {
        font-size: 10px;
        font-weight: 700;
        text-transform: uppercase;
        letter-spacing: 0.14em;
        color: var(--mm-accent) !important;
        margin-bottom: 4px;
    }
    .author-name {
        font: 700 13.5px/1.3 'Manrope', sans-serif;
        color: var(--mm-text) !important;
    }
    .author-bio {
        font-size: 11.5px;
        line-height: 1.55;
        color: var(--mm-muted) !important;
        margin-top: 6px;
    }

    /* Hero (Empty / Gate State) */
    .hero {
        position: relative;
        overflow: hidden;
        border: 1px solid var(--mm-line);
        background-color: var(--mm-surface);
        background-image:
            linear-gradient(var(--mm-grid) 1px, transparent 1px),
            linear-gradient(90deg, var(--mm-grid) 1px, transparent 1px);
        background-size: 28px 28px;
        border-radius: 26px;
        padding: 42px 46px 36px;
        box-shadow: 0 18px 50px var(--mm-shadow);
    }
    .hero::before {
        content: '';
        position: absolute;
        width: 380px;
        height: 380px;
        border-radius: 50%;
        right: -110px;
        top: -150px;
        background: radial-gradient(circle, var(--mm-accent-soft) 0%, transparent 70%);
        opacity: 0.22;
        pointer-events: none;
    }
    .hero::after {
        content: '∑';
        position: absolute;
        right: 44px;
        bottom: -58px;
        font: 800 260px/1 'Manrope', sans-serif;
        color: var(--mm-accent);
        opacity: 0.055;
        pointer-events: none;
    }
    .hero-pill {
        display: inline-flex;
        align-items: center;
        gap: 8px;
        padding: 6px 13px;
        border-radius: 999px;
        background: var(--mm-accent-bg);
        border: 1px solid var(--mm-accent-ring);
        color: var(--mm-accent);
        font-size: 11.5px;
        font-weight: 700;
        letter-spacing: 0.06em;
        text-transform: uppercase;
    }
    .hero-pill-dot {
        width: 7px;
        height: 7px;
        border-radius: 50%;
        background: var(--mm-accent);
        box-shadow: 0 0 0 3px var(--mm-accent-bg);
    }
    .hero h1 {
        margin: 18px 0 14px;
        color: var(--mm-text);
        font-size: clamp(36px, 4.8vw, 56px);
        line-height: 1.06;
        font-weight: 800;
        max-width: 720px;
        position: relative;
        z-index: 1;
    }
    .hero h1 span {
        font-family: 'Instrument Serif', Georgia, serif;
        font-style: italic;
        font-weight: 400;
        font-size: 1.08em;
        letter-spacing: -0.01em;
        background: linear-gradient(110deg, var(--mm-accent), var(--mm-accent-soft));
        -webkit-background-clip: text;
        background-clip: text;
        color: transparent;
        padding-right: 4px;
    }
    .hero p {
        color: var(--mm-muted);
        font-size: 15.5px;
        line-height: 1.65;
        max-width: 590px;
        margin: 0;
        position: relative;
        z-index: 1;
    }
    .trust-row {
        display: flex;
        flex-wrap: wrap;
        gap: 10px;
        margin-top: 26px;
        position: relative;
        z-index: 1;
    }
    .trust-chip {
        display: inline-flex;
        align-items: center;
        gap: 7px;
        padding: 6px 12px;
        border-radius: 10px;
        background: var(--mm-soft);
        border: 1px solid var(--mm-line);
        color: var(--mm-muted);
        font-size: 12px;
        font-weight: 600;
    }
    .trust-chip b {
        color: var(--mm-accent);
        font-weight: 700;
    }

    /* Compact Active Workspace Header */
    .session-bar {
        display: flex;
        align-items: center;
        justify-content: space-between;
        flex-wrap: wrap;
        gap: 12px;
        padding: 13px 18px;
        border-radius: 16px;
        background: var(--mm-surface);
        border: 1px solid var(--mm-line);
        box-shadow: 0 6px 22px var(--mm-shadow);
        margin-bottom: 18px;
    }
    .session-bar-left {
        display: flex;
        align-items: center;
        gap: 11px;
    }
    .session-dot {
        width: 9px;
        height: 9px;
        border-radius: 50%;
        background: var(--mm-accent);
        box-shadow: 0 0 0 4px var(--mm-accent-bg);
    }
    .session-title {
        font: 700 15px/1.2 'Manrope', sans-serif;
        color: var(--mm-text);
        letter-spacing: -0.02em;
    }
    .session-sub {
        font-size: 12px;
        color: var(--mm-muted);
    }
    .session-pills {
        display: flex;
        align-items: center;
        flex-wrap: wrap;
        gap: 8px;
    }
    .session-pill {
        font: 600 11.5px/1 'DM Sans', sans-serif;
        color: var(--mm-muted);
        background: var(--mm-soft);
        border: 1px solid var(--mm-line);
        padding: 6px 11px;
        border-radius: 999px;
    }
    .session-pill strong {
        color: var(--mm-accent);
        font-weight: 700;
    }

    .section-row {
        display: flex;
        align-items: baseline;
        justify-content: space-between;
        gap: 10px;
        margin: 28px 2px 14px;
    }
    .section-row strong {
        font: 700 16px/1.2 'Manrope', sans-serif;
        letter-spacing: -0.02em;
        color: var(--mm-text);
    }
    .section-row small {
        color: var(--mm-muted);
        font-size: 12px;
    }

    /* Buttons */
    .stButton > button,
    .stDownloadButton > button,
    [data-testid="stFormSubmitButton"] > button {
        border: 1px solid var(--mm-line);
        border-radius: 14px;
        background: var(--mm-surface);
        color: var(--mm-text);
        font-family: 'DM Sans', sans-serif;
        font-weight: 600;
        min-height: 46px;
        padding: 10px 16px;
        transition: transform 0.16s ease, box-shadow 0.16s ease, border-color 0.16s ease, background-color 0.16s ease;
        box-shadow: 0 2px 10px var(--mm-shadow);
    }
    .stButton > button:hover,
    .stDownloadButton > button:hover,
    [data-testid="stFormSubmitButton"] > button:hover {
        transform: translateY(-2px);
        border-color: var(--mm-accent-ring);
        box-shadow: 0 10px 24px var(--mm-shadow);
        color: var(--mm-accent);
        background: var(--mm-surface);
    }
    .stButton > button[kind="primary"],
    [data-testid="stFormSubmitButton"] > button[kind="primary"] {
        background: var(--mm-accent) !important;
        color: #ffffff !important;
        border-color: var(--mm-accent) !important;
        box-shadow: 0 8px 20px var(--mm-accent-ring);
    }
    .stButton > button[kind="primary"] *,
    [data-testid="stFormSubmitButton"] > button[kind="primary"] * {
        color: #ffffff !important;
    }
    .stButton > button[kind="primary"]:hover,
    [data-testid="stFormSubmitButton"] > button[kind="primary"]:hover {
        background: var(--mm-accent-deep) !important;
        border-color: var(--mm-accent-deep) !important;
        color: #ffffff !important;
    }
    /* Prompt starter buttons in main area */
    [data-testid="stMainBlockContainer"] .stButton > button[kind="secondary"] {
        justify-content: flex-start;
        text-align: left;
        min-height: 62px;
        padding: 13px 16px;
        line-height: 1.4;
        background: var(--mm-surface) !important;
        color: var(--mm-text) !important;
        border-color: var(--mm-line) !important;
    }
    [data-testid="stMainBlockContainer"] .stButton > button[kind="secondary"] * {
        color: var(--mm-text) !important;
    }
    [data-testid="stMainBlockContainer"] .stButton > button[kind="secondary"]:hover {
        border-color: var(--mm-accent) !important;
        background: var(--mm-soft) !important;
    }
    [data-testid="stMainBlockContainer"] .stButton > button[kind="secondary"]:hover * {
        color: var(--mm-accent) !important;
    }

    /* Chat Messages */
    [data-testid="stChatMessage"] {
        background: var(--mm-surface);
        border: 1px solid var(--mm-line);
        border-radius: 18px;
        box-shadow: 0 6px 22px var(--mm-shadow);
        margin: 12px 0;
        padding: 14px 18px;
        color: var(--mm-text);
    }
    [data-testid="stChatMessage"]:has([data-testid="stChatMessageAvatarUser"]) {
        background: var(--mm-bubble);
        border-color: var(--mm-accent-ring);
    }
    [data-testid="stChatMessage"]:has([data-testid="stChatMessageAvatarAssistant"]) {
        border-left: 3px solid var(--mm-accent);
    }
    [data-testid="stChatMessageAvatarUser"],
    [data-testid="stChatMessageAvatarAssistant"] {
        background: var(--mm-accent-bg) !important;
        color: var(--mm-accent) !important;
        border: 1px solid var(--mm-accent-ring);
    }
    [data-testid="stChatMessage"] p,
    [data-testid="stChatMessage"] li {
        color: var(--mm-text);
    }
    [data-testid="stChatMessage"] [data-testid="stMarkdownContainer"] {
        line-height: 1.65;
    }
    [data-testid="stChatMessage"] [data-testid="stExpander"] {
        border: 1px solid var(--mm-line);
        border-radius: 13px;
        background: var(--mm-soft);
        margin-top: 10px;
    }
    [data-testid="stChatMessage"] code {
        font-family: 'JetBrains Mono', monospace;
        font-size: 0.88em;
        white-space: pre-wrap;
        overflow-wrap: anywhere;
    }

    /* Tool Execution Trace Cards */
    .trace-list {
        display: flex;
        flex-direction: column;
        gap: 10px;
        padding: 4px 0 2px;
    }
    .trace-card {
        border: 1px solid var(--mm-line);
        border-radius: 12px;
        background: var(--mm-surface);
        padding: 12px 14px;
    }
    .trace-head {
        display: flex;
        align-items: center;
        justify-content: space-between;
        gap: 8px;
        margin-bottom: 9px;
    }
    .trace-id {
        display: inline-flex;
        align-items: center;
        gap: 8px;
    }
    .trace-step {
        font: 700 10.5px/1 'JetBrains Mono', monospace;
        padding: 4px 7px;
        border-radius: 6px;
        background: var(--mm-accent-bg);
        color: var(--mm-accent);
        border: 1px solid var(--mm-accent-ring);
    }
    .trace-name {
        font: 600 13px/1.2 'JetBrains Mono', monospace;
        color: var(--mm-text);
    }
    .trace-status {
        font: 600 11px/1 'DM Sans', sans-serif;
        padding: 4px 9px;
        border-radius: 999px;
    }
    .trace-status.ok {
        background: var(--mm-ok-bg);
        color: var(--mm-ok-fg);
    }
    .trace-status.warn {
        background: var(--mm-warn-bg);
        color: var(--mm-warn-fg);
    }
    .trace-io {
        display: grid;
        grid-template-columns: 1fr 1fr;
        gap: 8px;
    }
    .trace-box {
        background: var(--mm-soft);
        border: 1px solid var(--mm-line);
        border-radius: 9px;
        padding: 8px 10px;
    }
    .trace-box-label {
        font: 700 9.5px/1 'DM Sans', sans-serif;
        letter-spacing: 0.12em;
        text-transform: uppercase;
        color: var(--mm-muted);
        margin-bottom: 4px;
    }
    .trace-box-val {
        font: 500 12px/1.45 'JetBrains Mono', monospace;
        color: var(--mm-text);
        word-break: break-word;
    }
    .no-tool-pill {
        display: inline-flex;
        align-items: center;
        gap: 6px;
        margin-top: 6px;
        padding: 4px 10px;
        border-radius: 999px;
        background: var(--mm-soft);
        border: 1px solid var(--mm-line);
        color: var(--mm-muted);
        font-size: 11.5px;
        font-weight: 500;
    }

    /* Chat Input */
    [data-testid="stChatInput"] {
        max-width: 1020px;
        margin: auto;
    }
    [data-testid="stChatInput"] > div {
        border-radius: 18px;
        border: 1px solid var(--mm-line);
        box-shadow: 0 12px 32px var(--mm-shadow);
        background: var(--mm-surface);
        transition: border-color 0.18s ease, box-shadow 0.18s ease;
    }
    [data-testid="stChatInput"] > div:focus-within {
        border-color: var(--mm-accent);
        box-shadow: 0 0 0 3px var(--mm-accent-bg), 0 12px 32px var(--mm-shadow);
    }
    [data-testid="stChatInput"] textarea {
        color: var(--mm-text) !important;
        caret-color: var(--mm-accent);
    }
    [data-testid="stChatInput"] textarea::placeholder {
        color: var(--mm-muted) !important;
        opacity: 1;
    }
    [data-testid="stChatInput"] button,
    [data-testid="stChatInput"] button svg {
        color: var(--mm-accent) !important;
        fill: currentColor;
    }

    /* Footer */
    .footer {
        text-align: center;
        color: var(--mm-muted);
        font-size: 12px;
        margin-top: 34px;
        padding-top: 16px;
        border-top: 1px solid var(--mm-line);
    }
    .footer span {
        color: var(--mm-accent);
        font-weight: 600;
    }

    @media (max-width: 720px) {
        .block-container {
            padding: 1.2rem 0.9rem 6rem;
        }
        .hero {
            padding: 28px 22px;
            border-radius: 20px;
        }
        .hero::after {
            right: 8px;
            bottom: -24px;
            font-size: 150px;
        }
        .hero p {
            font-size: 14px;
        }
        .trace-io {
            grid-template-columns: 1fr;
        }
    }
    </style>
    """
    for token, value in tokens.items():
        css = css.replace(token, value)
    st.markdown(css, unsafe_allow_html=True)


def format_call_args(args: object) -> str:
    """Format tool arguments concisely for display."""
    if isinstance(args, dict):
        if len(args) == 1:
            return str(next(iter(args.values())))
        return ", ".join(f"{k}={v}" for k, v in args.items())
    return str(args)


def is_error_result(call: dict) -> bool:
    """Detect whether a tool invocation returned an error or validation warning."""
    if call.get("status") and call["status"] != "success":
        return True
    result_text = str(call.get("result", "")).lower()
    return any(phrase in result_text for phrase in ("cannot divide", "invalid input", "please provide", "no real square root"))


def render_calls(calls: list[dict], expanded_default: bool = False) -> None:
    """Render an inspection trace for tool calls executed during an assistant turn."""
    if not calls:
        st.markdown('<div class="no-tool-pill">ℹ Direct response · no math tool invoked</div>', unsafe_allow_html=True)
        return

    chain_names = [call["name"] for call in calls]
    chain_preview = " → ".join(chain_names[:3]) + (" → …" if len(chain_names) > 3 else "")
    label = f"⚡ {len(calls)} tool call{'s' if len(calls) != 1 else ''} · {chain_preview}"

    with st.expander(label, expanded=expanded_default):
        cards = []
        for index, call in enumerate(calls, 1):
            err = is_error_result(call)
            status_cls = "warn" if err else "ok"
            status_label = "⚠ Notice" if err else "✓ Executed"
            step_num = f"{index:02d}"
            tool_name = html.escape(str(call.get("name", "tool")))
            arg_text = html.escape(format_call_args(call.get("args", {})))
            res_text = html.escape(str(call.get("result", "")))
            cards.append(
                f'<div class="trace-card">'
                f'  <div class="trace-head">'
                f'    <div class="trace-id"><span class="trace-step">{step_num}</span><span class="trace-name">{tool_name}</span></div>'
                f'    <span class="trace-status {status_cls}">{status_label}</span>'
                f'  </div>'
                f'  <div class="trace-io">'
                f'    <div class="trace-box"><div class="trace-box-label">Input</div><div class="trace-box-val">{arg_text}</div></div>'
                f'    <div class="trace-box"><div class="trace-box-label">Result</div><div class="trace-box-val">{res_text}</div></div>'
                f'  </div>'
                f'</div>'
            )
        st.markdown(f'<div class="trace-list">{"".join(cards)}</div>', unsafe_allow_html=True)


def build_transcript_markdown(turns: list[dict]) -> str:
    """Generate a clean Markdown transcript of the session."""
    lines = [
        "# Math Mage — Session Transcript",
        f"_Crafted by {AUTHOR_NAME}_",
        "",
    ]
    for i, turn in enumerate(turns, 1):
        lines.append(f"## Turn {i}")
        lines.append(f"**Question:** {turn['question']}")
        lines.append("")
        lines.append(f"**Answer:** {turn['answer']}")
        if turn["calls"]:
            lines.append("")
            lines.append("**Tool Calls:**")
            for idx, call in enumerate(turn["calls"], 1):
                lines.append(f"{idx}. `{call['name']}` — input: `{format_call_args(call['args'])}` → result: `{call['result']}`")
        lines.extend(["", "---", ""])
    return "\n".join(lines)


if "turns" not in st.session_state:
    st.session_state.turns = []
if "agent_messages" not in st.session_state:
    st.session_state.agent_messages = []
if "dark" not in st.session_state:
    st.session_state.dark = False
if "expand_tools" not in st.session_state:
    st.session_state.expand_tools = False

apply_styles(st.session_state.dark)


def secret(name: str):
    """Read Cloud secrets when present; fall back to local .env values."""
    try:
        value = st.secrets.get(name)
    except FileNotFoundError:
        value = None
    return value or os.getenv(name)


def request_error(exc: Exception) -> str:
    """Explain provider failures without rendering raw exceptions that may contain secrets."""
    if isinstance(exc, RuntimeError) and str(exc) in {
        "The agent did not return a final response. Please try again.",
        "The agent returned an empty answer. Please try again.",
    }:
        return str(exc)
    if isinstance(exc, RuntimeError):
        detail = str(exc)
        key = secret("GOOGLE_API_KEY")
        if key:
            detail = detail.replace(key, "[redacted]")
        return f"Model runtime error: {detail[:220] or 'no detail provided'}"
    for error in (exc, exc.__cause__, exc.__context__):
        if error is None:
            continue
        code = getattr(error, "code", None) or getattr(error, "status_code", None)
        try:
            code = int(code)
        except (TypeError, ValueError):
            code = None
        if code in (401, 403):
            return f"Model access denied (HTTP {code}). Check your API key and project access."
        if code == 404:
            return "Model unavailable (HTTP 404). Check that your project supports this model."
        if code == 429:
            return "Free-tier rate or daily quota reached (HTTP 429). Try again after the quota resets."
        if code == 400:
            return "The model rejected this request (HTTP 400). Please try a simpler question."
        if code and code >= 500:
            return f"The model service returned HTTP {code}. Please try again later."
        if type(error).__name__ in {"ConnectError", "ConnectionError", "ConnectTimeout", "ReadTimeout", "TimeoutException"}:
            return f"Could not connect to the model ({type(error).__name__}). Check your internet connection."
    return f"The request failed ({type(exc).__name__}). Please share this error type for diagnosis."


access_code = secret("APP_ACCESS_CODE")
if access_code and not st.session_state.get("access_granted", False):
    st.markdown(
        f"""
        <div class="hero">
            <div class="hero-pill"><span class="hero-pill-dot"></span>Private Showcase</div>
            <h1>Welcome to <span>Math Mage.</span></h1>
            <p>Enter your showcase access code to start conversing with the tool-calling math assistant built by {html.escape(AUTHOR_NAME)}.</p>
        </div>
        """,
        unsafe_allow_html=True,
    )
    st.write("")
    _, gate_col, _ = st.columns([1, 1.8, 1])
    with gate_col:
        with st.form("access_form"):
            submitted_code = st.text_input("Access code", type="password", placeholder="Enter access code…")
            submitted = st.form_submit_button("Unlock workspace", type="primary", width="stretch")
        if submitted:
            if hmac.compare_digest(submitted_code, str(access_code)):
                st.session_state.access_granted = True
                st.rerun()
            else:
                st.error("That access code is incorrect.")
    st.stop()


total_calls = sum(len(turn["calls"]) for turn in st.session_state.turns)

with st.sidebar:
    st.markdown(
        f'<div class="brand"><div class="brand-mark">{BRAND_SVG}</div><div><div class="brand-title">Math Mage</div><div class="brand-sub">Precision Math Workspace</div></div></div>',
        unsafe_allow_html=True,
    )

    if st.button("＋  New conversation", width="stretch", type="primary"):
        st.session_state.turns = []
        st.session_state.agent_messages = []
        st.rerun()

    st.markdown('<div class="sidebar-section-label">Preferences</div>', unsafe_allow_html=True)
    st.toggle("Dark appearance", key="dark")
    st.toggle("Auto-expand tool trace", key="expand_tools")

    st.markdown('<div class="sidebar-section-label">Session Overview</div>', unsafe_allow_html=True)
    st.markdown(
        f"""
        <div class="stat-grid">
            <div class="stat-card">
                <div class="stat-value">{len(st.session_state.turns)}</div>
                <div class="stat-label">Turns</div>
            </div>
            <div class="stat-card">
                <div class="stat-value">{total_calls}</div>
                <div class="stat-label">Tool calls</div>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    with st.expander(f"Math toolset ({len(TOOL_CATALOG)})", expanded=False):
        items_html = "".join(
            f'<div class="tool-ref-item"><div class="tool-ref-icon">{html.escape(sym)}</div><div><div class="tool-ref-name">{html.escape(name)}</div><div class="tool-ref-desc">{html.escape(desc)}</div></div></div>'
            for sym, name, desc in TOOL_CATALOG
        )
        st.markdown(f'<div class="tool-ref-list">{items_html}</div>', unsafe_allow_html=True)

    if st.session_state.turns:
        st.download_button(
            "Export transcript (.md)",
            data=build_transcript_markdown(st.session_state.turns),
            file_name="math-mage-transcript.md",
            mime="text/markdown",
            width="stretch",
        )

    st.markdown(
        f"""
        <div class="author-card">
            <div class="author-kicker">Crafted By</div>
            <div class="author-name">{html.escape(AUTHOR_NAME)}</div>
            <div class="author-bio">Natural language in. Real LangChain tool calls out.<br><br>Answers are generated by an AI model; double-check critical calculations.</div>
        </div>
        """,
        unsafe_allow_html=True,
    )


if not st.session_state.turns:
    st.markdown(
        """
        <div class="hero">
            <div class="hero-pill"><span class="hero-pill-dot"></span>Tool-Verified Math Engine</div>
            <h1>Math made <span>conversational.</span></h1>
            <p>Ask any arithmetic, power, or square-root question in everyday language. Math Mage selects the right tools in sequence, exposes every execution trace, and returns a clear answer.</p>
            <div class="trust-row">
                <div class="trust-chip"><b>6</b>&nbsp;Native math tools</div>
                <div class="trust-chip"><b>Multi-step</b>&nbsp;Tool chaining</div>
                <div class="trust-chip"><b>Live</b>&nbsp;Execution trace</div>
                <div class="trust-chip"><b>Gemini 3.5</b>&nbsp;Flash-Lite</div>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )
    st.markdown(
        '<div class="section-row"><strong>Try a prompt</strong><small>Click any card to run · or type your own below</small></div>',
        unsafe_allow_html=True,
    )
    cols = st.columns(2, gap="medium")
    for i, (symbol, label, prompt_text) in enumerate(SUGGESTIONS):
        with cols[i % 2]:
            if st.button(f"{symbol}  {label}  —  {prompt_text}", key=f"suggest_{i}", width="stretch"):
                st.session_state.pending_question = prompt_text
                st.rerun()
else:
    st.markdown(
        f"""
        <div class="session-bar">
            <div class="session-bar-left">
                <span class="session-dot"></span>
                <div>
                    <div class="session-title">Math Mage Session</div>
                    <div class="session-sub">Follow-up context active · Session only</div>
                </div>
            </div>
            <div class="session-pills">
                <span class="session-pill"><strong>{len(st.session_state.turns)}</strong> turn{'s' if len(st.session_state.turns) != 1 else ''}</span>
                <span class="session-pill"><strong>{total_calls}</strong> tool call{'s' if total_calls != 1 else ''}</span>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )


for turn in st.session_state.turns:
    with st.chat_message("user", avatar=":material/person:"):
        st.markdown(turn["question"])
    with st.chat_message("assistant", avatar=":material/functions:"):
        st.markdown(turn["answer"])
        render_calls(turn["calls"], expanded_default=st.session_state.expand_tools)

question = st.chat_input("Ask a math question…", max_chars=2000)
question = st.session_state.pop("pending_question", None) or question
if question:
    with st.chat_message("user", avatar=":material/person:"):
        st.markdown(question)
    with st.chat_message("assistant", avatar=":material/functions:"):
        with st.spinner("Thinking and checking the math…"):
            try:
                agent = build_agent({"GOOGLE_API_KEY": secret("GOOGLE_API_KEY")})
                result = run_turn(agent, question, st.session_state.agent_messages)
            except (ConfigurationError, ValueError) as exc:
                st.warning(str(exc))
            except Exception as exc:
                st.error(request_error(exc))
            else:
                st.markdown(result.answer)
                render_calls(result.calls, expanded_default=st.session_state.expand_tools)
                st.session_state.agent_messages = result.messages
                st.session_state.turns.append({"question": question, "answer": result.answer, "calls": result.calls})
                st.rerun()

st.markdown(
    f'<div class="footer">Math Mage · Built by <span>{html.escape(AUTHOR_NAME)}</span> · Python, LangChain &amp; Streamlit</div>',
    unsafe_allow_html=True,
)
