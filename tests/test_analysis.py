"""Checks batch analysis keeps predictions and references distinct."""

import unittest

from analysis import analyze_headlines


class BatchAnalysisTests(unittest.TestCase):
    def test_batch_results_include_predictions_and_rule_evidence(self):
        rows = [
            {
                "headline": "Company reports record quarterly revenue",
                "data_type": "demo_synthetic",
            }
        ]

        result = analyze_headlines(rows)[0]

        self.assertEqual(result["predicted_sentiment"], "Positive")
        self.assertEqual(result["predicted_event_type"], "Earnings")
        self.assertIn("record", result["sentiment_matches"])
        self.assertIn("revenue", result["event_matches"])
        self.assertEqual(result["reference_sentiment"], "")

    def test_uploaded_reference_labels_do_not_replace_predictions(self):
        rows = [
            {
                "headline": "Company reports record revenue",
                "data_type": "user_uploaded",
                "reference_sentiment": "Negative",
                "reference_event_type": "Operations",
            }
        ]

        result = analyze_headlines(rows)[0]

        self.assertEqual(result["predicted_sentiment"], "Positive")
        self.assertEqual(result["reference_sentiment"], "Negative")
        self.assertEqual(result["predicted_event_type"], "Earnings")
        self.assertEqual(result["reference_event_type"], "Operations")


if __name__ == "__main__":
    unittest.main()
