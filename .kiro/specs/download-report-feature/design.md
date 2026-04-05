# Download Report Feature Bugfix Design

## Overview

The report download feature has several defects: it only produces PDF output, omits the per-feature score breakdown and learning resources, labels the evaluation outcome as a hiring verdict ("Decision: Selected/Rejected"), and provides no format selector in either dashboard. Additionally, `ResultInDB` is missing the `feature_breakdown` field, and the `CandidateDashboard` RadialBarChart score text overlaps the chart due to a negative-margin hack.

The fix adds DOCX support via `python-docx`, enriches both report formats with a feature score breakdown table and learning resources mapped to weak areas, replaces the decision label with a neutral "Evaluation Outcome" + disclaimer, adds a format-selector modal to both dashboards, corrects the chart overlap with proper CSS positioning, and adds `feature_breakdown: Optional[dict]` to `ResultInDB`.

---

## Glossary

- **Bug_Condition (C)**: The set of conditions that trigger any of the defects described in this spec — missing DOCX format, missing feature breakdown, missing learning resources, verdict-style decision label, absent format selector, or chart overlap.
- **Property (P)**: The desired correct behavior for each bug condition — correct format generation, neutral labeling, resource inclusion, format selector presence, and proper chart layout.
- **Preservation**: Existing behaviors that must remain unchanged — authentication enforcement, error responses (400/404), explanations and feedback sections in reports, dashboard layouts, and PDF Content-Type headers.
- **`generate_pdf_report()`**: Function in `backend/utils/pdf_utils.py` that builds a PDF using fpdf2. Currently missing feature breakdown, learning resources, and uses verdict-style decision label.
- **`generate_docx_report()`**: New function to be added to `backend/utils/pdf_utils.py` using python-docx, producing a DOCX with the same sections as the enriched PDF.
- **`download_report()`**: Route handler in `backend/routes/predict.py` (`GET /predict/report/{result_id}`). Will accept a `?format=pdf|docx` query parameter.
- **`THRESHOLDS`**: Per-feature threshold dict in `backend/services/explainer_service.py` used to determine weak areas.
- **`LEARNING_RESOURCES`**: New mapping from feature key to curated resource list, to be defined in `backend/utils/pdf_utils.py`.
- **`ResultInDB`**: Pydantic model in `backend/models/result.py`. Missing `feature_breakdown: Optional[dict]` field.
- **`isBugCondition(input)`**: Pseudocode predicate identifying inputs that trigger any of the documented defects.
- **`FormatSelectorModal`**: New React component (or inline state) in both dashboards that presents PDF/DOCX buttons before initiating a download.

---

## Bug Details

### Bug Condition

The bug manifests across six distinct defect areas that share a common root: the report generation pipeline was built as a minimal MVP and never extended. The `download_report` route ignores format, `generate_pdf_report` omits feature data and uses verdict language, no format selector exists in the UI, `ResultInDB` lacks the `feature_breakdown` field, and the RadialBarChart uses a negative-margin workaround that causes visual overlap.

**Formal Specification:**
```
FUNCTION isBugCondition(input)
  INPUT: input — one of:
           ReportRequest { result_id, format, feature_breakdown, score_per_feature }
           UIDownloadAction { dashboard: "candidate" | "recruiter" }
           DashboardRender { component: "CandidateDashboard" }
  OUTPUT: boolean

  IF input IS ReportRequest THEN
    RETURN (input.format == "docx")                          -- no DOCX support
        OR ("Decision:" IN report_content(input))            -- verdict label present
        OR (learning_resources_section ABSENT IN report_content(input)
            AND any_feature_below_threshold(input.score_per_feature))
        OR (feature_breakdown_section ABSENT IN report_content(input))
  END IF

  IF input IS UIDownloadAction THEN
    RETURN format_selector_modal NOT shown before download
  END IF

  IF input IS DashboardRender THEN
    RETURN score_text overlaps radial_chart  -- -mt-8 negative margin
  END IF

  RETURN false
END FUNCTION
```

### Examples

