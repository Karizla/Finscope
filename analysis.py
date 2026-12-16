"""Apply FinScope's sentiment and event rules to a set of headlines."""

from events import extract_event_type
from sentiment import analyze_sentiment


def analyze_headlines(rows):
    """Return predictions and visible rule evidence for each input row."""
    analyzed_rows = []

    for row in rows:
        headline = row["headline"]
        sentiment = analyze_sentiment(headline)
        event = extract_event_type(headline)
        event_evidence = "; ".join(
            f"{category}: {', '.join(matches)}"
            for category, matches in event["matched_categories"].items()
        )

        analyzed_rows.append(
            {
                "headline": headline,
                "data_type": row.get("data_type", "user_input"),
                "predicted_sentiment": sentiment["label"],
                "sentiment_score": sentiment["score"],
                "predicted_event_type": event["event_type"],
                "sentiment_matches": ", ".join(
                    sentiment["positive_matches"] + sentiment["negative_matches"]
                )
                or "None",
                "event_matches": event_evidence or "None",
                "reference_sentiment": row.get("reference_sentiment", ""),
                "reference_event_type": row.get("reference_event_type", ""),
            }
        )

    return analyzed_rows
