"""The design system of StudyAI: colors, icons, styles, and shared visual parts.

Most of the design is set in .streamlit/config.toml. This file adds only what the
Streamlit theme cannot do. The styles use two kinds of CSS selectors:

- "st-key-..." classes, which Streamlit creates from the key of a container.
- "data-testid" attributes for a few elements that have no key. If a future version
  of Streamlit renames them, only the decoration is lost. The application still works.
"""

import streamlit as st

APP_NAME = "StudyAI"

COLORS = {
    "accent": "#2563EB",  # Royal Blue
    "accent_hover": "#1D4ED8",  # Dark Royal Blue
    "sidebar": "#172554",  # Navy
    "background": "#F5F7FA",  # Light Gray
    "card": "#FFFFFF",  # White
    "hero": "#DBEAFE",  # Light Blue
    "text": "#111827",  # Near Black
    "heading": "#172554",  # Navy
    "muted": "#64748B",  # Slate Gray
    "border": "#E2E8F0",  # Light Slate
    "icon_background": "#EFF6FF",  # Very Light Blue
}

# Page name -> outline icon from Streamlit's built-in Material icons.
PAGE_ICONS = {
    "Home": ":material/home:",
    "Topic Explanation": ":material/lightbulb:",
    "Smart Summarizer": ":material/description:",
    "Quiz Generator": ":material/quiz:",
    "Prompt Engineering Lab": ":material/science:",
}

# This text contains no user input and no AI answers.
STYLES = f"""
<style>
/* Page width and text colors */
[data-testid="stMainBlockContainer"] {{
    max-width: 74rem;
    padding-left: 3rem;
    padding-right: 3rem;
}}
[data-testid="stMain"] h1 {{ padding-top: 0; }}
[data-testid="stMain"] :is(h2, h3) {{ color: {COLORS["heading"]}; }}
[data-testid="stMain"] [data-testid="stCaptionContainer"] {{
    color: {COLORS["muted"]};
    opacity: 1;
}}
[data-testid="stHeader"] {{ background: transparent; }}
[data-testid="stSkipToContent"] {{ color: {COLORS["accent_hover"]}; }}

/* White cards */
[class*="st-key-card_"] {{ background: {COLORS["card"]}; }}
[data-testid="stExpander"] details {{ background: {COLORS["card"]}; }}
[class*="st-key-card_"] hr, .st-key-status hr {{ margin: 0.5rem 0; }}

/* Small labels in capital letters */
[class*="st-key-label_"] p {{
    color: {COLORS["accent_hover"]};
    font-size: 0.75rem;
    font-weight: 600;
    letter-spacing: 0.12em;
}}
.st-key-label_hero p {{ color: {COLORS["heading"]}; }}
.st-key-label_workspace p {{ color: #BFDBFE; }}

/* Buttons */
[data-testid="stBaseButton-primary"]:is(:hover, :active) {{
    background: {COLORS["accent_hover"]};
    border-color: {COLORS["accent_hover"]};
}}
[data-testid="stMain"] [data-testid="stBaseButton-secondary"] {{
    background: {COLORS["card"]};
}}
[data-testid="stMain"] button:focus-visible {{
    outline: 2px solid {COLORS["accent_hover"]};
    outline-offset: 2px;
}}

/* Sidebar: compact top, menu, and API status */
[data-testid="stSidebarHeader"] {{ height: 2.75rem; margin-bottom: 0; }}
.st-key-navigation button {{ padding: 0.5rem 0.75rem; }}
.st-key-navigation button > div {{ justify-content: flex-start; width: 100%; }}
.st-key-status :is(p, [data-testid="stAlertContainer"]) {{ font-size: 0.85rem; }}
.st-key-status [data-testid="stAlertContainer"] {{ padding: 0.6rem 0.75rem; }}
.st-key-navigation [data-testid="stBaseButton-tertiary"]:hover {{
    background: #1E3A8A;
    color: #FFFFFF;
}}
.st-key-navigation button:focus-visible {{ outline: 2px solid {COLORS["hero"]}; }}

/* Home page */
.st-key-hero {{
    background: {COLORS["hero"]};
    border-radius: 0.75rem;
    padding: 2rem 2.5rem;
}}
[class*="st-key-icon_"] {{
    background: {COLORS["icon_background"]};
    border-radius: 0.5rem;
    color: {COLORS["accent"]};
}}
[class*="st-key-icon_"] p {{ font-size: 1.5rem; line-height: 1; }}

/* Headings inside AI answers are smaller than the headings of the page */
[class*="st-key-answer_"] :is(h1, h2, h3) {{ font-size: 1.15rem; }}

/* Form controls: visible empty radio buttons and progress bar, darker active text */
[data-testid="stRadioOption"]:not(:has(input:checked)) > div > div:first-child {{
    background: {COLORS["card"]};
    box-shadow: inset 0 0 0 1.5px {COLORS["muted"]};
}}
[data-testid="stProgressBarTrack"] {{ background: {COLORS["border"]}; }}
[data-testid="stTab"][aria-selected="true"],
[data-variant="segmented_control"][aria-checked="true"] {{
    color: {COLORS["accent_hover"]};
}}

/* Quiz answers: one box for each option */
[class*="st-key-quiz_answer_"] [data-testid="stRadioGroup"] {{ width: 100%; }}
[class*="st-key-quiz_answer_"] [data-testid="stRadioGroup"] > div {{ width: 100%; }}
[class*="st-key-quiz_answer_"] [data-testid="stRadioOption"] {{
    border: 1px solid {COLORS["border"]};
    border-radius: 0.375rem;
    padding: 0.6rem 0.75rem;
    width: 100%;
}}
[class*="st-key-quiz_answer_"] [data-testid="stRadioOption"]:hover {{
    border-color: {COLORS["accent"]};
}}
[class*="st-key-quiz_answer_"] [data-testid="stRadioOption"]:has(input:checked) {{
    background: {COLORS["icon_background"]};
    border-color: {COLORS["accent"]};
}}

@media (max-width: 640px) {{
    [data-testid="stMainBlockContainer"] {{ padding-left: 1rem; padding-right: 1rem; }}
    .st-key-hero {{ padding: 1.5rem; }}
    .st-key-illustration {{ display: none; }}
}}
</style>
"""

