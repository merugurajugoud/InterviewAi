import io
from fpdf import FPDF
from fpdf.enums import XPos, YPos
import PyPDF2
from docx import Document
from docx.shared import Pt
from utils.logger import get_logger

logger = get_logger(__name__)


def _get_thresholds():
    from services.explainer_service import THRESHOLDS
    return THRESHOLDS


def _get_feature_labels():
    from services.explainer_service import FEATURE_LABELS
    return FEATURE_LABELS


LEARNING_RESOURCES = {
    "keyword_match_score": [
        "LeetCode (leetcode.com) - practice domain-specific coding problems",
        "Official documentation for your target tech stack",
    ],
    "communication_score": [
        "Coursera: Improving Communication Skills (coursera.org)",
        "Toastmasters International (toastmasters.org)",
    ],
    "sentiment_score": [
        "TED Talks on confidence and public speaking (ted.com)",
        "Coursera: Dynamic Public Speaking (coursera.org)",
    ],
    "vocab_richness": [
        "Vocabulary.com - daily vocabulary building (vocabulary.com)",
        "Magoosh Vocabulary Builder (magoosh.com)",
    ],
    "filler_ratio": [
        "Toastmasters International (toastmasters.org)",
        "Public Speaking workshops on Eventbrite",
    ],
    "experience_years": [
        "Build a GitHub portfolio - contribute to open source projects",
        "First Contributions guide (firstcontributions.github.io)",
    ],
    "education_score": [
        "Coursera degrees and professional certificates (coursera.org)",
        "edX professional certificates (edx.org)",
    ],
    "skills_count": [
        "Udemy - skill-specific courses (udemy.com)",
        "Pluralsight - technology skill paths (pluralsight.com)",
    ],
}


def _safe(text: str) -> str:
    """Replace non-latin-1 characters so fpdf2 Helvetica doesn't crash."""
    return (text
        .replace('\u2014', '-').replace('\u2013', '-')  # em/en dash
        .replace('\u2018', "'").replace('\u2019', "'")  # smart quotes
        .replace('\u201c', '"').replace('\u201d', '"')  # smart double quotes
        .replace('\u2022', '*').replace('\u2026', '...')  # bullet, ellipsis
        .encode('latin-1', errors='replace').decode('latin-1'))


def extract_text_from_pdf(file_bytes: bytes) -> str:
    try:
        reader = PyPDF2.PdfReader(io.BytesIO(file_bytes))
        text = ""
        for page in reader.pages:
            text += page.extract_text() or ""
        return text.strip()
    except Exception as e:
        logger.error(f"PDF extraction error: {e}")
        return ""


