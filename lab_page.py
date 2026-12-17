"""The Prompt Engineering Lab page: prompt preview and technique comparison.

The last comparison is kept in st.session_state.lab_experiment until the next one.
"""

from datetime import datetime

import altair as alt  # Installed together with Streamlit.

import streamlit as st

from ai_service import get_model_name
from comparison_service import (
    FAILED,
    METHOD_NOTE,
    NOT_EXECUTED,
    RATING_CRITERIA,
    RATING_NOTE,
    SUCCESS,
    average_rating,
    build_prompts,
    build_report,
    build_table,
    measure,
    new_results,
    run_techniques,
)
from design import COLORS, card, show_answer, show_empty_state, show_header
from page_helpers import (
    LAB_RATING_PREFIX,
    MAX_NOTES_LENGTH,
    find_problem,
    show_prompt,
    show_request_button,
)
from prompts import (
    ANSWER_FEEDBACK,
    DIFFICULTIES,
    LANGUAGES,
    MAX_QUESTIONS,
    MIN_QUESTIONS,
    PROMPT_TECHNIQUES,
    QUIZ_GENERATION,
    SUMMARIZATION,
    SUMMARY_LENGTHS,
    TASKS,
)
from quiz_service import QuizError, option_text, parse_quiz

SIDE_BY_SIDE = "Side by side"
ONE_AT_A_TIME = "One at a time"

CHARTS = ["Response time (s)", "Prompt words", "Response words"]
# Each technique has the same color in every chart.
CHART_COLORS = dict(
    zip(PROMPT_TECHNIQUES, [COLORS["accent"], COLORS["sidebar"], COLORS["muted"]])
)

STATUS_BADGES = {
    SUCCESS: (":material/check_circle:", "green"),
    FAILED: (":material/error:", "red"),
    NOT_EXECUTED: (":material/pause_circle:", "gray"),
}


def show_prompt_lab():
    show_header(
        "Prompt Engineering Lab",
        "Give three prompting techniques the same task and compare what the AI returns.",
    )

    task, content, options = show_experiment_inputs()
    prompts = {}
    problem = find_problem(content, MAX_NOTES_LENGTH, "The study material is empty.")
    if not problem:
        try:
            prompts = build_prompts(task, content, options)
        except ValueError as error:
            problem = str(error)

    compare_tab, preview_tab = st.tabs(["Compare techniques", "Preview a prompt"])
    with compare_tab:
        show_comparison(task, content, options, prompts, problem)
    with preview_tab:
        show_prompt_preview(prompts, problem)


# --- Inputs -------------------------------------------------------------------


def show_experiment_inputs():
    """Show the shared settings. Return the task, the content, and the options."""
    with card("lab_form"):
        st.subheader("Experiment setup")
        columns = st.columns(3)
        task = columns[0].selectbox("Educational task", TASKS, key="lab_task")
        options = {
            "difficulty": columns[1].selectbox(
                "Difficulty", list(DIFFICULTIES), key="lab_difficulty"
            ),
            "language": columns[2].selectbox(
                "Response language", LANGUAGES, key="lab_language"
            ),
        }

        # These options are only needed for some tasks.
        if task == QUIZ_GENERATION:
            st.session_state.setdefault("lab_num_questions", 5)
            options["num_questions"] = st.number_input(
                "Number of questions",
                min_value=MIN_QUESTIONS,
                max_value=MAX_QUESTIONS,
                key="lab_num_questions",
            )
        if task == SUMMARIZATION:
            st.session_state.setdefault("lab_summary_length", "Medium")
            options["summary_length"] = st.selectbox(
                "Summary length", list(SUMMARY_LENGTHS), key="lab_summary_length"
            )

        content_label = "Study topic or lecture notes"
        if task == ANSWER_FEEDBACK:
            content_label = "Quiz questions (you can include the correct answers)"
        content = st.text_area(
            content_label,
            height=150,
            help=f"Up to {MAX_NOTES_LENGTH:,} characters.",
            key="lab_content",
        )
        if task == ANSWER_FEEDBACK:
            options["student_answers"] = st.text_area(
                "Student answers", key="lab_answers"
            )
    return task, content, options


# --- Tab: preview -------------------------------------------------------------


def show_prompt_preview(prompts, problem):
    """Show the exact prompt of one technique, without calling Gemini."""
    st.write("See the exact prompt each technique creates. Nothing is sent to Gemini.")
    technique = st.selectbox(
        "Prompting technique", list(PROMPT_TECHNIQUES), key="lab_technique"
    )
    st.caption(PROMPT_TECHNIQUES[technique])
    if problem:
        st.info(f"{problem} Enter the text, then press Ctrl+Enter to see the prompt.")
    else:
        st.code(prompts[technique], language=None, wrap_lines=True)