# An original drawing for this project: three books, a bookmark, and a pencil.
BOOKS_IMAGE = f"""
<svg viewBox="0 0 280 180" xmlns="http://www.w3.org/2000/svg">
  <g stroke="{COLORS["heading"]}" stroke-width="2.5" stroke-linejoin="round"
     stroke-linecap="round">
    <rect x="30" y="132" width="200" height="32" rx="4" fill="{COLORS["accent"]}"/>
    <path d="M52 132v32M64 132v32" fill="none"/>
    <rect x="48" y="100" width="170" height="32" rx="4" fill="{COLORS["card"]}"/>
    <path d="M196 100v32M184 100v32M66 116h60" fill="none"/>
    <path d="M132 88C112 70 84 68 58 74V22c26-6 54-4 74 14z"
          fill="{COLORS["background"]}"/>
    <path d="M132 88c20-18 48-20 74-14V22c-26-6-54-4-74 14z"
          fill="{COLORS["card"]}"/>
    <path d="M74 38c14-2 28 0 40 8M74 54c14-2 28 0 40 8M150 46c12-8 26-10 40-8"
          fill="none"/>
    <path d="M168 21v34l8-7 8 7V19" fill="{COLORS["accent"]}"/>
    <path d="M244 164V78l8-16 8 16v86z" fill="{COLORS["icon_background"]}"/>
    <path d="M244 78h16M244 150h16" fill="none"/>
    <path d="M14 164h256" fill="none"/>
  </g>
</svg>
"""


def apply_styles():
    """Add the styles to the page. Called once in every run by app.py."""
    st.html(STYLES)


def card(name, **options):
    """Return a white box with a border. Each card on a page needs its own name."""
    return st.container(border=True, key=f"card_{name}", **options)


def show_label(name, text):
    """Show a small label, for example above a heading."""
    with st.container(key=f"label_{name}"):
        st.markdown(text)


def show_icon(page):
    """Show the icon of a page on a light blue square."""
    with st.container(
        border=False,
        key=f"icon_{page}",
        width=44,
        height=44,
        horizontal_alignment="center",
        vertical_alignment="center",
    ):
        st.markdown(PAGE_ICONS[page], width="content")


def show_header(page, description):
    """Show the label, title, and short description at the top of a study tool."""
    with st.container(gap="xsmall"):
        show_label("page", f"STUDY TOOL {list(PAGE_ICONS).index(page):02}")
        st.title(page)
        st.write(description)


def show_answer(name, text):
    """Show an AI answer as Markdown, in lines that are comfortable to read."""
    with st.container(key=f"answer_{name}"):
        st.markdown(text, width=760)


def show_empty_state(title, hint):
    """Tell the user what will appear here and how to start."""
    with st.container(border=True, horizontal_alignment="center"):
        st.markdown(f"**{title}**", text_alignment="center")
        st.caption(hint, text_alignment="center")


def show_footer():
    st.divider()
    st.caption(
        f"**{APP_NAME}** · University project for the Prompt Engineering course · "
        "AI answers can contain mistakes, so check important information."
    )
