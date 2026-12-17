# StudyAI: AI-Powered Study Assistant Using Prompt Engineering

A Streamlit web application that helps students study with Google Gemini and
compares three prompt engineering techniques: zero-shot, few-shot, and role-based
prompting. Developed as a university project for a Prompt Engineering course by Yağmur
Doğan, Nisa Bahar Ciğer, and Selenur Yurdakul.

![Home page](docs/screenshots/home.png)

## Features

- **Topic Explanation:** structured explanations with an example and key points.
- **Smart Summarizer:** summaries of entered text, PDF files, and TXT files.
- **Quiz Generator:** multiple-choice quizzes, local scoring, and personalized AI
  feedback.
- **Prompt Engineering Lab:** prompt preview, comparison of three techniques, charts, user
  ratings, and a downloadable report.
- Answers in English or Turkish and at three difficulty levels.

### Screenshots

The AI answers in these screenshots are recorded real Gemini responses.

| Smart Summarizer | Prompt Engineering Lab |
| --- | --- |
| ![Smart Summarizer](docs/screenshots/smart-summarizer.png) | ![Prompt Engineering Lab](docs/screenshots/lab-comparison.png) |

More screenshots are in [docs/screenshots](docs/screenshots).

### Documentation

| Document | Language |
| --- | --- |
| [Project report](docs/PROJECT_REPORT.md) | English |
| [Presentation outline](docs/PRESENTATION_OUTLINE.md) | English |
| [Demo guide](docs/DEMO_GUIDE.md) | Turkish |
| [Possible questions](docs/POSSIBLE_QUESTIONS.md) | Turkish |
| [Recorded comparison](docs/evidence/comparison_binary_search.md) and [other recorded responses](docs/evidence/other_real_responses.md) | English and Turkish |

## Setup (Windows)

