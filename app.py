import os
from pathlib import Path

import streamlit as st
from dotenv import load_dotenv
import hashlib
import json

from quiz_generator import (
    create_model,
    extract_text_from_file,
    extract_text_from_pdf,
    generate_quiz as generate_quiz_questions,
    normalize_pasted_text,
    summarize_material,
)

PROJECT_DIR = Path(__file__).resolve().parent
DEFAULT_PDF = PROJECT_DIR / "Prompt Engineering.pdf"
load_dotenv(PROJECT_DIR / ".env")

st.set_page_config(page_title="LangChain Study Quiz Generator", page_icon="📚", layout="wide")
st.title("📚 LangChain Study Quiz Generator")
st.caption("Summarize study material and turn it into an interactive multiple-choice quiz")


def get_api_key():
    key = os.getenv("OPENAI_API_KEY")
    if key:
        return key
    try:
        key = st.secrets["OPENAI_API_KEY"]
        if key:
            return key
    except Exception:
        pass
    return st.session_state.get("session_api_key")


def get_api_key_source():
    if os.getenv("OPENAI_API_KEY"):
        return "Available in .env"
    try:
        if st.secrets["OPENAI_API_KEY"]:
            return "Available in Streamlit secrets"
    except Exception:
        pass
    if st.session_state.get("session_api_key"):
        return "Entered for this session"
    return None


def reset_quiz_state():
    for key in ("quiz", "current_question", "score", "answered", "review", "selected_answer"):
        st.session_state.pop(key, None)


def reset_session_state():
    reset_quiz_state()
    for key in ("material", "source_name", "page_count", "summary"):
        st.session_state.pop(key, None)


def reset_for_new_source():
    reset_quiz_state()
    st.session_state.pop("summary", None)


SUMMARY_CACHE_DIR = PROJECT_DIR / "summary_cache"
SUMMARY_CACHE_DIR.mkdir(parents=True, exist_ok=True)


def get_summary_cache_key(material: str, model_name: str) -> str:
    identity = f"{model_name}\n{material}".encode("utf-8")
    return hashlib.sha256(identity).hexdigest()


def get_summary_cache_path(material: str, model_name: str) -> Path:
    return SUMMARY_CACHE_DIR / f"{get_summary_cache_key(material, model_name)}.json"


def load_cached_summary(material: str, model_name: str):
    cache_path = get_summary_cache_path(material, model_name)
    if not cache_path.exists():
        return None
    try:
        cache = json.loads(cache_path.read_text(encoding="utf-8"))
        summary = cache.get("summary")
        return summary if isinstance(summary, str) and summary.strip() else None
    except (json.JSONDecodeError, OSError):
        return None


def save_cached_summary(material: str, model_name: str, source_name: str, summary: str) -> None:
    cache_path = get_summary_cache_path(material, model_name)
    cache_path.write_text(json.dumps({
        "source_name": source_name,
        "model_name": model_name,
        "material_hash": get_summary_cache_key(material, model_name),
        "summary": summary,
    }, ensure_ascii=False, indent=2), encoding="utf-8")


def list_cached_summaries():
    entries = []
    for cache_path in sorted(SUMMARY_CACHE_DIR.glob("*.json"), key=lambda path: path.stat().st_mtime, reverse=True):
        try:
            cache = json.loads(cache_path.read_text(encoding="utf-8"))
            summary = cache.get("summary")
            if isinstance(summary, str) and summary.strip():
                entries.append({"label": cache.get("source_name") or cache_path.stem, "summary": summary})
        except (json.JSONDecodeError, OSError):
            continue
    return entries


