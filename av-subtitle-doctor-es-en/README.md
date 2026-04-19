# AV Subtitle Doctor (ES ↔ EN)

A polished demo project for **subtitle QA, bilingual rewriting, and speaker-aware audiovisual language analysis** focused on **Spanish ↔ English** workflows.

This project was designed to showcase a profile that sits at the intersection of:

- NLP and noisy text processing
- audiovisual language and subtitling
- bilingual localization (ES/EN)
- transcript cleanup and structured analytical output
- human-centered quality control rather than blind machine translation

## Why this project

Most subtitle demos stop at transcription or raw translation.  
**AV Subtitle Doctor** is intentionally different: it treats subtitles as **a constrained audiovisual writing problem**.

The app helps review and improve subtitle material by checking:

- timing-friendly line length
- punctuation and readability issues
- direct-translation artifacts
- tone / register mismatches
- subtitle rewrites for different use cases:
  - natural subtitles
  - dubbing-friendly lines
  - concise platform style

It also includes an optional **speaker-aware transcription pipeline** for audio files when an OpenAI API key is available.

## Key features

### 1) Subtitle QA + rewrite
Upload an `.srt` file or paste a transcript and get:

- segment-level issue diagnosis
- concise QA summary
- rewritten subtitle lines in the target language
- downloadable revised `.srt`

### 2) ES ↔ EN localization styles
Supported directions:

- Spanish → English
- English → Spanish

Supported output styles:

- Natural subtitle
- Dubbing-friendly
- Concise platform style

### 3) Optional speaker-aware transcription
If you add an `OPENAI_API_KEY`, the app can send audio to OpenAI's audio transcription endpoint for a diarized transcript, then turn that output into subtitle-style segments.

### 4) Demo mode
If no API key is configured, the app still works in **demo mode**:

- parses `.srt`
- runs subtitle QA heuristics
- rewrites lines with a deterministic fallback
- lets reviewers explore the UI and outputs without secrets

## Demo screenshots

### App overview
![App overview](assets/mock_ui_overview.png)

### Example output view
![Output view](assets/mock_ui_output.png)

## Repository structure

```text
av-subtitle-doctor-es-en/
├── app.py
├── requirements.txt
├── .env.example
├── .gitignore
├── LICENSE
├── README.md
├── av_subtitle_doctor/
│   ├── __init__.py
│   ├── io_utils.py
│   ├── subtitle_logic.py
│   ├── prompts.py
│   └── openai_client.py
├── examples/
│   ├── input_spanish_sample.srt
│   ├── output_english_sample.srt
│   ├── input_english_sample.srt
│   ├── output_spanish_sample.srt
│   └── sample_transcript.txt
└── tests/
    └── test_subtitle_logic.py
```

## Quick start

### 1) Create a virtual environment
```bash
python -m venv .venv
source .venv/bin/activate
```

### 2) Install dependencies
```bash
pip install -r requirements.txt
```

### 3) Optional: add your OpenAI API key
Create a `.env` file from `.env.example` and set:

```bash
OPENAI_API_KEY=your_key_here
```

### 4) Run the app
```bash
python app.py
```

Then open the local Gradio URL in your browser.

## Example use cases

- subtitle QA for short-form social video
- bilingual subtitle cleanup for interviews
- localization review for documentary clips
- transcript-to-subtitle restructuring
- showcasing practical NLP + AV-language workflow design in a portfolio

## Notes

- The app is intentionally built as a **portfolio-grade demo**, not a production subtitle platform.
- In demo mode, rewriting is heuristic and conservative.
- With API access, the strongest value comes from structured bilingual rewriting and explanation.

## Suggested portfolio description

You can describe this project like this:

> Built a bilingual audiovisual language demo for Spanish–English subtitle QA and rewriting, combining noisy transcript handling, subtitle-specific diagnostics, localization-aware rewriting, and optional speaker-aware transcription.

## License

MIT
