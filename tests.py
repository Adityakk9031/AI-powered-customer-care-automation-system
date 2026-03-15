import os
import tempfile
import unittest

import pandas as pd

from classify import CATEGORY_DESCRIPTIONS, CATEGORIES, _parse_gemini_response, classify_dataset


class TestClassification(unittest.TestCase):
    def setUp(self):
        # Ensure we never call the real Gemini API during tests.
        os.environ["GEMINI_API_KEY"] = ""

    def test_parse_gemini_response_valid(self):
        raw = "```json\n[{\"index\": 1, \"category\": \"order_status\", \"confidence\": 0.9}]```"
        parsed = _parse_gemini_response(raw)
        self.assertIsInstance(parsed, list)
        self.assertEqual(parsed[0]["category"], "order_status")

    def test_parse_gemini_response_invalid(self):
        self.assertIsNone(_parse_gemini_response("no json here"))

    def test_classify_dataset_creates_output(self):
        df = pd.DataFrame(
            {
                "id": [1, 2],
                "message": ["Hello", "Where is my order?"],
                "channel": ["email", "whatsapp"],
                "timestamp": ["2026-01-01 00:00:00", "2026-01-02 00:00:00"],
            }
        )

        with tempfile.TemporaryDirectory() as tmpdir:
            input_path = os.path.join(tmpdir, "dataset.csv")
            output_path = os.path.join(tmpdir, "classified.csv")
            df.to_csv(input_path, index=False)

            result_df = classify_dataset(input_path, output_path)

            self.assertTrue(os.path.exists(output_path))
            self.assertIn("category", result_df.columns)
            self.assertIn("confidence", result_df.columns)
            self.assertTrue(all(c in CATEGORIES for c in result_df["category"]))


if __name__ == "__main__":
    unittest.main()