# --- Tab: comparison ----------------------------------------------------------


def show_comparison(task, content, options, prompts, problem):
    st.write(
        "The model, study material, and all settings are identical. Only the opening "
        "of the prompt depends on the technique."
    )

    def compare():
        forget_ratings()
        experiment = {
            "number": st.session_state.get("lab_experiment_count", 0) + 1,
            "created": datetime.now().strftime("%Y-%m-%d %H:%M"),
            "settings": describe_settings(task, options),
            "content": content.strip(),
            "num_questions": options.get("num_questions"),
            "results": new_results(prompts),
        }
        # Saved before the requests, so finished results can never get lost.
        st.session_state.lab_experiment_count = experiment["number"]
        st.session_state.lab_experiment = experiment
        run(experiment, list(PROMPT_TECHNIQUES))

    show_request_button(
        "lab_compare",
        "Compare All Three Techniques",
        compare,
        problem,
        message="Asking Gemini three times, one after another...",
    )
    st.caption(f"Model: {get_model_name()} | Uses three Gemini requests")

    experiment = st.session_state.get("lab_experiment")
    if experiment is None:
        show_empty_state(
            "Your comparison will appear here",
            "Enter a topic or notes above, then start the comparison.",
        )
        return

    results = experiment["results"]
    if {name: result["prompt"] for name, result in results.items()} != prompts:
        st.warning("This comparison was created with previous input or settings.")
    show_shared_settings(experiment)
    show_run_status(results)
    show_results(experiment)

    ratings = read_ratings(experiment)
    show_measurements(results, ratings)
    st.info(METHOD_NOTE)
    st.download_button(
        "Download Comparison Report",
        data=build_report(experiment, ratings).encode("utf-8"),
        file_name="comparison_report.md",
        mime="text/markdown",
        on_click="ignore",  # Downloading does not need to redraw the page.
        icon=":material/download:",
        key="lab_download",
    )


def run(experiment, techniques, retried=False):
    """Run techniques and tell the sidebar whether every request succeeded."""
    results = experiment["results"]
    run_techniques(results, techniques, retried)
    st.session_state.last_request_ok = all(
        results[technique]["status"] == SUCCESS for technique in techniques
    )


def describe_settings(task, options):
    """Return the shared settings as label -> value."""
    settings = {
        "Model": get_model_name(),
        "Task": task,
        "Difficulty": options["difficulty"],
        "Response language": options["language"],
    }
    if "num_questions" in options:
        settings["Number of questions"] = options["num_questions"]
    if "summary_length" in options:
        settings["Summary length"] = options["summary_length"]
    settings["Generation settings"] = "Gemini defaults"
    return settings


def show_shared_settings(experiment):
    with card("lab_settings"):
        st.markdown("**Shared experiment settings**")
        st.markdown(
            " | ".join(f"{k}: **{v}**" for k, v in experiment["settings"].items())
        )
        content = experiment["content"]
        st.text(f"Study material: {content[:200]}{'...' if len(content) > 200 else ''}")
        st.caption(f"Created: {experiment['created']}")


def show_run_status(results):
    """Explain which techniques failed or were not executed."""
    failed = [name for name, r in results.items() if r["status"] == FAILED]
    skipped = [name for name, r in results.items() if r["status"] == NOT_EXECUTED]
    if failed:
        st.error(f"Failed: {', '.join(failed)}. Successful results are kept.")
    if skipped:
        st.warning(
            f"Not executed: {', '.join(skipped)}. The comparison stopped early to "
            "avoid more requests. You can run each technique separately below."
        )


# --- Results of each technique ------------------------------------------------


def show_results(experiment):
    st.header("Results")
    st.session_state.setdefault("lab_view", SIDE_BY_SIDE)
    view = st.segmented_control(
        "Layout", [SIDE_BY_SIDE, ONE_AT_A_TIME], required=True, key="lab_view"
    )
    results = experiment["results"]
    places = st.columns(3) if view == SIDE_BY_SIDE else st.tabs(list(results))
    for place, technique in zip(places, results):
        with place, card(f"lab_{technique}"):
            show_technique_result(experiment, technique)