with st.sidebar:
    st.header("Study setup")

    api_key = get_api_key()
    api_key_source = get_api_key_source()
    api_label = "🔑 " + api_key_source if api_key_source else "🔑 Add API key"

    with st.popover(api_label):
        if api_key_source:
            st.success(api_key_source)
        entered_key = st.text_input(
            "OpenAI API key",
            type="password",
            placeholder="Enter an API key for this session",
            help="The key is kept only in this browser session.",
            key="sidebar_api_key_popup",
        ).strip()
        if entered_key:
            st.session_state.session_api_key = entered_key
            api_key = entered_key
            st.success("Entered for this session")
        elif not api_key_source:
            st.info("No API key configured")

    available_pdfs = sorted(
        (path for path in PROJECT_DIR.glob("*.pdf") if path.is_file()),
        key=lambda path: path.name.lower(),
    )
    pdf_options = ["Default PDF"] + [path.name for path in available_pdfs]
    source_type = st.selectbox(
        "Study material",
        ["Available PDF", "Upload PDF", "Paste text"],
        key="sidebar_source_type",
    )

    if source_type == "Available PDF":
        if not available_pdfs:
            st.warning("No PDF files are available in the Projects folder.")
        else:
            selected_pdf_name = st.selectbox(
                "Available study materials",
                [pdf.name for pdf in available_pdfs],
                key="sidebar_available_pdf",
            )
            selected_pdf = next(pdf for pdf in available_pdfs if pdf.name == selected_pdf_name)
            if st.button("Load selected PDF", key="sidebar_load_selected_pdf", use_container_width=True):
                try:
                    material, page_count = extract_text_from_file(selected_pdf)
                    reset_for_new_source()
                    st.session_state.material = material
                    st.session_state.source_name = selected_pdf.name
                    st.session_state.page_count = page_count
                    st.rerun()
                except Exception as exc:
                    st.error(str(exc))

    elif source_type == "Upload PDF":
        uploaded = st.file_uploader("Choose a PDF", type=["pdf"], key="sidebar_uploaded_pdf")
        if uploaded is not None:
            if st.button("Load uploaded PDF", key="sidebar_load_uploaded_pdf", use_container_width=True):
                try:
                    material, page_count = extract_text_from_pdf(uploaded)
                    reset_for_new_source()
                    st.session_state.material = material
                    st.session_state.source_name = uploaded.name
                    st.session_state.page_count = page_count
                    st.rerun()
                except Exception as exc:
                    st.error(str(exc))

    else:
        pasted = st.text_area("Paste study material", height=180, key="sidebar_pasted_text")
        if st.button("Load pasted text", key="sidebar_load_pasted_text", use_container_width=True):
            try:
                material = normalize_pasted_text(pasted)
                reset_for_new_source()
                st.session_state.material = material
                st.session_state.source_name = "Pasted text"
                st.session_state.page_count = None
                st.rerun()
            except Exception as exc:
                st.error(str(exc))

    cached_summaries = list_cached_summaries()
    if cached_summaries:
        selected_summary_label = st.selectbox(
            "Available summaries",
            [entry["label"] for entry in cached_summaries],
            key="sidebar_available_summaries",
        )
        if st.button("Load selected summary", key="sidebar_load_cached_summary", use_container_width=True):
            selected_entry = next(
                entry for entry in cached_summaries
                if entry["label"] == selected_summary_label
            )
            st.session_state.summary = selected_entry["summary"]
            reset_quiz_state()
            st.success("Summary loaded from file cache")
            st.rerun()

    st.divider()
    st.subheader("Quiz settings")
    question_count = st.slider("Number of questions", 5, 20, 10, key="sidebar_question_count")
    difficulty = st.selectbox("Difficulty", ["Easy", "Medium", "Hard"], index=1, key="sidebar_difficulty")

    st.divider()
    generate_summary = st.button(
        "Generate summary",
        key="sidebar_generate_summary",
        type="primary",
        disabled=not st.session_state.get("material"),
        use_container_width=True,
    )
    generate_quiz_clicked = st.button(
        "Generate quiz",
        key="sidebar_generate_quiz",
        disabled=not st.session_state.get("summary"),
        use_container_width=True,
        help="Generate a summary first.",
    )
    if st.button("Reset session", key="sidebar_reset_session", use_container_width=True):
        reset_session_state()
        st.rerun()

model_name = os.getenv("OPENAI_MODEL", "gpt-4o-mini")
material = st.session_state.get("material")
source_name = st.session_state.get("source_name")
page_count = st.session_state.get("page_count")

