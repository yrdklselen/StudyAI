"""Inputs, request buttons, and results shared by several pages."""

import streamlit as st

import ai_service
from design import card, show_answer
from prompts import DIFFICULTIES, LANGUAGES, PROMPT_TECHNIQUES
from quiz_service import QuizError

MAX_TOPIC_LENGTH = 500
MAX_NOTES_LENGTH = 50_000

# Streamlit forgets the values of widgets when another page is opened.
INPUT_KEYS = [
    "topic_content",
    "topic_technique",
    "topic_difficulty",
    "topic_language",
    "summary_source",
    "summary_content",
    "summary_length",
    "summary_technique",
    "summary_difficulty",
    "summary_language",
    "quiz_content",
    "quiz_num_questions",
    "quiz_technique",
    "quiz_difficulty",
    "quiz_language",
    "lab_task",
    "lab_technique",
    "lab_difficulty",
    "lab_language",
    "lab_num_questions",
    "lab_summary_length",
    "lab_content",
    "lab_answers",
    "lab_view",
]

# The keys of the quiz answers and the lab ratings start with these texts.
QUIZ_ANSWER_PREFIX = "quiz_answer_"
LAB_RATING_PREFIX = "lab_rating_"


def open_page(page):
    """Open another page. Used by the sidebar menu and the buttons on the Home page."""
    st.session_state.page = page


def keep_inputs():
    """Keep the input values when the user opens another page."""
    for key in list(st.session_state):
        if key in INPUT_KEYS or str(key).startswith(
            (QUIZ_ANSWER_PREFIX, LAB_RATING_PREFIX)
        ):
            st.session_state[key] = st.session_state[key]


# --- Inputs -------------------------------------------------------------------


def show_settings(key):
    """Show the settings used by all pages and return them for build_prompt()."""
    columns = st.columns(3)
    difficulty = columns[0].selectbox(
        "Difficulty", list(DIFFICULTIES), key=f"{key}_difficulty"
    )
    language = columns[1].selectbox(
        "Response language", LANGUAGES, key=f"{key}_language"
    )
    technique = columns[2].selectbox(
        "Prompting technique", list(PROMPT_TECHNIQUES), key=f"{key}_technique"
    )
    st.caption(f"**{technique}:** {PROMPT_TECHNIQUES[technique]}")
    return {"technique": technique, "difficulty": difficulty, "language": language}


def find_problem(text, max_length, empty_message):
    """Return a message if the text cannot be used, or an empty string."""
    if not text.strip():
        return empty_message
    if len(text) > max_length:
        return (
            f"The text is too long: {len(text):,} characters. "
            f"The limit is {max_length:,}."
        )
    return ""


# --- Requests -----------------------------------------------------------------


def show_request_button(
    key,
    label,
    action,
    problem="",
    message="Waiting for Gemini...",
    button_type="primary",
):
    """Show a button that runs action() once for each click.

    action: a function that calls Gemini and saves the result in session state.
    problem: an error text that is shown instead of running the action.
    message: the text next to the loading spinner.
    """
    generating_key = f"{key}_generating"
    error_key = f"{key}_error"

    # The button is disabled during a request, so a double click sends only one.
    generating = st.session_state.get(generating_key, False)
    st.button(
        label,
        type=button_type,
        disabled=generating,
        on_click=start_generating,
        args=(generating_key,),
        key=f"{key}_button",
    )

    if generating:
        try:
            if problem:
                st.session_state[error_key] = problem
            else:
                with st.spinner(message):
                    action()
        except (ai_service.AIServiceError, QuizError) as error:
            st.session_state[error_key] = str(error)
        finally:
            st.session_state[generating_key] = False
        st.rerun()  # Draw the page again with the button enabled.

    # pop() removes the message, so it disappears after the next interaction.
    error_message = st.session_state.pop(error_key, "")
    if error_message:
        st.error(error_message)


def start_generating(generating_key):
    """Remember the click. Streamlit runs this before it redraws the page."""
    st.session_state[generating_key] = True


def request_text(prompt):
    """Call Gemini and remember for the sidebar whether the request succeeded."""
    st.session_state.last_request_ok = False
    text = ai_service.generate_response(prompt)
    st.session_state.last_request_ok = True
    return text


# --- Results ------------------------------------------------------------------


def show_result(
    key, text, prompt, download_label, download_name, prompt_label="View Generated Prompt"
):
    """Show a generated text with its download button and prompt."""
    with card(f"{key}_result"):
        show_answer(key, text)

    st.download_button(
        download_label,
        data=text.encode("utf-8"),
        file_name=download_name,
        mime="text/plain",
        on_click="ignore",  # Downloading does not need to redraw the page.
        icon=":material/download:",
        key=f"{key}_download",
    )
    show_prompt(prompt_label, prompt)


def show_prompt(label, prompt):
    """Show an exact prompt in a section that is closed at first."""
    with st.expander(label):
        st.code(prompt, language=None, wrap_lines=True)
