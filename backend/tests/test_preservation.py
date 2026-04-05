"""
Preservation Tests
==================
Minimal tests that MUST PASS on unfixed code.
No HTTP server, no DB, no PyPDF2 — raw bytes checks only.

Validates: Requirements 3.1, 3.2, 3.3, 3.4, 3.5, 3.8
"""

import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from utils.pdf_utils import generate_pdf_report


def test_pdf_contains_explanations():
    """Explanation strings appear verbatim in the raw PDF bytes."""
    result = generate_pdf_report("T", 80.0, "Selected", 90.0, ["reason A", "reason B"], ["tip 1"])
    assert b"reason A" in result
    assert b"reason B" in result
    assert b"tip 1" in result


def test_pdf_content_type_marker():
    """PDF output starts with the %PDF magic bytes."""
    result = generate_pdf_report("T", 80.0, "Selected", 90.0, ["reason A", "reason B"], ["tip 1"])
    assert result[:4] == b"%PDF"


def test_pdf_feedback_preserved():
    """Feedback strings appear verbatim in the raw PDF bytes."""
    result = generate_pdf_report("T", 80.0, "Selected", 90.0, [], ["skill gap X", "improve Y"])
    assert b"skill gap X" in result
    assert b"improve Y" in result


def test_generate_pdf_returns_bytes():
    """generate_pdf_report returns a non-empty bytes object."""
    result = generate_pdf_report("T", 80.0, "Selected", 90.0, ["reason A", "reason B"], ["tip 1"])
    assert isinstance(result, bytes)
    assert len(result) > 0
