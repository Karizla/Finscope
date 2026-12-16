"""Checks for FinScope's demo headline data."""

import unittest

from data import DEMO_DATA_TYPE, load_demo_headlines, parse_uploaded_csv


class DemoHeadlineDataTests(unittest.TestCase):
    def test_demo_data_has_headlines(self):
        headlines = load_demo_headlines()

        self.assertGreaterEqual(len(headlines), 5)
        self.assertTrue(all(row["headline"].strip() for row in headlines))

    def test_ids_are_unique(self):
        headlines = load_demo_headlines()
        ids = [row["headline_id"] for row in headlines]

        self.assertEqual(len(ids), len(set(ids)))

    def test_every_row_is_marked_as_synthetic_demo_data(self):
        headlines = load_demo_headlines()

        self.assertTrue(all(row["data_type"] == DEMO_DATA_TYPE for row in headlines))

    def test_uploaded_csv_keeps_reference_labels_separate(self):
        content = (
            b"headline,reference_sentiment,reference_event_type\n"
            b"Company reports revenue,Positive,Earnings\n"
        )

        rows = parse_uploaded_csv(content)

        self.assertEqual(rows[0]["data_type"], "user_uploaded")
        self.assertEqual(rows[0]["reference_sentiment"], "Positive")
        self.assertEqual(rows[0]["reference_event_type"], "Earnings")

    def test_uploaded_csv_requires_headline_column(self):
        with self.assertRaisesRegex(ValueError, "headline"):
            parse_uploaded_csv(b"title\nA company reports revenue\n")

    def test_uploaded_csv_rejects_blank_headlines(self):
        with self.assertRaisesRegex(ValueError, "blank headline"):
            parse_uploaded_csv(b"headline\n   \n")


if __name__ == "__main__":
    unittest.main()
