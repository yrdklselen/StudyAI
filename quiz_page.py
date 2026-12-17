"""The Quiz Generator page.

The page has three views, and st.session_state.quiz decides which one is shown:

1. Setup: there is no quiz yet.
2. Questions: there is a quiz, but quiz["answers"] is None.
3. Results: the answers were submitted and saved in quiz["answers"].
"""

import logging

import streamlit as st

from design import card, show_empty_state, show_header
from page_helpers import (
    MAX_NOTES_LENGTH,
    QUIZ_ANSWER_PREFIX,
    find_problem,
    request_text,
    show_prompt,
    show_request_button,
    show_result,
    show_settings,
)
from prompts import ANSWER_FEEDBACK, QUIZ_GENERATION, build_prompt
from quiz_service import (
    QuizError,
    calculate_score,
    describe_answers,
    describe_questions,
    describe_score,
    find_unanswered,
    option_text,
    parse_quiz,
)

QUESTION_COUNTS = [3, 5, 10, 15]

logger = logging.getLogger(__name__)


def show_quiz_generator():
    show_header(
        "Quiz Generator",
        "Create a multiple-choice quiz, test yourself, and get AI feedback.",
    )
    quiz = st.session_state.get("quiz")
    if quiz is None:
        show_setup()
        return

    st.caption(f"Created with: {' | '.join(quiz['settings'].values())}")
    if quiz["answers"] is None:
        show_questions(quiz)
    else:
        show_results(quiz)


# --- View 1: setup ------------------------------------------------------------


def show_setup():
    with card("quiz_form"):
        content = st.text_area(
            "Study topic or lecture notes",
            height=200,
            help=f"Up to {MAX_NOTES_LENGTH:,} characters.",
            key="quiz_content",
        )
        st.session_state.setdefault("quiz_num_questions", 5)
        num_questions = st.radio(
            "Number of questions",
            QUESTION_COUNTS,
            horizontal=True,
            key="quiz_num_questions",
        )
        settings = show_settings("quiz")

    def generate_quiz():
        prompt = build_prompt(
            QUIZ_GENERATION, content=content, num_questions=num_questions, **settings
        )
        answer = request_text(prompt)
        try:
            questions = parse_quiz(answer, num_questions)
        except QuizError as error:
            logger.warning("Unusable quiz: %s", error)
            raise QuizError(f"{error} No quiz was created. Please try again.") from error

        st.session_state.quiz = {
            "questions": questions,
            "prompt": prompt,
            "settings": settings,
            "answers": None,
            "attempt": next_attempt(),
            "feedback": None,
        }

    show_request_button(
        "quiz",
        "Generate Quiz",
        generate_quiz,
        problem=find_problem(
            content, MAX_NOTES_LENGTH, "Please enter a study topic or lecture notes."
        ),
    )
    show_empty_state(
        "Your quiz will appear here",
        "Fill in the form above, then click Generate Quiz.",
    )


def next_attempt():
    """Return a new number for the answer keys, so they start without a value."""
    st.session_state.quiz_attempts = st.session_state.get("quiz_attempts", 0) + 1
    return st.session_state.quiz_attempts


# --- View 2: questions --------------------------------------------------------


def show_questions(quiz):
    questions = quiz["questions"]
    keys = [
        f"{QUIZ_ANSWER_PREFIX}{quiz['attempt']}_{number}"
        for number in range(1, len(questions) + 1)
    ]
    answers = [st.session_state.get(key) for key in keys]

    answered = len(questions) - len(find_unanswered(answers))
    st.progress(
        answered / len(questions),
        text=f"Answered {answered} of {len(questions)} questions",
    )

    for number, (question, key) in enumerate(zip(questions, keys), start=1):
        with card(f"question_{number}"):
            st.markdown(f"**Question {number}**")
            st.markdown(question["question"])
            st.radio(
                f"Answer to question {number}",
                range(len(question["options"])),
                index=None,  # No answer is selected at first.
                format_func=lambda index, question=question: option_text(question, index),
                key=key,
                label_visibility="collapsed",
                width="stretch",
            )

    left, right = st.columns(2)
    if left.button("Submit Quiz", type="primary", key="quiz_submit", width="stretch"):
        unanswered = find_unanswered(answers)
        if unanswered:
            numbers = ", ".join(str(number) for number in unanswered)
            st.error(f"Please answer every question. Not answered yet: {numbers}.")
        else:
            quiz["answers"] = answers
            st.rerun()
    show_new_quiz_button(right)


