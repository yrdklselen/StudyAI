"""Tests for the Quiz Generator page.

Gemini is replaced with a mock, so these tests never send a real request.
"""

import unittest

from ai_service import AIServiceError
from page_helpers import MAX_NOTES_LENGTH
from prompts import ANSWER_FEEDBACK, PROMPT_TECHNIQUES, QUIZ_GENERATION, build_prompt
from quiz_service import describe_questions
from test_quiz_service import make_question, make_quiz_json
from test_study_pages import PageTestCase

FEEDBACK = "## Strengths\nMocked feedback"


class QuizPageTest(PageTestCase):
    page = "Quiz Generator"

    def generate_quiz(self, count=3):
        self.generate_response.return_value = make_quiz_json(count)
        self.app.text_area(key="quiz_content").set_value("Cells")
        self.app.radio(key="quiz_num_questions").set_value(count).run()
        self.click("quiz_button")

    def answer_radios(self):
        return [r for r in self.app.main.radio if r.key.startswith("quiz_answer_")]

    def answer(self, *indexes):
        """Select one option per question. None leaves a question unanswered."""
        for number, index in enumerate(indexes):
            if index is not None:
                self.answer_radios()[number].set_value(index).run()

    def finish_quiz(self, *indexes):
        self.generate_quiz(len(indexes))
        self.answer(*indexes)
        self.click("quiz_submit")

    def page_text(self):
        """Return all visible text on the page, including prompts and options."""
        texts = self.shown_text() + [code.value for code in self.app.main.code]
        texts += [caption.value for caption in self.app.main.caption]
        texts += [option for radio in self.app.main.radio for option in radio.options]
        return "\n".join(texts)

    def metrics(self):
        return [metric.value for metric in self.app.main.metric]

    def button_keys(self):
        return [button.key for button in self.app.main.button]

    # --- Generating a quiz ---

    def test_invalid_input_does_not_call_gemini(self):
        for content, message in [
            ("  ", "enter a study topic or lecture notes"),
            ("a" * (MAX_NOTES_LENGTH + 1), "too long"),
        ]:
            with self.subTest(message=message):
                self.app.text_area(key="quiz_content").set_value(content).run()
                self.click("quiz_button")
                self.assertIn(message, self.errors()[0])
        self.generate_response.assert_not_called()

    def test_exact_prompt_for_every_technique_and_count(self):
        self.assertEqual(
            self.app.radio(key="quiz_num_questions").options, ["3", "5", "10", "15"]
        )
        for technique, count in zip(PROMPT_TECHNIQUES, [5, 10, 15]):
            with self.subTest(technique=technique, count=count):
                self.app.selectbox(key="quiz_technique").set_value(technique)
                self.app.selectbox(key="quiz_difficulty").set_value("Advanced")
                self.app.selectbox(key="quiz_language").set_value("Turkish")
                self.generate_quiz(count)
                self.generate_response.assert_called_with(
                    build_prompt(
                        QUIZ_GENERATION,
                        technique,
                        "Cells",
                        difficulty="Advanced",
                        language="Turkish",
                        num_questions=count,
                    )
                )
                self.assertEqual(len(self.answer_radios()), count)
                self.click("quiz_new")

    def test_unusable_quiz_is_rejected(self):
        self.generate_quiz()
        self.click("quiz_new")
        for answer in ["Sorry, no quiz.", make_quiz_json(2)]:
            with self.subTest(answer=answer[:20]):
                self.generate_response.return_value = answer
                with self.assertLogs("quiz_page", "WARNING"):
                    self.click("quiz_button")
                self.assertIn("No quiz was created", self.errors()[0])
                self.assertFalse(self.answer_radios())

    def test_api_error_during_generation(self):
        self.generate_response.side_effect = AIServiceError("No connection.")
        self.generate_quiz()
        self.assertEqual(self.errors(), ["No connection."])
        self.assertFalse(self.app.button(key="quiz_button").disabled)

    # --- Answering ---

    def test_nothing_is_selected_or_revealed_before_submission(self):
        self.generate_quiz()
        self.assertEqual([r.value for r in self.answer_radios()], [None] * 3)
        self.answer(0, 0)
        text = self.page_text()
        for secret in ["Correct", "Explanation", "Because of reason", "Incorrect"]:
            self.assertNotIn(secret, text)
        self.assertFalse(self.app.main.expander)

    def test_all_questions_must_be_answered(self):
        self.generate_quiz()
        self.answer(1, None, None)
        progress = self.app.main.get("progress")[0].proto
        self.assertEqual(progress.text, "Answered 1 of 3 questions")
        self.assertEqual(progress.value, 33)
        self.click("quiz_submit")
        self.assertIn("Not answered yet: 2, 3.", self.errors()[0])
        self.assertFalse(self.metrics())

    def test_answers_are_kept_on_other_pages(self):
        self.generate_quiz()
        self.answer(1, 0)
        self.open_page("Home")
        self.open_page("Smart Summarizer")
        self.open_page(self.page)
        self.assertEqual([r.value for r in self.answer_radios()], [1, 0, None])
        self.generate_response.assert_called_once()

    # --- Results ---

    def test_results(self):
        self.finish_quiz(1, 0, 1)
        self.assertEqual(self.metrics(), ["67%", "2", "1"])
        text = self.page_text()
        self.assertIn("**Your answer:** A) Option 2a", text)
        self.assertEqual(text.count("**Correct answer:** B) Option"), 3)
        self.assertEqual(text.count("**Explanation:** Because of reason"), 3)
        self.assertEqual(text.count("[Correct]"), 2)
        self.assertEqual(text.count("[Incorrect]"), 1)
        self.assertEqual(self.app.code[0].value, self.generate_response.call_args[0][0])

        self.open_page("Home")
        self.open_page(self.page)
        self.assertEqual(self.metrics(), ["67%", "2", "1"])
        self.generate_response.assert_called_once()

    def test_retake_resets_answers_without_a_request(self):
        self.finish_quiz(1, 0, 1)
        self.generate_response.return_value = FEEDBACK
        self.click("quiz_feedback_button")

        self.click("quiz_retake")
        self.assertEqual([r.value for r in self.answer_radios()], [None] * 3)
        self.assertEqual(self.app.main.get("progress")[0].proto.value, 0)
        self.answer(1, 1, 1)
        self.click("quiz_submit")
        self.assertEqual(self.metrics(), ["100%", "3", "0"])
        self.assertNotIn(FEEDBACK, self.shown_text())
        self.assertEqual(self.generate_response.call_count, 2)

    def test_new_quiz_keeps_input_and_starts_without_answers(self):
        self.finish_quiz(1, 0, 1)
        self.click("quiz_new")
        self.assertFalse(self.metrics())
        self.assertEqual(self.app.text_area(key="quiz_content").value, "Cells")
        self.assertEqual(self.app.radio(key="quiz_num_questions").value, 3)
        self.generate_response.assert_called_once()

        self.generate_quiz(3)
        self.assertEqual([r.value for r in self.answer_radios()], [None] * 3)
        self.assertEqual(self.generate_response.call_count, 2)

    # --- AI feedback ---

    def test_feedback(self):
        self.app.selectbox(key="quiz_technique").set_value("Role-based")
        self.app.selectbox(key="quiz_language").set_value("Turkish")
        self.finish_quiz(1, 0, 1)
        self.generate_response.assert_called_once()  # Submitting sends nothing.

        self.generate_response.return_value = FEEDBACK
        self.click("quiz_feedback_button")
        expected = build_prompt(
            ANSWER_FEEDBACK,
            "Role-based",
            describe_questions([make_question(number) for number in [1, 2, 3]]),
            language="Turkish",
            student_answers=(
                "1. B) Option 1b (correct)\n2. A) Option 2a (incorrect)\n"
                "3. B) Option 3b (correct)"
            ),
            score="2 / 3 correct (67%)",
        )
        self.generate_response.assert_called_with(expected)
        self.assertIn(FEEDBACK, self.shown_text())
        self.assertEqual(self.app.code[1].value, expected)

        # Feedback stays, and it cannot be requested twice by accident.
        self.assertNotIn("quiz_feedback_button", self.button_keys())
        self.open_page("Home")
        self.open_page(self.page)
        self.assertIn(FEEDBACK, self.shown_text())
        self.assertEqual(self.generate_response.call_count, 2)

    def test_feedback_error_keeps_the_results(self):
        self.finish_quiz(1, 0, 1)
        self.generate_response.side_effect = AIServiceError("Rate limit reached.")
        self.click("quiz_feedback_button")
        self.assertEqual(self.errors(), ["Rate limit reached."])
        self.assertEqual(self.metrics(), ["67%", "2", "1"])
        self.assertIn("**Explanation:** Because of reason 1.", self.shown_text())
        self.assertFalse(self.app.button(key="quiz_feedback_button").disabled)


if __name__ == "__main__":
    unittest.main()
