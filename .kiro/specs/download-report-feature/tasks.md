# Implementation Plan

- [x] 1. Write bug condition exploration test
  - **Property 1: Bug Condition** - Report Format, Label, Breakdown, and UI Defects
  - **CRITICAL**: This test MUST FAIL on unfixed code — failure confirms the bugs exist
  - **DO NOT attempt to fix the test or the code when it fails**
  - **GOAL**: Surface counterexamples that demonstrate each defect on unfixed code
  - **Scoped PBT Approach**: Scope each property to the concrete failing case(s) for reproducibility
  - Test 1 — DOCX format: call `GET /predict/report/{id}?format=docx` and assert response has `Content-Type: application/vnd.openxmlformats-officedocument.wordprocessingml.document` — will return 422 or PDF on unfixed code
  - Test 2 — Verdict label: call `generate_pdf_report(...)` and assert `"Decision:"` is absent from output bytes — will fail because unfixed code writes `"Decision: Rejected"` in bold
  - Test 3 — Missing feature breakdown: call `generate_pdf_report(...)` with a `feature_breakdown` dict and assert at least one feature label (e.g. `"Keyword Match"`) appears in output — will fail on unfixed code
  - Test 4 — Missing learning resources: call `generate_pdf_report(...)` with `communication_score=0.30` (below threshold 0.40) and assert a resource string (e.g. `"Coursera"`) appears in output — will fail on unfixed code
  - Test 5 — Chart overlap: render `CandidateDashboard` and assert the score `<p>` element does NOT have class `-mt-8` — will fail on unfixed code
  - Run all tests on UNFIXED code
  - **EXPECTED OUTCOME**: All tests FAIL (this is correct — it proves the bugs exist)
  - Document counterexamples found (e.g. `"Decision: Rejected"` present, `"Coursera"` absent, 422 on docx request)
  - Mark task complete when tests are written, run, and failures are documented
  - _Requirements: 1.1, 1.2, 1.3, 1.4, 1.5, 1.6_

- [x] 2. Write preservation property tests (BEFORE implementing fix)
  - **Property 2: Preservation** - Auth, Error Responses, Report Content, and Dashboard Layout
  - **IMPORTANT**: Follow observation-first methodology — run unfixed code with non-buggy inputs and record actual outputs
  - Observe: unauthenticated `GET /predict/report/{id}` returns HTTP 401 on unfixed code
  - Observe: `GET /predict/report/nonexistent` returns HTTP 404 on unfixed code
  - Observe: `GET /predict/report/not-an-objectid` returns HTTP 400 on unfixed code
  - Observe: `generate_pdf_report(explanations=["reason A", "reason B"], feedback=["tip 1"])` output contains `"reason A"`, `"reason B"`, `"tip 1"` verbatim
  - Observe: `format=pdf` response has `Content-Type: application/pdf` and `Content-Disposition: attachment` header
  - Write property-based test: for any list of explanation strings and feedback items (non-buggy inputs), the report output contains all items verbatim
  - Write property-based test: for any result_id that is unauthenticated / missing / malformed, the response status code matches the original (401 / 404 / 400)
  - Verify all preservation tests PASS on UNFIXED code
  - **EXPECTED OUTCOME**: Tests PASS (confirms baseline behavior to preserve)
  - Mark task complete when tests are written, run, and passing on unfixed code
  - _Requirements: 3.1, 3.2, 3.3, 3.4, 3.5, 3.6, 3.7, 3.8_

- [x] 3. Add `feature_breakdown` field to `ResultInDB` (backend/models/result.py)
  - Add `feature_breakdown: Optional[dict] = None` to the `ResultInDB` Pydantic model
  - Verify `ResultInDB` accepts and stores a `feature_breakdown` dict without validation error
  - _Bug_Condition: isBugCondition(input) where feature_breakdown_section ABSENT IN report_content_
  - _Expected_Behavior: ResultInDB validates and surfaces feature_breakdown via the Pydantic layer_
  - _Preservation: All other ResultInDB fields and validation remain unchanged_
  - _Requirements: 2.6_

