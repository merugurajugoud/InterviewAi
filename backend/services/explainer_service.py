import pickle
import numpy as np
import os
from services.ml_service import FEATURE_NAMES, _load_model, _model, _scaler, build_feature_vector
from utils.logger import get_logger

logger = get_logger(__name__)

FEATURE_LABELS = {
    "keyword_match_score": "Technical keyword match",
    "communication_score": "Communication quality",
    "sentiment_score": "Overall sentiment / confidence",
    "vocab_richness": "Vocabulary richness",
    "filler_ratio": "Filler word usage (negative)",
    "experience_years": "Years of experience",
    "education_score": "Education level",
    "skills_count": "Number of listed skills",
}

THRESHOLDS = {
    "keyword_match_score": 0.30,
    "communication_score": 0.40,
    "sentiment_score": 0.45,
    "vocab_richness": 0.30,
    "filler_ratio": 0.05,   # high filler = bad
    "experience_years": 0.20,
    "education_score": 0.40,
    "skills_count": 0.25,
}


def explain(nlp_features: dict, profile: dict, decision: str) -> dict:
    """
    Produce SHAP-style explanations. Uses model SHAP values when available,
    falls back to rule-based reasoning from feature values.
    """
    import importlib
    import services.ml_service as ml_svc
    ml_svc._load_model()

    feature_vec = build_feature_vector(nlp_features, profile)
    reasons = []
    shap_dict = {}

    # Try real SHAP
    try:
        if ml_svc._model is not None and ml_svc._scaler is not None:
            import shap as shap_lib
            scaled = ml_svc._scaler.transform([feature_vec])
            explainer = shap_lib.TreeExplainer(ml_svc._model)
            shap_values = explainer.shap_values(scaled)
            # For binary classification shap_values is a list [class0, class1]
            sv = shap_values[1][0] if isinstance(shap_values, list) else shap_values[0]
            shap_dict = {FEATURE_NAMES[i]: round(float(sv[i]), 4) for i in range(len(FEATURE_NAMES))}
    except Exception as e:
        logger.warning(f"SHAP computation failed, using rule-based fallback: {e}")

    # Rule-based reasons (always generated for human readability)
    named = {FEATURE_NAMES[i]: feature_vec[i] for i in range(len(FEATURE_NAMES))}

    if named["keyword_match_score"] < THRESHOLDS["keyword_match_score"]:
        reasons.append("Low technical keyword match — candidate's transcript lacked sufficient domain keywords.")
    if named["communication_score"] < THRESHOLDS["communication_score"]:
        reasons.append("Poor communication quality — responses were unclear or lacked structure.")
    if named["sentiment_score"] < THRESHOLDS["sentiment_score"]:
        reasons.append("Negative or low-confidence sentiment detected in the interview.")
    if named["filler_ratio"] > THRESHOLDS["filler_ratio"]:
        reasons.append("High filler word usage ('uh', 'um', 'like') reduced fluency score.")
    if named["vocab_richness"] < THRESHOLDS["vocab_richness"]:
        reasons.append("Limited vocabulary richness in responses.")
    if named["experience_years"] < THRESHOLDS["experience_years"]:
        reasons.append("Insufficient years of professional experience for this role.")
    if named["education_score"] < THRESHOLDS["education_score"]:
        reasons.append("Educational background below the typical threshold for this position.")
    if named["skills_count"] < THRESHOLDS["skills_count"]:
        reasons.append("Few relevant technical skills listed in the candidate profile.")

    if decision == "Selected" and not reasons:
        reasons.append("Candidate met all key thresholds — technical, communication, and experience requirements satisfied.")

    return {
        "reasons": reasons if reasons else ["All evaluation criteria were within acceptable ranges."],
        "shap_values": shap_dict,
        "feature_breakdown": {FEATURE_LABELS.get(k, k): round(float(v), 4) for k, v in named.items()},
    }
