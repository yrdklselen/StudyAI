"""Tests for the Topic Explanation and Smart Summarizer pages.

Gemini is replaced with a mock, so these tests never send a real request.
"""

import unittest
from pathlib import Path
from unittest.mock import patch

from streamlit.testing.v1 import AppTest

from ai_service import AIServiceError
from prompts import PROMPT_TECHNIQUES, SUMMARIZATION, TOPIC_EXPLANATION, build_prompt
from study_pages import MAX_NOTES_LENGTH, MAX_TOPIC_LENGTH, UPLOAD_FILE
from test_file_reader import TURKISH_TEXT, make_pdf

APP_FILE = str(Path(__file__).parent / "app.py")
ANSWER = "## Tanım\nMocked answer: ğüşİöç"


class PageTestCase(unittest.TestCase):
    """Shared setup: opens one page with a mocked Gemini function."""

    page = "Home"

    def setUp(self):
        patcher = patch("ai_service.generate_response", return_value=ANSWER)
        self.generate_response = patcher.start()
        self.addCleanup(patcher.stop)
        # A fake key, so the tests also work on a computer without a .env file.
        environment = patch.dict("os.environ", {"GEMINI_API_KEY": "fake-key-for-tests"})
        environment.start()
        self.addCleanup(environment.stop)
        self.app = AppTest.from_file(APP_FILE, default_timeout=30).run()
        self.open_page(self.page)

    def open_page(self, name):
        self.app.sidebar.button(key=f"nav_{name}").click().run()
        self.assertFalse(self.app.exception)

    def highlighted_pages(self):
        """Return the pages whose buttons are highlighted in the sidebar menu."""
        buttons = self.app.sidebar.button
        return [button.label for button in buttons if button.proto.type == "primary"]

    def click(self, key):
        self.app.button(key=key).click().run()
        self.assertFalse(self.app.exception)

    def errors(self):
        return [error.value for error in self.app.main.error]

    def shown_text(self):
        return [markdown.value for markdown in self.app.main.markdown]


class TopicExplanationTest(PageTestCase):
    page = "Topic Explanation"

    def generate(self, topic="Photosynthesis"):
        self.app.text_area(key="topic_content").set_value(topic).run()
        self.click("topic_button")

    def test_invalid_topics_do_not_call_gemini(self):
        cases = [("", "enter a study topic"), (" \n", "enter a study topic")]
        cases.append(("a" * (MAX_TOPIC_LENGTH + 1), "too long"))
        for topic, message in cases:
            with self.subTest(message=message):
                self.generate(topic)
                self.assertIn(message, self.errors()[0])
        self.generate_response.assert_not_called()

    def test_exact_prompt_is_sent_and_shown(self):
        for technique in PROMPT_TECHNIQUES:
            with self.subTest(technique=technique):
                self.app.selectbox(key="topic_technique").set_value(technique)
                self.app.selectbox(key="topic_difficulty").set_value("Advanced")
                self.app.selectbox(key="topic_language").set_value("Turkish")
                self.generate()
                expected = build_prompt(
                    TOPIC_EXPLANATION,
                    technique,
                    "Photosynthesis",
                    difficulty="Advanced",
                    language="Turkish",
                )
                self.generate_response.assert_called_with(expected)
                self.assertEqual(self.app.code[0].value, expected)
                self.assertIn(ANSWER, self.shown_text())
        self.assertEqual(self.generate_response.call_count, len(PROMPT_TECHNIQUES))

    def test_other_actions_do_not_repeat_the_request(self):
        self.generate()
        self.assertFalse(self.app.main.warning)
        prompt = self.app.code[0].value

        self.app.selectbox(key="topic_difficulty").set_value("Advanced").run()
        self.assertIn("previous input or settings", self.app.main.warning[0].value)
        self.assertEqual(self.app.code[0].value, prompt)

        self.app.selectbox(key="topic_difficulty").set_value("Beginner").run()
        self.assertFalse(self.app.main.warning)

        self.app.download_button(key="topic_download").click().run()
        self.open_page("Home")
        self.open_page(self.page)
        self.assertEqual(self.app.text_area(key="topic_content").value, "Photosynthesis")
        self.assertFalse(self.app.main.warning)
        self.assertIn(ANSWER, self.shown_text())
        self.generate_response.assert_called_once()

    def test_button_is_disabled_during_a_request(self):
        self.generate()
        self.assertFalse(self.app.button(key="topic_button").disabled)
        self.app.session_state["topic_generating"] = True
        disabled_values = []

        def check_button(*args, **kwargs):
            if kwargs["key"] == "topic_button":
                disabled_values.append(kwargs["disabled"])
            return False

        with patch("streamlit.button", side_effect=check_button):
            self.app.run()
        # First drawn as disabled, then enabled after the request.
        self.assertEqual(disabled_values, [True, False])

    def test_api_error_keeps_the_previous_result(self):
        self.generate()
        self.generate_response.side_effect = AIServiceError("Rate limit reached.")
        self.generate("Gravity")
        self.assertEqual(self.errors(), ["Rate limit reached."])
        self.assertIn(ANSWER, self.shown_text())
        self.assertTrue(self.app.main.warning)
        self.assertFalse(self.app.button(key="topic_button").disabled)
        self.assertFalse(self.app.session_state["last_request_ok"])


