import unittest
from unittest.mock import patch

from services.url_analyzer import (
    analyze_url_comprehensive,
    get_explicit_scheme,
    _is_public_ip
)


class TestURLAnalyzer(unittest.TestCase):

    def test_explicit_scheme(self):
        self.assertEqual(
            get_explicit_scheme("https://google.com"),
            "https"
        )

    def test_no_scheme(self):
        self.assertEqual(
            get_explicit_scheme("google.com"),
            ""
        )

    def test_private_ip_blocked(self):
        self.assertFalse(_is_public_ip("127.0.0.1"))
        self.assertFalse(_is_public_ip("192.168.1.1"))

    def test_public_ip_allowed(self):
        self.assertTrue(_is_public_ip("8.8.8.8"))

    def test_invalid_url(self):
        result = analyze_url_comprehensive("")

        self.assertEqual(result["verdict"], "Unknown")

    def test_punycode_detection(self):
        result = analyze_url_comprehensive(
            "https://xn--example-9d0b.com",
            execute_network=False
        )

        self.assertIn(
            "punycode_domain",
            result["url_flags"]
        )

    @patch("services.url_analyzer.check_url_reputation")
    @patch("services.url_analyzer._resolve_hostname")
    def test_ssrf_blocking(self, mock_dns, mock_reputation):

        mock_dns.return_value = {
            "status": "blocked",
            "ips": ["127.0.0.1"],
            "unsafe_ips": ["127.0.0.1"]
        }

        mock_reputation.return_value = {
            "status": "not_listed"
        }

        result = analyze_url_comprehensive(
            "https://example.com"
        )

        self.assertEqual(result["verdict"], "Malicious")


if __name__ == "__main__":
    unittest.main()
    