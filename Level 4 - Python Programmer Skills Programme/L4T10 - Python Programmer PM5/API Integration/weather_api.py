import requests
import json
import os
from typing import Optional, Dict, Any, Tuple


class WeatherAPI:
    """Comprehensive API client for weather data and user preference simulation.

    Handles OpenWeatherMap (real weather data) and JSONPlaceholder (mock user preferences).
    Covers all CRUD operations with proper status code handling.
    """

    def __init__(self, api_key: Optional[str] = None):
        self.api_key = api_key or os.getenv("OPENWEATHER_API_KEY", "")
        self.weather_base_url = "https://api.openweathermap.org/data/2.5/weather"
        self.mock_base_url = "https://jsonplaceholder.typicode.com/users"
        self._validate_api_key()

    def _validate_api_key(self):
        if not self.api_key:
            raise ValueError(
                "API key is required. Pass it to the constructor or set "
                "OPENWEATHER_API_KEY environment variable."
            )

    def _request(self, method: str, url: str, **kwargs) -> requests.Response:
        resp = requests.request(method, url, timeout=10, **kwargs)
        return resp

    def _format_weather(self, data: Dict[str, Any]) -> str:
        """Format raw weather API response into readable output."""
        main = data.get("main", {})
        weather = data.get("weather", [{}])[0]
        wind = data.get("wind", {})
        return (
            f"Weather in {data.get('name', 'Unknown')}, {data.get('sys', {}).get('country', '')}:\n"
            f"  Condition: {weather.get('description', 'N/A').title()}\n"
            f"  Temperature: {main.get('temp', 'N/A')}°C\n"
            f"  Feels like: {main.get('feels_like', 'N/A')}°C\n"
            f"  Humidity: {main.get('humidity', 'N/A')}%\n"
            f"  Pressure: {main.get('pressure', 'N/A')} hPa\n"
            f"  Wind Speed: {wind.get('speed', 'N/A')} m/s\n"
            f"  Cloudiness: {data.get('clouds', {}).get('all', 'N/A')}%"
        )

    # ------------------------------------------------------------------ #
    # Step 2: Test API endpoints
    # ------------------------------------------------------------------ #
    def test_endpoint(self, city: str = "London") -> Tuple[int, Dict[str, Any]]:
        """Verify weather API accessibility and API key validity."""
        params = {"q": city, "appid": self.api_key}
        resp = self._request("GET", self.weather_base_url, params=params)
        data = resp.json() if resp.ok else {}
        return resp.status_code, data

    # ------------------------------------------------------------------ #
    # Step 3: Retrieve information – GET
    # ------------------------------------------------------------------ #
    def get_weather(self, city: str, units: str = "metric") -> Tuple[int, Dict[str, Any], str]:
        """Fetch and display current weather for any city."""
        params = {"q": city, "appid": self.api_key, "units": units}
        resp = self._request("GET", self.weather_base_url, params=params)
        if resp.ok:
            data = resp.json()
            readable = self._format_weather(data)
        else:
            data = resp.json()
            readable = f"Error: {data.get('message', 'Unknown error')}"
        return resp.status_code, data, readable

    # ------------------------------------------------------------------ #
    # Step 4: Add new data – POST
    # ------------------------------------------------------------------ #
    def save_preferences(
        self, user_id: int, city: str, units: str, contact: str
    ) -> Tuple[int, Dict[str, Any]]:
        """Simulate saving user weather notification preferences via mock API."""
        payload = {
            "userId": user_id,
            "preferred_city": city,
            "temperature_units": units,
            "contact_method": contact,
            "notifications_enabled": True,
        }
        resp = self._request("POST", self.mock_base_url, json=payload)
        data = resp.json() if resp.ok else {}
        return resp.status_code, data

    # ------------------------------------------------------------------ #
    # Step 5: Change existing information – PUT
    # ------------------------------------------------------------------ #
    def update_preferences(
        self, user_id: int, updates: Dict[str, Any]
    ) -> Tuple[int, Dict[str, Any]]:
        """Simulate updating existing user notification preferences via mock API."""
        resp = self._request("PUT", f"{self.mock_base_url}/{user_id}", json=updates)
        data = resp.json() if resp.ok else {}
        return resp.status_code, data

    # ------------------------------------------------------------------ #
    # Step 6: Delete existing information – DELETE
    # ------------------------------------------------------------------ #
    def delete_preferences(self, user_id: int) -> Tuple[int, Dict[str, Any]]:
        """Simulate removing a user's notification preferences via mock API."""
        resp = self._request("DELETE", f"{self.mock_base_url}/{user_id}")
        data = resp.json() if resp.ok and resp.text else {}
        return resp.status_code, data

    # ------------------------------------------------------------------ #
    # Step 7: View the status codes of the response
    # ------------------------------------------------------------------ #
    @staticmethod
    def interpret_status_code(status_code: int) -> str:
        """Return human-readable meaning of an HTTP status code."""
        meanings = {
            200: "200 OK - Request succeeded",
            201: "201 Created - Resource created successfully",
            204: "204 No Content - Request succeeded, no content returned",
            400: "400 Bad Request - Invalid request syntax",
            401: "401 Unauthorized - Invalid or missing API key",
            404: "404 Not Found - Resource not found",
            429: "429 Too Many Requests - Rate limit exceeded",
            500: "500 Internal Server Error - Server-side error",
        }
        return meanings.get(status_code, f"{status_code} - Unknown status code")

    # ------------------------------------------------------------------ #
    # Step 8: Generate a Python snippet
    # ------------------------------------------------------------------ #
    @staticmethod
    def generate_snippet() -> str:
        """Return a reusable Python snippet for weather API automation."""
        return """import requests

API_KEY = "your_api_key_here"
BASE_URL = "https://api.openweathermap.org/data/2.5/weather"


def get_weather(city, units="metric"):
    params = {"q": city, "appid": API_KEY, "units": units}
    resp = requests.get(BASE_URL, params=params, timeout=10)
    if resp.status_code == 200:
        data = resp.json()
        print(f"City: {data['name']}")
        print(f"Temperature: {data['main']['temp']}°{units[0].upper()}")
        print(f"Condition: {data['weather'][0]['description'].title()}")
        print(f"Humidity: {data['main']['humidity']}%")
    else:
        print(f"Error {resp.status_code}: {resp.json().get('message', 'Unknown')}")
    return resp.status_code, resp.json()


if __name__ == "__main__":
    get_weather("London")
"""


