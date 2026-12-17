"""Tests for the design system and the sidebar navigation."""

import tomllib
import unittest
from pathlib import Path

from app import PAGES
from design import COLORS, PAGE_ICONS
from test_study_pages import PageTestCase

CONFIG_FILE = Path(__file__).parent / ".streamlit" / "config.toml"


class ThemeTest(unittest.TestCase):
    def test_theme_uses_the_same_palette(self):
        theme = tomllib.loads(CONFIG_FILE.read_text(encoding="utf-8"))["theme"]
        self.assertEqual(theme["primaryColor"], COLORS["accent"])
        self.assertEqual(theme["backgroundColor"], COLORS["background"])
        self.assertEqual(theme["textColor"], COLORS["text"])
        self.assertEqual(theme["borderColor"], COLORS["border"])
        self.assertEqual(theme["sidebar"]["backgroundColor"], COLORS["sidebar"])


class NavigationTest(PageTestCase):
    def test_only_the_open_page_is_highlighted(self):
        self.assertEqual(list(PAGES), list(PAGE_ICONS))
        for page in PAGES:
            with self.subTest(page=page):
                self.open_page(page)
                self.assertEqual(self.highlighted_pages(), [page])

    def test_start_learning_opens_topic_explanation(self):
        self.click("start_learning")
        self.assertEqual(self.highlighted_pages(), ["Topic Explanation"])
        self.assertEqual(self.app.main.title[0].value, "Topic Explanation")


if __name__ == "__main__":
    unittest.main()
