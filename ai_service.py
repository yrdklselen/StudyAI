"""Connection layer between the application and the Google Gemini API.

Other files only need generate_response() to get text from Gemini, and
AIServiceError to handle anything that goes wrong.
"""

import logging
import os
from pathlib import Path

import httpx2  # The HTTP library used by google-genai; needed for network errors.
from dotenv import load_dotenv
from google import genai
from google.genai import errors, types

# Load the .env file that sits next to this script.
load_dotenv(Path(__file__).parent / ".env")

# The value used in .env.example, which is not a real key.
PLACEHOLDER_KEY = "your_api_key_here"

# Used when GEMINI_MODEL is not set in the .env file.
DEFAULT_MODEL = "gemini-3.5-flash-lite"

REQUEST_TIMEOUT_MS = 60_000

# Technical details of failed requests are written to the terminal.
logger = logging.getLogger(__name__)


class AIServiceError(Exception):
    """A Gemini problem, with a message that is safe to show to the user."""


class RateLimitError(AIServiceError):
    """Gemini refused the request because of a rate limit or quota."""


def get_api_key():
    """Return the Gemini API key, or an empty string if it is not set."""
    api_key = os.getenv("GEMINI_API_KEY", "").strip()
    return "" if api_key == PLACEHOLDER_KEY else api_key


def is_api_key_configured():
    """Return True if an API key is set. This does not check that it is valid."""
    return bool(get_api_key())


def get_model_name():
    """Return the model name from the .env file, or the default model."""
    return os.getenv("GEMINI_MODEL", "").strip() or DEFAULT_MODEL


def generate_response(prompt):
    """Send a prompt to Gemini and return the generated text.

    Raises AIServiceError with a user-friendly message if the request fails.
    """
    if not prompt.strip():
        raise AIServiceError("The prompt is empty. Please enter some text.")

    api_key = get_api_key()
    if not api_key:
        raise AIServiceError(
            "Gemini API key not found. Add GEMINI_API_KEY to your .env file "
            "and restart the application."
        )
    if not api_key.isascii():
        raise AIServiceError(
            "The Gemini API key contains invalid characters. "
            "Check GEMINI_API_KEY in your .env file."
        )

    try:
        with genai.Client(
            api_key=api_key,
            http_options=types.HttpOptions(timeout=REQUEST_TIMEOUT_MS),
        ) as client:
            response = client.models.generate_content(
                model=get_model_name(), contents=prompt
            )
    except errors.APIError as error:
        # Only the code and status are logged: the full text may contain the key.
        logger.warning("Gemini API error: %s %s", error.code, error.status)
        error_type = RateLimitError if error.code == 429 else AIServiceError
        raise error_type(describe_api_error(error)) from error
    except httpx2.TimeoutException as error:
        logger.warning("Gemini timeout: %s", type(error).__name__)
        raise AIServiceError(
            "Gemini took too long to respond. Please try again."
        ) from error
    except httpx2.RequestError as error:
        logger.warning("Gemini network error: %s", type(error).__name__)
        raise AIServiceError(
            "Could not reach Gemini. Check your internet connection and try again."
        ) from error

    text = (response.text or "").strip()
    if not text:
        reasons = [candidate.finish_reason for candidate in response.candidates or []]
        logger.warning("Gemini returned no text. Finish reasons: %s", reasons)
        raise AIServiceError(
            "Gemini returned an empty response. Try rephrasing your prompt."
        )
    return text


def describe_api_error(error):
    """Turn an error returned by the Gemini API into a user-friendly message.

    The original error text is not shown because it may contain the API key.
    """
    details = str(error)

    # Gemini reports an invalid key with code 400, not only with 401 or 403.
    if error.code in (401, 403) or "API_KEY_INVALID" in details:
        return (
            "Gemini rejected the API key. Check that GEMINI_API_KEY in your .env "
            "file is correct and has access to the Gemini API."
        )
    if error.code == 404:
        return (
            f"The model '{get_model_name()}' is not available. "
            "Set a different GEMINI_MODEL in your .env file."
        )
    if error.code == 429:
        # Rate limits and quotas share code 429; daily quotas are named "PerDay".
        if "PerDay" in details:
            return "The daily Gemini quota has been used up. Please try again tomorrow."
        return (
            "Gemini rate limit or quota reached. Wait a minute and try again. "
            "If this continues, check your quota in Google AI Studio."
        )
    if error.code >= 500:
        return "Gemini is temporarily unavailable. Please try again in a moment."
    return f"Gemini could not process the request (error {error.code})."
