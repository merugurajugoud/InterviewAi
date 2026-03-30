from utils.logger import get_logger

logger = get_logger(__name__)


def generate_feedback(explanations: list, nlp_features: dict, profile: dict) -> dict:
    """Transform SHAP explanations into structured, actionable feedback."""
    skill_gaps = []
    communication_gaps = []
    experience_gaps = []
    suggestions = []

    keyword_score = nlp_features.get("keyword_match_score", 0)
    comm_score = nlp_features.get("communication_score", 0)
    sent_score = nlp_features.get("sentiment_score", 0.5)
    filler = nlp_features.get("filler_ratio", 0)
    exp_years = profile.get("experience_years", 0)
    skills = profile.get("skills", [])
    education = profile.get("education", "")
    job_role = profile.get("job_role", "this role")

    # Skill gap analysis
    if keyword_score < 0.3:
        skill_gaps.append(f"Technical keyword coverage is low ({keyword_score * 100:.0f}%).")
        suggestions.append(f"Study core technologies frequently mentioned in job descriptions for {job_role}.")
    if len(skills) < 3:
        skill_gaps.append("Very few skills listed in the candidate profile.")
        suggestions.append("Expand your skill set and ensure your profile accurately lists all relevant technologies.")

    # Communication gap analysis
    if comm_score < 0.4:
        communication_gaps.append("Communication responses lacked clarity and structure.")
        suggestions.append("Practice the STAR method (Situation, Task, Action, Result) for behavioral questions.")
    if filler > 0.05:
        communication_gaps.append(f"High filler word usage detected (ratio: {filler:.2f}).")
        suggestions.append("Record mock interviews and review them to reduce filler words like 'um', 'uh', 'like'.")
    if sent_score < 0.4:
        communication_gaps.append("Responses showed low confidence or negative sentiment overall.")
        suggestions.append("Work on confident, positive framing — focus on what you can do, not what you can't.")

    # Experience gap analysis
    if exp_years < 2:
        experience_gaps.append(f"Only {exp_years} year(s) of experience — below typical threshold for {job_role}.")
        suggestions.append("Consider internships, open-source contributions, or personal projects to build experience.")
    if "bachelor" not in education.lower() and "master" not in education.lower() and "phd" not in education.lower():
        experience_gaps.append("Formal educational credential was not detected or is below expectations.")
        suggestions.append("Highlight relevant certifications, bootcamps, or MOOCs to compensate for formal education gaps.")

    if not skill_gaps and not communication_gaps and not experience_gaps:
        suggestions.append("Keep refining your skills and maintain strong communication in future interviews.")

    return {
        "skill_gaps": skill_gaps,
        "communication_gaps": communication_gaps,
        "experience_gaps": experience_gaps,
        "improvement_suggestions": suggestions,
    }
