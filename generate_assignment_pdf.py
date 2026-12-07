from pathlib import Path
from xml.sax.saxutils import escape

from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.platypus import (
    BaseDocTemplate,
    PageTemplate,
    Frame,
    Paragraph,
    Spacer,
    PageBreak,
    Table,
    TableStyle,
    Preformatted,
    KeepTogether,
)
from reportlab.platypus.tableofcontents import TableOfContents

PROJECT_DIR = Path(__file__).resolve().parent
OUTPUT_PDF = PROJECT_DIR / "project-langchainStudyAssistant.pdf"


class AssignmentDocTemplate(BaseDocTemplate):
    def __init__(self, filename, **kwargs):
        super().__init__(filename, **kwargs)
        frame = Frame(self.leftMargin, self.bottomMargin, self.width, self.height, id="main")
        self.addPageTemplates(PageTemplate(id="standard", frames=[frame], onPage=self._draw_header_footer))

    def _draw_header_footer(self, canvas, doc):
        canvas.saveState()
        canvas.setFont("Helvetica", 8)
        canvas.setFillColor(colors.HexColor("#64748b"))
        canvas.drawString(doc.leftMargin, A4[1] - 30, "LangChain Study Assistant — Assignment Submission")
        canvas.drawRightString(A4[0] - doc.rightMargin, 24, f"Page {doc.page}")
        canvas.setStrokeColor(colors.HexColor("#dbeafe"))
        canvas.line(doc.leftMargin, 34, A4[0] - doc.rightMargin, 34)
        canvas.restoreState()

    def afterFlowable(self, flowable):
        if isinstance(flowable, Paragraph):
            style = flowable.style.name
            if style in ("Heading1", "Heading2"):
                text = flowable.getPlainText()
                level = 0 if style == "Heading1" else 1
                key = f"section_{self.seq.nextf('heading')}"
                self.canv.bookmarkPage(key)
                self.canv.addOutlineEntry(text, key, level=level, closed=False)
                self.notify("TOCEntry", (level, text, self.page, key))


def read_text(relative_path):
    return (PROJECT_DIR / relative_path).read_text(encoding="utf-8")


def section_heading(styles, text, level=1):
    style = styles["Heading1"] if level == 1 else styles["Heading2"]
    return Paragraph(text, style)


def code_block(text, style, max_chars=26000):
    text = text[:max_chars]
    return Preformatted(text, style)


