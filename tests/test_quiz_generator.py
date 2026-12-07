from pathlib import Path
import sys

import pytest
from pydantic import ValidationError

PROJECT_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_DIR))

from quiz_generator import (
    QuizQuestion,
    QuizResponse,
    clean_text,
    extract_text_from_file,
    normalize_pasted_text,
)


def test_clean_text_removes_empty_lines_and_duplicate_lines():
    result = clean_text("  First line  \n\nSecond line\nSecond line")
    assert result == "First line\nSecond line"


def test_normalize_pasted_text_rejects_empty_input():
    with pytest.raises(ValueError):
        normalize_pasted_text("   \n ")


def test_normalize_pasted_text_enforces_limit():
    with pytest.raises(ValueError, match="character limit"):
        normalize_pasted_text("x" * 101, max_characters=100)


def test_quiz_question_requires_four_unique_options():
    with pytest.raises(ValidationError):
        QuizQuestion(
            question="Which concept is described?",
            options=["Recall", "Recall", "Compare", "Synthesize"],
            correct_answer="Recall",
            explanation="Recall is the basic identification skill.",
            difficulty="easy",
        )


def test_quiz_question_requires_correct_answer_in_options():
    with pytest.raises(ValueError):
        QuizQuestion(
            question="Which concept is described?",
            options=["Recall", "Application", "Comparison", "Synthesis"],
            correct_answer="Not listed",
            explanation="The correct answer is not included in the options.",
            difficulty="medium",
        )


def test_quiz_response_accepts_valid_question():
    question = QuizQuestion(
        question="Which term means designing effective model inputs?",
        options=["Prompt engineering", "Vector indexing", "Model training", "Data retrieval"],
        correct_answer="Prompt engineering",
        explanation="Prompt engineering focuses on inputs for language models.",
        difficulty="easy",
    )
    response = QuizResponse(questions=[question])
    assert len(response.questions) == 1


def test_default_pdf_extracts_text():
    pdf_path = PROJECT_DIR / "Prompt Engineering.pdf"
    text, page_count = extract_text_from_file(pdf_path)
    assert text
    assert len(text) > 100
    assert page_count > 0
