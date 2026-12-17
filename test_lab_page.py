"""Tests for the comparison in the Prompt Engineering Lab and for the Home page.

Gemini is replaced with a mock, so these tests never send a real request.
"""

import unittest
from unittest.mock import patch

from ai_service import AIServiceError, RateLimitError
from app import PAGES
from comparison_service import RATING_CRITERIA, build_prompts
from home_page import FEATURES
from prompts import FEW_SHOT, PROMPT_TECHNIQUES, QUIZ_GENERATION, TASKS, ZERO_SHOT
from test_quiz_service import make_quiz_json
from test_study_pages import PageTestCase

TEXTS = ["Zero answer", "Few answer", "Role answer"]


class LabPageTest(PageTestCase):
    page = "Prompt Engineering Lab"

    def compare(self, outcomes=TEXTS, content="Binary search"):
        self.generate_response.side_effect = list(outcomes)
        self.app.text_area(key="lab_content").set_value(content).run()
        self.click("lab_compare_button")

    def results(self):
        return self.app.session_state["lab_experiment"]["results"]

    def statuses(self):
        return [result["status"] for result in self.results().values()]

    def table(self):
        return self.app.main.dataframe[0].value

    def rate(self, technique, criterion, value):
        key = f"lab_rating_1_{technique}_{criterion}"
        self.app.segmented_control(key=key).set_value(value).run()
        self.assertFalse(self.app.exception)

    def test_invalid_input_does_not_call_gemini(self):
        self.compare(content=" ")
        self.assertIn("study material is empty", self.errors()[0])
        self.app.selectbox(key="lab_task").set_value(TASKS[3])
        self.compare(content="Question 1")
        self.assertIn("student answers are empty", self.errors()[0])
        self.generate_response.assert_not_called()

    def test_comparison_shows_prompts_responses_and_measurements(self):
        self.compare()
        prompts = build_prompts(
            TASKS[0], "Binary search", {"difficulty": "Beginner", "language": "English"}
        )
        sent = [call.args[0] for call in self.generate_response.call_args_list]
        self.assertEqual(sent, list(prompts.values()))
        shown_prompts = [code.value for code in self.app.main.code]
        for prompt, text in zip(prompts.values(), TEXTS):
            self.assertIn(prompt, shown_prompts)
            self.assertIn(text, self.shown_text())
        self.assertEqual(list(self.table()["Technique"]), list(PROMPT_TECHNIQUES))
        self.assertEqual(list(self.table()["Response words"]), [2, 2, 2])
        self.assertTrue(any("Model: **" in text for text in self.shown_text()))

    def test_other_actions_do_not_repeat_the_requests(self):
        self.compare()
        self.rate(ZERO_SHOT, "Clarity", 4)
        self.app.segmented_control(key="lab_view").set_value("One at a time").run()
        self.assertIn(TEXTS[2], self.shown_text())
        self.app.download_button(key="lab_download").click().run()
        self.assertFalse(self.app.main.warning)
        self.app.selectbox(key="lab_difficulty").set_value("Advanced").run()
        self.assertIn("previous input or settings", self.app.main.warning[0].value)
        self.open_page("Home")
        self.open_page(self.page)
        self.assertIn(TEXTS[0], self.shown_text())
        self.assertEqual(self.table()["User rating (average)"][0], 4)
        self.assertEqual(self.app.selectbox(key="lab_difficulty").value, "Advanced")
        self.assertEqual(self.generate_response.call_count, 3)

    def test_partial_failure_and_retry(self):
        self.compare([TEXTS[0], AIServiceError("Timeout."), TEXTS[2]])
        self.assertEqual(self.statuses(), ["Success", "Failed", "Success"])
        self.assertIn("Timeout.", self.errors())
        self.assertFalse(self.app.session_state["last_request_ok"])
        self.rate(ZERO_SHOT, "Clarity", 5)

        self.generate_response.side_effect = ["Few answer after retry"]
        self.click(f"lab_retry_1_{FEW_SHOT}_button")
        self.assertEqual(self.statuses(), ["Success"] * 3)
        self.assertEqual(self.generate_response.call_count, 4)
        self.assertEqual(
            self.generate_response.call_args.args[0], self.results()[FEW_SHOT]["prompt"]
        )
        self.assertIn("Few answer after retry", self.shown_text())
        self.assertIn(TEXTS[0], self.shown_text())
        self.assertEqual(self.table()["User rating (average)"][0], 5)
        self.assertFalse(self.errors())

    def test_rate_limit_stops_and_names_skipped_techniques(self):
        self.compare([RateLimitError("Quota reached."), "x", "x"])
        self.assertEqual(self.statuses(), ["Failed", "Not executed", "Not executed"])
        self.assertEqual(self.generate_response.call_count, 1)
        self.assertIn("Few-shot, Role-based", self.app.main.warning[0].value)
        self.assertIn("Quota reached.", self.errors())

    def test_ratings_are_averaged_and_reset_for_a_new_comparison(self):
        self.compare()
        for criterion, value in zip(RATING_CRITERIA, [5, 4, 4, 4]):
            self.rate(FEW_SHOT, criterion, value)
        self.assertIn("Your average: **4.25**", self.shown_text())
        self.assertEqual(self.table()["User rating (average)"][1], 4.25)

        self.compare()
        self.assertNotIn("Your average: **4.25**", self.shown_text())
        self.assertEqual(self.shown_text().count("Your average: **not rated**"), 3)

    def test_quiz_responses_are_checked_and_formatted(self):
        self.app.selectbox(key="lab_task").set_value(QUIZ_GENERATION).run()
        self.app.number_input(key="lab_num_questions").set_value(2).run()
        self.compare([make_quiz_json(2), "no quiz", make_quiz_json(1)])
        self.assertEqual(self.statuses(), ["Success"] * 3)
        self.assertEqual(self.shown_text().count("**Question 2**"), 1)
        warnings = [warning.value for warning in self.app.main.warning]
        self.assertEqual(len(warnings), 2)
        self.assertIn("not valid JSON", warnings[0])
        self.assertIn("instead of 2", warnings[1])


class HomePageTest(PageTestCase):
    def test_cards_open_the_pages(self):
        for page, _ in FEATURES:
            with self.subTest(page=page):
                self.open_page("Home")
                self.click(f"open_{page}")
                self.assertEqual(self.highlighted_pages(), [page])
                self.assertEqual(self.app.main.title[0].value, page)

    def test_connection_test(self):
        self.assertIn("Not tested yet", self.app.sidebar.info[0].value)
        self.generate_response.side_effect = AIServiceError("No connection.")
        self.click("connection_button")
        self.assertEqual(self.errors(), ["No connection."])
        self.assertFalse(self.app.main.success)

        self.generate_response.side_effect = ["Plants make food."]
        self.click("connection_button")
        self.assertIn("Plants make food.", self.shown_text())
        self.assertIn("Connected", self.app.sidebar.success[0].value)

    def test_missing_key_is_explained_on_every_page(self):
        with patch.dict("os.environ", {"GEMINI_API_KEY": ""}):
            for page in PAGES:
                with self.subTest(page=page):
                    self.open_page(page)
                    self.assertIn("API key not found", self.app.sidebar.warning[0].value)

    def test_footer_on_every_page(self):
        for page in PAGES:
            with self.subTest(page=page):
                self.open_page(page)
                footer = self.app.main.caption[-1].value
                self.assertIn("Prompt Engineering course", footer)


if __name__ == "__main__":
    unittest.main()
