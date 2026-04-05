# Bugfix Requirements Document

## Introduction

The interview evaluation platform currently supports downloading evaluation reports only as PDF via a single endpoint (`GET /predict/report/{result_id}`). The existing report omits learning resources for weak areas, exposes the hiring decision prominently (which can be misread as a selection/rejection directive), and provides no DOCX format option. This spec captures the requirements to extend the report download feature to support both PDF and DOCX formats, include learning resource suggestions for weak skill areas, and ensure the report presents scores and evaluation data without making or implying a hiring decision.

## Bug Analysis

### Current Behavior (Defect)

1.1 WHEN a user requests a report download THEN the system only generates a PDF file with no DOCX option available.

1.2 WHEN the report is generated THEN the system prominently displays a "Decision: Selected / Rejected" label styled as a hiring verdict, which implies a direct hiring decision rather than an evaluation score.

1.3 WHEN a candidate's evaluation reveals weak areas (low scores in keyword match, communication, vocabulary, etc.) THEN the system does not include any learning resource suggestions in the downloaded report.

1.4 WHEN a recruiter downloads a report from the candidate table in RecruiterDashboard THEN the system provides only a single unlabeled download icon with no format choice.

1.5 WHEN a candidate downloads their report from CandidateDashboard THEN the system provides only a single "Download Report" button with no format choice.

1.6 WHEN the PDF report is generated THEN the system does not include the per-feature score breakdown (keyword match, communication quality, sentiment, etc.) that is visible in the UI on ResultPage.

### Expected Behavior (Correct)

2.1 WHEN a user requests a report download THEN the system SHALL offer both PDF and DOCX format options and generate the selected format.

2.2 WHEN the report is generated THEN the system SHALL present the evaluation score and confidence level as informational metrics, and SHALL NOT frame the output as a hiring decision (the decision field SHALL be labeled "Evaluation Outcome" and accompanied by a disclaimer that the report is for informational purposes only).

2.3 WHEN a candidate's feature scores reveal weak areas (any feature score below its defined threshold) THEN the system SHALL include curated learning resource suggestions (links or resource names) for each identified weak area in the downloaded report.

2.4 WHEN a recruiter clicks the download action for a candidate in RecruiterDashboard THEN the system SHALL present a format selector (PDF / DOCX) before initiating the download.

2.5 WHEN a candidate clicks "Download Report" in CandidateDashboard THEN the system SHALL present a format selector (PDF / DOCX) before initiating the download.

2.6 WHEN the report is generated in either format THEN the system SHALL include the full per-feature score breakdown section matching the data shown in the ResultPage UI.

### Unchanged Behavior (Regression Prevention)

3.1 WHEN a user with a valid JWT token requests a report THEN the system SHALL CONTINUE TO require authentication and return 401 for unauthenticated requests.

3.2 WHEN a result ID does not exist in the database THEN the system SHALL CONTINUE TO return a 404 error response.

3.3 WHEN an invalid (non-ObjectId) result ID is provided THEN the system SHALL CONTINUE TO return a 400 error response.

3.4 WHEN a report is downloaded THEN the system SHALL CONTINUE TO include the explanations (SHAP/rule-based reasons) section in the report.

3.5 WHEN a report is downloaded THEN the system SHALL CONTINUE TO include the structured feedback sections (skill gaps, communication gaps, experience gaps, improvement suggestions).

3.6 WHEN the recruiter dashboard loads THEN the system SHALL CONTINUE TO display the candidate table with score, role, and existing action buttons without layout regression.

3.7 WHEN the candidate dashboard loads THEN the system SHALL CONTINUE TO display the radial score chart, decision badge, confidence bar, and feedback sections without regression.

3.8 WHEN a PDF report is requested THEN the system SHALL CONTINUE TO return the response with `Content-Type: application/pdf` and a `Content-Disposition: attachment` header.