class SummarizerTest(PageTestCase):
    page = "Smart Summarizer"

    def upload(self, name, data):
        self.app.radio(key="summary_source").set_value(UPLOAD_FILE).run()
        self.app.file_uploader(key="summary_file").set_value(
            (name, data, "application/octet-stream")
        ).run()

    def test_invalid_notes_do_not_call_gemini(self):
        for notes, message in [
            ("", "enter your lecture notes"),
            ("a" * (MAX_NOTES_LENGTH + 1), "too long"),
        ]:
            with self.subTest(message=message):
                self.app.text_area(key="summary_content").set_value(notes).run()
                self.click("summary_button")
                self.assertIn(message, self.errors()[0])

        self.app.radio(key="summary_source").set_value(UPLOAD_FILE).run()
        self.click("summary_button")
        self.assertIn("upload a PDF or TXT", self.errors()[0])
        self.generate_response.assert_not_called()

    def test_entered_text_with_every_length(self):
        self.app.text_area(key="summary_content").set_value(TURKISH_TEXT)
        for length in ["Short", "Medium", "Detailed"]:
            with self.subTest(length=length):
                self.app.radio(key="summary_length").set_value(length).run()
                self.click("summary_button")
                expected = build_prompt(
                    SUMMARIZATION, "Zero-shot", TURKISH_TEXT, summary_length=length
                )
                self.generate_response.assert_called_with(expected)
                self.assertEqual(self.app.code[0].value, expected)
                self.assertIn(ANSWER, self.shown_text())

    def test_settings_are_kept_on_other_pages(self):
        self.assertEqual(self.app.radio(key="summary_length").value, "Medium")
        self.app.radio(key="summary_length").set_value("Short").run()
        self.open_page("Home")
        self.open_page(self.page)
        self.assertEqual(self.app.radio(key="summary_length").value, "Short")
        self.assertFalse(self.app.main.warning)

    def test_uploaded_file_is_not_combined_with_entered_text(self):
        self.app.text_area(key="summary_content").set_value("Entered notes").run()
        for name, data in [
            ("notes.txt", TURKISH_TEXT.encode("utf-8")),
            ("notes.pdf", make_pdf(TURKISH_TEXT)),
        ]:
            with self.subTest(name=name):
                self.upload(name, data)
                self.assertIn(name, self.app.main.info[0].value)
                self.click("summary_button")
                self.generate_response.assert_called_with(
                    build_prompt(SUMMARIZATION, "Zero-shot", TURKISH_TEXT)
                )

    def test_warning_for_pdf_pages_without_text(self):
        self.upload("notes.pdf", make_pdf(TURKISH_TEXT, pages=3))
        self.assertFalse(self.app.main.warning)

        self.upload("mixed.pdf", make_pdf(TURKISH_TEXT, pages=3, empty_pages=(2,)))
        self.assertIn("No text was found on these pages: 2.", self.app.main.warning[0].value)
        self.click("summary_button")
        self.assertEqual(len(self.app.main.warning), 1)
        captions = [caption.value for caption in self.app.main.caption]
        self.assertTrue(any("mixed.pdf (no text on pages: 2)" in c for c in captions))

    def test_scanned_pdf_shows_an_error(self):
        self.upload("scan.pdf", make_pdf())
        self.assertIn("scanned", self.errors()[0])
        self.click("summary_button")
        self.generate_response.assert_not_called()

    def test_api_error_is_shown(self):
        self.generate_response.side_effect = AIServiceError("No connection.")
        self.app.text_area(key="summary_content").set_value("Notes").run()
        self.click("summary_button")
        self.assertEqual(self.errors(), ["No connection."])
        self.assertFalse(self.app.code)


if __name__ == "__main__":
    unittest.main()