- **DOCX request**: `GET /predict/report/abc123?format=docx` → currently returns 422 or falls back to PDF. Expected: valid DOCX bytes with `Content-Type: application/vnd.openxmlformats-officedocument.wordprocessingml.document`.
- **Verdict label**: Generated PDF contains `"Decision: Rejected"` in bold red. Expected: `"Evaluation Outcome: Rejected"` with disclaimer `"This report is for informational purposes only..."`.
- **Missing resources**: Candidate with `communication_score=0.30` (below threshold 0.40) receives a report with no Coursera/Toastmasters links. Expected: learning resources section lists Coursera and Toastmasters for communication.
- **Missing feature breakdown**: Report has no table of keyword_match, communication_score, etc. Expected: a per-feature table with score vs threshold for each of the 8 features.
- **No format selector (recruiter)**: Clicking the download icon immediately navigates to the PDF URL. Expected: a modal appears with "PDF" and "DOCX" buttons.
- **Chart overlap**: Score text `{result.score}%` rendered with `-mt-8` overlaps the RadialBarChart arc. Expected: score text absolutely centered inside a relative wrapper.

---

## Expected Behavior

### Preservation Requirements

**Unchanged Behaviors:**
- Unauthenticated requests to `GET /predict/report/{result_id}` must continue to return HTTP 401.
- Requests with a non-existent `result_id` must continue to return HTTP 404.
- Requests with a malformed (non-ObjectId) `result_id` must continue to return HTTP 400.
- PDF reports must continue to be returned with `Content-Type: application/pdf` and `Content-Disposition: attachment; filename=report_*.pdf`.
- The explanations section (SHAP/rule-based reasons) must remain present in all generated reports.
- The structured feedback sections (skill gaps, communication gaps, experience gaps, improvement suggestions) must remain present in all generated reports.
- The RecruiterDashboard candidate table (name, email, role, score, decision badge, view/download actions) must continue to render without layout regression.
- The CandidateDashboard score chart, decision badge, confidence bar, and feedback sections must continue to render correctly after the overlap fix.

**Scope:**
All inputs that do NOT involve the six defect conditions above are unaffected by this fix. This includes:
- All other API endpoints (auth, upload, process, predict POST, dashboard, assistant).
- Mouse/keyboard interactions unrelated to the download action.
- Report content for candidates with all features above threshold (no learning resources section needed, but the section may be omitted or shown as empty).

---

## Hypothesized Root Cause

1. **MVP-only report generation**: `generate_pdf_report()` was written as a minimal proof-of-concept. It receives only `score`, `decision`, `confidence`, `explanations`, and `feedback` — `feature_breakdown` was never passed through from the route handler, even though it exists in the result document.

2. **Missing `feature_breakdown` in `ResultInDB`**: The Pydantic model omits the field, so it is not validated or surfaced via the model layer, making it easy to overlook when building the report.

3. **No format parameter on the route**: `download_report()` has no `format` query param and always calls `generate_pdf_report()`. DOCX generation was never implemented and `python-docx` is absent from `requirements.txt`.

4. **Verdict-style label copied from ML output**: The `decision` field value (`"Selected"` / `"Rejected"`) was passed directly into the report header without any neutral framing or disclaimer.

5. **No format selector in UI**: Both dashboards use a plain `<a href={getReportUrl(...)}>` anchor that navigates directly. No modal or state was added for format selection. `getReportUrl()` in `api.js` returns a plain string with no format param.

6. **Negative-margin chart overlap**: The score text `<p className="... -mt-8">` was a quick visual hack to pull the text up over the chart. It breaks at different viewport sizes and overlaps the SVG arc.

---

## Correctness Properties

Property 1: Bug Condition - Report Format Support

_For any_ report request where `format=docx`, the fixed `download_report` endpoint SHALL return non-empty bytes with `Content-Type: application/vnd.openxmlformats-officedocument.wordprocessingml.document` and a valid DOCX structure (parseable by python-docx), and for `format=pdf` (or no format param), SHALL continue to return a valid PDF with `Content-Type: application/pdf`.

**Validates: Requirements 2.1, 3.8**

