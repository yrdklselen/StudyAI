"""Quiz parsing, validation, and scoring. This file does not call Gemini.

A question is a dictionary with the keys "question", "options" (four texts),
"correct_answer_index" (0 to 3), and "explanation". Student answers are a list
with one option index per question, or None for an unanswered question.
"""

import json
import re

OPTION_LETTERS = "ABCD"


class QuizError(Exception):
    """An unusable quiz, with a message that is safe to show to the user."""


# --- Parsing and validation ---------------------------------------------------


def parse_quiz(text, expected_count):
    """Turn Gemini's JSON answer into a list of checked questions.

    Raises QuizError if anything is missing or wrong. Nothing is guessed or
    repaired, so the student never sees an invented question or answer.
    """
    try:
        data = json.loads(remove_code_fence(text))
    except ValueError as error:
        raise QuizError("The AI answer is not valid JSON.") from error

    questions = data.get("questions") if isinstance(data, dict) else None
    if not isinstance(questions, list):
        raise QuizError("The AI answer does not contain a list of questions.")
    if len(questions) != expected_count:
        raise QuizError(
            f"The quiz has {len(questions)} question(s) instead of {expected_count}."
        )
    return [
        check_question(question, number)
        for number, question in enumerate(questions, start=1)
    ]


def remove_code_fence(text):
    """Return the JSON inside a Markdown code fence, or the text if there is none."""
    match = re.fullmatch(
        r"```(?:json)?\s*(.*?)\s*```", text.strip(), re.DOTALL | re.IGNORECASE
    )
    return match.group(1) if match else text


def check_question(data, number):
    """Return a clean copy of one question, or raise QuizError."""
    if not isinstance(data, dict):
        raise QuizError(f"Question {number} has the wrong format.")

    for key in ["question", "explanation"]:
        if not is_filled_text(data.get(key)):
            raise QuizError(f"Question {number} has no {key} text.")

    options = data.get("options")
    if not isinstance(options, list) or len(options) != len(OPTION_LETTERS):
        raise QuizError(f"Question {number} does not have exactly four options.")
    if not all(is_filled_text(option) for option in options):
        raise QuizError(f"Question {number} has an empty or invalid option.")
    options = [option.strip() for option in options]
    if len(set(options)) != len(options):
        raise QuizError(f"Question {number} has repeated options.")

    index = data.get("correct_answer_index")
    # type() is used because isinstance(True, int) is also true in Python.
    if type(index) is not int or not 0 <= index < len(options):
        raise QuizError(f"Question {number} has an invalid correct answer index.")

    return {
        "question": data["question"].strip(),
        "options": options,
        "correct_answer_index": index,
        "explanation": data["explanation"].strip(),
    }


def is_filled_text(value):
    """Return True if the value is a text with at least one visible character."""
    return isinstance(value, str) and bool(value.strip())


# --- Answers and score --------------------------------------------------------


def find_unanswered(answers):
    """Return the numbers of the questions without an answer."""
    return [number for number, answer in enumerate(answers, start=1) if answer is None]


def calculate_score(questions, answers):
    """Return the number of correct and incorrect answers and the percentage."""
    if len(answers) != len(questions) or find_unanswered(answers):
        raise ValueError("Every question must be answered before scoring.")

    correct = sum(
        answer == question["correct_answer_index"]
        for question, answer in zip(questions, answers)
    )
    total = len(questions)
    return {
        "correct": correct,
        "incorrect": total - correct,
        "total": total,
        "percentage": round(100 * correct / total),
    }


# --- Text versions, used on the page and in the feedback prompt ---------------


def option_text(question, index):
    """Return an option with its letter, such as "B) Carbon dioxide"."""
    return f"{OPTION_LETTERS[index]}) {question['options'][index]}"


def describe_questions(questions):
    """Return the questions, options, correct answers, and explanations as text."""
    parts = []
    for number, question in enumerate(questions, start=1):
        options = "\n".join(option_text(question, index) for index in range(4))
        correct_option = option_text(question, question["correct_answer_index"])
        parts.append(
            f"{number}. {question['question']}\n{options}\n"
            f"Correct answer: {correct_option}\n"
            f"Explanation: {question['explanation']}"
        )
    return "\n\n".join(parts)


def describe_answers(questions, answers):
    """Return the student's answers as text, each marked correct or incorrect."""
    lines = []
    for number, (question, answer) in enumerate(zip(questions, answers), start=1):
        is_correct = answer == question["correct_answer_index"]
        result = "correct" if is_correct else "incorrect"
        lines.append(f"{number}. {option_text(question, answer)} ({result})")
    return "\n".join(lines)


def describe_score(score):
    """Return the score as text, such as "2 / 3 correct (67%)"."""
    return f"{score['correct']} / {score['total']} correct ({score['percentage']}%)"