def show_technique_result(experiment, technique):
    result = experiment["results"][technique]
    st.subheader(technique)
    st.caption(PROMPT_TECHNIQUES[technique])
    icon, color = STATUS_BADGES[result["status"]]
    st.badge(result["status"], icon=icon, color=color)
    st.markdown(
        "\n".join(
            f"- {name}: **{'-' if value is None else f'{value:,}'}**"
            for name, value in measure(result).items()
        )
    )
    if result["retried"]:
        st.caption("Measured in a separate retry.")

    if result["status"] == SUCCESS:
        st.divider()
        show_response(technique, result["text"], experiment["num_questions"])
    else:
        if result["error"]:
            st.error(result["error"])
        show_retry_button(experiment, technique)

    show_prompt("View Exact Prompt", result["prompt"])
    if result["status"] == SUCCESS:
        show_rating_controls(experiment, technique)


def show_response(technique, text, num_questions):
    """Show a response. Quiz JSON is checked and shown as readable questions."""
    if num_questions is None:
        show_answer(technique, text)
        return
    try:
        questions = parse_quiz(text, num_questions)
    except QuizError as error:
        st.warning(f"Gemini answered, but the quiz is not usable: {error}")
        st.code(text, language=None, wrap_lines=True)
        return
    for number, question in enumerate(questions, start=1):
        st.markdown(f"**Question {number}**")
        st.markdown(question["question"])
        for index in range(len(question["options"])):
            st.markdown(option_text(question, index))
        correct = option_text(question, question["correct_answer_index"])
        st.markdown(f"**Correct answer:** {correct}")
        st.markdown(f"**Explanation:** {question['explanation']}")


def show_retry_button(experiment, technique):
    """Show a button that sends only this technique again."""
    failed = experiment["results"][technique]["status"] == FAILED
    show_request_button(
        # The number keeps a late click from starting a request in a newer comparison.
        f"lab_retry_{experiment['number']}_{technique}",
        f"{'Retry' if failed else 'Run'} {technique}",
        lambda: run(experiment, [technique], retried=True),
        button_type="secondary",
    )


# --- User ratings -------------------------------------------------------------


def rating_key(experiment, technique, criterion):
    return f"{LAB_RATING_PREFIX}{experiment['number']}_{technique}_{criterion}"


def show_rating_controls(experiment, technique):
    st.divider()
    st.markdown("**Your evaluation** (optional)")
    st.caption("1 = poor, 5 = excellent. Click a number again to remove it.")
    for criterion in RATING_CRITERIA:
        st.segmented_control(
            criterion,
            [1, 2, 3, 4, 5],
            key=rating_key(experiment, technique, criterion),
        )
    average = average_rating(read_ratings(experiment)[technique])
    st.markdown(f"Your average: **{'not rated' if average is None else average}**")


def read_ratings(experiment):
    """Return technique -> criterion -> rating. Missing ratings are None."""
    return {
        technique: {
            criterion: st.session_state.get(rating_key(experiment, technique, criterion))
            for criterion in RATING_CRITERIA
        }
        for technique in experiment["results"]
    }


def forget_ratings():
    """Remove the ratings of the previous comparison."""
    for key in list(st.session_state):
        if str(key).startswith(LAB_RATING_PREFIX):
            del st.session_state[key]


# --- Table and charts ---------------------------------------------------------


def show_measurements(results, ratings):
    st.header("Measurements")
    table = build_table(results, ratings)
    st.dataframe(table, hide_index=True, width="stretch")
    st.caption(f"Response time covers the whole request. {RATING_NOTE}")

    # Three charts, because the values have different units and sizes.
    for column, name in zip(st.columns(len(CHARTS)), CHARTS):
        rows = [row for row in table if row[name] is not None]
        with column, card(f"chart_{name}"):
            st.markdown(f"**{name}**")
            if rows:
                st.altair_chart(make_chart(rows, name), height=180)
            else:
                st.caption("No measurements yet.")


def make_chart(rows, name):
    """Return a horizontal bar chart. Each technique keeps its color and position."""
    techniques = list(PROMPT_TECHNIQUES)
    return (
        alt.Chart(alt.Data(values=rows))
        .mark_bar(cornerRadiusEnd=4)
        .encode(
            x=alt.X(f"{name}:Q", title=None),
            y=alt.Y("Technique:N", sort=techniques, title=None),
            color=alt.Color(
                "Technique:N",
                scale=alt.Scale(domain=techniques, range=list(CHART_COLORS.values())),
                legend=None,
            ),
            tooltip=["Technique:N", f"{name}:Q"],
        )
    )
