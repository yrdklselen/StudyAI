"""Tests for the pages in app.py. They do not call the Gemini API."""

import unittest
from pathlib import Path
from unittest.mock import patch

from streamlit.testing.v1 import AppTest

from app import PAGES
from prompts import ANSWER_FEEDBACK, PROMPT_TECHNIQUES, TASKS, build_prompt

APP_FILE = str(Path(__file__).parent / "app.py")


class AppTests(unittest.TestCase):
    def setUp(self):
        # Replace the Gemini function so that no test can send a real request.
        patcher = patch("ai_service.generate_response")
        self.generate_response = patcher.start()
        self.addCleanup(patcher.stop)
        self.app = AppTest.from_file(APP_FILE, default_timeout=30).run()

    def open_page(self, name):
        self.app.sidebar.button(key=f"nav_{name}").click().run()

    def test_all_pages_open(self):
        for page in PAGES:
            with self.subTest(page=page):
                self.open_page(page)
                self.assertFalse(self.app.exception)
                self.assertTrue(self.app.main.title)

    def test_preview_shows_the_exact_prompt(self):
        self.open_page("Prompt Engineering Lab")
        self.assertFalse(self.app.code)  # No prompt before content is entered.
        self.app.text_area(key="lab_content").set_value("Photosynthesis")

        for task in TASKS:
            for technique in PROMPT_TECHNIQUES:
                with self.subTest(task=task, technique=technique):
                    self.app.selectbox(key="lab_task").set_value(task)
                    self.app.selectbox(key="lab_technique").set_value(technique)
                    self.app.selectbox(key="lab_language").set_value("Turkish").run()
                    answers = ""
                    if task == ANSWER_FEEDBACK:
                        answers = "My answer"
                        self.app.text_area(key="lab_answers").set_value(answers).run()

                    expected = build_prompt(
                        task,
                        technique,
                        "Photosynthesis",
                        language="Turkish",
                        student_answers=answers,
                    )
                    self.assertFalse(self.app.exception)
                    self.assertEqual(self.app.code[0].value, expected)

        self.generate_response.assert_not_called()


if __name__ == "__main__":
    unittest.main()
