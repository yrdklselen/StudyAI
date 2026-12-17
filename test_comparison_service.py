"""Tests for comparison_service.py. Gemini is replaced with a mock."""

import unittest
from unittest.mock import patch

from ai_service import AIServiceError, RateLimitError
from comparison_service import (
    FAILED,
    METHOD_NOTE,
    NOT_EXECUTED,
    RATING_CRITERIA,
    SUCCESS,
    average_rating,
    build_prompts,
    build_report,
    code_block,
    count_words,
    measure,
    new_results,
    run_techniques,
)
from prompts import FEW_SHOT, PROMPT_TECHNIQUES, ROLE_BASED, TASKS, ZERO_SHOT

TECHNIQUES = list(PROMPT_TECHNIQUES)
OPTIONS = {"difficulty": "Beginner", "language": "English"}


def run_mocked(outcomes, techniques=TECHNIQUES, results=None):
    """Run techniques with mocked outcomes: texts to return or errors to raise."""
    results = results or new_results(build_prompts(TASKS[0], "Binary search", OPTIONS))
    with patch("ai_service.generate_response", side_effect=outcomes) as mock:
        run_techniques(results, techniques)
    return results, mock


def statuses(results):
    return [result["status"] for result in results.values()]


class RunTest(unittest.TestCase):
    def test_prompts_share_everything_except_the_technique(self):
        for task in TASKS:
            with self.subTest(task=task):
                options = {**OPTIONS, "student_answers": "1. A"}
                prompts = build_prompts(task, "Binary search", options)
                self.assertEqual(list(prompts), TECHNIQUES)
                for prompt in prompts.values():
                    self.assertTrue(prompt.endswith(prompts[ZERO_SHOT]))
                self.assertEqual(len(set(prompts.values())), 3)

    def test_each_prompt_is_sent_once(self):
        results, mock = run_mocked(["one", "two", "three"])
        sent = [call.args for call in mock.call_args_list]
        self.assertEqual(sent, [(result["prompt"],) for result in results.values()])
        self.assertEqual([r["text"] for r in results.values()], ["one", "two", "three"])
        self.assertEqual(statuses(results), [SUCCESS] * 3)

    def test_failure_keeps_the_other_results(self):
        results, mock = run_mocked(["one", AIServiceError("Timeout."), "three"])
        self.assertEqual(statuses(results), [SUCCESS, FAILED, SUCCESS])
        self.assertEqual(results[FEW_SHOT]["error"], "Timeout.")
        self.assertEqual(mock.call_count, 3)

    def test_rate_limit_stops_the_remaining_requests(self):
        results, mock = run_mocked(["one", RateLimitError("Quota."), "three"])
        self.assertEqual(statuses(results), [SUCCESS, FAILED, NOT_EXECUTED])
        self.assertEqual(mock.call_count, 2)

    def test_retry_changes_only_the_failed_technique(self):
        results, _ = run_mocked(["one", AIServiceError("Timeout."), "three"])
        results, mock = run_mocked(["two"], [FEW_SHOT], results)
        mock.assert_called_once_with(results[FEW_SHOT]["prompt"])
        self.assertEqual([r["text"] for r in results.values()], ["one", "two", "three"])
        self.assertEqual(results[FEW_SHOT]["error"], "")


class MeasurementTest(unittest.TestCase):
    def test_count_words(self):
        for text, words in [("", 0), ("one", 1), ("bir  iki\nüç\tdört ", 4)]:
            with self.subTest(text=text):
                self.assertEqual(count_words(text), words)

    def test_measurements(self):
        with patch("time.perf_counter", side_effect=[10.0, 12.345]):
            results, _ = run_mocked(["Çok iyi cevap"], [ZERO_SHOT])
        results[ZERO_SHOT]["prompt"] = "two words"
        self.assertEqual(
            measure(results[ZERO_SHOT]),
            {
                "Response time (s)": 2.35,
                "Prompt words": 2,
                "Response words": 3,
                "Prompt characters": 9,
                "Response characters": 13,
            },
        )

    def test_failed_result_has_no_response_measurements(self):
        results, _ = run_mocked([AIServiceError("Timeout.")], [ZERO_SHOT])
        values = measure(results[ZERO_SHOT])
        self.assertIsNone(values["Response time (s)"])
        self.assertIsNone(values["Response words"])
        self.assertGreater(values["Prompt words"], 0)

    def test_average_rating(self):
        for numbers, average in [
            ([5, 4, 4, 4], 4.25),
            ([1, None, 4, None], 2.5),
            ([None] * 4, None),
        ]:
            with self.subTest(numbers=numbers):
                ratings = dict(zip(RATING_CRITERIA, numbers))
                self.assertEqual(average_rating(ratings), average)


class ReportTest(unittest.TestCase):
    def test_report_contains_the_whole_experiment(self):
        results, _ = run_mocked(["Cevap ğüş", AIServiceError("Timeout."), "# Three"])
        ratings = {name: dict.fromkeys(RATING_CRITERIA) for name in TECHNIQUES}
        ratings[ROLE_BASED] = dict(zip(RATING_CRITERIA, [5, 4, 3, 4]))
        experiment = {
            "created": "2026-01-02 10:00",
            "settings": {"Model": "test-model", "Task": TASKS[0]},
            "content": "Binary search",
            "results": results,
        }
        report = build_report(experiment, ratings)

        self.assertIn("| Model | test-model |", report)
        self.assertIn("Study material:\n\n```text\nBinary search\n```", report)
        self.assertIn("| Role-based | 5 | 4 | 3 | 4 | 4.0 |", report)
        self.assertIn("| Zero-shot | - | - | - | - | - |", report)
        self.assertIn("```text\nCevap ğüş\n```", report)
        self.assertIn("```text\n# Three\n```", report)
        self.assertIn("Error: Timeout.", report)
        self.assertIn(METHOD_NOTE, report)
        for result in results.values():
            self.assertIn(f"```text\n{result['prompt']}\n```", report)

    def test_code_in_a_response_cannot_close_the_code_block(self):
        self.assertEqual(code_block("```\nx\n```"), "````text\n```\nx\n```\n````")


if __name__ == "__main__":
    unittest.main()