def show_new_quiz_button(column):
    """Show a button that returns to the setup, where the last input is kept."""
    column.button(
        "Generate New Quiz",
        on_click=start_new_quiz,
        key="quiz_new",
        width="stretch",
        help="Closes this quiz and returns to the quiz settings.",
    )


def start_new_quiz():
    st.session_state.quiz = None
    forget_answers()


def retake_quiz():
    """Ask the same questions again, without the old answers and feedback."""
    quiz = st.session_state.quiz
    quiz["answers"] = None
    quiz["feedback"] = None
    quiz["attempt"] = next_attempt()
    forget_answers()


def forget_answers():
    """Remove the selected answers from session state."""
    for key in list(st.session_state):
        if str(key).startswith(QUIZ_ANSWER_PREFIX):
            del st.session_state[key]


# --- View 3: results ----------------------------------------------------------


def show_results(quiz):
    questions = quiz["questions"]
    answers = quiz["answers"]
    score = calculate_score(questions, answers)

    st.subheader("Your result")
    columns = card("score").columns(3)
    columns[0].metric("Score", f"{score['percentage']}%")
    columns[1].metric("Correct answers", score["correct"])
    columns[2].metric("Incorrect answers", score["incorrect"])

    left, right = st.columns(2)
    left.button("Retake Quiz", on_click=retake_quiz, key="quiz_retake", width="stretch")
    show_new_quiz_button(right)

    st.subheader("Answer review")
    for number, (question, answer) in enumerate(zip(questions, answers), start=1):
        show_review(number, question, answer)
    show_prompt("View Quiz Generation Prompt", quiz["prompt"])

    st.subheader("Personalized AI feedback")
    show_feedback(quiz, score)


def show_review(number, question, answer):
    """Show the student's answer, the correct answer, and the explanation."""
    correct_index = question["correct_answer_index"]
    with card(f"review_{number}"):
        if answer == correct_index:
            st.markdown(f"**Question {number}** :green-badge[Correct]")
        else:
            st.markdown(f"**Question {number}** :red-badge[Incorrect]")
        st.markdown(question["question"])
        st.markdown(f"**Your answer:** {option_text(question, answer)}")
        st.markdown(f"**Correct answer:** {option_text(question, correct_index)}")
        st.markdown(f"**Explanation:** {question['explanation']}")


def show_feedback(quiz, score):
    """Show the AI feedback, or the button that requests it."""
    feedback = quiz["feedback"]
    if feedback:
        show_result(
            "quiz_feedback",
            feedback["text"],
            feedback["prompt"],
            download_label="Download Feedback",
            download_name="feedback.txt",
            prompt_label="View Feedback Prompt",
        )
        return

    def generate_feedback():
        # The settings of the quiz are used, including its prompting technique.
        prompt = build_prompt(
            ANSWER_FEEDBACK,
            content=describe_questions(quiz["questions"]),
            student_answers=describe_answers(quiz["questions"], quiz["answers"]),
            score=describe_score(score),
            **quiz["settings"],
        )
        quiz["feedback"] = {"text": request_text(prompt), "prompt": prompt}

    st.write("Get your strengths, topics to improve, and a short revision plan.")
    show_request_button("quiz_feedback", "Generate AI Feedback", generate_feedback)
