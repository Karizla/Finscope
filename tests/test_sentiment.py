"""Checks for FinScope's explainable sentiment baseline."""

import unittest

from sentiment import analyze_sentiment


class SentimentBaselineTests(unittest.TestCase):
    def test_positive_matches_produce_positive_score(self):
        result = analyze_sentiment("The company BEATS estimates and reports profit")

        self.assertEqual(result["label"], "Positive")
        self.assertEqual(result["score"], 2)
        self.assertEqual(result["positive_matches"], ["beats", "profit"])

    def test_negative_matches_produce_negative_score(self):
        result = analyze_sentiment("Production pauses after equipment failure")

        self.assertEqual(result["label"], "Negative")
        self.assertEqual(result["score"], -2)
        self.assertEqual(result["negative_matches"], ["pauses", "failure"])

    def test_no_matches_produce_neutral_score(self):
        result = analyze_sentiment("Central bank discusses interest rates")

        self.assertEqual(result["label"], "Neutral")
        self.assertEqual(result["score"], 0)
        self.assertEqual(result["positive_matches"], [])
        self.assertEqual(result["negative_matches"], [])

    def test_mixed_matches_are_combined_into_one_score(self):
        result = analyze_sentiment("Profit rises, but losses increase")

        self.assertEqual(result["positive_matches"], ["profit", "rises"])
        self.assertEqual(result["negative_matches"], ["losses"])
        self.assertEqual(result["score"], 1)
        self.assertEqual(result["label"], "Positive")


if __name__ == "__main__":
    unittest.main()
