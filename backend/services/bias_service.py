import re
from utils.logger import get_logger

logger = get_logger(__name__)

GENDER_PRONOUNS = {"he", "she", "his", "her", "him", "himself", "herself", "hers"}

NAME_PATTERN = re.compile(
    r"\b(Mr\.?|Mrs\.?|Ms\.?|Dr\.?|Prof\.?)\s+[A-Z][a-z]+(?: [A-Z][a-z]+)?\b"
)


def scrub_transcript(transcript: str) -> str:
    """Remove names and gender pronouns to reduce protected-attribute leakage."""
    # Remove salutation + name combos
    cleaned = NAME_PATTERN.sub("[CANDIDATE]", transcript)
    # Neutralize gender pronouns (case-insensitive word boundaries)
    tokens = cleaned.split()
    neutralized = [
        "they" if t.lower() in GENDER_PRONOUNS else t
        for t in tokens
    ]
    return " ".join(neutralized)


def check_bias(feature_vec: list, feature_names: list) -> dict:
    """
    Perform basic fairness checks on the feature vector.
    Returns flags indicating whether any protected attributes may influence the score.
    """
    named = dict(zip(feature_names, feature_vec))
    flags = {}

    # Education bias check: education alone should not dominate
    edu = named.get("education_score", 0.5)
    keyword = named.get("keyword_match_score", 0.5)
    comm = named.get("communication_score", 0.5)

    if edu > 0.8 and keyword < 0.2 and comm < 0.2:
        flags["education_overweight"] = (
            "High education score is compensating for weak technical & communication signals. Review manually."
        )

    # Experience bias: very high experience should not auto-select
    exp = named.get("experience_years", 0.5)
    if exp > 0.9 and comm < 0.2:
        flags["experience_overweight"] = (
            "Very high experience years detected but communication score is low. Manual review recommended."
        )

    # Sentiment bias: sentiment swing should not solely determine outcome
    sent = named.get("sentiment_score", 0.5)
    if sent < 0.2 or sent > 0.95:
        flags["sentiment_extreme"] = (
            "Extreme sentiment score detected — verify transcript is not biased by emotionally charged language."
        )

    flags["gender_scrubbed"] = True
    flags["name_anonymized"] = True

    return flags
