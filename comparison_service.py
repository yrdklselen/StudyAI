"""Running, measuring, and reporting a comparison of the three techniques.

This file contains no interface code. A result is a dictionary that belongs to one
technique and has the keys "status", "prompt", "text", "error", "seconds", and
"retried".
"""

import re
import time

import ai_service
from prompts import PROMPT_TECHNIQUES, build_prompt

SUCCESS = "Success"
FAILED = "Failed"
NOT_EXECUTED = "Not executed"

RATING_CRITERIA = ["Clarity", "Relevance", "Completeness", "Educational usefulness"]

METHOD_NOTE = (
    "This is one exploratory comparison. AI answers and response times change from "
    "request to request, so a single run does not show a statistically significant "
    "advantage for any technique. A longer or faster answer is not automatically better."
)
RATING_NOTE = (
    "Ratings are the personal evaluation of the user. They do not measure the "
    "accuracy of the AI."
)

# --- Running the comparison ---------------------------------------------------


def build_prompts(task, content, options):
    """Return one prompt per technique. Only the technique is different."""
    return {
        technique: build_prompt(task, technique, content, **options)
        for technique in PROMPT_TECHNIQUES
    }


def new_results(prompts):
    """Return a result for each technique that has not been executed yet."""
    return {
        technique: {
            "status": NOT_EXECUTED,
            "prompt": prompt,
            "text": "",
            "error": "",
            "seconds": None,
            "retried": False,
        }
        for technique, prompt in prompts.items()
    }


def run_techniques(results, techniques, retried=False):
    """Send the prompts one after another and save each outcome in results.

    A failed technique does not affect the others, except for a quota or rate-limit
    error: the remaining techniques are then not sent at all.
    """
    for technique in techniques:
        result = results[technique]
        result["retried"] = retried
        start = time.perf_counter()
        try:
            text = ai_service.generate_response(result["prompt"])
            seconds = time.perf_counter() - start
            result.update(status=SUCCESS, text=text, error="", seconds=seconds)
        except ai_service.RateLimitError as error:
            result.update(status=FAILED, error=str(error))
            break
        except ai_service.AIServiceError as error:
            result.update(status=FAILED, error=str(error))


# --- Measurements and ratings -------------------------------------------------


def count_words(text):
    """Count the parts of a text that are separated by spaces or line breaks."""
    return len(text.split())


def measure(result):
    """Return the measurements of a result. Missing values are None."""
    succeeded = result["status"] == SUCCESS
    return {
        "Response time (s)": round(result["seconds"], 2) if succeeded else None,
        "Prompt words": count_words(result["prompt"]),
        "Response words": count_words(result["text"]) if succeeded else None,
        "Prompt characters": len(result["prompt"]),
        "Response characters": len(result["text"]) if succeeded else None,
    }


def average_rating(ratings):
    """Return the average of the given ratings, or None if there are none.

    ratings: criterion -> number from 1 to 5, or None if it was not rated.
    """
    given = [rating for rating in ratings.values() if rating is not None]
    return round(sum(given) / len(given), 2) if given else None


def build_table(results, ratings):
    """Return one table row per technique."""
    return [
        {
            "Technique": technique,
            "Status": result["status"],
            **measure(result),
            "User rating (average)": average_rating(ratings[technique]),
        }
        for technique, result in results.items()
    ]


# --- Report -------------------------------------------------------------------


def build_report(experiment, ratings):
    """Return the whole comparison as Markdown text."""
    results = experiment["results"]
    parts = [
        "# StudyAI: Prompt Technique Comparison",
        f"Created: {experiment['created']}",
        "## Experiment settings",
        markdown_table(
            [
                {"Setting": name, "Value": value}
                for name, value in experiment["settings"].items()
            ]
        ),
        "Study material:",
        code_block(experiment["content"]),
        "All settings and the study material are the same for every technique. Only the "
        "technique-specific opening of the prompt is different.",
        "## Measurements",
        markdown_table(build_table(results, ratings)),
        "Response time covers the whole request, including the network. Words are "
        "separated by spaces or line breaks.",
        "## User evaluation (1-5)",
        markdown_table(
            [
                {
                    "Technique": technique,
                    **ratings[technique],
                    "Average": average_rating(ratings[technique]),
                }
                for technique in results
            ]
        ),
        RATING_NOTE,
        "## Limitations",
        METHOD_NOTE,
    ]
    for technique, result in results.items():
        parts += [f"## {technique}", PROMPT_TECHNIQUES[technique]]
        parts.append(f"Status: {result['status']}")
        if result["error"]:
            parts.append(f"Error: {result['error']}")
        if result["retried"]:
            parts.append("This result comes from a separate retry.")
        parts += ["### Exact prompt", code_block(result["prompt"])]
        if result["status"] == SUCCESS:
            parts += ["### Response", code_block(result["text"])]
    return "\n\n".join(parts) + "\n"


def markdown_table(rows):
    """Return a list of dictionaries as a Markdown table. None is shown as "-"."""
    headers = list(rows[0])
    lines = [headers, ["---"] * len(headers)]
    lines += [["-" if row[h] is None else str(row[h]) for h in headers] for row in rows]
    return "\n".join("| " + " | ".join(line) + " |" for line in lines)


def code_block(text):
    """Put a text in a code block, so that it stays exactly as it is.

    The fence is longer than any row of backticks inside the text.
    """
    longest = max((len(row) for row in re.findall("`+", text)), default=0)
    fence = "`" * max(3, longest + 1)
    return f"{fence}text\n{text}\n{fence}"
