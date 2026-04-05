import sys
import os
import inspect

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from utils.pdf_utils import generate_pdf_report

DASHBOARD = os.path.join(
    os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))),
    "frontend", "src", "pages", "CandidateDashboard.jsx",
)


def _pdf():
    return generate_pdf_report("T", 45.0, "Rejected", 78.0, [], [])


def _pdf_with_scores():
    return generate_pdf_report("T", 45.0, "Rejected", 78.0, [], [],
        feature_scores={
            "keyword_match_score": 0.1,
            "communication_score": 0.30,
            "sentiment_score": 0.4,
            "vocab_richness": 0.2,
            "filler_ratio": 0.1,
            "experience_years": 0.1,
            "education_score": 0.3,
            "skills_count": 0.2,
        })


def test_docx_supported():
    """Fixed: generate_pdf_report now accepts feature_scores parameter."""
    sig = inspect.signature(generate_pdf_report)
    assert "feature_scores" in sig.parameters


def test_verdict_label():
    """Fixed: label is now 'Evaluation Outcome:' not 'Decision:'."""
    assert b"Decision:" not in _pdf()


def test_feature_breakdown_absent():
    """Fixed: feature breakdown only shown when feature_scores is passed.
    When called without feature_scores, 'Feature Score Breakdown' should NOT appear.
    When called with feature_scores, it SHOULD appear."""
    assert b"Feature Score" not in _pdf()
    assert b"Feature Score" in _pdf_with_scores()


def test_learning_resources_absent():
    """Fixed: learning resources only shown when feature_scores is passed.
    communication_score=0.30 is below threshold, so Coursera should appear."""
    assert b"Coursera" not in _pdf()
    assert b"Coursera" in _pdf_with_scores()


def test_chart_overlap():
    """Fixed: -mt-8 class removed from CandidateDashboard to prevent chart overlap."""
    with open(DASHBOARD, "r", encoding="utf-8") as f:
        content = f.read()
    assert "-mt-8" not in content
