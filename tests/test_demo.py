import json
import unittest
from unittest.mock import patch
from urllib.error import URLError

from demo.app import create_app


class DemoTests(unittest.TestCase):
    def setUp(self):
        app = create_app()
        app.config.update(
            TESTING=True,
            N8N_API_KEY="test-only-key",
            N8N_WEBHOOK_URL="http://127.0.0.1:5678/webhook/nouveau-prospect",
        )
        self.app = app
        self.client = app.test_client()
        self.lead = {
            "nom": "Sofia Demo",
            "email": "SOFIA@example.com ",
            "entreprise": "Demo Studio",
            "budget": 4500.50,
            "besoin": "Automate lead tracking",
        }

    def test_form_and_assets_do_not_contain_key(self):
        for path in ("/", "/static/style.css", "/static/script.js"):
            with self.subTest(path=path):
                response = self.client.get(path)
                try:
                    self.assertEqual(response.status_code, 200)
                    self.assertNotIn(b"test-only-key", response.data)
                finally:
                    response.close()

    @patch("demo.app.build_opener")
    def test_forwards_normalized_body_and_key_to_n8n(self, build_opener):
        open_request = build_opener.return_value.open
        open_request.return_value.__enter__.return_value.status = 201
        response = self.client.post("/api/leads", json=self.lead)
        self.assertEqual(response.status_code, 201)
        self.assertTrue(response.json["success"])

        sent = open_request.call_args.args[0]
        self.assertEqual(sent.full_url, self.app.config["N8N_WEBHOOK_URL"])
        self.assertEqual(sent.method, "POST")
        self.assertEqual(sent.get_header("X-api-key"), "test-only-key")
        self.assertEqual(sent.get_header("Content-type"), "application/json")
        self.assertEqual(json.loads(sent.data), {**self.lead, "email": "sofia@example.com"})
        self.assertIsNone(build_opener.call_args.args[0].redirect_request(None, None, 302, None, None, None))

    @patch("demo.app.webhook_status")
    def test_rejects_bad_input_without_contacting_n8n(self, webhook):
        invalid = [
            [],
            {**self.lead, "nom": " "},
            {**self.lead, "email": "invalid"},
            {**self.lead, "budget": -1},
            {**self.lead, "budget": True},
            {**self.lead, "budget": "4500"},
            {**self.lead, "budget": float("inf")},
        ]
        for body in invalid:
            with self.subTest(body=body):
                self.assertEqual(self.client.post("/api/leads", json=body).status_code, 400)
        self.assertEqual(self.client.post("/api/leads", data="abc").status_code, 415)
        for data, status in (("{", 400), ('"' + "x" * 17000 + '"', 413)):
            response = self.client.post("/api/leads", data=data, content_type="application/json")
            self.assertEqual(response.status_code, status)
        webhook.assert_not_called()

    @patch("demo.app.webhook_status")
    def test_maps_upstream_responses(self, webhook):
        for upstream, expected in ((400, 400), (409, 409), (403, 502), (500, 502), (302, 502)):
            with self.subTest(upstream=upstream):
                webhook.return_value = upstream
                response = self.client.post("/api/leads", json=self.lead)
                self.assertEqual(response.status_code, expected)
                self.assertFalse(response.json["success"])

        webhook.side_effect = URLError("offline")
        self.assertEqual(self.client.post("/api/leads", json=self.lead).status_code, 502)

    @patch("demo.app.webhook_status", return_value=404)
    def test_logs_unexpected_upstream_status_without_exposing_credentials(self, webhook):
        with self.assertLogs(self.app.logger, level="WARNING") as logs:
            response = self.client.post("/api/leads", json=self.lead)
        webhook.assert_called_once()
        self.assertEqual(response.status_code, 502)
        self.assertIn("n8n webhook returned unexpected HTTP 404.", logs.output[0])
        self.assertNotIn(self.app.config["N8N_API_KEY"], logs.output[0])
        self.assertNotIn(self.app.config["N8N_WEBHOOK_URL"], logs.output[0])

    @patch("demo.app.webhook_status")
    def test_missing_config(self, webhook):
        self.app.config["N8N_API_KEY"] = ""
        self.assertEqual(self.client.post("/api/leads", json=self.lead).status_code, 503)
        webhook.assert_not_called()


if __name__ == "__main__":
    unittest.main()
