# LangChain Study Assistant

A lightweight Streamlit application that summarizes PDF or pasted study material and generates interactive four-option multiple-choice quizzes with LangChain.

## Features

- Provides a dropdown of available PDF study materials.
- Accepts uploaded PDFs or pasted text.
- Extracts PDF text with PyPDF2.
- Summarizes material into concise, topic-adaptive bullet points.
- Caches generated summaries as JSON files for reuse in later sessions.
- Provides a separate dropdown for available cached summaries.
- Generates 5–20 structured quiz questions.
- Supports easy, medium, and hard difficulty levels.
- Shows immediate answer feedback and explanations.
- Calculates a final score and reviews incorrect answers.
- Uses no embeddings or vector database.

## Download

### Option 1: Download the project ZIP

1. Download the project folder or repository as a ZIP file.
2. Extract the ZIP on your computer.
3. Open a terminal in the extracted `Projects` folder.

### Option 2: Clone a Git repository

```bash
git clone <repository-url>
cd <repository-folder>/Projects
```

The downloaded project should contain:

- `app.py`
- `quiz_generator.py`
- `requirements.txt`
- `README.md`
- `plan.md`
- `project-langchainStudyQuizGenerator.md`
- `Prompt Engineering.pdf`
- `tests/test_quiz_generator.py`

## Prerequisites

- Python 3.9 or later
- An OpenAI API key, or another compatible key entered in the app
- A terminal application

## Install and Run

### macOS or Linux

```bash
cd /path/to/project/Projects
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
streamlit run app.py
```

### Windows

```powershell
cd C:\path\to\project\Projects
python -m venv .venv
.venv\Scripts\activate
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
streamlit run app.py
```

Open the local URL printed by Streamlit, usually:

```text
http://localhost:8501
```

## API Key Configuration

The app can accept the API key through the **API key** popover in the left sidebar. The key remains in the browser session and is not written to a file.

Alternatively, copy `.env.example` to `.env` and add a key:

```bash
cp .env.example .env
```

On Windows:

```powershell
copy .env.example .env
```

Then edit `.env`:

```text
OPENAI_API_KEY=your-openai-api-key-here
OPENAI_MODEL=gpt-4o-mini
```

Restart Streamlit after changing `.env`.

## Usage

1. Use the left sidebar to choose an available PDF, upload a PDF, or paste text.
2. Load the selected study material.
3. Enter or verify the API key.
4. Select the number of questions and difficulty.
5. Generate the summary.
6. Generate the quiz or load a previously generated summary.
7. Answer questions and review the final score.

Cached summaries are stored in `summary_cache/` as JSON files.

## Tests

From the `Projects` folder:

```bash
python -m pytest tests/test_quiz_generator.py -q
```

## Limits

- Pasted text is limited to 100,000 characters.
- Large PDFs are summarized in chunks and combined before quiz generation.
- Extracted text must be readable; scanned or image-only PDFs require OCR before use.
- Cached summaries are keyed by material content and model name.