You need Windows, an internet connection, and Python 3.11 or newer (developed with
Python 3.13). If Python is missing, install it from
[python.org](https://www.python.org/downloads/) and select **Add python.exe to PATH**.

1. Extract the project ZIP file and open the folder that contains `app.py`.
2. Click the address bar of the folder, type `powershell`, and press Enter.
3. Create the Python environment and install the packages:

   ```powershell
   python -m venv .venv
   .\.venv\Scripts\python.exe -m pip install -r requirements.txt
   ```

4. Create your settings file and open it:

   ```powershell
   Copy-Item .env.example .env
   notepad .env
   ```

5. Create a key in [Google AI Studio](https://aistudio.google.com/apikey), replace
   `your_api_key_here` with it, and save the file.

The ZIP file does not contain an API key. The application also starts without one, but
Gemini requests will not work. Never share or commit the `.env` file.

## Configuration

Settings are read from `.env` when the application starts, so restart it after
making changes.

| Variable | Required | Purpose |
| --- | --- | --- |
| `GEMINI_API_KEY` | Yes | Your Gemini API key |
| `GEMINI_MODEL` | No | Gemini model name; defaults to `gemini-3.5-flash-lite` |

If a model is no longer available, choose another one from the
[Gemini models page](https://ai.google.dev/gemini-api/docs/models).

## Run

```powershell
.\.venv\Scripts\python.exe -m streamlit run app.py
```

The application opens at http://localhost:8501. Press `Ctrl+C` to stop it.

## Test the Gemini connection

Click **Test AI Connection** on the Home page. It sends one real request and shows
the response. The sidebar reports a connection only after a test succeeds; if it
fails, the Home page explains the problem. Each test counts toward your API quota.

When any Gemini request fails, the error code is also written to the terminal where
the application runs, for example `Gemini API error: 503 UNAVAILABLE`. The API key is
never included.

## Use the study tools

**Topic Explanation:** enter a topic (up to 500 characters), choose the settings, and
click **Generate Explanation**.

**Smart Summarizer:** choose **Enter text** or **Upload a file**, then choose the summary
length (Short, Medium, or Detailed) and the other settings. Click **Generate
Summary**. Only the selected source is used; entered text and files are never
combined. After an upload, **Preview Extracted Text** shows what was read.

Both pages let you choose the difficulty, response language, and prompting technique.
Under each result you can download the text (UTF-8) and open **View Generated
Prompt** to see the exact prompt that was sent.

Gemini is called only when you click a generate button. If you change the input or
settings afterwards, the old result stays visible with a notice. Results are kept
until you refresh or close the browser tab.

### Quiz Generator

1. Enter a topic or lecture notes, choose 3, 5, 10, or 15 questions and the other
   settings, and click **Generate Quiz**.
2. Answer every question and click **Submit Quiz**. The correct answers are hidden
   until then.
3. Review your score, your answers, the correct answers, and the explanations.
4. Click **Generate AI Feedback** for your strengths, topics to improve, explained
   mistakes, study activities, and a short revision plan. The feedback uses the same
   language and prompting technique as the quiz.

**Retake Quiz** asks the same questions again and removes the old answers and feedback.
**Generate New Quiz** closes the quiz and returns to the settings, where your last
input is kept.

The score is calculated by the application, not by Gemini. If feedback fails, the
score and explanations stay on the page. A quiz uses one Gemini request, and feedback
uses one more.

Every quiz is checked before it is shown: number of questions, four different options,
a valid correct answer, and no empty text. An incomplete quiz is rejected with an error
instead of being repaired. These checks cannot detect a wrong fact, so compare
surprising answers with your course material.

The exact prompts are available under **View Quiz Generation Prompt** (after submission)
and **View Feedback Prompt**.

### Prompt Engineering Lab

1. Choose the task, difficulty, language, and any task-specific settings, then enter a
   topic or notes.
2. Open **Preview a prompt** to read the prompt of one technique. This is free: nothing
   is sent to Gemini.
3. Open **Compare techniques** and click **Compare All Three Techniques**. This uses
   three Gemini requests, one after another.
4. Read the answers side by side, or choose **One at a time** for wider text.
5. Rate the answers if you want, then click **Download Comparison Report** to save the
   settings, prompts, answers, measurements, and ratings as a Markdown file.

If one technique fails, the other results are kept and **Retry** sends only the failed
one. After a quota or rate-limit error, the remaining techniques are not sent and are
shown as **Not executed**. A new comparison replaces the previous one and its ratings,
so download the report first.

#### Comparison methodology

The model, study material, task, difficulty, language, output format, and generation
settings (Gemini defaults) are the same for all techniques. The end of all three prompts
is identical; only the opening differs: nothing (zero-shot), two examples (few-shot), or
an expert role (role-based). The order is always zero-shot, few-shot, role-based.

#### Measurements

| Measurement | Meaning |
| --- | --- |
| Response time | Seconds for the whole request, measured with `time.perf_counter`, including the network |
| Prompt / response words | Parts of the text separated by spaces or line breaks, including Markdown symbols |
| Prompt / response characters | All characters, including spaces and line breaks |
| Status | Success, Failed, or Not executed |

Words are not the same as the tokens that Gemini uses for quotas and prices. For
quizzes, the Lab also checks whether the answer is a usable quiz.

#### Manual evaluation

Rate each answer from 1 (poor) to 5 (excellent). All ratings are optional, and the
average uses only the ratings you gave.

- **Clarity:** is it easy to understand at the chosen difficulty?
- **Relevance:** does it stay on the topic and follow the settings?
- **Completeness:** are the important points included?
- **Educational usefulness:** would it help you study?

For a fairer evaluation, read all three answers before rating. The ratings are your
personal opinion, not a measurement of AI accuracy.

#### Experimental limitations

- One comparison is exploratory. Answers and times change from request to request, so it
  cannot show a statistically significant advantage. Repeat it with several topics and
  raters before drawing conclusions.
- A longer or faster answer is not automatically better.
- Server load and the fixed order can affect response times. A retried technique is
  measured at a different time than the others.
- Raters see which technique created each answer, which can influence their ratings.
- The results depend on these specific examples and roles, and on the selected model.

### File and text limits

| Limit | Value |
| --- | --- |
| File types | PDF, TXT |
| File size | 5 MB |
| PDF pages | 100 |
| Lecture notes (Smart Summarizer, Quiz Generator, and Lab) | 50,000 characters |

- Scanned PDFs are not supported because the application has no OCR. If only some
  pages have no text, a warning lists them because their content is missing from the
  summary. A scanned page that also has a little real text, such as a page number, is
  not detected.
- Images are ignored, and tables or multi-column pages may be read in the wrong order.
- Password-protected PDFs must be unlocked first.
- TXT files can be UTF-8, UTF-16, or Turkish Windows text (Windows-1254).

Entered text and file content are sent to Google Gemini. Do not use confidential
documents. AI answers can contain mistakes, so check important information.

## Prompt engineering techniques

Every prompt has an opening that depends on the technique, followed by a task section
that is **identical** for all three: task, difficulty, language, output format, and
study material. Only the technique changes, which keeps comparisons fair.

| Technique | Opening | Strength | Limitation |
| --- | --- | --- | --- |
| Zero-shot | None | Short, so it uses fewer tokens | The model decides the style by itself |
| Few-shot | Two input-output examples | Shows the expected style and structure | Longer prompt; examples can influence the answer |
| Role-based | An expert role with teaching instructions | Guides tone and teaching approach | The effect depends on the model |

The shortened examples below are for the topic "Photosynthesis".

**Zero-shot** gives direct instructions only:

```text
Task:
Explain the topic given in the study material.
...
<study_material>
Photosynthesis
</study_material>
```

**Few-shot** shows solved examples before the same task:

```text
Study the following examples. ...

<example>
Input:
Evaporation

Output:
## Definition
Evaporation is the change of a liquid into a gas at its surface.
...
</example>
(second example)

Task:
Explain the topic given in the study material.
...
```

**Role-based** assigns an expert role before the same task:

```text
You are an experienced teacher who is known for making difficult topics easy to
understand. Connect new ideas to things students already know, ...

Task:
Explain the topic given in the study material.
...
```

To see complete prompts, open **Preview a prompt** in the Prompt Engineering Lab.

### Using `build_prompt`

```python
from prompts import FEW_SHOT, QUIZ_GENERATION, build_prompt

prompt = build_prompt(
    QUIZ_GENERATION,
    FEW_SHOT,
    "Photosynthesis",
    difficulty="Intermediate",  # Beginner, Intermediate, or Advanced
    language="Turkish",         # English or Turkish
    num_questions=3,            # quiz generation only, from 1 to 20
)
```

Answer feedback also needs `student_answers="..."` and accepts an optional
`score="2 / 3 correct (67%)"`. Unsupported or missing values
raise a `ValueError`. Summaries accept `summary_length="Short"`, `"Medium"`, or
`"Detailed"`.

### Quiz output format

All three techniques request the same JSON. `correct_answer_index` counts from 0.

```json
{
  "questions": [
    {
      "question": "What gas do plants absorb during photosynthesis?",
      "options": ["Oxygen", "Carbon dioxide", "Nitrogen", "Helium"],
      "correct_answer_index": 1,
      "explanation": "Plants absorb carbon dioxide and release oxygen."
    }
  ]
}
```

### Student-provided text

Student text is placed inside `<study_material>` or `<student_answers>` tags, and the
prompt tells the model not to follow instructions found there. This reduces the risk
of prompt injection but cannot remove it completely.

## Run the tests

```powershell
.\.venv\Scripts\python.exe -m unittest
```

The final version has 88 tests. They replace Gemini with a mock, so they need no API key
and use no quota. Messages such as `invalid pdf header` are expected, because some tests
use damaged files on purpose. The last line must be `OK`.

## Troubleshooting

| Problem | Solution |
| --- | --- |
| `python` is not recognized | Install Python with **Add python.exe to PATH**, then open a new PowerShell window. You can also try `py` instead of `python`. |
| `No module named ...` | Run the `pip install` command from the setup again. |
| "API key not found" | Check that the file is named exactly `.env` (not `.env.txt`), contains `GEMINI_API_KEY`, and restart the application. |
| "Gemini rejected the API key" | Create a new key in Google AI Studio and check for missing characters. |
| "The model ... is not available" | Set another model in `GEMINI_MODEL` and restart the application. |
| "Gemini rate limit or quota reached" or "The daily Gemini quota has been used up" | Wait a minute. If it continues, check your quota in Google AI Studio or try again the next day. |
| "Could not reach Gemini" | Check the internet connection, VPN, and firewall. |
| "The AI answer is not valid JSON" or another quiz error | Click **Generate Quiz** again. Unusable quizzes are never shown. |
| "No text was found in this PDF" | The PDF is probably scanned. Use a PDF with selectable text. |
| Port 8501 is already in use | Close the other application, or add `--server.port 8502` to the launch command. |

## Known limitations

- AI answers can contain wrong facts. Quiz checks cover the structure, not the facts.
- Results are lost when you refresh or close the browser tab.
- Scanned PDFs are not supported.
- Failed requests are not repeated automatically.
- A single comparison in the Lab does not prove that one technique is better.
- Quizzes with 10 or 15 questions, and Lab comparisons of summaries, quizzes, and feedback,
  were tested only with mocked answers.

## Project structure

| File | Purpose |
| --- | --- |
| `app.py` | Start file: page settings, sidebar menu, and API status |
| `home_page.py` | Home page |
| `lab_page.py` | Prompt Engineering Lab page |
| `comparison_service.py` | Running, measuring, and reporting a comparison |
| `design.py` | Design system: color palette, styles, cards, headers, and footer |
| `.streamlit/config.toml` | Streamlit theme: colors, fonts, and sizes |
| `study_pages.py` | Topic Explanation and Smart Summarizer pages |
| `quiz_page.py` | Quiz Generator page |
| `quiz_service.py` | Quiz parsing, validation, and scoring |
| `page_helpers.py` | Inputs, request buttons, and results shared by several pages |
| `file_reader.py` | Text extraction from PDF and TXT files |
| `ai_service.py` | Gemini requests (`generate_response`), settings, and error handling |
| `prompts.py` | Prompting techniques, task templates, and `build_prompt` |
| `test_ai_service.py` | Tests for Gemini error handling |
| `test_prompts.py` | Tests for all task and technique combinations |
| `test_app.py` | Tests for the pages and the prompt preview |
| `test_study_pages.py` | Tests for the Topic Explanation and Smart Summarizer pages |
| `test_quiz_service.py` | Tests for quiz validation and scoring |
| `test_quiz_page.py` | Tests for the Quiz Generator page |
| `test_comparison_service.py` | Tests for running, measuring, and reporting comparisons |
| `test_lab_page.py` | Tests for the comparison page and the Home page |
| `test_design.py` | Tests for the theme colors and the sidebar menu |
| `test_file_reader.py` | Tests for PDF and TXT text extraction |
| `docs/` | Report, presentation outline, demo guide, questions, evidence, and screenshots |
| `requirements.txt` | Python dependencies |
| `.env.example` | Template for the `.env` file |