if material:
    st.success(f"Loaded: {source_name}")
    col1, col2 = st.columns(2)
    col1.metric("Characters", f"{len(material):,}")
    if page_count:
        col2.metric("Pages", page_count)

if generate_summary:
    if not material:
        st.warning("Load study material before generating a summary.")
    else:
        cached_summary = load_cached_summary(material, model_name)
        if cached_summary:
            st.session_state.summary = cached_summary
            reset_quiz_state()
            st.success("Summary loaded from file cache — no API tokens used")
            st.rerun()
        elif not api_key:
            st.error("Add an API key to generate this summary for the first time.")
        else:
            try:
                model = create_model(api_key=api_key, model=model_name)
                with st.spinner("Summarizing the study material..."):
                    summary = summarize_material(material, model)
                save_cached_summary(material, model_name, source_name or "Unknown source", summary)
                st.session_state.summary = summary
                reset_quiz_state()
                st.success("Summary generated and saved to file cache")
                st.rerun()
            except Exception as exc:
                st.error(str(exc))

summary = st.session_state.get("summary")
if summary:
    st.subheader("Study summary")
    st.markdown(summary)

    if generate_quiz_clicked:
        if not api_key:
            st.error("Add an API key before generating study content.")
        else:
            try:
                model = create_model(api_key=api_key, model=model_name)
                with st.spinner("Creating multiple-choice questions..."):
                    quiz = generate_quiz_questions(
                        summary,
                        model,
                        question_count=question_count,
                        difficulty=difficulty.lower(),
                        retries=1,
                    )
                st.session_state.quiz = quiz
                st.session_state.current_question = 0
                st.session_state.score = 0
                st.session_state.answered = False
                st.session_state.review = []
            except Exception as exc:
                st.error(str(exc))

quiz = st.session_state.get("quiz")
if quiz:
    st.divider()
    st.subheader("Interactive quiz")

    index = st.session_state.get("current_question", 0)
    total = len(quiz.questions)

    if index >= total:
        score = st.session_state.get("score", 0)
        st.success(f"Quiz complete: {score}/{total} ({round(score / total * 100)}%)")
        review = st.session_state.get("review", [])
        if review:
            st.subheader("Review incorrect answers")
            for item in review:
                st.markdown(f"**{item['question']}**")
                st.write(f"Your answer: {item['selected']}")
                st.write(f"Correct answer: {item['correct']}")
                st.caption(item["explanation"])
        if st.button("Restart quiz", key="restart_quiz"):
            st.session_state.current_question = 0
            st.session_state.score = 0
            st.session_state.answered = False
            st.session_state.review = []
            st.rerun()
    else:
        question = quiz.questions[index]
        st.progress((index + 1) / total)
        st.markdown(f"**Question {index + 1} of {total}:** {question.question}")

        labels = [f"{chr(65 + i)}. {option}" for i, option in enumerate(question.options)]
        label_to_option = dict(zip(labels, question.options))

        selected_label = st.radio(
            "Choose one answer",
            labels,
            key=f"question_{index}",
            disabled=st.session_state.get("answered", False),
        )

        if not st.session_state.get("answered", False):
            if st.button("Submit answer", key=f"submit_answer_{index}"):
                selected = label_to_option[selected_label]
                is_correct = selected == question.correct_answer

                if is_correct:
                    st.success("Correct!")
                    st.session_state.score = st.session_state.get("score", 0) + 1
                else:
                    st.error("Not quite.")
                    st.session_state.review = st.session_state.get("review", []) + [{
                        "question": question.question,
                        "selected": selected,
                        "correct": question.correct_answer,
                        "explanation": question.explanation,
                    }]

                st.info(f"**Explanation:** {question.explanation}")
                st.session_state.answered = True
                st.session_state.selected_answer = selected
                st.rerun()
        else:
            selected = st.session_state.get("selected_answer")
            if selected == question.correct_answer:
                st.success("Correct!")
            else:
                st.error("Not quite.")
            st.info(f"**Explanation:** {question.explanation}")
            if st.button("Next question", key=f"next_question_{index}"):
                st.session_state.current_question = index + 1
                st.session_state.answered = False
                st.session_state.pop("selected_answer", None)
                st.rerun()
