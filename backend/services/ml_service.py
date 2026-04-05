import pickle
import numpy as np
import os
from utils.logger import get_logger

logger = get_logger(__name__)

MODEL_PATH = os.path.join(os.path.dirname(__file__), "../ml/model.pkl")
SCALER_PATH = os.path.join(os.path.dirname(__file__), "../ml/scaler.pkl")

_model = None
_scaler = None

FEATURE_NAMES = [
    "keyword_match_score",
    "communication_score",
    "sentiment_score",
    "vocab_richness",
    "filler_ratio",
    "experience_years",
    "education_score",
    "skills_count",
]


def _load_model():
    global _model, _scaler
    if _model is None:
        try:
            with open(MODEL_PATH, "rb") as f:
                _model = pickle.load(f)
            with open(SCALER_PATH, "rb") as f:
                _scaler = pickle.load(f)
            logger.info("ML model loaded successfully")
        except FileNotFoundError:
            logger.warning("Model files not found – using heuristic fallback")
            _model = None
            _scaler = None


def _education_score(education: str) -> float:
    edu = education.lower()
    if "phd" in edu or "doctorate" in edu:
        return 1.0
    if "master" in edu or "mtech" in edu or "msc" in edu or "mba" in edu:
        return 0.8
    if "bachelor" in edu or "btech" in edu or "bsc" in edu or "be" in edu:
        return 0.6
    if "diploma" in edu:
        return 0.4
    return 0.2


def build_feature_vector(nlp_features: dict, profile: dict) -> np.ndarray:
    """Combine NLP output + candidate profile into a numeric feature vector."""
    edu_score = _education_score(profile.get("education", ""))
    skills_count = min(len(profile.get("skills", [])) / 10.0, 1.0)
    experience_norm = min(profile.get("experience_years", 0) / 10.0, 1.0)

    vec = [
        nlp_features.get("keyword_match_score", 0.0),
        nlp_features.get("communication_score", 0.0),
        nlp_features.get("sentiment_score", 0.5),
        nlp_features.get("vocab_richness", 0.0),
        nlp_features.get("filler_ratio", 0.0),
        experience_norm,
        edu_score,
        skills_count,
    ]
    return np.array(vec, dtype=float)


def predict(nlp_features: dict, profile: dict) -> dict:
    """Run prediction, return score, decision, confidence."""
    _load_model()
    feature_vec = build_feature_vector(nlp_features, profile)

    if _model is not None and _scaler is not None:
        scaled = _scaler.transform([feature_vec])
        prob = _model.predict_proba(scaled)[0]
        selected_prob = float(prob[1])
    else:
        # Strict heuristic fallback
        weights = [0.25, 0.20, 0.10, 0.10, -0.15, 0.20, 0.10, 0.05]
        raw = sum(w * v for w, v in zip(weights, feature_vec))
        selected_prob = max(0.0, min(raw, 1.0))

    # ── Named feature values ─────────────────────────────────────────────────
    kw   = feature_vec[0]   # keyword_match_score
    comm = feature_vec[1]   # communication_score
    exp  = feature_vec[5]   # experience_years (normalised 0-1)
    edu  = feature_vec[6]   # education_score
    fill = feature_vec[4]   # filler_ratio
    skills = feature_vec[7] # skills_count (normalised)

    # ── Hard-fail gates — applied REGARDLESS of model output ─────────────────
    # Any single gate triggers rejection
    hard_fail = (
        kw < 0.15 or                        # barely any technical keywords
        comm < 0.25 or                      # very poor communication structure
        fill > 0.15 or                      # excessive filler words
        skills < 0.05 or                    # essentially no skills listed
        (kw < 0.25 and skills < 0.10) or    # weak tech + no skills
        (exp < 0.10 and edu < 0.40)         # no experience AND low education
    )

    # ── Penalty: drag down score for weak profiles ───────────────────────────
    # Penalise the raw probability before applying threshold
    penalty = 0.0
    if kw < 0.25:   penalty += 0.15
    if comm < 0.40: penalty += 0.10
    if fill > 0.10: penalty += 0.10
    if skills < 0.15: penalty += 0.10
    adjusted_prob = max(0.0, selected_prob - penalty)

    # ── Selection threshold raised to 0.65 ───────────────────────────────────
    SELECTION_THRESHOLD = 0.65

    if hard_fail or adjusted_prob < SELECTION_THRESHOLD:
        decision = "Rejected"
        score = round(min(adjusted_prob * 100, 59.9), 2)
    else:
        decision = "Selected"
        score = round(adjusted_prob * 100, 2)

    confidence = round(max(adjusted_prob, 1 - adjusted_prob) * 100, 2)

    return {
        "score": score,
        "decision": decision,
        "confidence": confidence,
        "feature_vector": feature_vec.tolist(),
    }
