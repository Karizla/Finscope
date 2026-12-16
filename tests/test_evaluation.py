"""Checks FinScope's evaluation calculations and label handling."""

import unittest

from evaluation import evaluate_predictions


SENTIMENT_LABELS = ("Positive", "Neutral", "Negative")


class EvaluationTests(unittest.TestCase):
    def test_accuracy_per_class_scores_and_macro_averages(self):
        rows = [
            {"reference": "Positive", "predicted": "Positive"},
            {"reference": "Positive", "predicted": "Neutral"},
            {"reference": "Negative", "predicted": "Negative"},
            {"reference": "Neutral", "predicted": "Neutral"},
        ]

        result = evaluate_predictions(
            rows, "reference", "predicted", SENTIMENT_LABELS, SENTIMENT_LABELS
        )

        self.assertEqual(result["accuracy"], 0.75)
        self.assertAlmostEqual(result["per_class"][0]["precision"], 1.0)
        self.assertAlmostEqual(result["per_class"][0]["recall"], 0.5)
        self.assertAlmostEqual(result["per_class"][0]["f1"], 2 / 3)
        self.assertAlmostEqual(result["macro_precision"], 5 / 6)
        self.assertAlmostEqual(result["macro_recall"], 5 / 6)
        self.assertAlmostEqual(result["macro_f1"], 7 / 9)

    def test_confusion_matrix_uses_reference_rows_and_prediction_columns(self):
        rows = [{"reference": "Positive", "predicted": "Negative"}]

        result = evaluate_predictions(
            rows, "reference", "predicted", SENTIMENT_LABELS, SENTIMENT_LABELS
        )

        self.assertEqual(result["confusion_matrix"]["Positive"]["Negative"], 1)
        self.assertEqual(result["confusion_matrix"]["Positive"]["Positive"], 0)

    def test_blank_references_are_skipped_and_counted(self):
        rows = [
            {"reference": "Positive", "predicted": "Positive"},
            {"reference": "", "predicted": "Negative"},
        ]

        result = evaluate_predictions(
            rows, "reference", "predicted", SENTIMENT_LABELS, SENTIMENT_LABELS
        )

        self.assertEqual(result["evaluated_rows"], 1)
        self.assertEqual(result["missing_reference_rows"], 1)
        self.assertEqual(result["accuracy"], 1.0)

    def test_labels_are_normalized_for_case_and_outer_spaces(self):
        rows = [{"reference": " positive ", "predicted": "POSITIVE"}]

        result = evaluate_predictions(
            rows, "reference", "predicted", SENTIMENT_LABELS, SENTIMENT_LABELS
        )

        self.assertEqual(result["accuracy"], 1.0)

    def test_unknown_reference_labels_are_not_silently_ignored(self):
        rows = [{"reference": "Bullish", "predicted": "Positive"}]

        with self.assertRaisesRegex(ValueError, "Bullish"):
            evaluate_predictions(
                rows, "reference", "predicted", SENTIMENT_LABELS, SENTIMENT_LABELS
            )

    def test_prediction_only_labels_remain_visible_in_the_matrix(self):
        reference_labels = ("Earnings", "Other")
        prediction_labels = ("Earnings", "Unclassified")
        rows = [{"reference": "Other", "predicted": "Unclassified"}]

        result = evaluate_predictions(
            rows, "reference", "predicted", reference_labels, prediction_labels
        )

        self.assertEqual(result["confusion_matrix"]["Other"]["Unclassified"], 1)
        self.assertIn("Unclassified", result["labels"])


if __name__ == "__main__":
    unittest.main()