# ------------------------------------------------------------------ #
# CLI entry point
# ------------------------------------------------------------------ #
def main():
    import sys

    if len(sys.argv) < 2:
        print("Usage: python weather_api.py <city> [api_key]")
        print("  or set OPENWEATHER_API_KEY environment variable")
        sys.exit(1)

    city = sys.argv[1]
    api_key = sys.argv[2] if len(sys.argv) > 2 else None

    try:
        client = WeatherAPI(api_key)
    except ValueError as e:
        print(f"Error: {e}")
        sys.exit(1)

    print(f"\n--- Step 2: Testing endpoint with city '{city}' ---")
    status, _ = client.test_endpoint(city)
    print(f"Status: {client.interpret_status_code(status)}")

    print(f"\n--- Step 3: Fetching weather for '{city}' ---")
    status, data, readable = client.get_weather(city)
    print(f"Status: {client.interpret_status_code(status)}")
    print(readable)

    print(f"\n--- Step 4: POST - Saving user preferences ---")
    status, data = client.save_preferences(1, city, "metric", "email")
    print(f"Status: {client.interpret_status_code(status)}")
    if data:
        print(f"Created user preference record: {json.dumps(data, indent=2)}")

    print(f"\n--- Step 5: PUT - Updating user preferences ---")
    status, data = client.update_preferences(1, {"contact_method": "sms"})
    print(f"Status: {client.interpret_status_code(status)}")
    if data:
        print(f"Updated record: {json.dumps(data, indent=2)}")

    print(f"\n--- Step 6: DELETE - Removing user preferences ---")
    status, data = client.delete_preferences(1)
    print(f"Status: {client.interpret_status_code(status)}")

    print(f"\n--- Step 7: Status Code Summary ---")
    print("All status codes were logged and interpreted above.")

    print(f"\n--- Step 8: Reusable Python Snippet ---")
    print(client.generate_snippet())


if __name__ == "__main__":
    main()
