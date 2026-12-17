"""Tests for quiz_service.py: parsing, validation, and scoring."""

import json
import unittest

from quiz_service import (
    QuizError,
    calculate_score,
    describe_answers,
    describe_questions,
    describe_score,
    find_unanswered,
    parse_quiz,
)


def make_question(number=1, **changes):
    """Return a valid question. The correct option is always B."""
    question = {
        "question": f"Soru {number}: ğüşİöç?",
        "options": [f"Option {number}{letter}" for letter in "abcd"],
        "correct_answer_index": 1,
        "explanation": f"Because of reason {number}.",
    }
    question.update(changes)
    return question


def make_quiz_json(count=3):
    questions = [make_question(number) for number in range(1, count + 1)]
    return json.dumps({"questions": questions}, ensure_ascii=False)


class ParseQuizTest(unittest.TestCase):
    def test_plain_and_fenced_json(self):
        plain = make_quiz_json()
        expected = json.loads(plain)["questions"]
        for text in [
            plain,
            f"\n{plain}\n",
            f"```json\n{plain}\n```",
            f"```JSON\n{plain}\n```\n",
            f"```\n{plain}\n```",
        ]:
            with self.subTest(text=text[:10]):
                self.assertEqual(parse_quiz(text, 3), expected)

    def test_code_fence_inside_a_question_is_kept(self):
        question = make_question(question="What does this print?\n```\nprint(1)\n```")
        text = "```json\n" + json.dumps({"questions": [question]}) + "\n```"
        self.assertEqual(parse_quiz(text, 1), [question])

    def test_malformed_responses(self):
        for text, message in [
            ("", "not valid JSON"),
            ("Here is your quiz!", "not valid JSON"),
            (make_quiz_json()[:-20], "not valid JSON"),
            ("[]", "list of questions"),
            ("{}", "list of questions"),
            ('{"questions": "none"}', "list of questions"),
        ]:
            with self.subTest(text=text), self.assertRaisesRegex(QuizError, message):
                parse_quiz(text, 3)

    def test_question_count(self):
        for count in [0, 2, 4]:
            with self.subTest(count=count):
                with self.assertRaisesRegex(QuizError, "instead of 3"):
                    parse_quiz(make_quiz_json(count), 3)

    def test_invalid_questions(self):
        for changes, message in [
            ({"question": " "}, "no question text"),
            ({"question": None}, "no question text"),
            ({"explanation": ""}, "no explanation text"),
            ({"options": ["a", "b", "c"]}, "exactly four options"),
            ({"options": ["a", "b", "c", "d", "e"]}, "exactly four options"),
            ({"options": "abcd"}, "exactly four options"),
            ({"options": ["a", "b", "c", ""]}, "empty or invalid option"),
            ({"options": ["a", "b", "c", 4]}, "empty or invalid option"),
            ({"options": ["a", "b", "c", "a "]}, "repeated options"),
            ({"correct_answer_index": -1}, "invalid correct answer index"),
            ({"correct_answer_index": 4}, "invalid correct answer index"),
            ({"correct_answer_index": "1"}, "invalid correct answer index"),
            ({"correct_answer_index": 1.0}, "invalid correct answer index"),
            ({"correct_answer_index": True}, "invalid correct answer index"),
            ({"correct_answer_index": None}, "invalid correct answer index"),
        ]:
            with self.subTest(changes=changes):
                questions = [make_question(1), make_question(2, **changes)]
                with self.assertRaisesRegex(QuizError, f"Question 2 .*{message}"):
                    parse_quiz(json.dumps({"questions": questions}), 2)

    def test_missing_values_and_wrong_question_type(self):
        for key in make_question():
            with self.subTest(missing=key), self.assertRaises(QuizError):
                question = make_question()
                del question[key]
                parse_quiz(json.dumps({"questions": [question]}), 1)
        with self.assertRaisesRegex(QuizError, "wrong format"):
            parse_quiz('{"questions": ["text"]}', 1)


class ScoreTest(unittest.TestCase):
    def setUp(self):
        self.questions = [make_question(number) for number in [1, 2, 3]]

    def test_score(self):
        for answers, correct, percentage in [
            ([1, 1, 1], 3, 100),
            ([1, 0, 1], 2, 67),
            ([0, 2, 1], 1, 33),
            ([0, 2, 3], 0, 0),
        ]:
            with self.subTest(answers=answers):
                score = calculate_score(self.questions, answers)
                self.assertEqual(score["correct"], correct)
                self.assertEqual(score["incorrect"], 3 - correct)
                self.assertEqual(score["percentage"], percentage)

    def test_unanswered_questions(self):
        # 0 is a valid answer (option A) and must not count as unanswered.
        self.assertEqual(find_unanswered([0, None, 2, None]), [2, 4])
        for answers in [[1, None, 1], [1, 1]]:
            with self.subTest(answers=answers), self.assertRaises(ValueError):
                calculate_score(self.questions, answers)

    def test_descriptions_for_feedback(self):
        questions_text = describe_questions(self.questions)
        self.assertEqual(questions_text.count("Correct answer: B) Option"), 3)
        self.assertIn("2. Soru 2: ğüşİöç?\nA) Option 2a\nB) Option 2b", questions_text)
        self.assertEqual(
            describe_answers(self.questions, [1, 0, 1]),
            "1. B) Option 1b (correct)\n2. A) Option 2a (incorrect)\n"
            "3. B) Option 3b (correct)",
        )
        score = calculate_score(self.questions, [1, 0, 1])
        self.assertEqual(describe_score(score), "2 / 3 correct (67%)")


if __name__ == "__main__":
    unittest.main()