- [x] 4. Add `python-docx` to requirements.txt (backend/requirements.txt)
  - Append `python-docx` to `backend/requirements.txt`
  - _Bug_Condition: isBugCondition(input) where input.format == "docx" — library absent causes ImportError_
  - _Expected_Behavior: DOCX generation is importable and available at runtime_
  - _Preservation: All existing dependencies unchanged_
  - _Requirements: 2.1_

- [x] 5. Add `LEARNING_RESOURCES` map and update `generate_pdf_report()` and add `generate_docx_report()` (backend/utils/pdf_utils.py)

  - [x] 5.1 Add `LEARNING_RESOURCES` module-level dict
    - Define mapping from each of the 8 feature keys to a list of curated resource strings:
      - `keyword_match_score` → LeetCode, domain-specific documentation
      - `communication_score` → Coursera (communication courses), Toastmasters
      - `sentiment_score` → TED Talks, presentation skills courses
      - `vocab_richness` → Magoosh, Vocabulary.com
      - `filler_ratio` → Toastmasters, public speaking workshops
      - `experience_years` → GitHub portfolio building, open source contribution guides
      - `education_score` → Coursera degrees/certificates, edX professional certificates
      - `skills_count` → Udemy, Pluralsight
    - _Requirements: 2.3_

  - [x] 5.2 Update `generate_pdf_report()` signature and content
    - Add parameters: `feature_breakdown: dict` and `feature_scores: dict`
    - Replace `"Decision: {decision}"` header with `"Evaluation Outcome: {decision}"`
    - Add disclaimer cell after the outcome line: `"This report is for informational purposes only..."`
    - Add "Feature Score Breakdown" section: table rows for each feature showing label, score (2 dp), threshold, and pass/fail indicator
    - Add "Learning Resources" section: for each feature where `score < threshold`, list resources from `LEARNING_RESOURCES`
    - Keep all existing sections (explanations, feedback, footer) unchanged
    - _Bug_Condition: isBugCondition(input) where "Decision:" IN report_content OR feature_breakdown_section ABSENT OR learning_resources_section ABSENT_
    - _Expected_Behavior: report contains "Evaluation Outcome", disclaimer, feature breakdown table, and learning resources for weak features_
    - _Preservation: explanations and feedback sections remain present and identical in content_
    - _Requirements: 2.2, 2.3, 2.6, 3.4, 3.5_

  - [x] 5.3 Add `generate_docx_report()` function
    - New function with the same signature as the updated `generate_pdf_report()`
    - Use `python-docx` (`Document`) to build a DOCX with identical sections: Header, Candidate Info, Evaluation Outcome + disclaimer, Feature Score Breakdown table, Explanations, Feedback, Learning Resources, Footer
    - Return `bytes` via `io.BytesIO`
    - _Bug_Condition: isBugCondition(input) where input.format == "docx"_
    - _Expected_Behavior: returns non-empty bytes parseable as a valid DOCX by python-docx_
    - _Requirements: 2.1_

- [x] 6. Update `download_report` route with `format` query param (backend/routes/predict.py)
  - Add `format: str = Query("pdf", regex="^(pdf|docx)$")` parameter to `download_report()`
  - Import `generate_docx_report` alongside `generate_pdf_report`
  - Pass `feature_breakdown` and raw feature scores from the result document to both generators
  - Branch on `format`: call `generate_docx_report()` for `"docx"`, `generate_pdf_report()` for `"pdf"`
  - Set `media_type` and `Content-Disposition` filename extension correctly per format (`report_*.pdf` vs `report_*.docx`)
  - _Bug_Condition: isBugCondition(input) where input.format == "docx" — route ignores format param_
  - _Expected_Behavior: format=docx returns valid DOCX bytes with correct Content-Type; format=pdf (or no param) returns PDF with Content-Type: application/pdf_
  - _Preservation: 401/404/400 error responses unchanged; PDF Content-Type and Content-Disposition headers unchanged for format=pdf_
  - _Requirements: 2.1, 3.1, 3.2, 3.3, 3.8_

- [x] 7. Update `getReportUrl()` in api.js to accept format param (frontend/src/services/api.js)
  - Change signature to `getReportUrl(resultId, format = "pdf")`
  - Return `` `/api/predict/report/${resultId}?format=${format}` ``
  - _Bug_Condition: isBugCondition(input) where format_selector_modal NOT shown — getReportUrl has no format param_
  - _Expected_Behavior: URL includes ?format=pdf or ?format=docx as specified by caller_
  - _Preservation: default format="pdf" keeps existing call sites working without changes_
  - _Requirements: 2.1, 2.4, 2.5_

