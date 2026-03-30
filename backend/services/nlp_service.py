import re
import nltk
from nltk.corpus import stopwords
from nltk.tokenize import word_tokenize, sent_tokenize
from nltk.sentiment import SentimentIntensityAnalyzer
from utils.logger import get_logger

logger = get_logger(__name__)

# Download required NLTK data on first run
def _ensure_nltk():
    for resource in ["punkt", "stopwords", "vader_lexicon", "punkt_tab"]:
        try:
            nltk.data.find(f"tokenizers/{resource}")
        except LookupError:
            try:
                nltk.download(resource, quiet=True)
            except Exception:
                pass

_ensure_nltk()

TECHNICAL_KEYWORDS = [
    "python", "java", "javascript", "typescript", "react", "node", "sql", "nosql",
    "mongodb", "postgresql", "mysql", "docker", "kubernetes", "aws", "azure", "gcp",
    "machine learning", "deep learning", "tensorflow", "pytorch", "scikit-learn",
    "fastapi", "flask", "django", "rest", "api", "microservices", "git", "linux",
    "html", "css", "algorithm", "data structure", "system design", "ci/cd",
    "agile", "scrum", "oop", "functional programming", "testing", "devops",
    "neural network", "nlp", "computer vision", "analytics", "spark", "kafka",
    "redis", "elasticsearch", "c++", "c#", "ruby", "go", "rust", "scala",
]


def _get_stopwords():
    try:
        return set(stopwords.words("english"))
    except Exception:
        return set()


def analyze_transcript(transcript: str) -> dict:
    """Run full NLP analysis on an interview transcript."""
    if not transcript or len(transcript.strip()) < 10:
        return _empty_features()

    text_lower = transcript.lower()

    # --- Keyword / Technical skill match ---
    matched_keywords = [kw for kw in TECHNICAL_KEYWORDS if kw in text_lower]
    keyword_match_score = min(len(matched_keywords) / 10.0, 1.0)  # normalize 0–1

    # --- Tokenization & stopword removal ---
    try:
        tokens = word_tokenize(text_lower)
        sw = _get_stopwords()
        filtered_tokens = [t for t in tokens if t.isalpha() and t not in sw]
    except Exception:
        tokens = text_lower.split()
        filtered_tokens = tokens

    # --- Vocabulary richness ---
    vocab_richness = len(set(filtered_tokens)) / max(len(filtered_tokens), 1)

    # --- Sentence-level communication quality ---
    try:
        sentences = sent_tokenize(transcript)
    except Exception:
        sentences = [s.strip() for s in transcript.split('.') if s.strip()]

    avg_sentence_length = (
        sum(len(s.split()) for s in sentences) / max(len(sentences), 1)
    )
    # Good communication: 10–25 words per sentence
    comm_score = 1.0 - abs(avg_sentence_length - 17.5) / 17.5
    comm_score = max(0.0, min(comm_score, 1.0))

    # --- Sentiment ---
    try:
        sia = SentimentIntensityAnalyzer()
        sentiment = sia.polarity_scores(transcript)
        sentiment_score = (sentiment["compound"] + 1) / 2  # normalize -1..1 -> 0..1
    except Exception:
        sentiment_score = 0.5

    # --- Filler word ratio (lower = better) ---
    fillers = ["uh", "um", "like", "you know", "basically", "literally", "actually"]
    filler_count = sum(text_lower.count(f) for f in fillers)
    filler_ratio = filler_count / max(len(tokens), 1)

    return {
        "keyword_match_score": round(keyword_match_score, 4),
        "matched_keywords": matched_keywords[:15],
        "communication_score": round(comm_score, 4),
        "sentiment_score": round(sentiment_score, 4),
        "vocab_richness": round(vocab_richness, 4),
        "filler_ratio": round(filler_ratio, 4),
        "total_tokens": len(tokens),
        "sentence_count": len(sentences),
        "avg_sentence_length": round(avg_sentence_length, 2),
    }


def _empty_features() -> dict:
    return {
        "keyword_match_score": 0.0,
        "matched_keywords": [],
        "communication_score": 0.0,
        "sentiment_score": 0.5,
        "vocab_richness": 0.0,
        "filler_ratio": 0.0,
        "total_tokens": 0,
        "sentence_count": 0,
        "avg_sentence_length": 0.0,
    }
