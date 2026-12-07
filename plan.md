## Plan: LangChain Study Quiz Generator Implementation

Recommended approach: build a lightweight Streamlit app in `Projects/` using PyPDF2, LangChain LCEL, Pydantic structured output, and OpenAI-compatible chat models. Keep all extracted text, summaries, and quiz state in memory; do not add embeddings or vector stores. Start with the default `Prompt Engineering.pdf`, while also supporting pasted text and uploaded PDFs.

**Architecture**

- `Projects/app.py`: Streamlit interface and session-state quiz workflow.
- `Projects/quiz_generator.py`: PDF/text processing, prompt chains, Pydantic models, validation, and context-size handling.
- `Projects/requirements.txt`: pinned compatible LangChain, OpenAI, PyPDF2, Pydantic, Streamlit, and dotenv dependencies.
- `Projects/.env.example`: provider key and model configuration template without a real secret.
- `Projects/tests/test_quiz_generator.py`: unit tests for extraction, cleaning, schema validation, scoring, and chain behavior with mocked model responses.
- Optional `Projects/README.md`: setup, execution, environment variables, and usage instructions.

**Implementation steps**

1. **Prepare dependencies and configuration**
   - Add compatible packages and pin versions that support LangChain core, LCEL, Pydantic structured parsing, PyPDF2, and Streamlit.
   - Use `ChatOpenAI` by default, with `OPENAI_API_KEY`, `OPENAI_MODEL` or a documented model value, and `temperature=0` in implementation.
   - Resolve the API key from Streamlit secrets or environment variables, and show a clear configuration message when missing.

2. **Implement PDF and text ingestion**
   - Open uploaded files and `Projects/Prompt Engineering.pdf` through a PyPDF2 reader.
   - Extract text page by page, normalize whitespace, remove empty pages, and optionally trim repeated headers or blank lines.
   - Reject encrypted, image-only, unreadable, or empty documents with a user-facing error.
   - Normalize pasted text and enforce a documented maximum character limit.

3. **Add context and length controls**
   - Calculate extracted text size and keep it within the selected model’s practical prompt budget.
   - For the default 7-page PDF, try a direct summary prompt first.
   - For larger material, use a map-reduce-style LangChain sequence: summarize chunks, then combine the chunk summaries into a final concise summary.
   - Do not introduce retrieval or persist intermediate chunks beyond the current session.

4. **Build Pydantic data models**
   - Define a `QuizQuestion` model for question, four unique options, correct answer, explanation, and difficulty.
   - Define a `QuizResponse` model containing a list of quiz questions.
   - Represent `correct_answer` as option text for unambiguous validation, while the UI maps it to A-D.
   - Require exactly four options and validate that the correct answer occurs exactly once among them.
   - Validate question count, unique questions, and allowed difficulty values.

5. **Create separate LangChain prompts and LCEL chains**
   - Build a summary `ChatPromptTemplate` that only uses supplied material and requests concise sectioned bullet points.
   - Build a quiz `ChatPromptTemplate` that receives the summary, requested count, and difficulty.
   - Add Pydantic output parser format instructions to the quiz prompt.
   - Compose `prompt | model | PydanticOutputParser` for both chains, or use a string parser for summary plus Pydantic parsing for quiz output.
   - Reuse LCEL patterns for `invoke` and, where useful, streaming summary output.

6. **Implement quiz generation reliability**
   - Generate the requested number of questions and validate the response before displaying it.
   - Retry once for malformed output or schema violations.
   - If validation still fails, show an actionable error and keep prior session state intact.
   - Balance coverage by instructing the model to cover distinct key concepts in the summary.

7. **Implement the Streamlit user experience**
   - Add source selection: default PDF, upload a PDF, or paste text.
   - Show source name, extracted character/page counts, and extraction status.
   - Provide a “Generate Summary” action and a summary display.
   - Provide question count, difficulty, and optional topic/name controls.
   - Generate and display one question at a time with radio options labeled A-D.
   - Use session state for the current question, answer, score, and answer review.
   - Show immediate correctness feedback and explanation after submission.
   - Add Next and Restart controls; finish with score and incorrect-answer review.

8. **Improve prompt adaptability**
   - Do not include prompt-engineering-specific assumptions in the prompt or UI.
   - Instruct prompts to stay grounded in supplied material and avoid unsupported facts.
   - Make the summary and quiz output adapt to document topic, difficulty, and requested question count.

9. **Add documentation and setup**
   - Document install commands, API configuration, model selection, and `streamlit run app.py` startup.
   - Document supported inputs, in-memory-only behavior, and known context limits.
   - Include an example quiz run using `Prompt Engineering.pdf`.

**Dependencies**

- `PyPDF2`
- `langchain-core`, `langchain-openai`, `langchain`
- `pydantic`
- `streamlit`
- `python-dotenv`

**Verification**

1. Run PDF extraction against `Projects/Prompt Engineering.pdf`; verify text is non-empty and the expected page count is available.
2. Test empty, invalid, encrypted, and image-only PDF inputs with mocked or local fixtures.
3. Test pasted-text input and uploaded-PDF input through cleaning and size-limit functions.
4. Unit-test Pydantic schemas for exactly four distinct options, one valid correct answer, and allowed difficulty values.
5. Mock model responses to verify successful output, malformed JSON retry, repeated invalid output, and missing-key behavior.
6. Verify direct summary generation for the default PDF and chunked summary behavior for synthetic long text.
7. Run an end-to-end Streamlit quiz: generate summary, create at least 5 questions, answer correctly and incorrectly, confirm feedback, score, and review.
8. Confirm no embeddings, vector stores, retrievers, external document loaders, or persistent document storage are imported or used.

**Scope decisions**

- **Included:** Streamlit interface, OpenAI-compatible chat model, default and uploaded PDFs, pasted text, summary, structured MCQs, score, feedback, and incorrect-answer review.
- **Default model:** `ChatOpenAI` with environment-configured model and temperature `0`; model/provider may later be replaced behind a small model-factory function.
- **Difficulty:** Easy for recall, medium for application/comparison, and hard for synthesis or nuanced inference from the material.
- **Question count:** UI range of 5–20, with 10 recommended; adjust after testing model reliability.
- **Text limit:** first measure extracted size, then set a safe character limit based on the chosen model context and test results rather than hard-coding an arbitrary limit.
- **Excluded:** vector databases, embeddings, reranking, external retrieval, persistent chat/document storage, authentication, and fine-tuning.