Property 2: Bug Condition - Neutral Evaluation Outcome Label

_For any_ generated report (PDF or DOCX), the fixed report generation functions SHALL NOT include the string `"Decision: Selected"` or `"Decision: Rejected"` as a section header or prominent label, and SHALL include the string `"Evaluation Outcome"` and a disclaimer stating the report is for informational purposes only.

**Validates: Requirements 2.2**

Property 3: Bug Condition - Learning Resources for Weak Areas

_For any_ result where one or more feature scores are below their defined threshold (as specified in `THRESHOLDS`), the fixed report generation SHALL include at least one curated learning resource for each such weak feature, drawn from the `LEARNING_RESOURCES` mapping.

**Validates: Requirements 2.3**

Property 4: Bug Condition - Per-Feature Score Breakdown Included

_For any_ result with a non-empty `feature_breakdown` dict, the fixed report generation SHALL include a section listing each feature's label, its score, and its threshold, for all 8 features defined in `FEATURE_LABELS`.

**Validates: Requirements 2.6**

Property 5: Preservation - Auth, 404, and 400 Error Responses

_For any_ request to `GET /predict/report/{result_id}` that is unauthenticated, references a non-existent result, or provides a malformed ID, the fixed endpoint SHALL produce the same HTTP status code (401, 404, 400 respectively) as the original endpoint.

**Validates: Requirements 3.1, 3.2, 3.3**

Property 6: Preservation - Explanations and Feedback in Reports

_For any_ result with non-empty `explanations` and `feedback`, the fixed report generation functions SHALL include both the explanations section and all non-empty feedback sub-sections (skill gaps, communication gaps, experience gaps, improvement suggestions) in the generated output, identical in content to what the original `generate_pdf_report()` produced for those fields.

**Validates: Requirements 3.4, 3.5**

---

## Fix Implementation

### Changes Required

**File**: `backend/models/result.py`

**Change 1 — Add `feature_breakdown` field to `ResultInDB`**:
- Add `feature_breakdown: Optional[dict] = None` to the model so the field is validated and accessible via the Pydantic layer.

---

**File**: `backend/requirements.txt`

**Change 2 — Add `python-docx`**:
- Append `python-docx` to the requirements file so DOCX generation is available.

---

**File**: `backend/utils/pdf_utils.py`

**Change 3 — Add `LEARNING_RESOURCES` mapping**:
- Define a module-level dict mapping each feature key to a list of resource strings:
  - `keyword_match_score` → LeetCode, domain-specific documentation
  - `communication_score` → Coursera (communication courses), Toastmasters
  - `sentiment_score` → TED Talks, presentation skills courses
  - `vocab_richness` → vocabulary builder apps (e.g., Magoosh, Vocabulary.com)
  - `filler_ratio` → Toastmasters, public speaking workshops
  - `experience_years` → GitHub portfolio building, open source contribution guides
  - `education_score` → Coursera degrees/certificates, edX professional certificates
  - `skills_count` → Udemy, Pluralsight

**Change 4 — Update `generate_pdf_report()` signature and content**:
- Add parameters: `feature_breakdown: dict`, `feature_scores: dict` (raw per-feature float values keyed by feature name).
- Replace `"Decision: {decision}"` header with `"Evaluation Outcome: {decision}"`.
- Add disclaimer cell after the outcome line.
- Add a "Feature Score Breakdown" section: table rows for each feature showing label, score (formatted to 2 dp), threshold, and a pass/fail indicator.
- Add a "Learning Resources" section: for each feature where `score < threshold`, list the resources from `LEARNING_RESOURCES`.
- Keep all existing sections (explanations, feedback, footer) unchanged.

**Change 5 — Add `generate_docx_report()` function**:
- New function with the same signature as the updated `generate_pdf_report()`.
- Uses `python-docx` (`Document`) to build a DOCX with identical sections: Header, Candidate Info, Evaluation Outcome + disclaimer, Feature Score Breakdown table, Explanations, Feedback, Learning Resources, Footer.
- Returns `bytes` (via `io.BytesIO`).

---

