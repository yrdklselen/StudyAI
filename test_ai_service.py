"""Tests for the error handling in ai_service.py. No real requests are sent."""

import unittest
from types import SimpleNamespace
from unittest.mock import patch

import httpx2
from google.genai import errors

import ai_service

FAKE_KEY = "fake-key-for-tests"


def api_error(code, status, message=""):
    return errors.APIError(
        code, {"error": {"code": code, "status": status, "message": message}}
    )


class ErrorTest(unittest.TestCase):
    def check(self, message, log_text, **mock_options):
        """Check the user message and the log for one mocked Gemini result."""
        with (
            patch.dict("os.environ", {"GEMINI_API_KEY": FAKE_KEY}),
            patch("google.genai.models.Models.generate_content", **mock_options),
            self.assertLogs("ai_service", "WARNING") as logs,
            self.assertRaises(ai_service.AIServiceError) as caught,
        ):
            ai_service.generate_response("Hello")
        self.assertIn(message, str(caught.exception))
        self.assertIn(log_text, logs.output[0])
        self.assertNotIn(FAKE_KEY, str(caught.exception) + logs.output[0])

    def test_api_errors(self):
        for code, status, details, message in [
            (400, "INVALID_ARGUMENT", "API_KEY_INVALID", "rejected the API key"),
            (403, "PERMISSION_DENIED", f"key {FAKE_KEY}", "rejected the API key"),
            (404, "NOT_FOUND", "", "is not available"),
            (429, "RESOURCE_EXHAUSTED", "PerMinute", "rate limit or quota"),
            (429, "RESOURCE_EXHAUSTED", "PerDay", "daily Gemini quota"),
            (503, "UNAVAILABLE", "", "temporarily unavailable"),
        ]:
            with self.subTest(code=code, details=details):
                error = api_error(code, status, details)
                self.check(message, f"{code} {status}", side_effect=error)

    def test_timeout_and_network_errors(self):
        self.check(
            "took too long", "ReadTimeout", side_effect=httpx2.ReadTimeout("slow")
        )
        self.check(
            "Could not reach", "ConnectError", side_effect=httpx2.ConnectError("down")
        )

    def test_empty_response(self):
        candidate = SimpleNamespace(finish_reason="SAFETY")
        response = SimpleNamespace(text=None, candidates=[candidate])
        self.check("empty response", "SAFETY", return_value=response)


if __name__ == "__main__":
    unittest.main()
