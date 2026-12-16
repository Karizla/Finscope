"""A small, explainable word-count baseline for headline sentiment."""

import re


# This is a hand-written teaching list, not a validated financial lexicon.
POSITIVE_WORDS = {
    "beat",
    "beats",
    "exceed",
    "exceeds",
    "gain",
    "gains",
    "grow",
    "grows",
    "growth",
    "profit",
    "profits",
    "rallies",
    "rally",
    "record",
    "rise",
    "rises",
    "strong",
    "strengthens",
    "surge",
    "surges",
    "upgrade",
    "upgrades",
}

NEGATIVE_WORDS = {
    "bankruptcy",
    "cut",
    "cuts",
    "decline",
    "declines",
    "fail",
    "fails",
    "failure",
    "fall",
    "falls",
    "fine",
    "fined",
    "fraud",
    "lawsuit",
    "layoff",
    "layoffs",
    "loss",
    "losses",
    "miss",
    "misses",
    "pause",
    "pauses",
    "recall",
    "recalls",
    "weak",
    "weakens",
}


def analyze_sentiment(headline):
    """Score exact word matches and return both the label and its evidence."""
    tokens = re.findall(r"[a-z]+", headline.lower())
    positive_matches = [word for word in tokens if word in POSITIVE_WORDS]
    negative_matches = [word for word in tokens if word in NEGATIVE_WORDS]

    score = len(positive_matches) - len(negative_matches)
    if score > 0:
        label = "Positive"
    elif score < 0:
        label = "Negative"
    else:
        label = "Neutral"

    return {
        "label": label,
        "score": score,
        "positive_matches": positive_matches,
        "negative_matches": negative_matches,
    }
