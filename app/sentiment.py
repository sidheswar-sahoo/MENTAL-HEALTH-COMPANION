"""
Sentiment Analysis Engine
-------------------------
Uses NLTK's VADER (Valence Aware Dictionary and sEntiment Reasoner) lexicon,
which is well suited for short, informal text such as chat messages and
journal entries written by students.

This module also implements a lightweight keyword-based "risk flag" detector
that looks for language associated with acute emotional distress, so the
application can proactively surface crisis-support resources. This is a
simple heuristic layer, NOT a clinical or diagnostic tool.
"""
import nltk

try:
    nltk.data.find("sentiment/vader_lexicon.zip")
except LookupError:
    nltk.download("vader_lexicon", quiet=True)

from nltk.sentiment import SentimentIntensityAnalyzer

_analyzer = SentimentIntensityAnalyzer()

# Heuristic distress keywords used only to raise a supportive prompt in the UI.
# This list is intentionally general and non-exhaustive.
DISTRESS_KEYWORDS = [
    "hopeless", "worthless", "can't go on", "give up", "no reason to live",
    "want to die", "end it all", "self harm", "hurting myself", "suicidal",
    "no point in living", "better off without me",
]


def analyze_sentiment(text: str) -> dict:
    """
    Returns a dict with compound/pos/neu/neg scores, a simple label,
    and a risk_flag boolean based on keyword heuristics.
    """
    scores = _analyzer.polarity_scores(text)
    compound = scores["compound"]

    if compound >= 0.05:
        label = "Positive"
    elif compound <= -0.05:
        label = "Negative"
    else:
        label = "Neutral"

    lowered = text.lower()
    risk_flag = any(keyword in lowered for keyword in DISTRESS_KEYWORDS)

    return {
        "compound": compound,
        "positive": scores["pos"],
        "neutral": scores["neu"],
        "negative": scores["neg"],
        "label": label,
        "risk_flag": risk_flag,
    }