**File**: `backend/routes/predict.py`

**Change 6 — Add `format` query parameter to `download_report()`**:
- Add `format: str = Query("pdf", regex="^(pdf|docx)$")` parameter.
- Import `generate_docx_report` alongside `generate_pdf_report`.
- Pass `feature_breakdown` and raw feature scores from the result document to both generators.
- Branch on `format`: call `generate_docx_report()` for `"docx"`, `generate_pdf_report()` for `"pdf"`.
- Set correct `media_type` and `Content-Disposition` filename extension per format.

---

**File**: `frontend/src/services/api.js`

**Change 7 — Update `getReportUrl()` to accept format**:
- Change signature to `getReportUrl(resultId, format = "pdf")`.
- Return `/api/predict/report/${resultId}?format=${format}`.

---

**File**: `frontend/src/pages/RecruiterDashboard.jsx`

**Change 8 — Add format selector modal**:
- Add `formatModal` state: `{ open: false, resultId: null }`.
- Replace the `<a href={getReportUrl(c.result_id)}>` anchor with a `<button>` that sets `formatModal = { open: true, resultId: c.result_id }`.
- Render a small modal/popover (conditionally) with two buttons: "PDF" and "DOCX". Each button constructs the URL via `getReportUrl(formatModal.resultId, format)`, opens it in a new tab, and closes the modal.

---

**File**: `frontend/src/pages/CandidateDashboard.jsx`

**Change 9 — Add format selector modal**:
- Same pattern as Change 8: replace the `<a>` anchor with a button + modal state.

**Change 10 — Fix RadialBarChart score text overlap**:
- Wrap the `<ResponsiveContainer>` and score `<p>` in a single `<div className="relative w-40 h-40">`.
- Change the `<ResponsiveContainer>` to `width="100%" height="100%"` inside the wrapper.
- Change the score `<p>` to `className="absolute inset-0 flex items-center justify-center text-4xl font-extrabold text-white"`, removing the `-mt-8` hack.

---

## Testing Strategy

### Validation Approach

Testing follows two phases: first run exploratory tests against the unfixed code to surface counterexamples and confirm root causes, then verify the fix satisfies all correctness properties and preserves existing behavior.

### Exploratory Bug Condition Checking

**Goal**: Surface counterexamples that demonstrate each defect on unfixed code. Confirm or refute the root cause hypotheses.

**Test Plan**: Write unit tests that call the existing `generate_pdf_report()` and `download_report` route with inputs that should trigger each defect. Run on unfixed code to observe failures.

**Test Cases**:
1. **DOCX format request**: Call `GET /predict/report/{id}?format=docx` — expect 422 or PDF fallback (will fail/misbehave on unfixed code).
2. **Verdict label check**: Call `generate_pdf_report(...)` and assert `"Decision:"` is absent from output — will fail on unfixed code.
3. **Learning resources absent**: Call `generate_pdf_report(...)` with a feature score below threshold and assert resources section is present — will fail on unfixed code.
4. **Feature breakdown absent**: Call `generate_pdf_report(...)` with a `feature_breakdown` dict and assert feature labels appear in output — will fail on unfixed code.
5. **Chart overlap**: Render `CandidateDashboard` and assert score text has no `-mt-8` class — will fail on unfixed code.

**Expected Counterexamples**:
- `generate_pdf_report()` output contains `"Decision: Rejected"` — confirms verdict label defect.
- `generate_pdf_report()` output does not contain any resource URL/name — confirms missing resources defect.
- Route returns 422 for `?format=docx` — confirms missing format parameter.

### Fix Checking

**Goal**: Verify that for all inputs where the bug condition holds, the fixed functions produce the expected behavior.

**Pseudocode:**
```
FOR ALL input WHERE isBugCondition(input) DO
  result := fixed_handler(input)
  ASSERT expectedBehavior(result)
    -- format=docx → valid DOCX bytes, correct Content-Type
    -- report content contains "Evaluation Outcome", not "Decision: Selected/Rejected"
    -- report content contains resources for each feature below threshold
    -- report content contains all 8 feature labels with scores and thresholds
    -- UI shows format selector modal before download
    -- score text is absolutely centered, no overlap
END FOR
```

