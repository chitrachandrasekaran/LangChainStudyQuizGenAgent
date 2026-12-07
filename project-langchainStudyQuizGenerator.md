# LangChain Study Quiz Generator

## Project Overview

Develop a lightweight, interactive study assistant using LangChain. The assistant should help a student understand and review course material by:

1. Summarizing study material into clear, concise points.
2. Generating multiple-choice quiz questions from the summarized content.
3. Working without an external retrieval mechanism or vector database.

The application should be user-friendly, adaptable to different subjects, and interactive. It should accept course documents or text selected by the user and generate review quizzes with four answer options, including the correct answer.

## Study Material

Use `Prompt Engineering.pdf` in the project folder as the default study material.

Content must be extracted with **PyPDF2** and loaded directly into LangChain prompts. The application may also accept pasted text or another PDF uploaded by the user.

## Core Features

- Extract text from PDF files using PyPDF2.
- Validate that extracted text is available and non-empty.
- Summarize the material into concise, well-organized bullet points.
- Generate configurable multiple-choice quiz questions from the summary.
- Provide exactly four options per question.
- Clearly identify the correct answer.
- Add a short explanation for why the correct answer is right.
- Allow the user to choose a quiz length, difficulty, and number of questions.
- Let the user answer questions interactively.
- Display immediate feedback after each answer.
- Calculate and report a final score.
- Support other topics and user-provided text without hard-coded subject logic.

## Functional Workflow

1. Load `Prompt Engineering.pdf` or accept another PDF/text input.
2. Extract text from the PDF with PyPDF2.
3. Clean and combine the extracted text.
4. Pass the material directly to a LangChain summarization prompt.
5. Generate a concise study summary.
6. Pass the summary to a LangChain quiz-generation prompt.
7. Parse the generated quiz into a structured format.
8. Present questions with four options in an interactive interface or terminal application.
9. Collect answers, show feedback, and calculate the final score.

## Suggested Architecture

- **Document Loader:** PyPDF2-based PDF text extraction.
- **Prompt Templates:** Separate LangChain prompts for summarization and quiz generation.
- **LCEL Chain:** Compose the prompt, language model, and output parser.
- **Structured Output:** JSON or Pydantic-based quiz output.
- **User Interface:** A simple Streamlit interface or terminal-based interface.
- **Storage:** In-memory data only; no vector database or external retrieval system.

## Technical Requirements

- LangChain
- LangChain prompt templates and LCEL
- PyPDF2
- A compatible chat or text-generation model
- Pydantic or LangChain output parsers
- Optional: Streamlit for an interactive web interface

Keep the implementation lightweight. Do not use vector databases, embeddings, reranking services, persistent document stores, or external retrieval mechanisms.

## Example Dependencies

```text
langchain
langchain-openai
langchain-community
langchain-core
pypdf2
pydantic
streamlit
python-dotenv
```

Dependencies may be adjusted based on the selected language model provider.

## Prompt Requirements

### Summarization Prompt

The summarization prompt must:

- Use only the provided study material.
- Produce concise, accurate bullet points.
- Preserve key definitions and concepts.
- Organize information under useful headings.
- Avoid unsupported facts, speculation, and repetition.
- Adapt to the topic rather than assuming prompt engineering is the only subject.

### Quiz Prompt

The quiz prompt must:

- Use only the generated summary.
- Generate the requested number of questions.
- Cover a balanced range of important concepts.
- Provide exactly four distinct options for each question.
- Include one and only one correct answer.
- Include a concise explanation for the correct answer.
- Return valid structured output.
- Avoid answers that are clearly identifiable as implausible.

## Suggested Structured Quiz Format

```json
{
  "questions": [
    {
      "question": "What is prompt engineering?",
      "options": [
        "A method for training models from scratch",
        "The practice of designing effective inputs for a language model",
        "A vector database retrieval technique",
        "A programming language for AI applications"
      ],
      "correct_answer": "The practice of designing effective inputs for a language model",
      "explanation": "Prompt engineering focuses on designing inputs that guide a model toward useful responses.",
      "difficulty": "easy"
    }
  ]
}
```

## Example Interaction

```text
Welcome to the Study Quiz Generator

1. Load Prompt Engineering.pdf
2. Extract and summarize the document
3. Generate 10 multiple-choice questions
4. Answer the quiz interactively

Question 1:
Which of the following is the primary goal of prompt engineering?
A. Automatically indexing documents
B. Designing inputs that produce useful model responses
C. Replacing the language model
D. Storing embeddings in a database

Select A, B, C, or D:
```

After submission, the application should provide feedback such as:

```text
Correct!
Explanation: Prompt engineering is primarily concerned with designing effective inputs.
Your score: 1/1
```

## Interface Expectations

The interface should be clear and engaging, with:

- A PDF/text input section.
- A summary display.
- Quiz settings for question count and difficulty.
- A generate quiz button.
- One question displayed at a time or in a readable list.
- Immediate answer feedback.
- A final score and review of incorrect answers.

## Input Limits and Reliability

The application should handle PDF files with long or noisy text safely:

- Truncate or divide text only when necessary to fit model context limits.
- Avoid sending unnecessary empty or repeated pages.
- Preserve section and page context where useful.
- Fall back with a clear message when text extraction fails.
- Validate quiz output and regenerate or report an error if the expected structure is invalid.

## Success Criteria

The project is complete when the application:

- Successfully loads and extracts text from `Prompt Engineering.pdf`.
- Produces an accurate, concise summary.
- Generates multiple-choice questions based on the summary.
- Presents exactly four options with one correct answer.
- Runs interactively without a vector database or external retrieval service.
- Allows the user to select the answer and receive feedback.
- Works with another PDF or pasted text from a student.
