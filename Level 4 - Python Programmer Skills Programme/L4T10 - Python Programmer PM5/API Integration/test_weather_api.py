import json
import os
import unittest
from unittest.mock import patch, Mock
from weather_api import WeatherAPI


class TestWeatherAPI(unittest.TestCase):

    def setUp(self):
        self.api_key = "test_key_12345"
        self.client = WeatherAPI(self.api_key)

    def test_init_without_key_raises_error(self):
        with self.assertRaises(ValueError):
            WeatherAPI(api_key="")

    @patch.dict(os.environ, {"OPENWEATHER_API_KEY": "env_key"}, clear=True)
    def test_init_from_env_var(self):
        client = WeatherAPI()
        self.assertEqual(client.api_key, "env_key")

    # ------------------------------------------------------------------ #
    # Step 2: Test API endpoints
    # ------------------------------------------------------------------ #
    @patch("weather_api.requests.request")
    def test_test_endpoint_success(self, mock_request):
        mock_resp = Mock()
        mock_resp.ok = True
        mock_resp.status_code = 200
        mock_resp.json.return_value = {
            "name": "London",
            "sys": {"country": "GB"},
            "main": {"temp": 15.0},
        }
        mock_request.return_value = mock_resp

        status, data = self.client.test_endpoint("London")
        self.assertEqual(status, 200)
        self.assertEqual(data["name"], "London")

        mock_request.assert_called_once()
        args, kwargs = mock_request.call_args
        self.assertEqual(kwargs["params"]["q"], "London")
        self.assertEqual(kwargs["params"]["appid"], self.api_key)

    @patch("weather_api.requests.request")
    def test_test_endpoint_unauthorized(self, mock_request):
        mock_resp = Mock()
        mock_resp.ok = False
        mock_resp.status_code = 401
        mock_resp.json.return_value = {"message": "Invalid API key"}
        mock_request.return_value = mock_resp

        status, data = self.client.test_endpoint("London")
        self.assertEqual(status, 401)

    # ------------------------------------------------------------------ #
    # Step 3: Retrieve information - GET
    # ------------------------------------------------------------------ #
    @patch("weather_api.requests.request")
    def test_get_weather_success(self, mock_request):
        mock_resp = Mock()
        mock_resp.ok = True
        mock_resp.status_code = 200
        mock_resp.json.return_value = {
            "name": "New York",
            "sys": {"country": "US"},
            "main": {
                "temp": 22.5,
                "feels_like": 20.0,
                "humidity": 65,
                "pressure": 1012,
            },
            "weather": [{"description": "clear sky"}],
            "wind": {"speed": 3.5},
            "clouds": {"all": 10},
        }
        mock_request.return_value = mock_resp

        status, data, readable = self.client.get_weather("New York")
        self.assertEqual(status, 200)
        self.assertEqual(data["name"], "New York")
        self.assertIn("New York", readable)
        self.assertIn("22.5", readable)

        args, kwargs = mock_request.call_args
        self.assertEqual(kwargs["params"]["units"], "metric")

    @patch("weather_api.requests.request")
    def test_get_weather_not_found(self, mock_request):
        mock_resp = Mock()
        mock_resp.ok = False
        mock_resp.status_code = 404
        mock_resp.json.return_value = {"message": "city not found"}
        mock_request.return_value = mock_resp

        status, data, readable = self.client.get_weather("Atlantis")
        self.assertEqual(status, 404)
        self.assertIn("city not found", readable)

    # ------------------------------------------------------------------ #
    # Step 4: Add new data - POST
    # ------------------------------------------------------------------ #
    @patch("weather_api.requests.request")
    def test_save_preferences_success(self, mock_request):
        mock_resp = Mock()
        mock_resp.ok = True
        mock_resp.status_code = 201
        mock_resp.json.return_value = {
            "id": 1,
            "userId": 42,
            "preferred_city": "Tokyo",
            "temperature_units": "metric",
            "contact_method": "email",
            "notifications_enabled": True,
        }
        mock_request.return_value = mock_resp

        status, data = self.client.save_preferences(42, "Tokyo", "metric", "email")
        self.assertEqual(status, 201)
        self.assertEqual(data["userId"], 42)
        self.assertEqual(data["preferred_city"], "Tokyo")

        args, kwargs = mock_request.call_args
        self.assertEqual(args[0], "POST")
        self.assertIn("preferred_city", kwargs["json"])

    # ------------------------------------------------------------------ #
    # Step 5: Change existing information - PUT
    # ------------------------------------------------------------------ #
    @patch("weather_api.requests.request")
    def test_update_preferences_success(self, mock_request):
        mock_resp = Mock()
        mock_resp.ok = True
        mock_resp.status_code = 200
        mock_resp.json.return_value = {
            "id": 1,
            "contact_method": "sms",
            "notifications_enabled": False,
        }
        mock_request.return_value = mock_resp

        status, data = self.client.update_preferences(
            1, {"contact_method": "sms", "notifications_enabled": False}
        )
        self.assertEqual(status, 200)
        self.assertEqual(data["contact_method"], "sms")

        args, kwargs = mock_request.call_args
        self.assertEqual(args[0], "PUT")

    # ------------------------------------------------------------------ #
    # Step 6: Delete existing information - DELETE
    # ------------------------------------------------------------------ #
    @patch("weather_api.requests.request")
    def test_delete_preferences_success(self, mock_request):
        mock_resp = Mock()
        mock_resp.ok = True
        mock_resp.status_code = 200
        mock_resp.json.return_value = {}
        mock_request.return_value = mock_resp

        status, data = self.client.delete_preferences(1)
        self.assertEqual(status, 200)

        args, kwargs = mock_request.call_args
        self.assertEqual(args[0], "DELETE")

    @patch("weather_api.requests.request")
    def test_delete_preferences_not_found(self, mock_request):
        mock_resp = Mock()
        mock_resp.ok = False
        mock_resp.status_code = 404
        mock_resp.json.return_value = {}
        mock_request.return_value = mock_resp

        status, data = self.client.delete_preferences(999)
        self.assertEqual(status, 404)

    # ------------------------------------------------------------------ #
    # Step 7: View the status codes of the response
    # ------------------------------------------------------------------ #
    def test_interpret_status_code(self):
        test_cases = {
            200: "200 OK",
            201: "201 Created",
            204: "204 No Content",
            400: "400 Bad Request",
            401: "401 Unauthorized",
            404: "404 Not Found",
            429: "429 Too Many Requests",
            500: "500 Internal Server Error",
        }
        for code, expected_prefix in test_cases.items():
            result = self.client.interpret_status_code(code)
            self.assertTrue(
                result.startswith(expected_prefix),
                f"Expected '{result}' to start with '{expected_prefix}'",
            )

    def test_interpret_unknown_status_code(self):
        result = self.client.interpret_status_code(418)
        self.assertIn("418", result)
        self.assertIn("Unknown", result)

    # ------------------------------------------------------------------ #
    # Step 8: Generate a Python snippet
    # ------------------------------------------------------------------ #
    def test_generate_snippet(self):
        snippet = self.client.generate_snippet()
        self.assertIn("import requests", snippet)
        self.assertIn("def get_weather", snippet)
        self.assertIn("api.openweathermap.org", snippet)
        self.assertIn("your_api_key_here", snippet)
        # Snippet should be runnable as a standalone module
        self.assertIn('if __name__ == "__main__"', snippet)

    # ------------------------------------------------------------------ #
    # Integration-style: _format_weather output
    # ------------------------------------------------------------------ #
    def test_format_weather(self):
        sample_data = {
            "name": "Paris",
            "sys": {"country": "FR"},
            "main": {
                "temp": 18.0,
                "feels_like": 16.5,
                "humidity": 72,
                "pressure": 1015,
            },
            "weather": [{"description": "partly cloudy"}],
            "wind": {"speed": 4.2},
            "clouds": {"all": 40},
        }
        formatted = self.client._format_weather(sample_data)
        self.assertIn("Paris", formatted)
        self.assertIn("FR", formatted)
        self.assertIn("18.0", formatted)
        self.assertIn("Partly Cloudy", formatted)

    # ------------------------------------------------------------------ #
    # Request timeout handling
    # ------------------------------------------------------------------ #
    @patch("weather_api.requests.request")
    def test_request_timeout(self, mock_request):
        import requests

        mock_request.side_effect = requests.exceptions.Timeout("Connection timed out")
        with self.assertRaises(requests.exceptions.Timeout):
            self.client.get_weather("London")


class TestMain(unittest.TestCase):
    """Test the CLI entry point."""

    @patch("weather_api.WeatherAPI")
    def test_main_no_args(self, mock_api_class):
        import sys

        test_args = ["weather_api.py"]
        with patch.object(sys, "argv", test_args):
            with self.assertRaises(SystemExit) as ctx:
                from weather_api import main

                main()
            self.assertEqual(ctx.exception.code, 1)


if __name__ == "__main__":
    unittest.main()
