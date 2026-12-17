# StudyAI: Presentation Outline

Ten slides. The live demonstration on slide 7 follows `DEMO_GUIDE.md`. Screenshots are in
`docs/screenshots`.

## Slide 1: StudyAI

- AI-Powered Study Assistant Using Prompt Engineering
- Yağmur Doğan (230201054)
- Nisa Bahar Ciğer (230201076)
- Selenur Yurdakul (230201066)
- Prompt Engineering course

**Visual:** the hero area from `home.png`.

## Slide 2: The wording of a prompt changes the answer

- Students often use AI with short, unplanned prompts
- Answers vary in structure, level, and length
- Chat tools rarely show a fair comparison of prompts

**Visual:** one question with two different answers next to each other.

## Slide 3: Our objectives

- A practical study assistant for explanations, summaries, quizzes, and feedback
- Three prompting techniques for every task
- A fair and transparent comparison
- Reliable handling of errors and invalid AI output

**Visual:** four icons, one per objective.

## Slide 4: Simple, modular architecture

- Python and Streamlit for the interface
- Gemini model: `gemini-3.5-flash-lite`
- `prompts.py` builds every prompt
- `ai_service.py` is the only module that calls Gemini

**Visual:** simplified diagram: Page -> build_prompt -> generate_response -> Gemini. The
full diagram is in section 7 of the report.

## Slide 5: Four study tools in one application

- Topic Explanation
- Smart Summarizer for text, PDF, and TXT
- Quiz Generator with local scoring and AI feedback
- Prompt Engineering Lab
- English and Turkish answers, three difficulty levels

**Visual:** `smart-summarizer.png` and `quiz-results-and-feedback.png`.

## Slide 6: Only the opening of the prompt changes

| Technique | Opening |
| --- | --- |
| Zero-shot | Nothing |
| Few-shot | Two input-output examples |
| Role-based | An expert role with teaching instructions |

- The task, settings, output format, and study material stay identical

**Visual:** three stacked blocks with a different top part and the same bottom part.

## Slide 7: Live demonstration

- Topic Explanation
- Quiz and personalized feedback
- Comparison of the three techniques

**Visual:** only the application. Keep `lab-comparison.png` ready as a backup, labeled
"Recorded real result".

## Slide 8: Same task, different answers

| Technique | Time | Prompt words | Response words |
| --- | --- | --- | --- |
| Zero-shot | 7.03 s | 108 | 315 |
| Few-shot | 7.05 s | 322 | 173 |
| Role-based | 6.30 s | 141 | 358 |

- Topic: Binary Search Algorithm, Beginner, English
- The longest prompt gave the shortest answer
- One exploratory run: no technique is proven to be better

**Visual:** bar charts from `lab-measurements.png`.

## Slide 9: Tested, with known limits

- 88 automated tests passed (Gemini is replaced with a mock)
- Main features also checked with real Gemini requests
- One experiment, one topic, one model
- AI facts can be wrong; no OCR; results are not saved permanently

**Visual:** two columns: "Verified" and "Limitations".

## Slide 10: Conclusion and future work

- Prompt structure visibly changed the length and style of the answers
- A fair comparison needs equal conditions
- Next: more topics, repeated runs, blind student ratings, more techniques
- Thank you. Questions?

**Visual:** a short timeline of the next steps.
