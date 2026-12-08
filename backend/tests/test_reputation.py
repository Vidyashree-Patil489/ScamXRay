
import unittest
from unittest.mock import patch

from services.reputation import check_url_reputation


class TestReputation(unittest.TestCase):

    @patch("services.reputation.get_openphish_feed")
    def test_malicious_url(self, mock_feed):
        mock_feed.return_value = (
            {"https://phishing-example.com"},
            False
        )

        result = check_url_reputation(
            "https://phishing-example.com"
        )

        self.assertEqual(result["status"], "malicious")

    @patch("services.reputation.get_openphish_feed")
    def test_url_not_listed(self, mock_feed):
        mock_feed.return_value = (
            {"https://safe-example.com"},
            True
        )

        result = check_url_reputation(
            "https://another-example.com"
        )

        self.assertEqual(result["status"], "not_listed")

    def test_empty_url(self):
        result = check_url_reputation("")

        self.assertEqual(result["status"], "unknown")


if __name__ == "__main__":
    unittest.main()