
import unittest
from unittest.mock import patch

import httpx2

from app import app
from test_safety import create_sample_result
from google.genai import errors


class TestFlaskAPI(unittest.TestCase):

    def setUp(self):
        app.config["TESTING"] = True
        self.client = app.test_client()

        self.valid_email = {
            "subject": "Synthetic partnership proposal",
            "sender": "contact@brand.example",
            "body": "We would like to offer USD 2500 for a collaboration."
        }

    def test_homepage(self):
        response = self.client.get("/")
        self.assertEqual(response.status_code, 200)

    def test_health_endpoint(self):
        response = self.client.get("/api/health")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.get_json()["status"], "healthy")

    @patch("app.analyze_email")
    def test_successful_analysis(self, mock_analyze):
        mock_analyze.return_value = create_sample_result()

        response = self.client.post(
            "/api/analyze",
            json=self.valid_email
        )

        data = response.get_json()

        self.assertEqual(response.status_code, 200)
        self.assertTrue(data["success"])
        self.assertEqual(
            data["analysis"]["classification"],
            "brand_deal"
        )
        self.assertIn("processing_time", data)
        mock_analyze.assert_called_once()

    @patch("app.analyze_email")
    def test_empty_body(self, mock_analyze):
        response = self.client.post(
            "/api/analyze",
            json={"body": ""}
        )

        self.assertEqual(response.status_code, 400)
        self.assertFalse(response.get_json()["success"])
        mock_analyze.assert_not_called()

    @patch("app.analyze_email")
    def test_whitespace_body(self, mock_analyze):
        response = self.client.post(
            "/api/analyze",
            json={"body": "   "}
        )

        self.assertEqual(response.status_code, 400)
        mock_analyze.assert_not_called()

    @patch("app.analyze_email")
    def test_invalid_body_type(self, mock_analyze):
        response = self.client.post(
            "/api/analyze",
            json={"body": 123}
        )

        self.assertEqual(response.status_code, 400)
        mock_analyze.assert_not_called()

    @patch("app.analyze_email")
    def test_non_json_request(self, mock_analyze):
        response = self.client.post(
            "/api/analyze",
            data="Plain text email",
            content_type="text/plain"
        )

        self.assertEqual(response.status_code, 415)
        mock_analyze.assert_not_called()

    @patch("app.analyze_email")
    def test_malformed_json(self, mock_analyze):
        response = self.client.post(
            "/api/analyze",
            data='{"body":',
            content_type="application/json"
        )

        self.assertEqual(response.status_code, 400)
        mock_analyze.assert_not_called()

    @patch("app.analyze_email")
    def test_json_array_rejected(self, mock_analyze):
        response = self.client.post(
            "/api/analyze",
            json=["invalid", "request"]
        )

        self.assertEqual(response.status_code, 400)
        mock_analyze.assert_not_called()

    @patch("app.analyze_email")
    def test_body_length_limit(self, mock_analyze):
        response = self.client.post(
            "/api/analyze",
            json={"body": "A" * 20001}
        )

        self.assertEqual(response.status_code, 400)
        mock_analyze.assert_not_called()

    @patch("app.analyze_email")
    def test_request_size_limit(self, mock_analyze):
        response = self.client.post(
            "/api/analyze",
            json={"body": "A" * (300 * 1024)}
        )

        self.assertEqual(response.status_code, 413)
        mock_analyze.assert_not_called()

    @patch("app.analyze_email")
    def test_api_timeout(self, mock_analyze):
        mock_analyze.side_effect = TimeoutError(
            "Synthetic timeout"
        )

        response = self.client.post(
            "/api/analyze",
            json=self.valid_email
        )

        self.assertEqual(response.status_code, 504)
        self.assertFalse(response.get_json()["success"])

    @patch("app.analyze_email")
    def test_http_timeout(self, mock_analyze):
        mock_analyze.side_effect = httpx2.ReadTimeout(
            "Synthetic HTTP timeout"
        )

        response = self.client.post(
            "/api/analyze",
            json=self.valid_email
        )

        self.assertEqual(response.status_code, 504)

    @patch("app.analyze_email")
    def test_invalid_ai_response(self, mock_analyze):
        mock_analyze.side_effect = ValueError(
            "Synthetic invalid AI response"
        )

        response = self.client.post(
            "/api/analyze",
            json=self.valid_email
        )

        self.assertEqual(response.status_code, 502)
        self.assertFalse(response.get_json()["success"])

    @patch("app.analyze_email")
    def test_unexpected_server_error(self, mock_analyze):
        mock_analyze.side_effect = RuntimeError(
            "Synthetic internal error"
        )

        response = self.client.post(
            "/api/analyze",
            json=self.valid_email
        )

        self.assertEqual(response.status_code, 500)

        data = response.get_json()

        self.assertFalse(data["success"])
        self.assertNotIn(
            "Synthetic internal error",
            data["error"]
        )

    
    @patch("app.analyze_email")
    def test_gemini_rate_limit(self, mock_analyze):
        mock_analyze.side_effect = errors.ClientError(
            429,
            {
                "error": {
                    "code": 429,
                    "message": "Synthetic rate limit",
                    "status": "RESOURCE_EXHAUSTED"
                }
            }
        )

        response = self.client.post(
            "/api/analyze",
            json=self.valid_email
        )

        self.assertEqual(response.status_code, 429)
        self.assertFalse(response.get_json()["success"])

    @patch("app.analyze_email")
    def test_gemini_service_unavailable(self, mock_analyze):
        mock_analyze.side_effect = errors.ServerError(
            503,
            {
                "error": {
                    "code": 503,
                    "message": "Synthetic service failure",
                    "status": "UNAVAILABLE"
                }
            }
        )

        response = self.client.post(
            "/api/analyze",
            json=self.valid_email
        )

        self.assertEqual(response.status_code, 503)
        self.assertFalse(response.get_json()["success"])

    @patch("app.analyze_email")
    def test_gemini_configuration_error(self, mock_analyze):
        mock_analyze.side_effect = errors.ClientError(
            403,
            {
                "error": {
                    "code": 403,
                    "message": "Synthetic permission failure",
                    "status": "PERMISSION_DENIED"
                }
            }
        )

        response = self.client.post(
            "/api/analyze",
            json=self.valid_email
        )

        self.assertEqual(response.status_code, 500)
        self.assertFalse(response.get_json()["success"])

    @patch("app.analyze_email")
    def test_gemini_other_api_error(self, mock_analyze):
        mock_analyze.side_effect = errors.ClientError(
            400,
            {
                "error": {
                    "code": 400,
                    "message": "Synthetic provider error",
                    "status": "INVALID_ARGUMENT"
                }
            }
        )

        response = self.client.post(
            "/api/analyze",
            json=self.valid_email
        )

        self.assertEqual(response.status_code, 502)
        self.assertFalse(response.get_json()["success"])



if __name__ == "__main__":
    unittest.main()