### Preservation Checking

**Goal**: Verify that for all inputs where the bug condition does NOT hold, the fixed functions produce the same result as the original.

**Pseudocode:**
```
FOR ALL input WHERE NOT isBugCondition(input) DO
  ASSERT original_handler(input) == fixed_handler(input)
    -- 401 for unauthenticated requests
    -- 404 for missing result_id
    -- 400 for malformed result_id
    -- explanations section present and identical
    -- feedback sections present and identical
    -- PDF Content-Type and Content-Disposition headers unchanged
END FOR
```

**Testing Approach**: Property-based testing is recommended for report content preservation because:
- It generates many combinations of explanations, feedback items, and feature scores automatically.
- It catches edge cases (empty explanations, all features above threshold, very long feedback strings).
- It provides strong guarantees that the new sections do not corrupt existing content.

**Test Plan**: Observe behavior of existing `generate_pdf_report()` on unfixed code for inputs with no weak features, then write PBT tests asserting the same content is preserved after the fix.

**Test Cases**:
1. **Explanations preservation**: For any list of explanation strings, the fixed report contains all of them verbatim.
2. **Feedback preservation**: For any feedback dict with non-empty sub-lists, all items appear in the fixed report.
3. **Auth regression**: Unauthenticated request still returns 401.
4. **404 regression**: Non-existent result_id still returns 404.
5. **400 regression**: Malformed result_id still returns 400.
6. **PDF headers regression**: `format=pdf` response still has `Content-Type: application/pdf`.

### Unit Tests

- Test `generate_pdf_report()` with a candidate having all features above threshold — no learning resources section expected.
- Test `generate_pdf_report()` with multiple features below threshold — resources for each weak feature must appear.
- Test `generate_docx_report()` returns parseable DOCX bytes with all required sections.
- Test `download_report` route with `format=docx` returns correct Content-Type.
- Test `download_report` route with `format=pdf` returns correct Content-Type.
- Test `download_report` route with no `format` param defaults to PDF.
- Test `ResultInDB` accepts and stores `feature_breakdown` dict without validation error.

### Property-Based Tests

- **Property 1 (Format Support)**: Generate random `(candidate_name, score, decision, confidence, explanations, feedback, feature_breakdown, feature_scores)` tuples. For `format="pdf"`, assert output is non-empty bytes starting with `%PDF`. For `format="docx"`, assert output is non-empty bytes parseable as a DOCX.
- **Property 2 (Neutral Label)**: For any generated report, assert `"Decision: Selected"` and `"Decision: Rejected"` are absent, and `"Evaluation Outcome"` is present.
- **Property 3 (Learning Resources)**: For any `feature_scores` dict where at least one feature is below threshold, assert the report contains at least one resource string for each such feature.
- **Property 4 (Feature Breakdown)**: For any non-empty `feature_breakdown` dict, assert all 8 feature labels appear in the report output.
- **Property 5 (Auth/404/400 Regression)**: For any result_id value (missing, malformed, or unauthenticated), assert the response status code matches the original endpoint behavior.
- **Property 6 (Explanations/Feedback Preservation)**: For any non-empty `explanations` list and `feedback` dict, assert all items appear in the fixed report output unchanged.

### Integration Tests

- Full flow: run prediction → download PDF report → assert all 8 sections present (header, candidate info, evaluation outcome + disclaimer, feature breakdown, explanations, feedback, learning resources, footer).
- Full flow: run prediction → download DOCX report → open with python-docx → assert all section headings present.
- Format selector: render RecruiterDashboard with a candidate having a result_id → click download button → assert modal renders with PDF and DOCX options → click PDF → assert correct URL opened.
- Format selector: same flow for CandidateDashboard.
- Chart layout: render CandidateDashboard with a result → assert score `<p>` element has `absolute` positioning class and does not have `-mt-8` class.
- Context switching: navigate between RecruiterDashboard and CandidateDashboard → assert no layout regression in candidate table or score card.
