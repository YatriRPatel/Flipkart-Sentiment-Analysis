"""
backend/sentiment.py
--------------------
Rule-based sentiment scorer used by the Flask API.
Returns a label and a normalised polarity score in [-1, +1].
"""

import re

_POS_WORDS = {
    "good", "great", "excellent", "amazing", "love", "loved", "nice",
    "best", "perfect", "awesome", "fast", "happy", "recommend", "quality",
    "super", "fantastic", "wonderful", "brilliant", "smooth", "value",
    "satisfied", "pretty", "impressive", "durable", "solid",
}
_NEG_WORDS = {
    "bad", "worst", "poor", "broken", "damaged", "waste", "horrible",
    "slow", "disappointed", "refund", "return", "useless", "ugly",
    "defective", "crash", "dead", "overheating", "hang", "issue",
    "issues", "problem", "problems", "complain", "complaint", "fake",
    "scam", "fraud", "terrible", "awful", "hate", "disgusting",
}

_NEGATORS = {"not", "no", "never", "n't", "without"}


def predict(text: str) -> dict:
    """Return {label, score, pos, neg, tokens} for a single review."""
    if not isinstance(text, str) or not text.strip():
        return {"label": "Neutral", "score": 0.0,
                "pos": 0, "neg": 0, "tokens": 0}

    tokens = re.findall(r"\b[a-z]+\b", text.lower())
    pos = 0
    neg = 0
    invert = False
    for tok in tokens:
        if tok in _NEGATORS:
            invert = True
            continue
        if tok in _POS_WORDS:
            if invert: neg += 1
            else:      pos += 1
        elif tok in _NEG_WORDS:
            if invert: pos += 1
            else:      neg += 1
        invert = False

    n = max(len(tokens), 1)
    score = (pos - neg) / n
    if score >  0.04:  label = "Positive"
    elif score < -0.04: label = "Negative"
    else:               label = "Neutral"

    return {"label": label, "score": round(score, 4),
            "pos": pos, "neg": neg, "tokens": n}