- [x] 8. Fix RadialBarChart overlap and add format selector modal in CandidateDashboard (frontend/src/pages/CandidateDashboard.jsx)

  - [x] 8.1 Fix RadialBarChart score text overlap
    - Wrap `<ResponsiveContainer>` and score `<p>` in a single `<div className="relative w-40 h-40">`
    - Change `<ResponsiveContainer>` to `width="100%" height="100%"` inside the wrapper
    - Change score `<p>` to `className="absolute inset-0 flex items-center justify-center text-4xl font-extrabold text-white"`, removing the `-mt-8` class
    - _Bug_Condition: isBugCondition(DashboardRender) where score_text overlaps radial_chart due to -mt-8_
    - _Expected_Behavior: score text is absolutely centered inside a relative wrapper with no overlap_
    - _Preservation: score chart, decision badge, confidence bar, and feedback sections continue to render correctly_
    - _Requirements: 3.7_

  - [x] 8.2 Add format selector modal
    - Add `formatModal` state: `{ open: false, resultId: null }`
    - Replace the `<a href={getReportUrl(...)}>` anchor with a `<button>` that sets `formatModal = { open: true, resultId: result.id || result.result_id }`
    - Render a modal (conditionally on `formatModal.open`) with "PDF" and "DOCX" buttons; each button calls `getReportUrl(formatModal.resultId, format)`, opens in a new tab, and closes the modal
    - _Bug_Condition: isBugCondition(UIDownloadAction { dashboard: "candidate" }) where format_selector_modal NOT shown_
    - _Expected_Behavior: clicking Download Report shows a format selector modal before initiating download_
    - _Preservation: CandidateDashboard layout and all other sections unchanged_
    - _Requirements: 2.5, 3.7_

- [x] 9. Add format selector modal to RecruiterDashboard (frontend/src/pages/RecruiterDashboard.jsx)
  - Add `formatModal` state: `{ open: false, resultId: null }`
  - Replace the `<a href={getReportUrl(c.result_id)}>` anchor with a `<button>` that sets `formatModal = { open: true, resultId: c.result_id }`
  - Render a modal (conditionally on `formatModal.open`) with "PDF" and "DOCX" buttons; each button calls `getReportUrl(formatModal.resultId, format)`, opens in a new tab, and closes the modal
  - _Bug_Condition: isBugCondition(UIDownloadAction { dashboard: "recruiter" }) where format_selector_modal NOT shown_
  - _Expected_Behavior: clicking the download icon shows a format selector modal before initiating download_
  - _Preservation: candidate table (name, email, role, score, decision badge, view/download actions) renders without layout regression_
  - _Requirements: 2.4, 3.6_

- [x] 10. Verify bug condition exploration test now passes
  - **Property 1: Expected Behavior** - Report Format, Label, Breakdown, and UI Defects
  - **IMPORTANT**: Re-run the SAME tests from task 1 — do NOT write new tests
  - The tests from task 1 encode the expected behavior; when they pass, the fix is confirmed
  - Run all 5 bug condition tests from step 1 against the fixed code
  - **EXPECTED OUTCOME**: All tests PASS (confirms all 6 defects are resolved)
  - _Requirements: 2.1, 2.2, 2.3, 2.4, 2.5, 2.6_

- [x] 11. Verify preservation tests still pass
  - **Property 2: Preservation** - Auth, Error Responses, Report Content, and Dashboard Layout
  - **IMPORTANT**: Re-run the SAME tests from task 2 — do NOT write new tests
  - Run all preservation property tests from step 2 against the fixed code
  - **EXPECTED OUTCOME**: All tests PASS (confirms no regressions)
  - _Requirements: 3.1, 3.2, 3.3, 3.4, 3.5, 3.6, 3.7, 3.8_

- [x] 12. Checkpoint — Ensure all tests pass
  - Run the full test suite (unit, property-based, and integration tests)
  - Confirm bug condition exploration tests pass (task 10)
  - Confirm preservation tests pass (task 11)
  - Ensure all tests pass; ask the user if any questions arise
