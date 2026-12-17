"""StudyAI: start file with the page settings, navigation, and API status."""

import streamlit as st

from ai_service import get_model_name, is_api_key_configured
from design import APP_NAME, PAGE_ICONS, apply_styles, show_footer, show_label
from home_page import show_home
from lab_page import show_prompt_lab
from page_helpers import keep_inputs, open_page
from quiz_page import show_quiz_generator
from study_pages import show_summarizer, show_topic_explanation

# Each page name is linked to the function that draws its page.
PAGES = {
    "Home": show_home,
    "Topic Explanation": show_topic_explanation,
    "Smart Summarizer": show_summarizer,
    "Quiz Generator": show_quiz_generator,
    "Prompt Engineering Lab": show_prompt_lab,
}


def show_navigation(selected_page):
    """Show the sidebar menu. The button of the open page is highlighted."""
    with st.sidebar:
        st.title(APP_NAME, icon=":material/school:")
        with st.container(key="navigation", gap="xxsmall"):
            show_label("workspace", "WORKSPACE")
            for page in PAGES:
                st.button(
                    page,
                    icon=PAGE_ICONS[page],
                    type="primary" if page == selected_page else "tertiary",
                    on_click=open_page,
                    args=(page,),
                    key=f"nav_{page}",
                    width="stretch",
                )


def show_connection_status():
    """Show the Gemini status, based on the last real request in this session."""
    last_request_ok = st.session_state.get("last_request_ok")

    with st.sidebar.container(key="status", gap="xsmall"):
        st.divider()
        st.markdown("**Gemini API status**")
        if not is_api_key_configured():
            st.warning("API key not found. Add it to your .env file.")
        elif last_request_ok is None:
            st.info("Not tested yet. Use the test button on the Home page.")
        elif last_request_ok:
            st.success("Connected (last request succeeded)")
        else:
            st.error("The last Gemini request failed")
        st.caption(f"Model: {get_model_name()}")


def main():
    st.set_page_config(page_title=APP_NAME, page_icon=":material/school:", layout="wide")

    apply_styles()

    selected_page = st.session_state.setdefault("page", "Home")
    show_navigation(selected_page)

    keep_inputs()
    PAGES[selected_page]()
    show_footer()

    # Drawn after the page so that it includes the result of a request just made.
    show_connection_status()


if __name__ == "__main__":
    main()