def generate_pdf_report(candidate_name: str, score: float, decision: str,
                        confidence: float, explanations: list, feedback: list,
                        feature_scores: dict = None, feature_breakdown: dict = None) -> bytes:
    THRESHOLDS = _get_thresholds()
    FEATURE_LABELS = _get_feature_labels()

    pdf = FPDF()
    pdf.compress = False
    pdf.add_page()

    # Title
    pdf.set_font("Helvetica", "B", 20)
    pdf.set_fill_color(37, 99, 235)
    pdf.set_text_color(255, 255, 255)
    pdf.cell(0, 14, "Interview Evaluation Report", fill=True,
             new_x=XPos.LMARGIN, new_y=YPos.NEXT, align="C")
    pdf.ln(6)

    # Candidate Info
    pdf.set_text_color(30, 30, 30)
    pdf.set_font("Helvetica", "B", 13)
    pdf.cell(0, 8, _safe(f"Candidate: {candidate_name}"), new_x=XPos.LMARGIN, new_y=YPos.NEXT)
    pdf.set_font("Helvetica", "", 12)
    pdf.cell(0, 7, _safe(f"Score: {score:.1f} / 100"), new_x=XPos.LMARGIN, new_y=YPos.NEXT)

    color = (22, 163, 74) if decision == "Selected" else (220, 38, 38)
    pdf.set_text_color(*color)
    pdf.set_font("Helvetica", "B", 13)
    pdf.cell(0, 8, _safe(f"Evaluation Outcome: {decision}  (Confidence: {confidence:.1f}%)"),
             new_x=XPos.LMARGIN, new_y=YPos.NEXT)
    pdf.set_text_color(100, 100, 100)
    pdf.set_font("Helvetica", "I", 10)
    pdf.cell(0, 6, _safe("This report is for informational purposes only and does not constitute a hiring decision."),
             new_x=XPos.LMARGIN, new_y=YPos.NEXT)
    pdf.ln(4)

    # Feature Score Breakdown
    if feature_scores is not None:
        pdf.set_text_color(30, 30, 30)
        pdf.set_font("Helvetica", "B", 13)
        pdf.cell(0, 8, "Feature Score Breakdown", new_x=XPos.LMARGIN, new_y=YPos.NEXT)
        pdf.set_font("Helvetica", "", 10)
        for key, threshold in THRESHOLDS.items():
            label = FEATURE_LABELS.get(key, key)
            raw_score = feature_scores.get(key, 0.0)
            indicator = "NEEDS WORK" if (raw_score > threshold if key == "filler_ratio" else raw_score < threshold) else "PASS"
            row = _safe(f"  {label}: {raw_score:.2f}  (threshold: {threshold})  [{indicator}]")
            pdf.cell(0, 6, row, new_x=XPos.LMARGIN, new_y=YPos.NEXT)
        pdf.ln(4)

    # Explainability
    pdf.set_text_color(30, 30, 30)
    pdf.set_font("Helvetica", "B", 13)
    pdf.cell(0, 8, "Why this decision was made:", new_x=XPos.LMARGIN, new_y=YPos.NEXT)
    pdf.set_font("Helvetica", "", 11)
    for reason in explanations:
        pdf.multi_cell(0, 7, _safe(f"  - {reason}"), new_x=XPos.LMARGIN, new_y=YPos.NEXT)
    pdf.ln(4)

    # Feedback
    pdf.set_font("Helvetica", "B", 13)
    pdf.cell(0, 8, "Improvement Suggestions:", new_x=XPos.LMARGIN, new_y=YPos.NEXT)
    pdf.set_font("Helvetica", "", 11)
    for item in feedback:
        pdf.multi_cell(0, 7, _safe(f"  * {item}"), new_x=XPos.LMARGIN, new_y=YPos.NEXT)
    pdf.ln(6)

    # Learning Resources
    if feature_scores is not None:
        pdf.set_text_color(30, 30, 30)
        pdf.set_font("Helvetica", "B", 13)
        pdf.cell(0, 8, "Recommended Learning Resources", new_x=XPos.LMARGIN, new_y=YPos.NEXT)
        for key, threshold in THRESHOLDS.items():
            raw_score = feature_scores.get(key, 0.0)
            below = raw_score > threshold if key == "filler_ratio" else raw_score < threshold
            if below:
                label = FEATURE_LABELS.get(key, key)
                pdf.set_font("Helvetica", "B", 11)
                pdf.cell(0, 7, _safe(f"  {label}:"), new_x=XPos.LMARGIN, new_y=YPos.NEXT)
                pdf.set_font("Helvetica", "", 11)
                for resource in LEARNING_RESOURCES.get(key, []):
                    pdf.multi_cell(0, 6, _safe(f"    - {resource}"), new_x=XPos.LMARGIN, new_y=YPos.NEXT)
        pdf.ln(6)

    # Footer
    pdf.set_font("Helvetica", "I", 9)
    pdf.set_text_color(150, 150, 150)
    pdf.cell(0, 6, "Generated by the Explainable Interview Rejection System",
             new_x=XPos.LMARGIN, new_y=YPos.NEXT, align="C")

    return bytes(pdf.output())


def generate_docx_report(candidate_name: str, score: float, decision: str,
                         confidence: float, explanations: list, feedback: list,
                         feature_scores: dict = None, feature_breakdown: dict = None) -> bytes:
    THRESHOLDS = _get_thresholds()
    FEATURE_LABELS = _get_feature_labels()

    doc = Document()

    title = doc.add_paragraph()
    run = title.add_run("Interview Evaluation Report")
    run.bold = True
    run.font.size = Pt(20)

    doc.add_paragraph(f"Candidate: {candidate_name}")
    doc.add_paragraph(f"Score: {score:.1f} / 100")
    doc.add_paragraph(f"Evaluation Outcome: {decision}  (Confidence: {confidence:.1f}%)")
    doc.add_paragraph(
        "This report is for informational purposes only and does not constitute a hiring decision."
    )

    if feature_scores is not None:
        doc.add_heading("Feature Score Breakdown", level=2)
        table = doc.add_table(rows=1, cols=4)
        table.style = "Table Grid"
        hdr = table.rows[0].cells
        hdr[0].text, hdr[1].text, hdr[2].text, hdr[3].text = "Feature", "Score", "Threshold", "Status"
        for key, threshold in THRESHOLDS.items():
            label = FEATURE_LABELS.get(key, key)
            raw_score = feature_scores.get(key, 0.0)
            status = "NEEDS WORK" if (raw_score > threshold if key == "filler_ratio" else raw_score < threshold) else "PASS"
            row = table.add_row().cells
            row[0].text, row[1].text, row[2].text, row[3].text = label, f"{raw_score:.2f}", str(threshold), status

    doc.add_heading("Why this decision was made:", level=2)
    for reason in explanations:
        doc.add_paragraph(reason, style="List Bullet")

    doc.add_heading("Improvement Suggestions:", level=2)
    for item in feedback:
        doc.add_paragraph(item, style="List Bullet")

    if feature_scores is not None:
        doc.add_heading("Recommended Learning Resources", level=2)
        for key, threshold in THRESHOLDS.items():
            raw_score = feature_scores.get(key, 0.0)
            below = raw_score > threshold if key == "filler_ratio" else raw_score < threshold
            if below:
                label = FEATURE_LABELS.get(key, key)
                doc.add_heading(label, level=3)
                for resource in LEARNING_RESOURCES.get(key, []):
                    doc.add_paragraph(resource, style="List Bullet")

    doc.add_paragraph("Generated by the Explainable Interview Rejection System")

    buf = io.BytesIO()
    doc.save(buf)
    buf.seek(0)
    return buf.read()
