from io import BytesIO
from pathlib import Path
from typing import Iterable, List, Optional, Union

from dotenv import load_dotenv
from langchain_core.output_parsers import PydanticOutputParser, StrOutputParser
from langchain_core.prompts import ChatPromptTemplate
from langchain_openai import ChatOpenAI
from pydantic import BaseModel, Field, field_validator
from PyPDF2 import PdfReader

load_dotenv()


class QuizQuestion(BaseModel):
    question: str = Field(min_length=5)
    options: List[str] = Field(min_length=4, max_length=4)
    correct_answer: str
    explanation: str = Field(min_length=5)
    difficulty: str

    @field_validator("options")
    @classmethod
    def validate_options(cls, options: List[str]) -> List[str]:
        cleaned = [option.strip() for option in options]
        if any(not option for option in cleaned):
            raise ValueError("Each option must contain text")
        if len(set(cleaned)) != 4:
            raise ValueError("Options must be unique")
        return cleaned

    @field_validator("difficulty")
    @classmethod
    def validate_difficulty(cls, difficulty: str) -> str:
        value = difficulty.strip().lower()
        if value not in {"easy", "medium", "hard"}:
            raise ValueError("Difficulty must be easy, medium, or hard")
        return value

    @field_validator("correct_answer")
    @classmethod
    def validate_correct_answer(cls, answer: str) -> str:
        if not answer.strip():
            raise ValueError("Correct answer must contain text")
        return answer.strip()

    def model_post_init(self, __context) -> None:
        if self.correct_answer not in self.options:
            raise ValueError("correct_answer must exactly match one of the options")


class QuizResponse(BaseModel):
    questions: List[QuizQuestion] = Field(min_length=1)


SUMMARY_PROMPT = ChatPromptTemplate.from_messages([
    ("system", (
        "You are a factual study assistant. Summarize only the supplied material. "
        "Do not use outside knowledge, speculate, or repeat information. "
        "Preserve key terms, definitions, examples, relationships, and conclusions."
    )),
    ("human", (
        "Create a concise, well-organized summary of the study material below. "
        "Use short headings and bullet points. Adapt headings to the actual topic.\n\n"
        "STUDY MATERIAL:\n{material}"
    )),
])

QUIZ_PROMPT = ChatPromptTemplate.from_messages([
    ("system", (
        "You are a quiz author grounded strictly in the supplied summary. "
        "Generate accurate, useful multiple-choice questions without outside facts. "
        "Every question must have exactly four distinct options and exactly one correct answer. "
        "Use the option text itself as the correct_answer value, with no A-D prefix."
    )),
    ("human", (
        "Create {question_count} multiple-choice questions about the summary below. "
        "Target difficulty: {difficulty}.\n"
        "Easy means recall, medium means application or comparison, and hard means synthesis or nuanced inference. "
        "Balance coverage across the distinct key concepts and vary the position of the correct answer. "
        "Each explanation must briefly explain why the correct answer is right.\n\n"
        "SUMMARY:\n{summary}\n\n"
        "{format_instructions}"
    )),
])


def clean_text(text: str) -> str:
    lines = []
    previous = None
    for raw_line in text.splitlines():
        line = " ".join(raw_line.split())
        if not line:
            continue
        if line == previous:
            continue
        lines.append(line)
        previous = line
    return "\n".join(lines).strip()


def extract_text_from_pdf(source: Union[str, Path, BytesIO]) -> tuple:
    try:
        reader = PdfReader(source)
        if getattr(reader, "is_encrypted", False):
            raise ValueError("The PDF is encrypted and cannot be read.")

        page_text = []
        for page in reader.pages:
            text = page.extract_text() or ""
            cleaned = clean_text(text)
            if cleaned:
                page_text.append(cleaned)

        text = clean_text("\n".join(page_text))
        if not text:
            raise ValueError("No readable text was found. The PDF may contain only images.")
        return text, len(reader.pages)
    except ValueError:
        raise
    except Exception as exc:
        raise ValueError("The PDF could not be read. It may be damaged or unsupported.") from exc


def extract_text_from_file(file_path: Union[str, Path]) -> tuple:
    return extract_text_from_pdf(file_path)


def normalize_pasted_text(text: str, max_characters: int = 100_000) -> str:
    cleaned = clean_text(text)
    if not cleaned:
        raise ValueError("Please enter study material before generating a summary.")
    if len(cleaned) > max_characters:
        raise ValueError(
            f"Pasted text exceeds the {max_characters:,}-character limit. "
            "Please shorten it or provide a PDF."
        )
    return cleaned


def create_model(api_key: Optional[str] = None, model: str = "gpt-4o-mini") -> ChatOpenAI:
    if not api_key:
        raise ValueError("OPENAI_API_KEY is missing. Add it to your environment or Streamlit secrets.")
    return ChatOpenAI(model=model, temperature=0, api_key=api_key)


def summarize_material(material: str, model: ChatOpenAI, chunk_size: int = 10_000) -> str:
    material = clean_text(material)
    if not material:
        raise ValueError("Study material is empty.")

    summary_chain = SUMMARY_PROMPT | model | StrOutputParser()
    if len(material) <= chunk_size:
        summary = summary_chain.invoke({"material": material})
        return clean_text(summary)

    chunks = [material[index:index + chunk_size] for index in range(0, len(material), chunk_size)]
    chunk_summaries = []
    for chunk in chunks:
        chunk_summary = summary_chain.invoke({"material": chunk})
        chunk_summaries.append(clean_text(chunk_summary))

    combined = "\n\n".join(chunk_summaries)
    summary = summary_chain.invoke({
        "material": (
            "Combine these partial summaries into one accurate, non-repetitive summary:\n\n"
            + combined
        )
    })
    return clean_text(summary)


def generate_quiz(
    summary: str,
    model: ChatOpenAI,
    question_count: int = 10,
    difficulty: str = "medium",
    retries: int = 1,
) -> QuizResponse:
    if question_count < 1 or question_count > 20:
        raise ValueError("Question count must be between 1 and 20.")
    if difficulty not in {"easy", "medium", "hard"}:
        raise ValueError("Difficulty must be easy, medium, or hard.")

    parser = PydanticOutputParser(pydantic_object=QuizResponse)
    chain = QUIZ_PROMPT | model | parser

    last_error = None
    for _ in range(retries + 1):
        try:
            result = chain.invoke({
                "summary": summary,
                "question_count": question_count,
                "difficulty": difficulty,
                "format_instructions": parser.get_format_instructions(),
            })
            if len(result.questions) != question_count:
                raise ValueError(
                    f"Generated {len(result.questions)} questions instead of {question_count}."
                )
            return result
        except Exception as exc:
            last_error = exc

    raise ValueError(
        "The quiz could not be generated as valid structured data after retrying. "
        f"Details: {last_error}"
    )