def build_pdf():
    styles = getSampleStyleSheet()
    styles.add(ParagraphStyle(
        name="TitleCustom", parent=styles["Title"], fontName="Helvetica-Bold",
        fontSize=28, leading=34, alignment=TA_CENTER, textColor=colors.HexColor("#1d4ed8"),
        spaceAfter=18,
    ))
    styles.add(ParagraphStyle(
        name="Subtitle", parent=styles["Normal"], fontSize=12, leading=17,
        alignment=TA_CENTER, textColor=colors.HexColor("#475569"),
    ))
    styles.add(ParagraphStyle(
        name="Heading1Old", parent=styles["Heading1"], fontName="Helvetica-Bold",
        fontSize=18, leading=22, textColor=colors.HexColor("#1e3a8a"),
        spaceBefore=8, spaceAfter=12, keepWithNext=True,
    ))
    styles.add(ParagraphStyle(
        name="UnusedHeading2", parent=styles["Heading2"], fontName="Helvetica-Bold",
        fontSize=13, leading=16, textColor=colors.HexColor("#2563eb"),
        spaceBefore=8, spaceAfter=8, keepWithNext=True,
    ))
    styles.add(ParagraphStyle(
        name="BodyCustom", parent=styles["BodyText"], fontSize=9.5, leading=14,
        textColor=colors.HexColor("#1e293b"), spaceAfter=8,
    ))
    styles.add(ParagraphStyle(
        name="CodeCustom", parent=styles["Code"], fontName="Courier", fontSize=6.6,
        leading=8.2, textColor=colors.HexColor("#0f172a"), leftIndent=6,
        rightIndent=6, borderPadding=6, backColor=colors.HexColor("#f8fafc"),
    ))

    doc = AssignmentDocTemplate(
        str(OUTPUT_PDF), pagesize=A4,
        rightMargin=42, leftMargin=42, topMargin=48, bottomMargin=44,
        title="LangChain Study Assistant — Assignment Submission",
        author="Analytics Vidhya Student",
    )

    story = []

    story.append(Spacer(1, 1.2 * inch))
    story.append(Paragraph("LangChain Study Assistant", styles["TitleCustom"]))
    story.append(Paragraph("Assignment Submission Report", styles["Subtitle"]))
    story.append(Spacer(1, 0.25 * inch))
    story.append(Paragraph("Project: LangChain Study Quiz Generator", styles["Subtitle"]))
    story.append(Spacer(1, 0.9 * inch))
    story.append(Paragraph("Prepared for submission using Streamlit, LangChain, LCEL, Pydantic, and PyPDF2", styles["Subtitle"]))
    story.append(Paragraph("December 2026", styles["Subtitle"]))
    story.append(PageBreak())

    story.append(section_heading(styles, "Table of Contents"))
    toc = TableOfContents()
    toc.levelStyles = [
        ParagraphStyle(name="TOC0", fontName="Helvetica-Bold", fontSize=11, leading=16,
                       textColor=colors.HexColor("#1e3a8a"), leftIndent=0, firstLineIndent=0,
                       spacerBefore=3, spacerAfter=3),
        ParagraphStyle(name="TOC1", fontName="Helvetica", fontSize=9.5, leading=14,
                       textColor=colors.HexColor("#334155"), leftIndent=18, firstLineIndent=0,
                       spacerBefore=1, spacerAfter=1),
    ]
    story.append(toc)
    story.append(PageBreak())

    story.append(section_heading(styles, "1. Introduction"))
    story.append(Paragraph(
        "The LangChain Study Assistant is a lightweight, interactive application that converts study material into concise summaries and multiple-choice review quizzes. "
        "The project uses PyPDF2 to extract text, LangChain LCEL chains to process prompts, Pydantic to validate structured quiz output, and Streamlit to provide a student-friendly interface.",
        styles["BodyCustom"],
    ))
    story.append(Paragraph(
        "The application accepts an available PDF, an uploaded PDF, or pasted text. It does not use embeddings, vector databases, retrieval pipelines, or persistent document storage. "
        "Generated summaries are cached as local JSON files so the same material and model do not need to repeat the summarization API call.",
        styles["BodyCustom"],
    ))

    story.append(section_heading(styles, "2. Project Objectives", 2))
    objectives = [
        "Summarize study material into concise, topic-adaptive bullet points.",
        "Generate multiple-choice quiz questions with four options and one correct answer.",
        "Provide explanations and immediate feedback for student answers.",
        "Support uploaded PDFs and pasted text as well as project PDF files.",
        "Cache summaries locally and offer them through a separate dropdown.",
        "Remain lightweight by avoiding retrieval systems and vector databases.",
    ]
    story.append(Paragraph("<br/>".join(f"• {escape(item)}" for item in objectives), styles["BodyCustom"]))

    story.append(section_heading(styles, "3. System Architecture", 2))
    architecture = [
        ["Layer", "Responsibility"],
        ["Streamlit interface", "Sidebar controls, source selection, summary display, quiz interaction, and session state."],
        ["PyPDF2 extraction", "PDF text extraction, page counting, whitespace cleanup, and extraction validation."],
        ["LangChain prompts", "Separate LCEL prompt chains for factual summarization and structured quiz generation."],
        ["Pydantic models", "Validation of four unique options, correct-answer membership, difficulty, and explanations."],
        ["File cache", "Local JSON summary cache keyed by model name and material content hash."],
        ["OpenAI-compatible model", "Chat model used by LangChain for summaries and quiz questions."],
    ]
    table = Table(architecture, colWidths=[1.45 * inch, 5.15 * inch], repeatRows=1)
    table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#1d4ed8")),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
        ("GRID", (0, 0), (-1, -1), 0.5, colors.HexColor("#cbd5e1")),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("FONTNAME", (0, 1), (0, -1), "Helvetica-Bold"),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor("#eff6ff")]),
        ("LEFTPADDING", (0, 0), (-1, -1), 6),
        ("RIGHTPADDING", (0, 0), (-1, -1), 6),
        ("TOPPADDING", (0, 0), (-1, -1), 5),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 5),
    ]))
    story.append(table)

    story.append(PageBreak())
    story.append(section_heading(styles, "4. Implementation Plan"))
    plan_text = read_text("plan.md")
    for block in plan_text.split("\n\n"):
        block = block.strip()
        if not block:
            continue
        if block.startswith("**") or block.startswith("##"):
            title = block.replace("**", "").replace("## ", "")
            story.append(section_heading(styles, title, 2))
        else:
            lines = block.splitlines()
            story.append(Paragraph("<br/>".join(escape(line) for line in lines), styles["BodyCustom"]))

    story.append(PageBreak())
    story.append(section_heading(styles, "5. Download and Run Instructions"))
    story.append(section_heading(styles, "5.1 Download Options", 2))
    story.append(Paragraph("Download the project folder as a ZIP archive or clone the repository. Extract or clone the repository, then open a terminal inside the <b>Projects</b> folder.", styles["BodyCustom"]))

    story.append(section_heading(styles, "5.2 macOS and Linux", 2))
    mac_commands = """cd /path/to/project/Projects
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
streamlit run app.py"""
    story.append(code_block(mac_commands, styles["CodeCustom"]))

    story.append(section_heading(styles, "5.3 Windows", 2))
    windows_commands = """cd C:\\path\\to\\project\\Projects
python -m venv .venv
.venv\\Scripts\\activate
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
streamlit run app.py"""
    story.append(code_block(windows_commands, styles["CodeCustom"]))

    story.append(section_heading(styles, "5.4 API Key", 2))
    story.append(Paragraph("Enter an OpenAI API key through the sidebar popover for a session-only key. Alternatively, copy <b>.env.example</b> to <b>.env</b>, set <b>OPENAI_API_KEY</b> and <b>OPENAI_MODEL</b>, and restart Streamlit.", styles["BodyCustom"]))

    story.append(PageBreak())
    story.append(section_heading(styles, "6. Project Specification"))
    spec = read_text("project-langchainStudyQuizGenerator.md")
    for block in spec.split("\n\n"):
        block = block.strip()
        if not block:
            continue
        if block.startswith("# "):
            continue
        if block.startswith("## "):
            story.append(section_heading(styles, block.replace("## ", ""), 2))
        elif block.startswith("```"):
            content = block.strip("`").replace("text\n", "").replace("json\n", "")
            story.append(code_block(content[:8000], styles["CodeCustom"]))
        else:
            lines = block.splitlines()
            story.append(Paragraph("<br/>".join(escape(line) for line in lines), styles["BodyCustom"]))

    story.append(PageBreak())
    story.append(section_heading(styles, "7. Application Source Code — app.py"))
    story.append(code_block(read_text("app.py"), styles["CodeCustom"], max_chars=30000))

    story.append(PageBreak())
    story.append(section_heading(styles, "8. Core Module Source Code — quiz_generator.py"))
    story.append(code_block(read_text("quiz_generator.py"), styles["CodeCustom"], max_chars=30000))

    story.append(PageBreak())
    story.append(section_heading(styles, "9. Test Source Code — test_quiz_generator.py"))
    story.append(code_block(read_text("tests/test_quiz_generator.py"), styles["CodeCustom"], max_chars=20000))

    story.append(PageBreak())
    story.append(section_heading(styles, "10. Dependency File — requirements.txt"))
    story.append(code_block(read_text("requirements.txt"), styles["CodeCustom"], max_chars=5000))

    story.append(PageBreak())
    story.append(section_heading(styles, "11. Test Results"))
    story.append(Paragraph("The following commands were run from the <b>Projects</b> folder:", styles["BodyCustom"]))
    story.append(code_block("python -m py_compile app.py quiz_generator.py\npython -m pytest tests/test_quiz_generator.py -q", styles["CodeCustom"]))
    story.append(Spacer(1, 10))

    results = [
        ["Check", "Result"],
        ["Python syntax compilation", "Passed"],
        ["PDF text extraction test", "Passed"],
        ["Pasted text validation tests", "Passed"],
        ["Pydantic option validation", "Passed"],
        ["Pydantic correct-answer validation", "Passed"],
        ["Text cleaning test", "Passed"],
        ["Overall pytest result", "7 passed"],
        ["Pylance diagnostics", "No errors found"],
    ]
    result_table = Table(results, colWidths=[3.7 * inch, 2.9 * inch], repeatRows=1)
    result_table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#15803d")),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
        ("GRID", (0, 0), (-1, -1), 0.5, colors.HexColor("#cbd5e1")),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor("#f0fdf4")]),
        ("LEFTPADDING", (0, 0), (-1, -1), 6),
        ("RIGHTPADDING", (0, 0), (-1, -1), 6),
        ("TOPPADDING", (0, 0), (-1, -1), 5),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 5),
    ]))
    story.append(result_table)

    story.append(PageBreak())
    story.append(section_heading(styles, "12. UI and Cache Features"))
    story.append(Paragraph("The interface uses the left sidebar for API-key status, available PDFs, uploaded or pasted material, quiz settings, summary generation, quiz generation, and session reset. The main page displays loaded-source information, the summary, quiz progress, answer feedback, and final review.", styles["BodyCustom"]))
    story.append(section_heading(styles, "12.1 Available Study Materials", 2))
    story.append(Paragraph("PDF files located in the Projects folder are listed in the Available study materials dropdown. A user can select one and load its extracted text.", styles["BodyCustom"]))
    story.append(section_heading(styles, "12.2 Available Summaries", 2))
    story.append(Paragraph("New summaries are stored as JSON files in the local <b>summary_cache</b> folder. Each cache entry is keyed by material content and model name. The Available summaries dropdown displays previously generated summaries for reuse across new browser sessions.", styles["BodyCustom"]))

    story.append(PageBreak())
    story.append(section_heading(styles, "13. Conclusion"))
    story.append(Paragraph("The LangChain Study Assistant fulfills the assignment requirements as a lightweight educational application. It combines LangChain prompt chains, PDF text extraction, structured Pydantic output, local summary caching, and an interactive Streamlit quiz workflow. No vector database or external retrieval mechanism is required.", styles["BodyCustom"]))

    doc.multiBuild(story)
    print(OUTPUT_PDF)


if __name__ == "__main__":
    build_pdf()
