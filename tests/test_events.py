"""Checks for FinScope's rule-based event-type extraction."""

import unittest

from events import extract_event_type


class EventExtractionTests(unittest.TestCase):
    def test_examples_map_to_the_expected_categories(self):
        examples = {
            "Company reports quarterly revenue": "Earnings",
            "Regulator opens review into proposed bank merger": "Regulatory",
            "Court hears lawsuit over fraud allegations": "Legal",
            "Firms announce a cloud services partnership": "Partnership",
            "Manufacturer pauses production after equipment failure": "Operations",
            "Central bank signals possible interest rate increase": "Macroeconomic",
        }

        for headline, expected_type in examples.items():
            with self.subTest(headline=headline):
                result = extract_event_type(headline)
                self.assertEqual(result["event_type"], expected_type)

    def test_equal_top_matches_are_marked_ambiguous(self):
        result = extract_event_type("Company reports revenue and files lawsuit")

        self.assertEqual(result["event_type"], "Ambiguous")
        self.assertEqual(result["top_categories"], ["Earnings", "Legal"])

    def test_no_keyword_matches_are_unclassified(self):
        result = extract_event_type("Company shares an update about its next release")

        self.assertEqual(result["event_type"], "Unclassified")
        self.assertEqual(result["matched_categories"], {})

    def test_each_phrase_counts_once_even_when_repeated(self):
        result = extract_event_type("Revenue revenue revenue")

        self.assertEqual(result["matched_categories"]["Earnings"], ["revenue"])


if __name__ == "__main__":
    unittest.main()
