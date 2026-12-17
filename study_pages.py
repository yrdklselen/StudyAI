"""The Topic Explanation and Smart Summarizer pages.

Both pages collect the user's input and settings, then call show_generator(),
which sends the prompt to Gemini and shows the result.
"""

import streamlit as st

from design import card, show_empty_state, show_header
from file_reader import MAX_FILE_SIZE_MB, FileReadError, extract_text
from page_helpers import (
    MAX_NOTES_LENGTH,
    MAX_TOPIC_LENGTH,
    find_problem,
    request_text,
    show_request_button,
    show_result,
    show_settings,
)
from prompts import SUMMARIZATION, SUMMARY_LENGTHS, TOPIC_EXPLANATION, build_prompt

ENTER_TEXT = "Enter text"
UPLOAD_FILE = "Upload a file"

# --- Pages --------------------------------------------------------------------


def show_topic_explanation():
    show_header(
        "Topic Explanation",
        "Enter a topic and receive a clear, student-friendly explanation.",
    )

    with card("topic_form"):
        topic = st.text_area(
            "Study topic",
            height=100,
            placeholder="Example: How does photosynthesis work?",
            help=f"Up to {MAX_TOPIC_LENGTH:,} characters.",
            key="topic_content",
        )
        settings = show_settings("topic")

    show_generator(
        "topic",
        TOPIC_EXPLANATION,
        topic,
        settings,
        problem=find_problem(topic, MAX_TOPIC_LENGTH, "Please enter a study topic."),
        source="Entered topic",
        button_label="Generate Explanation",
        download_label="Download Explanation",
        download_name="explanation.txt",
    )


def show_summarizer():
    show_header("Smart Summarizer", "Turn your lecture notes into a clear summary.")

    with card("summary_form"):
        notes, source, problem = show_notes_input()
        st.session_state.setdefault("summary_length", "Medium")
        length = st.radio(
            "Summary length", list(SUMMARY_LENGTHS), horizontal=True, key="summary_length"
        )
        settings = show_settings("summary")
        settings["summary_length"] = length

    show_generator(
        "summary",
        SUMMARIZATION,
        notes,
        settings,
        problem=problem,
        source=source,
        button_label="Generate Summary",
        download_label="Download Summary",
        download_name="summary.txt",
    )


# --- Inputs -------------------------------------------------------------------


def show_notes_input():
    """Show one input method. Return the notes, their source, and any problem."""
    method = st.radio(
        "Notes source", [ENTER_TEXT, UPLOAD_FILE], horizontal=True, key="summary_source"
    )

    if method == ENTER_TEXT:
        notes = st.text_area(
            "Lecture notes",
            height=250,
            help=f"Up to {MAX_NOTES_LENGTH:,} characters.",
            key="summary_content",
        )
        st.caption("The summary will use only the text entered above.")
        problem = find_problem(
            notes, MAX_NOTES_LENGTH, "Please enter your lecture notes."
        )
        return notes, "Entered text", problem

    uploaded_file = st.file_uploader(
        "Lecture notes file (PDF or TXT)",
        type=["pdf", "txt"],
        max_upload_size=MAX_FILE_SIZE_MB,
        help="Scanned PDFs are not supported.",
        key="summary_file",
    )
    st.caption("The summary will use only the uploaded file, not any entered text.")
    if uploaded_file is None:
        return "", "", "Please upload a PDF or TXT file."

    try:
        notes, pages_without_text = read_file(uploaded_file.name, uploaded_file.getvalue())
    except FileReadError as error:
        st.error(str(error))
        return "", "", "Please upload a different file."

    st.info(f"Using `{uploaded_file.name}` ({len(notes):,} characters of text).")
    source = uploaded_file.name
    if pages_without_text:
        page_numbers = ", ".join(str(number) for number in pages_without_text)
        st.warning(
            f"No text was found on these pages: {page_numbers}. They may be scanned "
            "or blank, and their content will be missing from the summary."
        )
        source += f" (no text on pages: {page_numbers})"
    with st.expander("Preview Extracted Text"):
        st.text(notes[:2000] + ("..." if len(notes) > 2000 else ""))
    problem = find_problem(notes, MAX_NOTES_LENGTH, "The file contains no text.")
    return notes, source, problem


@st.cache_data(max_entries=5, show_spinner="Reading the file...")
def read_file(file_name, data):
    """Read the file once, instead of every time a setting changes."""
    return extract_text(file_name, data)


# --- Generating and showing results -------------------------------------------


def show_generator(
    key,
    task,
    content,
    settings,
    *,
    problem,
    source,
    button_label,
    download_label,
    download_name,
):
    """Show the generate button and the last result.

    Gemini is called only after a click on the button. The result stays in
    session state, so changing a setting or downloading never repeats a request.
    """
    prompt = "" if problem else build_prompt(task, content=content, **settings)
    result_key = f"{key}_result"

    def generate():
        # Saved at once, so a click during the request cannot lose the result.
        st.session_state[result_key] = {
            "text": request_text(prompt),
            "prompt": prompt,
            "details": " | ".join([source, *settings.values()]),
        }

    show_request_button(key, button_label, generate, problem)

    result = st.session_state.get(result_key)
    if result is None:
        show_empty_state(
            "Your result will appear here",
            f"Fill in the form above, then click {button_label}.",
        )
    else:
        if result["prompt"] != prompt:
            st.warning(
                "This result was created with previous input or settings. "
                f"Click **{button_label}** to update it."
            )
        st.caption(f"Created with: {result['details']}")
        show_result(key, result["text"], result["prompt"], download_label, download_name)
