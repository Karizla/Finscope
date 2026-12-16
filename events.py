"""Keyword rules that suggest one event type for a financial headline."""

import re


# Each phrase counts at most once per category, even if repeated in a headline.
EVENT_KEYWORDS = {
    "Earnings": (
        "earnings",
        "revenue",
        "quarterly results",
        "quarterly",
        "profit",
        "profits",
        "loss",
        "losses",
        "guidance",
        "estimates",
        "dividend",
        "eps",
    ),
    "Regulatory": (
        "regulator",
        "regulatory",
        "opens review",
        "antitrust",
        "sanction",
        "sanctions",
        "compliance",
        "approval",
        "approved",
        "rule",
        "rules",
    ),
    "Legal": (
        "lawsuit",
        "court",
        "settlement",
        "sued",
        "litigation",
        "fraud",
        "charged",
        "judge",
        "legal",
    ),
    "Partnership": (
        "partnership",
        "partner",
        "partners",
        "alliance",
        "collaboration",
        "joint venture",
        "merger",
        "acquisition",
        "acquires",
    ),
    "Operations": (
        "production",
        "factory",
        "operations",
        "outage",
        "recall",
        "shipment",
        "supply",
        "shutdown",
        "pauses",
        "failure",
        "equipment",
        "layoffs",
        "launch",
        "closes",
    ),
    "Macroeconomic": (
        "central bank",
        "interest rate",
        "interest rates",
        "inflation",
        "unemployment",
        "gdp",
        "recession",
        "economy",
        "economic",
        "tariff",
        "currency",
    ),
}


def extract_event_type(headline):
    """Return the leading category, all matched phrases, and any tie leaders."""
    normalized_headline = " ".join(re.findall(r"[a-z0-9]+", headline.lower()))
    matched_categories = {}

    for category, phrases in EVENT_KEYWORDS.items():
        matches = [
            phrase
            for phrase in phrases
            if re.search(rf"\b{re.escape(phrase)}\b", normalized_headline)
        ]
        if matches:
            matched_categories[category] = matches

    if not matched_categories:
        return {
            "event_type": "Unclassified",
            "matched_categories": {},
            "top_categories": [],
        }

    highest_match_count = max(len(matches) for matches in matched_categories.values())
    top_categories = [
        category
        for category, matches in matched_categories.items()
        if len(matches) == highest_match_count
    ]

    event_type = top_categories[0] if len(top_categories) == 1 else "Ambiguous"
    return {
        "event_type": event_type,
        "matched_categories": matched_categories,
        "top_categories": top_categories,
    }
